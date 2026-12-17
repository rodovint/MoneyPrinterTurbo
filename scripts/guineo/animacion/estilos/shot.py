import sys,asyncio
from playwright.async_api import async_playwright
async def main(url,out):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        pg.on('console',lambda m:print('LOG',m.text) if m.type=='error' else None)
        pg.on('pageerror',lambda e:print('ERR',e))
        await pg.goto(url); await pg.wait_for_function('window.ready===true',timeout=120000)
        await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=out,type='jpeg',quality=90)
        await b.close()
asyncio.run(main(sys.argv[1],sys.argv[2]))
