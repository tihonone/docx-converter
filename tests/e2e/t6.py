import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1300,'height':1000})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test2.docx')
        await pg.wait_for_selector('.file .meta .ok',timeout=15000)
        await pg.check('#c_enable'); await pg.wait_for_timeout(1000)
        await pg.click('[data-tab=code]'); c=await pg.input_value('#code'); print(c[:c.index('<body>')][-2800:]); 
        i=c.index('<body>'); print(c[i:i+1500].replace('base64','b'))
        await pg.click('[data-tab=msgs]'); print(await pg.inner_text('#msgs'))
        await pg.click('[data-tab=styles]'); await pg.screenshot(path=OUT+'/s4.png')
        await pg.click('[data-tab=preview]'); await pg.wait_for_timeout(300); await pg.screenshot(path=OUT+'/s5.png')
        print('ERRS',errs); await b.close()
asyncio.run(main())
