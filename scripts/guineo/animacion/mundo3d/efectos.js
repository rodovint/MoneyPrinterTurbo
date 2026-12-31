// Efectos de festejo 3D (Mui: "Sí, pásalos", 31/12/2026): fuegos artificiales y humo con los colores del club que festeja.
// Usa 00GameDevs VFX (MIT, carpeta vfx/). Solo para jugadas INVENTADAS o si el partido real tuvo fuegos o humo: lo que no pasó no se pone.
// Uso: const fx=festejo(E,{desde:6.3,hasta:9.9,c1:club.c1,c2:club.c2}); y al inicio de dibujar(t): fx(t).  ?efectos=0 los apaga para comparar.
import fuegosFX from'./vfx/effects/explosions/fireworks-bloom.js';import humoFX from'./vfx/effects/smoke/smoke-column.js';
// capas del efecto que lavan la tribuna con el acabado de cine: apagadas
const LAVAN=['sky-ambient-halo','burst-illuminated-clouds','ground-sky-bounce','rocket-trail-smoke','ground-launch-flash','mortar-muzzle-jet','burst-ignition-flash','burst-anamorphic-flare'];
export function festejo(E,{desde,hasta,c1='#1e6bff',c2='#ffffff',x=0,z=-11,y=0,escala=.38,cohetes=18,brillo=.55,humo=true,humoX=4.6,humoColor=c1}={}){
 if(new URLSearchParams(location.search).get('efectos')==='0')return()=>{};
 const fw=fuegosFX({color:c1,colorB:'#ffd400',colorC:c2,colorD:c1,fireworkCount:cohetes,glowIntensity:brillo,density:.8,quality:'high'});
 LAVAN.forEach(l=>fw.setLayerVisibility(l,false));fw.group.position.set(x,y,z);fw.group.scale.setScalar(escala);fw.group.visible=false;E.s.add(fw.group);
 const hm=humo?[-humoX,humoX].map(hx=>{const h=humoFX({color:humoColor,quality:'high'});h.group.position.set(x+hx,y,z+1);h.group.scale.setScalar(1.7);h.group.visible=false;E.s.add(h.group);return h}):[];
 // el humo no tiene seek: avanza por pasos fijos de 1/30 s para que cada cuadro salga igual (se reinicia si el tiempo vuelve atrás)
 const avanza=(h,k)=>{if(h._t==null||k<h._t){h.reset?.();h._t=0}while(h._t<k-1e-6){const d=Math.min(1/30,k-h._t);h.update(d);h._t+=d}};
 return t=>{const k=t-desde,on=k>0&&t<hasta;fw.group.visible=on;hm.forEach(h=>h.group.visible=on);if(on){fw.seek(k*.9);hm.forEach(h=>avanza(h,k+1.5))}}}
