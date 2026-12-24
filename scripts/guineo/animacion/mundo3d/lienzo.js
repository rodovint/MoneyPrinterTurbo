export const W=1080,H=1920,Y='#F6C90E',V='#7DBA2F',K='#111210',C='#FFF7DC';
export const cv=document.getElementById('c');cv.width=W;cv.height=H;export const x=cv.getContext('2d');
export const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));export const p=(t,a,b)=>cl((t-a)/(b-a));
export const lerp=(a,b,k)=>a+(b-a)*k;export const io=k=>k*k*(3-2*k);export const out=k=>1-Math.pow(1-k,3);
export const back=k=>{k=cl(k);const s=1.7;return 1+(s+1)*Math.pow(k-1,3)+s*Math.pow(k-1,2)};
export const bou=k=>{k=cl(k);const n=7.5625,d=2.75;if(k<1/d)return n*k*k;if(k<2/d)return n*(k-=1.5/d)*k+.75;if(k<2.5/d)return n*(k-=2.25/d)*k+.9375;return n*(k-=2.625/d)*k+.984375};
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export function txt(s,X,Yy,sz,col=K,o={}){x.save();x.translate(X,Yy);if(o.r)x.rotate(o.r);x.scale(o.sx||1,o.sy||1);x.font=`${sz}px ${o.f||'BS'}`;x.textAlign=o.a||'center';x.textBaseline=o.b||'middle';if(o.st){x.lineJoin='round';x.lineWidth=o.sw||16;x.strokeStyle=o.st;x.strokeText(s,0,0)}x.fillStyle=col;x.fillText(s,0,0);x.restore()}
export const wid=(s,sz,f='BS')=>{x.font=`${sz}px ${f}`;return x.measureText(s).width};
export function fit(s,X,Yy,max,sz,col,o={}){const w=wid(s,sz,o.f);txt(s,X,Yy,w>max?sz*max/w:sz,col,o)}
export const img=src=>new Promise(r=>{const i=new Image;i.onload=()=>r(i);i.src=src});
export async function fonts(){for(const [n,f] of [['BS','/fuentes/BigShoulders-Bold.ttf'],['GM','/fuentes/GeistMono-Bold.ttf']]){const a=new FontFace(n,`url(${f})`);await a.load();document.fonts.add(a)}}
// rótulo en caja: entra abriéndose. y = centro
export function rotulo(s,y,t,{max=880,sz=140,bg=K,fg=Y,h=190,r=0}={}){const k=back(p(t,0,.3));if(k<=0)return;x.save();x.translate(W/2,y);x.rotate(r);x.scale(1,Math.max(k,.01));const w=Math.min(max,wid(s,sz))+80;x.fillStyle=bg;x.fillRect(-w/2,-h/2,w,h);fit(s,0,5,max,sz,fg);x.restore()}
// frase hablada: globo claro abajo, palabra por palabra
export function globo(s,y,t,dur){const ps=s.split(' '),n=Math.ceil(p(t,0,dur*.85)*ps.length);const lin=[];let l='';for(const a of ps){if(wid(l+' '+a,92)>820){lin.push(l);l=a}else l=l?l+' '+a:a}lin.push(l);const h=lin.length*104+70,k=back(p(t,0,.25));x.save();x.translate(W/2,y);x.scale(Math.max(k,.01),Math.max(k,.01));x.fillStyle=K;x.beginPath();x.roundRect(-478,-h/2+14,980,h,44);x.fill();x.fillStyle=C;x.beginPath();x.roundRect(-490,-h/2,980,h,44);x.fill();x.fill(new Path2D(`M-60 ${-h/2+4} L0 ${-h/2-58} L60 ${-h/2+4}Z`));let i=0;lin.forEach((q,j)=>{const W0=wid(q,92);let X=-W0/2;for(const a of q.split(' ')){const w=wid(a+' ',92);if(i<n)txt(a,X,-h/2+88+j*104,92,i==n-1&&t<dur?'#C2410C':K,{a:'left'});X+=w;i++}});x.restore()}
export function sino(y,t){[['SÍ',V,W/2-220,0],['NO',C,W/2+220,.2]].forEach(([s,c,X,a])=>{const q=back(p(t,a,a+.3))*(1+.04*Math.sin(t*9+X));if(q<=0)return;x.save();x.translate(X,y);x.scale(q,q);x.fillStyle=K;x.beginPath();x.roundRect(-190,-78,380,156,78);x.fill();x.fillStyle=c;x.beginPath();x.roundRect(-176,-64,352,128,64);x.fill();txt(s,0,5,110,K);x.restore()})}
export function flash(t,a=.8,d=.16){if(t>=0&&t<d){x.fillStyle=`rgba(255,250,228,${a*(1-t/d)})`;x.fillRect(0,0,W,H)}}
