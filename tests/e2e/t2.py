import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        pg.on('console',lambda m: print('C',m.text)); pg.on('pageerror',lambda e:print('E',e))
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test.docx')
        await pg.wait_for_selector('.file .meta .ok')
        print(await pg.evaluate("JSON.stringify(window.__docx2html.getOpts())"))
        print(await pg.evaluate("""async()=>{const s=window.__docx2html.state;const o=window.__docx2html.getOpts();o.i_mode='files';const r=await window.__docx2html.convert(s.files[0],o);return JSON.stringify({imgs:r.images.length,msgs:r.messages,h:r.html.slice(0,120)})}"""))
        await b.close()
asyncio.run(main())
