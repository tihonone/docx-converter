import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1300,'height':900})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',[FX+'/test.docx',FX+'/test.docx'])
        await pg.wait_for_selector('.file .meta .ok')
        for cb in ['s_underline','s_highlight','s_comments','s_pagebreak','s_thead','o_links','i_lazy']: await pg.check('#'+cb)
        await pg.select_option('#s_tocm','gen')
        await pg.select_option('#s_shift','1'); await pg.select_option('#s_footnotes','remove'); await pg.select_option('#s_strike','del'); await pg.select_option('#o_format','compact'); await pg.select_option('#o_container','div')
        await pg.fill('#s_custom',"p[style-name='X'] => div.x:fresh")
        await pg.wait_for_timeout(1200)
        await pg.click('[data-tab=code]'); c=await pg.input_value('#code'); print(c[c.index('<body>'):][:900])
        await pg.select_option('#i_mode','omit'); await pg.select_option('#o_mode','fragment'); await pg.wait_for_timeout(1200)
        print((await pg.input_value('#code'))[-300:])
        await pg.select_option('#i_mode','files'); await pg.wait_for_timeout(1200)
        async with pg.expect_download() as d: await pg.click('#btnAll')
        dl=await d.value; await dl.save_as('all.zip'); print(dl.suggested_filename)
        await pg.screenshot(path=OUT+'/s3.png')
        print('ERRS',errs); await b.close()
asyncio.run(main())
