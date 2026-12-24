#!/usr/bin/env python3
"""Graba una historia de mundo3d. Uso (desde esta carpeta, tras `npm ci`):
  python3 grabar.py barrio-estadio --cuadros 1,5,9        -> salida/cuadros.jpg para revisar antes
  python3 grabar.py barrio-estadio [--voz voz.wav]        -> salida/barrio-estadio.mp4 (1080x1920, 30 fps, -14 LUFS)
  python3 grabar.py barrio-estadio --tramo 0/8            -> salida/tramo-0.mp4 (repartir en varias maquinas)
La voz es UNA pista ya puesta en su segundo; de ella sale el movimiento de la boca."""
import argparse,ast,base64,functools,http.server,json,os,shutil,subprocess,sys,threading,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
A=Path(__file__).resolve().parent;F=A.parents[1]/'fonts';S=A/'salida';S.mkdir(exist_ok=True)
a=argparse.ArgumentParser();a.add_argument('historia');a.add_argument('--cuadros');a.add_argument('--voz');a.add_argument('--tramo');a.add_argument('--desde',type=float);a.add_argument('--partido',help='local|visita|hora, ej. "emelec|liga de quito|noche"');a.add_argument('--cine',choices=['0','1'],help='prende o apaga el acabado de cine, para comparar');a.add_argument('--ancho',type=int,default=330);a.add_argument('--hilos',type=int,default=2);a=a.parse_args()
bocas=None
# colores de los clubes: una sola fuente, PALETAS de generar.py
clubes=json.dumps(next(ast.literal_eval(n.value) for n in ast.parse((A.parents[1]/'generar.py').read_text(encoding='utf8')).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='PALETAS')).encode()
if a.voz:
    import numpy as np
    pcm=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',a.voz,'-ac','1','-ar','48000','-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,'f4')
    v=np.array([np.sqrt((pcm[i:i+1600]**2).mean()) for i in range(0,max(1,len(pcm)-1599),1600)]);piso=v[v>v.max()*.05]
    v=np.clip(v/np.percentile(piso,90),0,1)**.8;bocas=json.dumps([round(float(z),3) for z in np.convolve(v,[.2,.6,.2],'same')]).encode()
class M(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*x):pass
    def translate_path(self,p):
        p=p.split('?')[0]
        return str(F/os.path.basename(p)) if p.startswith('/fuentes/') else super().translate_path(p)
    def do_GET(self):
        if self.path.startswith(('/voz/boca.json','/clubes.json')):
            b=clubes if 'clubes' in self.path else bocas or b'null';self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        else:super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(M,directory=str(A)));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_port}/index.html?grabar&h={a.historia}'+(f'&cine={a.cine}' if a.cine else '')+('&partido='+urllib.parse.quote(a.partido) if a.partido else '')
def pagina(pw):
    ex=shutil.which('google-chrome') or shutil.which('chromium')
    b=pw.chromium.launch(**({'executable_path':ex} if ex else {}),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    g=b.new_page();g.on('pageerror',lambda e:print('ERROR',e,file=sys.stderr));g.goto(URL);g.wait_for_function('window.ok',timeout=90000);return g
foto=lambda g,t:base64.b64decode(g.evaluate("t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',.93)}",t).split(',')[1])
def tramo(i,n,sal,ini=0):
    with sync_playwright() as pw:
        g=pagina(pw);N=round(g.evaluate('D')*30);r=range(max(ini,N*i//n),N*(i+1)//n);tmp=str(sal)[:-4]+'.tmp.mp4'
        f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
        for q in r:f.stdin.write(foto(g,q/30))
        f.stdin.close()
        if f.wait():raise SystemExit('ffmpeg fallo')
        os.replace(tmp,sal);return g.evaluate('sonidos'),N/30
if a.cuadros:
    with sync_playwright() as pw:
        g=pagina(pw);T=[float(z) for z in a.cuadros.split(',')]
        for i,t in enumerate(T):(S/f'c{i:02d}.jpg').write_bytes(foto(g,t))
    c=min(6,len(T));subprocess.run(['ffmpeg','-v','error','-y','-framerate','1','-i',str(S/'c%02d.jpg'),'-frames:v','1','-vf',f'scale={a.ancho}:-1,tile={c}x{-(-len(T)//c)}',str(S/'cuadros.jpg')],check=True)
    for i in range(len(T)):(S/f'c{i:02d}.jpg').unlink()
elif a.desde: # retoque del final sin repetir todo: usa salida/<historia>.mp4 como base
    n=round(a.desde*30);v=S/f'{a.historia}.mp4';so,d=tramo(0,1,S/'fin.mp4',n)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(v),'-i',str(S/'fin.mp4'),'-filter_complex',f'[0:v]trim=end_frame={n},setpts=PTS-STARTPTS[a];[a][1:v]concat=n=2:v=1','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',str(S/'unido.mp4')],check=True)
    (S/'lista.txt').write_text("file 'unido.mp4'\n");(S/'sonidos.json').write_text(json.dumps([so,d]))
    subprocess.run([sys.executable,'-I',str(A/'sonido.py'),str(S),str(S/f'{a.historia}.nuevo.mp4')]+([a.voz] if a.voz else []),check=True);os.replace(S/f'{a.historia}.nuevo.mp4',v)
elif a.tramo:
    i,n=map(int,a.tramo.split('/'));so,d=tramo(i,n,S/f'tramo-{i}.mp4');(S/'sonidos.json').write_text(json.dumps([so,d]))
else:
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(a.hilos) as ex:R=list(ex.map(lambda i:tramo(i,a.hilos,S/f'tramo-{i}.mp4'),range(a.hilos)))
    (S/'lista.txt').write_text(''.join(f"file 'tramo-{i}.mp4'\n" for i in range(a.hilos)));(S/'sonidos.json').write_text(json.dumps(R[0]))
    subprocess.run([sys.executable,'-I',str(A/'sonido.py'),str(S),str(S/f'{a.historia}.mp4')]+([a.voz] if a.voz else []),check=True)
