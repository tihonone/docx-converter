#!/usr/bin/env python3
"""Генерирует tests/fixtures/test5.docx: титульный лист с фоном и логотипом (привязанные рисунки),
оглавление (стили TOC и ссылки на закладки), многоуровневые списки через таблицы, длинные ссылки в таблице."""
import io, os, copy
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "test5.docx")


def png(w, h, color, text=""):
    im = Image.new("RGB", (w, h), color)
    if text:
        ImageDraw.Draw(im).text((10, 10), text, fill=(0, 0, 0))
    b = io.BytesIO(); im.save(b, "PNG"); b.seek(0)
    return b


def anchor_xml(rid, idn, cx, cy, hrel, hval, vrel, vval, behind, name):
    hpos = f'<wp:align>{hval}</wp:align>' if isinstance(hval, str) else f'<wp:posOffset>{hval}</wp:posOffset>'
    return f'''<w:r {nsdecls("w")} xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
 xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:drawing>
<wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="{idn}" behindDoc="{1 if behind else 0}" locked="0" layoutInCell="1" allowOverlap="1">
<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="{hrel}">{hpos}</wp:positionH><wp:positionV relativeFrom="{vrel}"><wp:posOffset>{vval}</wp:posOffset></wp:positionV>
<wp:extent cx="{cx}" cy="{cy}"/><wp:wrapNone/><wp:docPr id="{idn}" name="{name}"/>
<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="{idn}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>
<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>
</wp:anchor></w:drawing></w:r>'''


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2); sec.top_margin = sec.bottom_margin = Cm(2)
PWE, PHE = int(21 * 360000), int(29.7 * 360000)

# --- титульный лист ---
p0 = doc.add_paragraph()
rid_bg, _ = doc.part.get_or_add_image(png(420, 594, (40, 170, 140), "bg"))
rid_logo, _ = doc.part.get_or_add_image(png(300, 60, (255, 255, 255), "LOGO"))
p0._p.append(parse_xml(anchor_xml(rid_bg, 101, PWE, PHE, "page", 0, "page", 0, True, "bg")))
p0._p.append(parse_xml(anchor_xml(rid_logo, 102, 2160000, 430000, "margin", "left", "paragraph", 600000, False, "logo")))
for _ in range(8):
    doc.add_paragraph()
r = doc.add_paragraph().add_run("Руководство пользователя"); r.bold = True; r.font.size = Pt(40)
r = doc.add_paragraph().add_run("Версия 1.0"); r.font.size = Pt(24)

# --- оглавление ---
for lvl in (1, 2):
    st = doc.styles.add_style(f"toc {lvl}", WD_STYLE_TYPE.PARAGRAPH); st.base_style = doc.styles["Normal"]
toc_items = [(1, "1. Установка", "_Toc1"), (2, "1.1 Подготовка", "_Toc2"), (1, "2. Настройка", "_Toc3")]
doc.add_paragraph("Содержание", style="toc 2")
for lvl, txt, bm in toc_items:
    p = doc.add_paragraph(style=f"toc {lvl}")
    p._p.append(parse_xml(f'''<w:hyperlink {nsdecls("w")} w:anchor="{bm}"><w:r><w:t>{txt}</w:t></w:r><w:r><w:tab/></w:r><w:r><w:t>7</w:t></w:r></w:hyperlink>'''))
doc.add_page_break()


def heading(text, lvl, bm, bid):
    h = doc.add_heading(text, lvl)
    h._p.insert(1, parse_xml(f'<w:bookmarkStart {nsdecls("w")} w:id="{bid}" w:name="{bm}"/>'))
    h._p.append(parse_xml(f'<w:bookmarkEnd {nsdecls("w")} w:id="{bid}"/>'))


# --- нумерация ---
numbering = doc.part.numbering_part.element
first_num = numbering.find(qn('w:num'))


def add_abs(el):
    first_num.addprevious(el) if first_num is not None else numbering.append(el)


add_abs(parse_xml(f'''<w:abstractNum {nsdecls("w")} w:abstractNumId="90"><w:multiLevelType w:val="multilevel"/>
<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="360" w:hanging="360"/></w:pPr></w:lvl>
<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1.%2."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr></w:lvl>
<w:lvl w:ilvl="2"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1.%2.%3."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="1080" w:hanging="360"/></w:pPr></w:lvl>
</w:abstractNum>'''))
add_abs(parse_xml(f'''<w:abstractNum {nsdecls("w")} w:abstractNumId="91"><w:multiLevelType w:val="singleLevel"/>
<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="upperLetter"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="360" w:hanging="360"/></w:pPr></w:lvl></w:abstractNum>'''))
# num-элементы должны идти после всех abstractNum
numbering.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="90"><w:abstractNumId w:val="90"/></w:num>'))
numbering.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="91"><w:abstractNumId w:val="91"/></w:num>'))


def numbered(text, num, lvl, container=None):
    p = (container or doc).add_paragraph(text)
    p._p.get_or_add_pPr().append(parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="{lvl}"/><w:numId w:val="{num}"/></w:numPr>'))
    return p


heading("Установка", 1, "_Toc1", 1)
numbered("Первый уровень", 90, 0)
numbered("Подготовьте сервер.", 90, 1)
t = doc.add_table(rows=2, cols=2); t.style = "Table Grid"
c = t.cell(0, 0); c.paragraphs[0].text = ""; c._tc.remove(c.paragraphs[0]._p); numbered("Скачайте дистрибутив.", 90, 1, c); t.cell(0, 1).text = "Рисунок 1"
c = t.cell(1, 0); c.paragraphs[0].text = ""; c._tc.remove(c.paragraphs[0]._p); numbered("Запустите установщик.", 90, 1, c); t.cell(1, 1).text = "Рисунок 2"
numbered("Проверьте результат.", 90, 1)
heading("Подготовка", 2, "_Toc2", 2)
numbered("Второй уровень 1", 90, 0)
numbered("Пункт третьего уровня без второго.", 90, 2)
heading("Настройка", 1, "_Toc3", 3)
numbered("Первая буква", 91, 0)
numbered("Вторая буква", 91, 0)

# --- таблица с длинными ссылками ---
doc.add_paragraph("Ссылки:")
t2 = doc.add_table(rows=2, cols=3); t2.style = "Table Grid"; t2.autofit = False
for i, w in enumerate([2.5, 9, 5.5]):
    for cell in t2.columns[i].cells: cell.width = Cm(w)
t2.cell(0, 0).text = "Дата"; t2.cell(0, 1).text = "Адрес"; t2.cell(0, 2).text = "Комментарий"
t2.cell(1, 0).text = "17.02.2026"
t2.cell(1, 1).text = "https://support.example.com/help/KATA/8.0/en-US/246841/very/long/path/without/spaces/index.htm?param=1234567890abcdef"
t2.cell(1, 2).text = "Длинная ссылка без пробелов"

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("OK", OUT)
