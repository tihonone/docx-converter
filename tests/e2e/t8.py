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
        await pg.set_input_files('#picker',FX+'/test3.docx')
        await pg.wait_for_selector('.file .meta .ok')
        await pg.select_option('#o_out','md'); await pg.select_option('#s_tocm','gen'); await pg.check('#md_front'); await pg.wait_for_timeout(1000)
        await pg.click('[data-tab=code]'); print(await pg.input_value('#code'))
        await pg.click('[data-tab=msgs]'); print(await pg.inner_text('#msgs'))
        await pg.select_option('#md_heading','setext'); await pg.select_option('#md_bullet','*'); await pg.select_option('#md_emph','_'); await pg.select_option('#md_html','strip'); await pg.select_option('#md_tables','html'); await pg.wait_for_timeout(1000)
        await pg.click('[data-tab=code]'); print('-----\n'+(await pg.input_value('#code'))[:900])
        async with pg.expect_download() as d: await pg.click('#btnDl')
        print((await d.value).suggested_filename)
        await pg.click('[data-tab=preview]'); await pg.screenshot(path=OUT+'/s7.png')
        print('ERRS',errs); await b.close()
asyncio.run(main())
