import os,asyncio,json,zipfile,io
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures'); OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1400,'height':1000},accept_downloads=True)
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test4.docx')
        await pg.wait_for_selector('.file .meta .ok',timeout=15000)
        L=await pg.evaluate('JSON.stringify(__docx2html.state.files[0].result.layout)')
        print('LAYOUT',L[:1500])
        info=await pg.evaluate('JSON.stringify({secs:__docx2html.state.files[0].info.layout.sections,imgs:__docx2html.state.files[0].info.layout.imgs,tbl:__docx2html.state.files[0].info.layout.tables})')
        print('INFO',info)
        await pg.select_option('#t_layout','orig'); await pg.select_option('#p_sep','label'); await pg.wait_for_timeout(900)
        await pg.click('[data-tab=code]'); html=await pg.input_value('#code'); print(html[:200].replace('base64','b'))
        import re
        print(re.sub(r'base64,[A-Za-z0-9+/=]+','b64',html)[:5000])
        await pg.click('[data-tab=layout]'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT+'/l1.png')
        await pg.click('[data-tab=preview]'); await pg.wait_for_timeout(500)
        await pg.screenshot(path=OUT+'/l2.png')
        # drag handle test inside iframe
        fr=pg.frame_locator('#frame')
        n=await fr.locator('.dxh').count(); print('HANDLES',n)
        h=fr.locator('.dxh').first
        bb=await h.bounding_box(); print(bb)
        fb=await pg.locator('#frame').bounding_box()
        await pg.mouse.move(bb['x']+4,bb['y']+10); await pg.mouse.down(); await pg.mouse.move(bb['x']+80,bb['y']+10,steps=5); await pg.mouse.up()
        await pg.wait_for_timeout(1200)
        print('EDIT',await pg.evaluate('JSON.stringify(__docx2html.state.layout)'))
        await pg.screenshot(path=OUT+'/l3.png')
        # orientation override
        await pg.click('[data-tab=layout]')
        await pg.locator('#layoutBox table.sec select').nth(0).select_option('landscape'); await pg.wait_for_timeout(900)
        await pg.click('[data-tab=code]'); html=await pg.input_value('#code'); print('has landscape sec1', 'data-section="1" data-orientation="landscape"' in html, 'data-dx' in html)
        # markdown
        await pg.select_option('#o_out','md'); await pg.wait_for_timeout(900)
        md=await pg.input_value('#code'); print(re.sub(r'base64,[A-Za-z0-9+/=]+','b64',md)[:3500])
        await pg.check('#md_split'); await pg.select_option('#i_mode','files'); await pg.wait_for_timeout(1200)
        md=await pg.input_value('#code'); print(re.sub(r'base64,[A-Za-z0-9+/=]+','b64',md)[:3500])
        async with pg.expect_download() as d: await pg.click('#btnDl')
        dl=await d.value; await dl.save_as(OUT+'/split.zip'); print(dl.suggested_filename, zipfile.ZipFile(OUT+'/split.zip').namelist())
        print('ERRS',errs)
        await b.close()
asyncio.run(main())
