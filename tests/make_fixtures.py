#!/usr/bin/env python3
"""Генерирует tests/fixtures/test4.docx: три раздела (книжный, альбомный, книжный),
таблицы со скриншотами, мелкий значок в ячейке, таблица с объединёнными ячейками."""
import io, os
from docx import Document
from docx.shared import Cm
from docx.enum.section import WD_ORIENT, WD_SECTION
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "test4.docx")


def png(w, h, text, color):
    im = Image.new("RGB", (w, h), color)
    d = ImageDraw.Draw(im)
    d.rectangle([2, 2, w - 3, h - 3], outline=(30, 30, 30), width=3)
    d.text((12, 12), text, fill=(0, 0, 0))
    b = io.BytesIO(); im.save(b, "PNG"); b.seek(0)
    return b


def set_widths(table, widths_cm):
    table.autofit = False
    for i, w in enumerate(widths_cm):
        table.columns[i].width = Cm(w)
        for c in table.columns[i].cells:
            c.width = Cm(w)


doc = Document()
s1 = doc.sections[0]
s1.page_width, s1.page_height = Cm(21), Cm(29.7)
s1.left_margin = s1.right_margin = Cm(2)
doc.add_heading("Руководство со скриншотами", 1)
doc.add_paragraph("Раздел 1, книжная ориентация. Ниже таблица: значок, скриншот, комментарий.")

t = doc.add_table(rows=2, cols=3); t.style = "Table Grid"
set_widths(t, [3, 9, 4])
t.cell(0, 0).text = "Шаг"; t.cell(0, 1).text = "Скриншот"; t.cell(0, 2).text = "Комментарий"
t.cell(1, 0).paragraphs[0].add_run().add_picture(png(32, 32, "i", (255, 220, 120)), width=Cm(0.6))
t.cell(1, 1).paragraphs[0].add_run().add_picture(png(900, 500, "screenshot A", (200, 225, 255)), width=Cm(8.5))
t.cell(1, 2).text = "Нажмите кнопку"

doc.add_paragraph("Таблица с объединёнными ячейками:")
t2 = doc.add_table(rows=3, cols=3); t2.style = "Table Grid"
set_widths(t2, [5, 5, 6])
t2.cell(0, 0).merge(t2.cell(0, 1)).text = "Объединённая шапка"
t2.cell(0, 2).text = "C"
for r in (1, 2):
    for c in range(3):
        t2.cell(r, c).text = f"{r}.{c}"

s2 = doc.add_section(WD_SECTION.NEW_PAGE)
s2.orientation = WD_ORIENT.LANDSCAPE
s2.page_width, s2.page_height = Cm(29.7), Cm(21)
s2.left_margin = s2.right_margin = Cm(2)
doc.add_heading("Альбомный раздел", 2)
doc.add_paragraph("Раздел 2, альбомная ориентация. Широкая таблица с двумя скриншотами.")
t3 = doc.add_table(rows=2, cols=2); t3.style = "Table Grid"
set_widths(t3, [12.5, 12.5])
t3.cell(0, 0).text = "Было"; t3.cell(0, 1).text = "Стало"
t3.cell(1, 0).paragraphs[0].add_run().add_picture(png(1000, 600, "before", (255, 210, 210)), width=Cm(12))
t3.cell(1, 1).paragraphs[0].add_run().add_picture(png(1000, 600, "after", (210, 255, 210)), width=Cm(12))

s3 = doc.add_section(WD_SECTION.NEW_PAGE)
s3.orientation = WD_ORIENT.PORTRAIT
s3.page_width, s3.page_height = Cm(21), Cm(29.7)
s3.left_margin = s3.right_margin = Cm(2)
doc.add_heading("Заключение", 2)
doc.add_paragraph("Раздел 3, книжная ориентация. Обычный текст без таблиц.")
doc.add_paragraph("Первый пункт", style="List Bullet")
doc.add_paragraph("Второй пункт", style="List Bullet")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("OK", OUT)
