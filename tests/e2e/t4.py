import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test.docx')
        await pg.wait_for_selector('.file .meta .ok')
        print(await pg.evaluate("""async()=>{const orig=mammoth.convertToHtml;let seen;mammoth.convertToHtml=function(i,o){seen=JSON.stringify(Object.assign({},i,{arrayBuffer:'..'}))+JSON.stringify(Object.assign({},o,{arrayBuffer:'..',convertImage:typeof o.convertImage}));return orig.apply(this,arguments)};
          const s=window.__docx2html.state;await window.__docx2html.convert(s.files[0],window.__docx2html.getOpts());return seen}"""))
        await b.close()
asyncio.run(main())
