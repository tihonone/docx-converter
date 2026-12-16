import os,asyncio
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures'); OUT=os.path.join(ROOT,'tests','out')
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1400,'height':1100})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test4.docx')
        await pg.wait_for_selector('.file .meta .ok',timeout=15000)
        await pg.click('[data-tab=layout]')
        await pg.locator('#layoutBox details.tb summary').first.click()
        await pg.get_by_text('Подогнать под скриншоты').first.click(); await pg.wait_for_timeout(1200)
        print(await pg.evaluate('JSON.stringify(__docx2html.state.layout)'))
        print('open kept', await pg.locator('#layoutBox details.tb[open]').count())
        await pg.screenshot(path=OUT+'/l4.png')
        # number edit
        await pg.locator('#layoutBox details.tb[open] input[type=number]').nth(1).fill('10'); await pg.keyboard.press('Tab'); await pg.wait_for_timeout(1200)
        print(await pg.evaluate('JSON.stringify(__docx2html.state.layout)'))
        # reload persistence check via localStorage
        print('ERRS',errs); await b.close()
asyncio.run(main())
