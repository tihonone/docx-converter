import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio
from playwright.async_api import async_playwright
H='''<h1><a id="_Toc1"></a><strong>Заголовок</strong></h1><p>Текст<sup><a href="#doc-1-footnote-1" id="doc-1-footnote-ref-1">[1]</a></sup> со <a href="#_Toc1">ссылкой</a>, <a href="https://x.org/a b(1)">внешней</a> и <code>a`b</code>.<br />Новая строка. <u>под</u> <mark>выд</mark> H<sub>2</sub>O</p>
<ul><li>Один<ul><li>Вложенный<ol><li>Раз</li><li>Два</li></ol></li></ul></li><li>Два</li></ul>
<blockquote><p>Цитата</p><p>вторая</p></blockquote><pre>код
  строка</pre><hr /><table><thead><tr><th>A</th><th>B</th></tr></thead><tbody><tr><td><p>1</p><p>2</p></td><td>x</td></tr></tbody></table>
<p>1. не список</p><p><img src="images/image-001.png" alt="рис [1]" /></p>
<ol><li id="doc-1-footnote-1"><p>Текст сноски <a href="#doc-1-footnote-ref-1">↑</a></p></li></ol>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        r=await pg.evaluate("""(h)=>{const doc=new DOMParser().parseFromString('<!DOCTYPE html><html><body>'+h+'</body></html>','text/html');
        const heads=[...doc.body.querySelectorAll('h1,h2,h3,h4,h5,h6')];
        const o=window.__docx2html.getOpts(); o.o_out='md'; o.md_bullet='-';
        return window.__docx2html.toMarkdown(doc,doc.body,o,{heads,title:'t',fileName:'f.docx'}).text}""",H)
        print(r); await b.close()
asyncio.run(main())
