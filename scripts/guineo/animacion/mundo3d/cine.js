// Acabado de cine para mundo3d (Mui, 24/12/2026). Código propio. Se prende con escena({cine:{...}}) o ?cine=1.
// Orden: escena en luz real -> sombras de contacto -> resplandor -> desenfoque de fondo -> color, viñeta y grano.
import*as T from'three';
const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const LIN='uniform float n,f;float dist(float d){float z=d*2.-1.;return 2.*n*f/(f+n-z*(f-n));}';
export const BASE={contacto:.7,radio:.45,brillo:.2,umbral:1.7,lente:.5,contraste:.08,saturacion:1.03,frio:[.96,.99,1.06],calido:[1.015,1.003,.985],vineta:.26,grano:.02,exposicion:1.04};
export function acabado(r,W,H,op={}){
 const o={...BASE,...op},rt=(w,h,x={})=>new T.WebGLRenderTarget(Math.max(2,w|0),Math.max(2,h|0),{type:T.HalfFloatType,depthBuffer:false,...x});
 const dt=new T.DepthTexture(W,H,T.UnsignedIntType),A=rt(W,H,{samples:4,depthBuffer:true,depthTexture:dt}),ao=rt(W/2,H/2),ao2=rt(W/2,H/2),le=rt(W/2,H/2),B=[4,8,16].map(k=>[rt(W/k,H/k),rt(W/k,H/k)]);
 const cam=new T.OrthographicCamera(-1,1,1,-1,0,1),s=new T.Scene,q=new T.Mesh(new T.PlaneGeometry(2,2));q.frustumCulled=false;s.add(q);
 const m=(fs,u)=>new T.ShaderMaterial({vertexShader:VS,fragmentShader:fs,uniforms:Object.fromEntries(Object.entries(u).map(([k,v])=>[k,{value:v}])),depthTest:false,depthWrite:false,toneMapped:false});
 const pasa=(k,d,u={})=>{for(const a in u)k.uniforms[a].value=u[a];q.material=k;r.setRenderTarget(d);r.render(s,cam)},v2=(a,b)=>new T.Vector2(a,b);
 const mAO=m(`varying vec2 u;uniform sampler2D d;uniform vec2 px,tn;uniform float ra;${LIN}
  vec3 P(vec2 c){float z=dist(texture2D(d,c).r);return vec3((c*2.-1.)*tn*z,z);}
  void main(){vec3 p=P(u);if(p.z>45.){gl_FragColor=vec4(1.);return;}
   vec3 a=P(u+vec2(px.x,0.))-p,b=p-P(u-vec2(px.x,0.)),c=P(u+vec2(0.,px.y))-p,e=p-P(u-vec2(0.,px.y));vec3 N=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e));if(N.z>0.)N=-N;
   float g=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283,oc=0.;
   for(int i=0;i<16;i++){float t=(float(i)+.5)/16.,w=g+float(i)*2.4;vec2 s=u+vec2(cos(w),sin(w))*t*ra/(p.z*tn)*.5;vec3 v=P(s)-p;float l=length(v)+1e-4;oc+=max(0.,dot(N,v/l)-.12)*smoothstep(ra*1.6,ra*.2,l);}
   gl_FragColor=vec4(clamp(1.-oc/16.*2.6,0.,1.));}`,{d:dt,px:v2(1/W,1/H),tn:v2(1,1),ra:o.radio,n:.1,f:100});
 const mAB=m(`varying vec2 u;uniform sampler2D t,d;uniform vec2 px;${LIN}void main(){float z=dist(texture2D(d,u).r),a=0.,w=0.;for(int i=-3;i<=3;i++){vec2 c=u+px*float(i);float k=exp(-float(i*i)*.12)*smoothstep(.25,0.,abs(dist(texture2D(d,c).r)-z)/max(1.,z*.15));a+=texture2D(t,c).r*k;w+=k;}gl_FragColor=vec4(a/max(w,1e-3));}`,{t:null,d:dt,px:v2(0,0),n:.1,f:100});
 const mCl=m('varying vec2 u;uniform sampler2D t;uniform vec2 px;uniform float k;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++)c+=min(texture2D(t,u+px*(vec2(mod(float(i),2.),floor(float(i)/2.))*2.-1.)).rgb,vec3(6.));c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*max(0.,l-k)/max(l,1e-3),1.);}',{t:null,px:v2(0,0),k:o.umbral});
 const mBl=m('varying vec2 u;uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,u).rgb*.1964;c+=(texture2D(t,u+d*1.41).rgb+texture2D(t,u-d*1.41).rgb)*.2969;c+=(texture2D(t,u+d*3.29).rgb+texture2D(t,u-d*3.29).rgb)*.0945;c+=(texture2D(t,u+d*5.18).rgb+texture2D(t,u-d*5.18).rgb)*.0104;gl_FragColor=vec4(c,1.);}',{t:null,d:v2(0,0)});
 const COC='uniform float fo,ap;float coc(float z){return clamp((z-fo*1.4)/(fo*2.2),0.,1.)*ap;}';
 const mLe=m(`varying vec2 u;uniform sampler2D t,d;uniform vec2 px;${LIN}${COC}void main(){float me=coc(dist(texture2D(d,u).r));vec3 c=texture2D(t,u).rgb;float w=1.;for(int i=0;i<28;i++){float a=float(i)*2.39996,q=sqrt((float(i)+.5)/28.);vec2 s=u+vec2(cos(a),sin(a))*q*px*13.*max(me,.02);float k=smoothstep(0.,.25,coc(dist(texture2D(d,s).r)));c+=min(texture2D(t,s).rgb,vec3(4.))*k;w+=k;}gl_FragColor=vec4(c/w,me);}`,{t:null,d:dt,px:v2(1/W,1/H),fo:6,ap:o.lente,n:.1,f:100});
 const mF=new T.ShaderMaterial({vertexShader:VS,depthTest:false,depthWrite:false,uniforms:Object.fromEntries(Object.entries({t:A.texture,oa:ao.texture,l:le.texture,b0:B[0][0].texture,b1:B[1][0].texture,b2:B[2][0].texture,d:dt,ka:o.contacto,kb:o.brillo,ct:o.contraste,sa:o.saturacion,fr:new T.Vector3(...o.frio),ca:new T.Vector3(...o.calido),vi:o.vineta,gr:o.grano,ex:o.exposicion,q:0,n:.1,f:100}).map(([k,v])=>[k,{value:v}])),
  fragmentShader:`varying vec2 u;uniform sampler2D t,oa,l,b0,b1,b2,d;uniform float ka,kb,ct,sa,vi,gr,ex,q;uniform vec3 fr,ca;${LIN}
  void main(){float z=dist(texture2D(d,u).r);vec4 le=texture2D(l,u);float al=texture2D(t,u).a;vec3 c=mix(texture2D(t,u).rgb,le.rgb,smoothstep(.02,.3,le.a)*step(.999,al));
   float a=mix(1.,texture2D(oa,u).r,ka*smoothstep(40.,14.,z));c*=mix(vec3(a),vec3(1.),vec3(.12,.05,.0)*(1.-a));
   c+=(texture2D(b0,u).rgb*.5+texture2D(b1,u).rgb*.8+texture2D(b2,u).rgb)*kb;gl_FragColor=vec4(c*ex,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   c=gl_FragColor.rgb;float g=dot(c,vec3(.3,.59,.11));c=mix(vec3(g),c,sa);c=mix(c,c*c*(3.-2.*c),ct*2.);c*=mix(fr,ca,smoothstep(.12,.7,g));
   vec2 w=(u-.5)*vec2(1.,1.25);c*=1.-smoothstep(.35,.95,length(w))*vi;c+=al*(fract(sin(dot(gl_FragCoord.xy+q*97.,vec2(12.9898,78.233)))*43758.5453)-.5)*gr;c=clamp(c,0.,1.);gl_FragColor=vec4(c,max(al,max(c.r,max(c.g,c.b))));}`});
 let cuadro=0;return{o,dibuja(esc,cm,semilla){const L={n:cm.near,f:cm.far},hh=Math.tan(cm.fov*Math.PI/360);r.setRenderTarget(A);r.render(esc,cm);
  if(o.contacto>0){pasa(mAO,ao,{tn:v2(hh*cm.aspect,hh),ra:o.radio,...L});pasa(mAB,ao2,{t:ao.texture,px:v2(2/W,0),...L});pasa(mAB,ao,{t:ao2.texture,px:v2(0,2/H),...L})}
  let de=A.texture;B.forEach(([a,b],i)=>{if(!i)pasa(mCl,a,{t:de,px:v2(1/W,1/H),k:o.umbral});else pasa(mBl,a,{t:de,d:v2(.7/a.width,.7/a.height)});pasa(mBl,b,{t:a.texture,d:v2(1/a.width,0)});pasa(mBl,a,{t:b.texture,d:v2(0,1/a.height)});de=a.texture});
  pasa(mLe,le,{t:A.texture,fo:cm.userData.foco||6,ap:o.lente,...L});
  pasa(mF,null,{q:(semilla??cuadro++)%61,ka:o.contacto,kb:o.brillo,...L})}}}
// Césped con detalle: mata, briznas y manchas que se apagan con la distancia; verde natural. Uso: cesped(malla.material) (color o mapa).
export function cesped(mat,{fuerza=1,verde=[.86,.86,.56]}={}){mat.onBeforeCompile=s=>{
 s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 cW;').replace('#include <begin_vertex>','#include <begin_vertex>\ncW=(modelMatrix*vec4(position,1.)).xyz;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
 varying vec3 cW;float cH(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
 float cN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(cH(i),cH(i+vec2(1.,0.)),f.x),mix(cH(i+vec2(0.,1.)),cH(i+vec2(1.,1.)),f.x),f.y);}`)
 .replace('#include <map_fragment>',`#include <map_fragment>
 {vec2 p=cW.xz+50.;float w=max(length(dFdx(p)),length(dFdy(p))),a=cN(p*vec2(9.,5.)),b=cN(p*vec2(34.,14.)+a*2.),c=cN(p*vec2(90.,30.)+b*3.),bl=smoothstep(.0,.22,min(diffuseColor.r,diffuseColor.b)-diffuseColor.g*.55);
  float d=(a-.5)*.35*smoothstep(.12,.02,w)+(b-.5)*.6*smoothstep(.035,.008,w)+(c-.5)*.75*smoothstep(.014,.003,w)+(cN(p*.55)-.5)*.22+(cN(p*.17+7.)-.5)*.2;
  vec3 g=diffuseColor.rgb*vec3(${verde.map(v=>v.toFixed(3))})*(1.+d*${fuerza.toFixed(2)});g+=vec3(.05,.045,.0)*smoothstep(.55,.95,c)*smoothstep(.014,.003,w)*${fuerza.toFixed(2)};
  diffuseColor.rgb=mix(g,diffuseColor.rgb*(1.+d*.18),bl);}`)};mat.needsUpdate=true;return mat}
