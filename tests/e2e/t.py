import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1300,'height':1000})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test.docx')
        await pg.wait_for_selector('.file .meta .ok',timeout=15000)
        await pg.screenshot(path=OUT+'/s1.png')
        await pg.click('[data-preset=page]'); await pg.wait_for_timeout(900)
        await pg.screenshot(path=OUT+'/s2.png')
        await pg.click('[data-tab=code]'); 
        print((await pg.input_value('#code'))[:3000][:2500].replace('base64,','b64,')[:2500])
        await pg.select_option('#i_mode','files'); await pg.wait_for_timeout(900)
        async with pg.expect_download() as d: await pg.click('#btnDl')
        dl=await d.value; await dl.save_as('out.zip'); print(dl.suggested_filename)
        await pg.click('[data-preset=clean]'); await pg.wait_for_timeout(900)
        print((await pg.input_value('#code'))[:1500])
        print('ERRS',errs)
        await b.close()
asyncio.run(main())
