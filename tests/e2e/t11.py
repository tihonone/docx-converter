import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio,sys
from playwright.async_api import async_playwright
U=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(accept_downloads=True)
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(1500)
        fr=pg.frames
        # app may be inside iframe? use main page
        print((await pg.title()),len(await pg.content()),errs); await pg.screenshot(path=OUT+'/s9.png'); await pg.set_input_files('#picker',FX+'/test3.docx')
        await pg.wait_for_selector('.file .meta .ok',timeout=15000)
        await pg.select_option('#o_out','md'); await pg.wait_for_timeout(800)
        async with pg.expect_download() as d: await pg.click('text=Скачать .md')
        dl=await d.value; print(dl.suggested_filename)
        print('ERRS',errs); await b.close()
asyncio.run(main())
