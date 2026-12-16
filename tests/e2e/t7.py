import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1300,'height':1000})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test2.docx')
        await pg.wait_for_selector('.file .meta .ok')
        await pg.check('#c_enable'); await pg.select_option('#o_mode','fragment'); await pg.select_option('#s_shift','1'); await pg.select_option('#c_units','rem'); await pg.check('#c_width')
        await pg.click('[data-tab=styles]'); await pg.wait_for_timeout(1000)
        rows=pg.locator('#stylesBox tr')
        n=await rows.count()
        for i in range(n):
            if 'Заметка' in await rows.nth(i).inner_text():
                await rows.nth(i).locator('select').select_option('blockquote')
            if 'Акцент' in await rows.nth(i).inner_text():
                await rows.nth(i).locator('select').select_option('em')
        await pg.wait_for_timeout(1200)
        await pg.click('[data-tab=code]'); c=await pg.input_value('#code'); print(c[:2300].replace('base64','b'))
        print('reload map:', await pg.evaluate("localStorage.getItem('docx2html.map')"))
        await pg.click('[data-tab=preview]'); await pg.wait_for_timeout(300); await pg.screenshot(path=OUT+'/s6.png')
        print('ERRS',errs); await b.close()
asyncio.run(main())
