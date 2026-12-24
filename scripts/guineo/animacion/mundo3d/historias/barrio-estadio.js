// "Del barrio al estadio": muestra que junta diorama + personaje con huesos + estadio que se construye.
import{x,W,H,Y,V,K,C,p,cl,lerp,io,out,back,txt,fit,rotulo,globo,sino,flash,rng}from'../lienzo.js';import{T,escena,camara,M}from'../escena.js';import{persona,POSES,mezcla,boca,parpadeo}from'../persona.js';import{barrio}from'../barrio.js';import{estadio}from'../estadio.js';
const F1='Un día voy a jugar en un estadio lleno',F2='¡Se los dije!';
const t={habla:2.2,rien:5.0,corre:6.7,patea:7.75,cae:8.95,luz:13.7,frente:15.4,dije:16.9,preg:18.3},DUR=21;
export default async function({boca:vol}){
 const E=escena(),{s,cam}=E,B=barrio(s),S=estadio(s,{t0:t.cae+.45});const R=rng(9);
 const nino=persona({gorra:null,peinado:'rulos',camiseta:'#f6c90e',num:'10',piel:'#a8683f'});nino.k=1.08;s.add(nino);
 const am=[['#e8604c','7','#c98455','corto'],['#3e9bb5','9','#8a5432','cresta'],['#ffffff','5','#dba274','cola']].map(([c,n,pi,pe])=>{const a=persona({camiseta:c,banda:'#26326b',num:n,piel:pi,peinado:pe,short:'#26326b'});a.k=1.02;s.add(a);return a});
 const bal=new T.Group;s.add(bal);{const a=new T.Mesh(new T.IcosahedronGeometry(.17,3),M('#fff',{roughness:.4}));a.castShadow=true;bal.add(a);const i=new T.IcosahedronGeometry(.158,0).attributes.position;for(let n=0;n<i.count;n++){const v=new T.Vector3().fromBufferAttribute(i,n);const d=new T.Mesh(new T.CircleGeometry(.055,5),M('#151515',{side:2}));d.position.copy(v.clone().setLength(.172));d.lookAt(v.multiplyScalar(3));bal.add(d)}}
 const ani=[0,1].map(i=>{const m=new T.Mesh(new T.RingGeometry(.9,1,64),new T.MeshBasicMaterial({color:i?'#fff':Y,transparent:true,side:2}));m.rotation.x=-Math.PI/2;m.position.y=.2+i*.02;s.add(m);return m});
 const cf=[...Array(170)].map((_,i)=>{const m=new T.Mesh(new T.PlaneGeometry(.13,.08),new T.MeshBasicMaterial({color:[Y,V,'#fff','#e8604c'][i%4],side:2}));m.u=[(R()-.5)*8,3+R()*4,(R()-.5)*10,.7+R()*.7,R()*9];s.add(m);return m});
 const tomas=[
  {t:0,de:[1.3,.8,6.3,.05,1.05,2.4,42],a:[-.5,.95,5.9,0,1.08,2.4,40]},
  {t:t.habla,de:[.5,1.3,5.9,0,1.13,2.4,38],a:[.15,1.35,5.15,0,1.2,2.4,38]},
  {t:t.rien,de:[-.5,1.0,.3,0,1.15,4.3,46],a:[.4,1.1,.7,0,1.15,4.3,46]},
  {t:t.corre,de:[-1.7,.42,-1.5,.1,.85,2.2,46],a:[-1.5,.35,-1.5,.05,.9,1.0,46],hasta:t.patea,sigue:(q,v)=>{const k=io(p(q,t.patea+.08,t.patea+.55));v[4]=lerp(v[4],5.5,k);v[5]=lerp(v[5],.4,k)},golpe:[t.patea]},
  {t:8.4,de:[6.5,7.5,13,0,.4,.2,36],a:[5.5,6.2,11,0,.4,.2,36],hasta:t.cae},
  {t:t.cae,de:[5.5,6.2,11,0,.4,.2,36],a:[5,5.8,10.2,0,.4,.2,36],golpe:[t.cae]},
  {t:t.cae+.75,de:[6,24,22,0,1.5,0,36],a:[-19,27,39,0,3.2,0,30],hasta:13.4},
  {t:t.luz,de:[.9,.55,4.6,0,1.45,-1.5,52],a:[-.6,.7,4.3,0,1.8,-2,52],golpe:[t.luz]},
  {t:t.frente,de:[1.3,.55,-2.4,0,1.15,1.4,48],a:[-.6,.7,-2.0,0,1.2,1.4,48]},
  {t:t.dije,de:[.35,1.25,-1.75,0,1.2,1.2,40],a:[-.15,1.3,-1.4,0,1.22,1.2,40],hasta:t.preg},
  {t:t.preg,de:[.3,1.2,-2.3,0,1.05,1.2,44],a:[1.4,3.3,-7.4,0,1.75,1.8,42]}];
 const hf=(q,a,b)=>q>=a&&q<b;
 function dibujar(q){
  const est=q>t.cae;
  B.actuar(q,{animo:i=>est?p(q,t.luz-.3+i*.02,t.luz+i*.02):.0,fuera:p(q,t.cae+.05,t.cae+.8)});B.redes[1].n.parent.visible=q>t.corre;nino.visible=!hf(q,t.rien,t.corre);
  S.actuar(q,{luz:p(q,t.luz,t.luz+.1)*(hf(q,t.luz+.18,t.luz+.26)?.2:1),euforia:p(q,t.luz-.2,t.luz+.4)});const n=p(q,t.luz-.5,t.luz);E.sol.intensity=lerp(3,1.5,n);E.amb.intensity=lerp(1.15,1.0,n);E.rell.intensity=lerp(1,.8,n);
  // niño
  let e,pos=[0,.12,2.4],ry=0;
  if(q<t.habla){ // domina el balón
   const c=q*3.6,al=Math.max(0,Math.sin(c*Math.PI)),i=Math.floor(c)%2;e={...POSES.quieto(q),[i?'pI':'pD']:-.95*al,[i?'rI':'rD']:.75*al+.05,bIz:.65,bDz:.65,cI:.5,cD:.5,cx:.25,my:.5,risa:.8,giro:(i?-1:1)*.1*al}}
  else if(q<t.rien){const k=io(p(q,t.habla,t.habla+.25)),z=io(p(q,t.habla+1.3,t.habla+1.6))*(1-io(p(q,t.rien-.3,t.rien)));e=mezcla(POSES.quieto(q),mezcla(POSES.hablar(q),POSES.senalar(q),z),k);e.boca=boca(q,t.habla+.15,2.3,F1,vol);e.risa=.7;e.ceja=.5+.3*Math.sin(q*3)}
  else if(q<t.corre){ry=0;e=POSES.quieto(q);e.ceja=-1;e.risa=-.6}
  else if(q<t.patea+.7){const k=p(q,t.corre,t.patea-.22),u=.4*k*k+.6*k;ry=Math.PI;pos=[lerp(.35,-.05,u),.12,lerp(3.0,.95,u)];const ca=POSES.correr(u*15),pa=POSES.patear(p(q,t.patea-.32,t.patea+.55));e=mezcla(ca,pa,p(q,t.patea-.32,t.patea-.2));e.ceja=-1;e.risa=-.3;e.boca=.3}
  else if(q<t.frente){ry=Math.PI;pos=[0,.12,1.3];e=mezcla(POSES.asombro(q),POSES.festejar(q),io(p(q,t.luz+.7,t.luz+1)))}
  else{ry=Math.PI;pos=[0,.12,1.3];if(q<t.dije)e=POSES.festejar(q);else{const g=io(p(q,t.dije,t.dije+.2));e=mezcla(POSES.festejar(t.dije),POSES.hablar(q,1),g);e.boca=boca(q,t.dije+.1,.9,F2,vol);e.risa=1;e.ceja=.4;e.gui=q>t.dije+1?1-p(q,t.dije+1.45,t.dije+1.55):0;if(q>t.preg)e=mezcla(e,POSES.festejar(q),io(p(q,t.preg+.1,t.preg+.4)))}}
  if(q>t.habla&&!e.gui)e.parp=Math.min(e.parp,parpadeo(q));nino.position.set(...pos);nino.rotation.y=ry;nino.poner(e);
  // amigos: ríen y luego aplauden
  am.forEach((a,i)=>{const post=q>t.corre;a.visible=!(hf(q,0,t.rien)||hf(q,t.corre,t.frente));a.position.set(...(post?[[-1.35,.12,2.3],[1.35,.12,2.3],[-.85,.12,3.1]][i]:[(i-1)*.62,.12,4.3-(i==1?.25:0)]));a.rotation.y=post?Math.PI+[-.3,.3,-.15][i]:Math.PI+(i-1)*-.12;const g=post?mezcla(POSES.aplaudir(q,i*2),POSES.festejar(q,i*2),i==1?.9:.25):POSES.reir(q,i*2.1);if(post){g.boca=.6;g.ceja=.8}a.poner(g)});
  // balón
  let b;if(q<t.habla){const c=(q*3.6)%1,i=Math.floor(q*3.6)%2?-1:1;b=[lerp(-i,i,c)*.12,.6+.32*4*c*(1-c),2.78]}else if(q<t.rien)b=[.42,.29,2.75];else if(q<t.patea)b=[.07,.29,.55];else if(q<8.4){const k=(q-t.patea)/.65;b=[.07,.29+9*k,.55-.4*k]}else if(q<t.cae){const k=p(q,8.4,t.cae);b=[.0,lerp(9,.29,k*k),.2]}else{const d=q-t.cae;b=[0,.29+1.2*Math.abs(Math.sin(d*4.2))*Math.exp(-d*1.4),.2];if(q>t.luz)b=[.45,.29,1.05]}bal.position.set(...b);bal.rotation.set(-q*(hf(q,t.patea,t.cae)?18:hf(q,0,t.habla)?7:0),0,q>t.cae?0:.4);
  ani.forEach((m,i)=>{const k=p(q,t.cae+i*.12,t.cae+.75+i*.12);m.visible=k>0&&k<1;m.position.z=.2;m.scale.setScalar(.3+out(k)*11);m.material.opacity=1-k});
  cf.forEach(m=>{const d=q-t.luz-.05;m.visible=d>0;const[X,h,z,v,f]=m.u;const y=h+1.5-((d*v*1.6+f)%(h+1.4));m.position.set(X+Math.sin(d*2+f)*.4,Math.max(.2,y),z);m.rotation.set(d*4+f,d*3,f)});
  const n_=camara(cam,tomas,q,DUR);E.mostrar();
  // textos (zona alta y zona baja; la cara queda libre)
  if(q<t.habla)rotulo('TODOS SE RIERON DE ÉL',215,q+.3,{max:900,sz:150});
  if(hf(q,t.habla,t.rien-.05))globo(F1,1545,q-t.habla-.1,2.3);
  if(hf(q,t.rien,t.corre)){const d=q-t.rien;[['JA',220,300,-.15],['JA',860,300,.12],['JA',540,240,-.03]].forEach(([a,X,yy,r],i)=>{const k=back(p(d,i*.22,i*.22+.25));if(k>0)txt(a,X,yy+Math.sin(q*16+i)*10,240*k,[Y,C,V][i],{r,st:K,sw:38})})}
  if(hf(q,t.cae+.35,11.2))rotulo('Y EL BARRIO…',200,q-t.cae-.35);
  if(hf(q,11.2,t.luz))rotulo('SE HIZO GIGANTE',200,q-11.2);
  if(hf(q,t.luz+.1,t.dije))rotulo('ESTADIO LLENO',150,q-t.luz-.1,{bg:Y,fg:K});
  if(hf(q,t.dije,t.preg))globo(F2,1560,q-t.dije-.05,.9);
  if(q>t.preg){rotulo('¿TÚ TAMBIÉN TUVISTE',240,q-t.preg,{max:880,sz:120,h:160});rotulo('UN SUEÑO ASÍ?',400,q-t.preg-.12,{max:880,sz:120,h:160,bg:Y,fg:K});sino(1600,q-t.preg-.5)}
  flash(q-t.cae,.85);flash(q-t.luz,.9,.25);for(const a of[t.habla,t.rien,t.corre,t.frente,t.dije])flash(q-a,.35,.1)}
 const so=[];for(let i=1;i<8;i++)so.push(['toque',i/3.6,.35]);so.push(['barrido',t.habla-.12,.4],['barrido',t.corre-.1,.5],['risa',t.rien+.05,.5]);for(let i=0;i<5;i++)so.push(['paso',t.corre+.1+i*.16,.25]);so.push(['golpe',t.patea,1],['subida',t.patea,.45],['trueno',t.cae,1.1]);for(let i=0;i<34;i++)so.push(['bloque',t.cae+1.0+i*.065,.38]);for(let i=0;i<20;i++)so.push(['tic',t.cae+2.95+i*.03,.12]);so.push(['trueno',t.luz,.8],['campana',t.luz+.02,.3],['hinchada:7.2',t.luz-.1,.5],['pop',t.preg+.5,.4],['pop',t.preg+.7,.4]);if(!vol){for(const[a,d,f]of[[t.habla+.15,2.3,F1],[t.dije+.1,.9,F2]]){const m=(f.match(/[aeiouáéíóú]+/gi)||[]).length;for(let i=0;i<m;i++)so.push(['silaba:'+(i*37%5),a+i*d/m,.3])}}
 return{dur:DUR,dibujar,sonidos:so}}
