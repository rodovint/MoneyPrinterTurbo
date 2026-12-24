import*as T from'three';import{W,H,x,p,lerp,io}from'./lienzo.js';import{acabado,cesped}from'./cine.js';export{T,cesped};
export const M=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.8,...o});
export function caja(s,w,h,d,m,X=0,Y=0,Z=0){const a=new T.Mesh(new T.BoxGeometry(w,h,d),m);a.position.set(X,Y,Z);a.castShadow=a.receiveShadow=true;s.add(a);return a}
export function escena({cielo=['#3b2a63','#b4527a','#ff9a5a','#ffd08a'],calidad=.66,cine=null}={}){const qc=new URLSearchParams(location.search).get('cine');if(qc==='0')cine=null;if(qc==='1')cine=cine||{};
 const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W*calidad,H*calidad,false);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;
 const s=new T.Scene,c=document.createElement('canvas');c.width=8;c.height=512;const g=c.getContext('2d'),l=g.createLinearGradient(0,0,0,512);cielo.forEach((b,i)=>l.addColorStop(i/(cielo.length-1),b));g.fillStyle=l;g.fillRect(0,0,8,512);const f=new T.CanvasTexture(c);f.colorSpace=T.SRGBColorSpace;s.background=f;
 const cam=new T.PerspectiveCamera(36,W/H,.1,220);const amb=new T.HemisphereLight('#ffe0c0','#5a4470',1.15);s.add(amb);
 const sol=new T.DirectionalLight('#ffc98a',3);sol.position.set(-12,16,11);sol.castShadow=true;sol.shadow.mapSize.set(2048,2048);Object.assign(sol.shadow.camera,{left:-15,right:15,top:15,bottom:-15,near:1,far:60});sol.shadow.bias=-.0004;sol.shadow.normalBias=.03;s.add(sol);
 const rell=new T.DirectionalLight('#fff0dd',1);s.add(rell,rell.target); // relleno que sigue a la cámara: ninguna cara queda a contraluz
 const fin=cine&&acabado(r,Math.round(W*calidad),Math.round(H*calidad),cine);
 return{r,s,cam,amb,sol,rell,cine:fin?.o,pasto:(m,o)=>fin?cesped(m,o):m, // pasto: solo cambia si el acabado está prendido
 mostrar(){rell.position.copy(cam.position);const d=new T.Vector3;cam.getWorldDirection(d);rell.target.position.copy(cam.position).add(d);if(fin)fin.dibuja(s,cam);else r.render(s,cam);x.imageSmoothingQuality='high';x.drawImage(r.domElement,0,0,W,H)}}}
// tomas: [{t:inicio, de:[x,y,z, mx,my,mz, fov], a:[...], golpe:[segundos]}]. La toma dura hasta que empieza la siguiente.
export function camara(cam,tomas,t,fin){let i=0;while(i<tomas.length-1&&t>=tomas[i+1].t)i++;const q=tomas[i],f=tomas[i+1]?.t??fin;let k=p(t,q.t,q.hasta??f);k=q.lineal?k:io(k);const v=q.de.map((z,n)=>lerp(z,q.a[n],k));let g=0;for(const b of q.golpe||[]){const d=t-b;if(d>0&&d<.45)g=(.45-d)*.35}if(q.sigue)q.sigue(t,v);cam.position.set(v[0]+Math.sin(t*71)*g+.012*Math.sin(t*1.9),v[1]+Math.cos(t*63)*g+.012*Math.cos(t*2.3),v[2]);cam.fov=v[6];cam.updateProjectionMatrix();cam.lookAt(v[3],v[4],v[5]);cam.userData.foco=q.foco||cam.position.distanceTo(new T.Vector3(v[3],v[4],v[5]));return i}
