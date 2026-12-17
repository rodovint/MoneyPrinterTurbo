import sys,asyncio,base64,subprocess,time
from playwright.async_api import async_playwright
async def main(url,out,dur,fps=30):
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(fps),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto(url); await pg.wait_for_function('window.ready===true',timeout=120000); await pg.evaluate('document.fonts.ready')
        t0=time.time()
        for i in range(int(dur*fps)):
            await pg.evaluate(f'window.frame({i/fps})')
            ff.stdin.write(await pg.screenshot(type='jpeg',quality=88))
        print('s/frame',(time.time()-t0)/(dur*fps))
        await b.close()
    ff.stdin.close(); ff.wait()
asyncio.run(main(sys.argv[1],sys.argv[2],float(sys.argv[3])))
