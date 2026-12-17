import sys,asyncio
from playwright.async_api import async_playwright
async def main(jobs):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for url,t,out in jobs:
            pg=await b.new_page(viewport={'width':1080,'height':1920});pg.on('pageerror',lambda e:print('ERR',e))
            await pg.goto(url); await pg.wait_for_function('window.ready===true',timeout=180000)
            await pg.evaluate(f'window.frame({t})'); await pg.screenshot(path=out,type='jpeg',quality=92); await pg.close()
        await b.close()
a=sys.argv[1:];asyncio.run(main([a[i:i+3] for i in range(0,len(a),3)]))
