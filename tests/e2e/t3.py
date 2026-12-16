import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
FX=os.path.join(ROOT,'tests','fixtures')
OUT=os.path.join(ROOT,'tests','out'); os.makedirs(OUT,exist_ok=True)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        await pg.goto('file://'+ROOT+'/dist/docx-to-html.html')
        await pg.set_input_files('#picker',FX+'/test.docx')
        await pg.wait_for_selector('.file .meta .ok')
        print(await pg.evaluate("""async()=>{const buf=window.__docx2html.state.files[0].buffer;
          const out={};
          let r=await mammoth.convertToHtml({arrayBuffer:buf},{styleMap:["p[style-name='Title'] => h1:fresh"]}); out.a=r.value.slice(0,50)+JSON.stringify(r.messages);
          r=await mammoth.convertToHtml({arrayBuffer:buf},{styleMap:["p[style-name='Title'] => h1:fresh"],includeDefaultStyleMap:true,ignoreEmptyParagraphs:true}); out.b=r.value.slice(0,50);
          r=await mammoth.convertToHtml({arrayBuffer:buf},{styleMap:["p[style-name='Title'] => h1:fresh"],convertImage:mammoth.images.imgElement(async i=>({src:'x'}))}); out.c=r.value.slice(0,50)+r.value.slice(-80);
          return JSON.stringify(out)}"""))
        await b.close()
asyncio.run(main())
