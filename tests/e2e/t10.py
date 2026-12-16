import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1300,'height':1000})
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test3.docx')
        await pg.wait_for_selector('.file .meta .ok')
        await pg.select_option('#o_out','md'); await pg.wait_for_timeout(1200)
        print(len(await pg.get_attribute('#frame','srcdoc') or ''))
        await pg.screenshot(path=OUT+'/s8.png'); await b.close()
asyncio.run(main())
