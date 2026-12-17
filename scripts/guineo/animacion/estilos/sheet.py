import sys,asyncio
from playwright.async_api import async_playwright
from PIL import Image
async def main(url,out,ts):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        pg.on('pageerror',lambda e:print('ERR',e))
        await pg.goto(url); await pg.wait_for_function('window.ready===true',timeout=120000)
        ims=[]
        for t in ts:
            await pg.evaluate(f'window.frame({t})'); await pg.screenshot(path='/tmp/f.png'); ims.append(Image.open('/tmp/f.png').convert('RGB').resize((216,384)))
        S=Image.new('RGB',(216*5,384*((len(ims)+4)//5)))
        for i,im in enumerate(ims): S.paste(im,((i%5)*216,(i//5)*384))
        S.save(out); await b.close()
asyncio.run(main(sys.argv[1],sys.argv[2],[float(x) for x in sys.argv[3].split(',')]))
