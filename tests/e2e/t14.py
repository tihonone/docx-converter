"""Титульный лист, оглавление, нумерация списков, таблицы с переносом (фикстура test5.docx). Падает с AssertionError при расхождении."""
import os,asyncio,re
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
from playwright.async_api import async_playwright

async def conv(pg,opts):
    await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
    await pg.evaluate("localStorage.clear()")
    await pg.reload()
    for k,v in opts.items():
        await pg.evaluate("([k,v])=>{const e=document.getElementById(k); if(e.type==='checkbox') e.checked=!!v; else e.value=v; e.dispatchEvent(new Event('change',{bubbles:true}));}",[k,v])
    await pg.set_input_files('#picker',FX+'/test5.docx')
    await pg.wait_for_selector('.file .meta .ok, .file .meta .err',timeout=30000)
    r=await pg.evaluate("(()=>{const x=__docx2html.state.files[0]; return JSON.stringify({err:x.error,html:x.result&&x.result.html,msgs:x.result&&x.result.messages})})()")
    import json; r=json.loads(r); assert not r['err'],r['err']; return r['html'],r['msgs']

def strip(h): return re.sub(r'data:image[^"\)]+','DATA',h)

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1100,'height':900})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        # 1. значения по умолчанию, HTML
        h,m=await conv(pg,{'o_mode':'fragment'}); h=strip(h)
        assert 'class="docx-cover"' in h and 'docx-cover-bg' in h and 'docx-cover-fg' in h, 'обложка'
        assert h.index('docx-cover-in')<h.index('<nav class="toc">'), 'оглавление после обложки'
        assert 'Руководство пользователя' in h.split('<nav')[0], 'текст в обложке'
        nav=h[h.index('<nav'):h.index('</nav>')]
        assert nav.count('<a href="#_Toc')==3 and '<ul>' in nav and nav.count('<ul>')==2, 'вложенное оглавление документа'
        assert '>7<' not in nav and '\t' not in nav, 'номера страниц удалены'
        assert 'id="_Toc1"' in h, 'якоря'
        for lab in ['1.','1.1.','1.2.','1.3.','1.4.','2.1.1.','A.','B.']:
            assert '<span class="docx-num">'+lab+'</span>' in h, 'метка '+lab
        assert '<ol' not in h
        assert h.count('overflow-wrap:anywhere')==2 and h.count('docx-tscroll"')==2, 'перенос и прокрутка'
        # 2. титульный лист без фона / без обработки
        h,_=await conv(pg,{'o_mode':'fragment','c_cover':'text'}); h=strip(h)
        assert 'docx-cover-plain' in h and 'docx-cover-bg' not in h and 'class="docx-cover-fg"' not in h
        h,_=await conv(pg,{'o_mode':'fragment','c_cover':'image'}); h=strip(h)
        assert 'docx-cover' not in h
        # 3. оглавление: none / gen
        h,_=await conv(pg,{'o_mode':'fragment','s_tocm':'none'}); assert '<nav' not in strip(h) and 'Содержание' not in strip(h)
        h,_=await conv(pg,{'o_mode':'fragment','s_tocm':'gen'}); h=strip(h)
        assert h.index('docx-cover-in')<h.index('<nav class="toc">') and '#установка' in h and '_Toc1">1.' not in h
        # 4. структурные списки
        h,_=await conv(pg,{'o_mode':'fragment','l_mode':'struct'}); h=strip(h)
        assert '<ol type="A">' in h, 'буквенный список как ol'
        assert '<span class="docx-num">1.1.</span>' in h, 'составные номера остаются текстом'
        # 5. перенос выключен, сжатие
        h,_=await conv(pg,{'o_mode':'fragment','t_wrap':False,'t_narrow':'shrink'}); h=strip(h)
        assert 'overflow-wrap:anywhere' not in h and 'docx-tscroll' not in h
        # 6. Markdown
        h,m=await conv(pg,{'o_out':'md'}); h=strip(h)
        assert 'docx-cover' not in h and '**Руководство пользователя**' in h and '2.1.1. Пункт' in h and '**Содержание**' in h
        assert '- [1. Установка](#установка)' in h and '  - [1.1 Подготовка](#подготовка)' in h, h[:900]
        # 7. вёрстка: нет горизонтальной прокрутки страницы на узкой области
        for mode,w in (('scroll',360),('shrink',700)):
            await conv(pg,{'o_mode':'full','t_narrow':mode})
            html=await pg.evaluate("__docx2html.state.files[0].result.html")
            await pg.set_viewport_size({'width':w,'height':800}); await pg.set_content(html); await pg.wait_for_timeout(300)
            sw=await pg.evaluate("document.documentElement.scrollWidth")
            assert sw<=w+1, (mode,sw,w)
        print('OK; ERRS',errs); assert not errs; await b.close()
asyncio.run(main())
