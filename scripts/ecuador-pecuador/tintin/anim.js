// Ecuador Pecuador · "El duende que te roba el rumbo" — animación por planos
// Uso: node anim.js tiempos.json [desde_seg hasta_seg | --frame seg salida.png] > raw rgba (pipe a ffmpeg)
const L = require('./lib');
const fs = require('fs');
const { W, H, INK, clamp, lerp, ease, eOut, eIn, back, elastic, rng, mkCanvas, ink, ell, rr, lin, rad, hat, duende, caminante, mango, letrero, casita, puf, chispa, bigText } = L;
const FPS = 30;
const T = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
// T.k = tiempos clave (s) sacados de las palabras de la voz; T.total = duración total
const K = T.k;

const [cv, X] = mkCanvas();

// ---------- fondos pre-dibujados (capas de parallax) ----------
function skyLayer(warm) {
  const [c, x] = mkCanvas(1600, 1300);
  x.fillStyle = lin(x, [0, 0], [0, 1300], warm ? [[0, '#3b2a6e'], [0.35, '#c4537a'], [0.7, '#ff9a4d'], [1, '#ffd28a']] : [[0, '#140f3a'], [0.5, '#3a2a7a'], [1, '#7a5ab8']]);
  x.fillRect(0, 0, 1600, 1300);
  const r = rng(5);
  for (let i = 0; i < 6; i++) { const cx = r() * 1600, cy = 300 + r() * 500; x.fillStyle = warm ? 'rgba(255,190,150,.35)' : 'rgba(170,140,255,.18)';
    for (let k = 0; k < 6; k++) { ell(x, cx + k * 60 - 150, cy + Math.sin(k * 2) * 14, 110, 30); x.fill(); } }
  return c;
}
const SKY = skyLayer(true);
function hills(seed, col, colTop, base, amp, wid = 1800) {
  const [c, x] = mkCanvas(wid, 1400); const r = rng(seed);
  x.beginPath(); x.moveTo(0, 1400); let y = base; for (let px = 0; px <= wid; px += 40) { y = base - Math.sin(px / 260 + seed) * amp - Math.sin(px / 90 + seed * 2) * amp * 0.2; x.lineTo(px, y); }
  x.lineTo(wid, 1400); x.closePath(); x.fillStyle = lin(x, [0, base - amp], [0, 1400], [[0, colTop], [0.4, col], [1, col]]); x.fill();
  return c;
}
const HILL1 = hills(3, '#7a4a7e', '#b86a86', 700, 70), HILL2 = hills(7, '#3f5a3a', '#7a8a42', 820, 50);
function palmas(seed) { // palmas y matas de guineo de la costa
  const [c, x] = mkCanvas(1900, 1400); const r = rng(seed);
  for (let i = 0; i < 9; i++) {
    const px = 80 + i * 210 + r() * 60, py = 1000 + r() * 60, h = 300 + r() * 220, lean = (r() - 0.5) * 0.5;
    x.save(); x.translate(px, py); x.rotate(lean);
    x.beginPath(); x.moveTo(-10, 0); x.quadraticCurveTo(20, -h / 2, 0, -h); x.lineTo(14, -h); x.quadraticCurveTo(34, -h / 2, 10, 0); ink(x, '#3a2a30', 5);
    for (let k = 0; k < 7; k++) { const a = -Math.PI / 2 + (k - 3) * 0.45; x.save(); x.translate(6, -h); x.rotate(a);
      x.beginPath(); x.moveTo(0, 0); x.quadraticCurveTo(80, -40, 170, 20); x.quadraticCurveTo(80, -6, 0, 0); ink(x, '#2c4a2e', 4); x.restore(); }
    x.restore();
  }
  return c;
}
const PALMS = palmas(11);
function arbustos(seed, n, y0, col, hi) {
  const [c, x] = mkCanvas(2200, 600); const r = rng(seed);
  for (let i = 0; i < n; i++) { const bx = r() * 2200, by = y0 + r() * 80, br = 60 + r() * 90; ell(x, bx, by, br * 1.3, br); ink(x, col, 7); ell(x, bx - br * 0.3, by - br * 0.35, br * 0.6, br * 0.35); x.fillStyle = hi; x.fill(); }
  return c;
}
const BUSH = arbustos(13, 18, 300, '#2f6b3a', 'rgba(200,230,120,.35)');
const GRAIN = Array.from({ length: 4 }, (_, i) => { const [c, x] = mkCanvas(540, 960); const img = x.createImageData(540, 960); const r = rng(100 + i);
  for (let p = 0; p < img.data.length; p += 4) { const v = r() * 255; img.data[p] = img.data[p + 1] = img.data[p + 2] = v; img.data[p + 3] = 22; } x.putImageData(img, 0, 0); return c; });

// paisaje con camino: camX desplaza el parallax, horizonte en hz
function paisaje(c, camX, hz = 1050, o = {}) {
  c.drawImage(SKY, -260 - camX * 0.05, -120);
  // sol
  const sy = o.sunY == null ? hz - 120 : o.sunY;
  c.fillStyle = rad(c, 760 - camX * 0.04, sy, 10, 520, [[0, 'rgba(255,245,200,1)'], [0.13, 'rgba(255,220,140,.95)'], [0.4, 'rgba(255,160,90,.25)'], [1, 'rgba(255,140,80,0)']]);
  c.fillRect(0, 0, W, hz + 100);
  ell(c, 760 - camX * 0.04, sy, 70, 70); c.fillStyle = '#fff4c8'; c.fill();
  c.drawImage(HILL1, -300 - (camX * 0.12) % 600, hz - 820);
  c.drawImage(PALMS, -300 - (camX * 0.25) % 700, hz - 1000);
  c.drawImage(HILL2, -300 - (camX * 0.3) % 600, hz - 760);
  // suelo
  c.fillStyle = lin(c, [0, hz], [0, H], [[0, '#7a9a3e'], [0.4, '#5e7f30'], [1, '#3f5e24']]); c.fillRect(0, hz + 40, W, H);
  c.drawImage(BUSH, -400 - (camX * 0.45) % 800, hz - 260);
}
// camino de tierra en perspectiva
function camino(c, hz, camX, o = {}) {
  const vx = 540 + (o.vx || 0);
  c.beginPath(); c.moveTo(vx - 40, hz + 40); c.lineTo(vx + 40, hz + 40); c.lineTo(vx + 900, H); c.lineTo(vx - 900, H); c.closePath();
  c.fillStyle = lin(c, [0, hz], [0, H], [[0, '#c99a62'], [1, '#a2703e']]); c.fill();
  c.save(); c.clip(); const r = rng(21);
  for (let i = 0; i < 60; i++) { const zz = ((i / 60 + camX * 0.0006) % 1), yy = hz + 40 + Math.pow(zz, 2) * (H - hz), xx = vx + (r() - 0.5) * 2 * Math.pow(zz, 2) * 900;
    ell(c, xx, yy, 6 + zz * 26, 3 + zz * 10); c.fillStyle = 'rgba(110,70,40,.45)'; c.fill(); }
  c.restore();
}
// suelo lateral (vista de costado) que corre con la cámara
function sueloLado(c, y, camX) {
  c.fillStyle = lin(c, [0, y - 30], [0, H], [[0, '#d2a46a'], [0.15, '#b4834e'], [1, '#7a5230']]); c.fillRect(0, y - 30, W, H);
  c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.moveTo(0, y - 30); c.lineTo(W, y - 30); c.stroke();
  const r = rng(31);
  for (let i = 0; i < 40; i++) { const xx = ((r() * 2400 - camX) % 2400 + 2400) % 2400 - 200, yy = y - 10 + r() * 260; ell(c, xx, yy, 10 + r() * 20, 5 + r() * 6); c.fillStyle = 'rgba(90,55,30,.4)'; c.fill(); }
  // pasto del borde
  for (let i = 0; i < 70; i++) { const xx = ((i * 37 - camX) % 1200 + 1200) % 1200 - 60; c.beginPath(); c.moveTo(xx, y - 30); c.quadraticCurveTo(xx + 8, y - 70 - (i % 5) * 8, xx + 16, y - 30); ink(c, '#5e8a2e', 3); }
}
// hojas en primer plano
function hojaGrande(c, x, y, s, rot, col = '#2e7a3e') {
  c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s);
  c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(120, -60, 260, -40, 380, 0); c.bezierCurveTo(260, 60, 120, 70, 0, 0); ink(c, lin(c, [0, -60], [0, 60], [[0, '#5fb35a'], [1, col]]), 8);
  c.beginPath(); c.moveTo(10, 0); c.lineTo(360, 0); c.lineWidth = 5; c.strokeStyle = 'rgba(20,60,30,.6)'; c.stroke();
  for (let k = 1; k < 7; k++) { c.beginPath(); c.moveTo(k * 50, 0); c.lineTo(k * 50 + 40, -30 + (k % 2) * 60 - 30 * (k % 2)); c.lineWidth = 3; c.stroke(); }
  c.restore();
}

// ---------- capas de post ----------
let shake = 0;
function grade(warm, purple) {
  if (warm > 0) { X.save(); X.globalCompositeOperation = 'overlay'; X.globalAlpha = 0.22 * warm; X.fillStyle = '#ff9a3c'; X.fillRect(0, 0, W, H); X.restore(); }
  if (purple > 0) {
    X.save(); X.globalCompositeOperation = 'multiply'; X.globalAlpha = 0.7 * purple; X.fillStyle = '#5b4ad6'; X.fillRect(0, 0, W, H);
    X.globalCompositeOperation = 'screen'; X.globalAlpha = 0.35 * purple; X.fillStyle = rad(X, 540, 900, 50, 1100, [[0, '#d38cff'], [1, '#1a0f40']]); X.fillRect(0, 0, W, H); X.restore();
  }
  // viñeta
  X.fillStyle = rad(X, 540, 960, 520, 1250, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(20,5,30,.55)']]); X.fillRect(0, 0, W, H);
}
function magia(t, a) { // motas que flotan durante el encantamiento
  if (a <= 0.05) return; const r = rng(9); X.save(); X.globalCompositeOperation = 'screen';
  for (let k = 0; k < 40; k++) { const x0 = r() * W, sp = 40 + r() * 80, y = H - ((t * sp + r() * H) % (H + 200)), x = x0 + Math.sin(t * 1.5 + k) * 40, s = 4 + r() * 10;
    X.globalAlpha = a * (0.4 + 0.6 * Math.abs(Math.sin(t * 3 + k))); X.fillStyle = rad(X, x, y, 0, s * 3, [[0, '#f4d9ff'], [1, 'rgba(180,120,255,0)']]); X.fillRect(x - s * 3, y - s * 3, s * 6, s * 6); }
  X.restore(); }
function grano(f) { X.save(); X.globalCompositeOperation = 'overlay'; X.drawImage(GRAIN[f % 4], 0, 0, W, H); X.restore(); }
function flash(a, col = '#fff') { if (a <= 0) return; X.save(); X.globalAlpha = clamp(a); X.fillStyle = col; X.fillRect(0, 0, W, H); X.restore(); }

// ---------- sello de la marca "Ecuador Pecuador" ----------
const [SELLO, sx] = mkCanvas(640, 640);
(function dibujaSello() {
  const c = sx; c.translate(320, 320); c.rotate(-0.12);
  const red = '#c8102e';
  ell(c, 0, 0, 300, 300); c.fillStyle = '#fff3d6'; c.fill(); c.lineWidth = 18; c.strokeStyle = red; c.stroke();
  ell(c, 0, 0, 268, 268); c.lineWidth = 6; c.stroke();
  ell(c, 0, 0, 175, 175); c.lineWidth = 6; c.stroke();
  // franja tricolor
  c.save(); ell(c, 0, 0, 172, 172); c.clip(); c.fillStyle = '#ffd100'; c.fillRect(-180, -110, 360, 90); c.fillStyle = '#0a3d91'; c.fillRect(-180, -20, 360, 45); c.fillStyle = red; c.fillRect(-180, 25, 360, 45); c.restore();
  // texto circular
  c.fillStyle = red; c.font = '52px Anton'; c.textAlign = 'center'; c.textBaseline = 'middle';
  const arc = (txt, r, inv) => { // letras repartidas según su ancho real
    const ws = [...txt].map(ch => c.measureText(ch).width + 5), tot = ws.reduce((a, b) => a + b, 0) - 5;
    let acc = -tot / 2;
    for (let i = 0; i < ws.length; i++) { const a = (acc + ws[i] / 2 - 2.5) / r; acc += ws[i]; c.save(); if (inv) { c.rotate(-a); c.translate(0, r); } else { c.rotate(a); c.translate(0, -r); } c.fillText(txt[i], 0, 0); c.restore(); }
  };
  arc('ARCHIVO DE PECUADOR', 224, false); c.font = '46px Anton'; arc('LEYENDAS PECULIARES', 226, true);
  for (const sx of [-1, 1]) { ell(c, sx * 222, 0, 9, 9); c.fill(); }
  // centro: sombrerito
  c.save(); hat(c, 0, 62, 0.5, -0.1); c.restore();
  c.font = '66px Anton'; c.lineWidth = 12; c.strokeStyle = '#fff3d6'; c.strokeText('ECUADOR', 0, -112); c.fillText('ECUADOR', 0, -112);
  c.font = '72px Anton'; c.save(); c.translate(0, 112); c.rotate(-0.04); c.lineWidth = 14; c.strokeText('PECUADOR', 0, 0); c.fillText('PECUADOR', 0, 0); c.restore();
  // textura de tinta gastada
  const r = rng(77); c.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 900; i++) { const a = r() * 7, d = r() * 300; ell(c, Math.cos(a) * d, Math.sin(a) * d, 1 + r() * 4, 1 + r() * 3); c.fillStyle = 'rgba(0,0,0,.7)'; c.fill(); }
})();
function sello(t, cx, cy, size) { // t = segundos desde que cae
  if (t < 0) return;
  const k = t < 0.28 ? eIn(t / 0.28) : 1, s = t < 0.28 ? lerp(2.2, 1, k) : 1 + Math.sin(Math.min(t - 0.28, 0.5) * 30) * 0.04 * (1 - clamp((t - 0.28) / 0.5));
  X.save(); X.translate(cx, cy); X.rotate(-0.05 + Math.sin(t * 2) * 0.02); X.scale(s, s); X.globalAlpha = clamp(t / 0.12);
  X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = 30; X.shadowOffsetY = 14;
  X.drawImage(SELLO, -size / 2, -size / 2, size, size); X.restore();
  if (t > 0.28 && t < 0.7) { // anillo de impacto
    const q = (t - 0.28) / 0.42; X.save(); X.globalAlpha = 1 - q; X.lineWidth = 14 * (1 - q); X.strokeStyle = '#fff3d6'; ell(X, cx, cy, size * 0.5 + q * 240, size * 0.5 + q * 240); X.stroke(); X.restore();
  }
}

// ---------- planos ----------
// cada plano: [inicio, fin, fn(tl, dur, tg)]; tl = tiempo local, tg = global
const P = [];
const S = (a, b, fn, tr) => P.push({ a, b, fn, tr });

// A1 · gancho: hoja que se abre y asoma el sombrerito (primer plano, movimiento desde el cuadro 0)
S(0, K.a2, (tl, d, tg) => {
  const push = 1.12 + tl * 0.05;
  X.save(); X.translate(540, 960); X.scale(push, push); X.translate(-540, -960);
  paisaje(X, tl * 40, 1150, { sunY: 1000 });
  // tronco a la derecha y arbustos cercanos
  mango(X, 860, 1640, 0.95, { sway: Math.sin(tg * 2) });
  // sombrerito asomando detrás de la hoja: sube, mira, se esconde un poco
  const peek = ease(tl / 0.5) - 0.35 * ease((tl - 1.7) / 0.4);
  hat(X, 420, 1500 - peek * 120, 1.25, Math.sin(tg * 5) * 0.08, { feather: Math.sin(tg * 6) * 0.3 });
  // ojitos brillando bajo el ala
  if (peek > 0.5) { for (const dx of [-26, 26]) { ell(X, 420 + dx + Math.sin(tg * 3) * 6, 1540 - peek * 120 + 30, 12, 9); X.fillStyle = '#ffe766'; X.shadowColor = '#fff27a'; X.shadowBlur = 20; X.fill(); X.shadowBlur = 0; } }
  // hojas grandes en primer plano que se apartan
  const open = ease(tl / 0.6);
  hojaGrande(X, -80 - open * 120, 1560, 1.5, -0.25 - open * 0.25 + Math.sin(tg * 3) * 0.03);
  hojaGrande(X, 1160 + open * 120, 1600, -1.5, 0.25 + open * 0.25 + Math.sin(tg * 3.4) * 0.03);
  hojaGrande(X, 300, 1820, 1.2, -0.05 + Math.sin(tg * 2) * 0.04, '#2a6a36');
  X.restore();
  return { warm: 1 };
});
// A2 · plano general del sendero al atardecer (paneo), el sombrerito se esconde
S(K.a2, K.b1, (tl, d, tg) => {
  const cam = tl * 120;
  X.save(); X.translate(540, 960); X.scale(1.05 - tl * 0.02, 1.05 - tl * 0.02); X.translate(-540 - cam * 0.2, -960);
  paisaje(X, cam, 1000);
  camino(X, 1000, cam);
  mango(X, 260, 1250, 0.55, { sway: Math.sin(tg * 2) });
  mango(X, 960, 1330, 0.7, { sway: Math.sin(tg * 2 + 1) });
  casita(X, 560, 1050, 0.5);
  hat(X, 330, 1235 - Math.max(0, Math.sin(tl * 3)) * 30, 0.4, Math.sin(tg * 6) * 0.1);
  X.restore();
  // pájaros cruzando
  for (let k = 0; k < 3; k++) { const bx = (tl * 260 + k * 140) % 1300 - 100, by = 420 + k * 50 + Math.sin(tl * 6 + k) * 10; X.beginPath(); X.moveTo(bx - 24, by); X.quadraticCurveTo(bx - 10, by - 16 * Math.abs(Math.sin(tl * 12 + k)), bx, by); X.quadraticCurveTo(bx + 10, by - 16 * Math.abs(Math.sin(tl * 12 + k)), bx + 24, by); X.lineWidth = 5; X.strokeStyle = INK; X.stroke(); }
  return { warm: 1 };
});
// B1 · el caminante distraído con el celular (vista de costado, cámara que lo sigue)
S(K.b1, K.b2, (tl, d, tg) => {
  const cam = tg * 360, z = 1 + tl * 0.03;
  X.save(); X.translate(540, 960); X.scale(z, z); X.translate(-540, -960);
  paisaje(X, cam, 980);
  sueloLado(X, 1680, cam);
  caminante(X, 470, 1720, 1.22, { phase: tg * 7.5, look: 'phone' });
  // hojas del primer plano pasando rápido
  hojaGrande(X, ((-tg * 900) % 1800 + 1800) % 1800 - 300, 1860, 1.1, -0.1);
  X.restore();
  // brillo del celular
  X.save(); X.globalCompositeOperation = 'screen'; X.fillStyle = rad(X, 650, 830, 10, 240, [[0, 'rgba(150,230,255,.5)'], [1, 'rgba(150,230,255,0)']]); X.fillRect(300, 600, 600, 600); X.restore();
  return { warm: 1 };
});
// B2 · a ras del suelo: botas pisando y el sombrerito que pasa rodando y se detiene
S(K.b2, K.b3, (tl, d, tg) => {
  const roll = eOut(tl / Math.max(0.6, d * 0.8));
  X.save(); X.translate(540, 960); X.scale(1.02 + tl * 0.04, 1.02 + tl * 0.04); X.translate(-540, -960);
  paisaje(X, tg * 200, 820);
  sueloLado(X, 1380, tg * 500);
  // botas gigantes en primer plano (caminante cortado arriba)
  caminante(X, 300, 1560, 1.9, { phase: tg * 7.5, look: 'phone' });
  // sombrerito rodando de canto desde la derecha
  const hx = lerp(1300, 700, roll), spin = (1 - roll) * 14;
  const wob = roll > 0.98 ? Math.sin(tl * 30) * 0.15 * clamp(1 - (tl - d * 0.8) * 2) : 0;
  X.save(); X.translate(hx, 1440); X.rotate(roll < 0.98 ? 0 : wob);
  if (roll < 0.98) { X.save(); X.scale(0.25, 1); X.rotate(spin); X.restore(); hat(X, 0, -20, 0.7, Math.sin(spin) * 0.3, { squash: 0.9 }); }
  else hat(X, 0, -10, 0.7, wob);
  X.restore();
  // polvo
  for (let k = 0; k < 6; k++) { const q = (tl * 2 + k / 6) % 1; ell(X, hx + 80 + q * 140, 1470 - q * 50, 20 + q * 30, 12 + q * 18); X.fillStyle = `rgba(230,200,150,${0.5 * (1 - q)})`; X.fill(); }
  X.restore();
  return { warm: 1 };
});
// B3 · "ojo con seguir de largo": se congela, mira abajo, zoom de golpe
S(K.b3, K.c1, (tl, d, tg) => {
  const punch = 1 + 0.22 * back(tl / 0.35);
  X.save(); X.translate(540, 1100); X.scale(punch, punch); X.translate(-540, -1100);
  paisaje(X, 600, 980);
  sueloLado(X, 1560, 600);
  caminante(X, 430, 1600, 0.98, { phase: 1.2, walk: 0.25, look: tl < 0.2 ? 'phone' : 'scared', freeze: true });
  hat(X, 760, 1540, 0.55, Math.sin(tg * 8) * 0.04);
  // signo de exclamación
  if (tl > 0.2) { const q = back((tl - 0.2) / 0.3); X.save(); X.translate(300, 620); X.scale(q, q); bigText(X, ['!'], 0, 0, 200, { fill: '#ffd23f' }); X.restore(); }
  X.restore();
  return { warm: 1, purple: 0.15 * ease(tl / d) };
});
// C1 · ¡puf! aparece el Tin Tin bajo el sombrero (contrapicado, duende chiquito con actitud enorme)
S(K.c1, K.c2, (tl, d, tg) => {
  const z = 1.0 + tl * 0.06;
  X.save(); X.translate(540, 1500); X.scale(z, z); X.translate(-540, -1500);
  paisaje(X, 700, 1150, { sunY: 1080 });
  sueloLado(X, 1640, 700);
  // pies del caminante (gigantes, en el borde: contraste de escala)
  caminante(X, 60, 1720, 2.2, { phase: 1.2, walk: 0, look: 'scared', phone: false });
  const pop = tl - 0.15;
  if (pop < 0) hat(X, 600, 1610, 0.9, 0);
  else {
    const up = elastic(pop / 0.7);
    duende(X, 600, 1660, 1.25 * (0.6 + 0.4 * up), { step: tg * 9, stretch: 0.6 + 0.6 * up, grin: 1, arms: tl > 1 ? -1 : 1, blink: (tg % 2.3) < 0.1, laugh: tl });
  }
  puf(X, 600, 1560, 1.3, (tl - 0.12) / 0.6);
  for (let k = 0; k < 6; k++) chispa(X, 600 + Math.cos(tg * 2 + k) * 280, 1300 + Math.sin(tg * 3 + k) * 160, 18 + 8 * Math.sin(tg * 9 + k), tg * 2 + k);
  X.restore();
  return { warm: 0.7, purple: 0.35 + 0.3 * ease(tl / d), titulo: tl };
});
// C2 · pasos elásticos hasta el letrero, swish, la flecha apunta al árbol burlón
S(K.c2, K.c3, (tl, d, tg) => {
  const pan = ease(tl / d) * 160, zm = 1 + 0.1 * ease(tl / d); // acercamiento lento (sin dejar bordes vacíos)
  X.save(); X.translate(560, 1300); X.scale(zm, zm); X.translate(-560 - pan * 0.25, -1300);
  paisaje(X, 900 + pan, 1000);
  camino(X, 1000, 900, { vx: -200 });
  casita(X, 160, 1020, 0.45);
  mango(X, 950, 1420, 0.78, { sway: Math.sin(tg * 3) * 2, face: tl > d * 0.55 ? 1 + Math.sin(tg * 8) * 0.3 : 0.2, eye: Math.sin(tg * 2), blink: (tg % 1.7) < 0.08 });
  // giro del letrero: de la casa (izquierda) al árbol (derecha)
  const sw = ease((tl - d * 0.45) / 0.35);
  letrero(X, 560, 1560, 1.2, lerp(Math.PI, 0, sw) + (sw > 0.99 ? Math.sin(tl * 20) * 0.05 * clamp(1 - (tl - d * 0.8) * 3) : 0), 'CASA');
  // duende con pasos elásticos
  const dx = lerp(220, 430, ease(tl / (d * 0.45)));
  duende(X, dx, 1700, 1.2, { step: tg * 11, stretch: 1 + 0.25 * Math.abs(Math.sin(tg * 11)), grin: 1, arms: sw > 0 && sw < 1 ? 1 : 0, look: 1 });
  // estela del swish
  if (sw > 0 && sw < 1) { X.save(); X.globalAlpha = 0.7 * (1 - sw); X.lineWidth = 24; X.strokeStyle = '#fff3a8'; X.beginPath(); X.arc(560, 1176, 290, Math.PI * (1 - sw), Math.PI); X.stroke(); X.restore(); }
  X.restore();
  return { warm: 0.4, purple: 0.65 };
});
// C3 · "dar vueltas en el mismo lugar": el caminante gira mareado, el duende se ríe
S(K.c3, K.d1, (tl, d, tg) => {
  const rot = Math.sin(tg * 1.5) * 0.05;
  X.save(); X.translate(540, 960); X.rotate(rot); X.scale(1.1, 1.1); X.translate(-540, -960);
  paisaje(X, 1000 + Math.sin(tg * 4) * 60, 1000);
  camino(X, 1000, 1000);
  const spinPh = tg * 6, flip = Math.cos(spinPh) < 0;
  X.save(); X.translate(540, 0); X.scale(Math.max(0.38, Math.abs(Math.cos(spinPh))), 1); X.translate(-540, 0);
  caminante(X, 540, 1620, 0.95, { phase: tg * 8, walk: 0.6, look: 'dizzy', flip, sweat: tg % 1 });
  X.restore();
  // signos de pregunta que orbitan
  for (let k = 0; k < 3; k++) { const a = tg * 3 + k * 2.1; X.save(); X.translate(540 + Math.cos(a) * 250, 640 + Math.sin(a) * 70); X.rotate(Math.sin(a) * 0.3); bigText(X, ['?'], 0, 0, 120, { fill: '#fff3a8' }); X.restore(); }
  duende(X, 960, 1800, 0.6, { step: tg * 4, grin: 1, arms: 1, laugh: tg, flip: true });
  X.restore();
  return { warm: 0.2, purple: 0.9 };
});
// D1 · tres vueltas al mismo mango, con sudor de caricatura (contador en cifras)
S(K.d1, K.d2, (tl, d, tg) => {
  const z = 1 + tl * 0.03;
  X.save(); X.translate(540, 1200); X.scale(z, z); X.translate(-540, -1200);
  paisaje(X, 1200, 1000);
  X.fillStyle = '#6e8f34'; X.fillRect(0, 1300, W, H);
  // camino circular gastado alrededor del árbol
  ell(X, 540, 1560, 430, 120); X.lineWidth = 60; X.strokeStyle = 'rgba(160,110,60,.65)'; X.stroke();
  const vueltas = 3, ang = ease(tl / d) * vueltas * Math.PI * 2 - Math.PI / 2;
  const px = 540 + Math.cos(ang) * 430, py = 1560 + Math.sin(ang) * 120, depth = Math.sin(ang);
  const sc = 0.55 + depth * 0.12, flip = -Math.sin(ang) < 0;
  const walker = () => caminante(X, px, py, sc, { phase: tg * 9, look: 'dizzy', sweat: (tg * 1.6) % 1, flip });
  if (depth < 0) walker();
  mango(X, 540, 1560, 0.85, { sway: Math.sin(tg * 3) * 2, face: 1 + Math.sin(tg * 6) * 0.3, eye: Math.cos(ang), blink: (tg % 2) < 0.08 });
  if (depth >= 0) walker();
  duende(X, 950, 1820, 0.5, { step: tg * 3, grin: 1, arms: 1, laugh: tg, flip: true });
  X.restore();
  const n = Math.min(3, 1 + Math.floor(ease(tl / d) * vueltas + 0.25));
  return { warm: 0.1, purple: 1, vuelta: n, vueltaT: tg };
});
// D2 · se voltea la camiseta: giro con humo y queda al revés
S(K.d2, K.d3, (tl, d, tg) => {
  X.save(); X.translate(540, 960); X.scale(1.08, 1.08); X.translate(-540, -960);
  paisaje(X, 1300, 1000);
  X.fillStyle = '#6e8f34'; X.fillRect(0, 1300, W, H);
  mango(X, 880, 1500, 0.6, { face: 0.4, sway: Math.sin(tg * 3) });
  const sp = clamp((tl - 0.15) / 0.6), spin = sp * Math.PI * 4;
  X.save(); X.translate(500, 0); X.scale(Math.max(0.12, Math.abs(Math.cos(spin))), 1); X.translate(-500, 0);
  caminante(X, 500, 1700, 1.0, { phase: 1, walk: 0, look: sp < 1 ? 'scared' : 'front', inside: sp > 0.5, armsUp: sp > 0 && sp < 1, phone: false });
  X.restore();
  puf(X, 500, 1250, 2.2, (tl - 0.3) / 0.7, '#fff6e8');
  for (let k = 0; k < 8; k++) if (sp > 0 && sp < 1) chispa(X, 500 + Math.cos(spin + k) * 300, 1200 + Math.sin(spin + k) * 300, 22, spin);
  X.restore();
  return { warm: 0.2 + 0.3 * sp, purple: 1 - 0.3 * sp };
});
// D3 · se ríe antes del susto: vuelve la luz cálida y el duende desaparece en un puf
S(K.d3, K.e1, (tl, d, tg) => {
  const cl = ease(tl / (d * 0.7));
  X.save(); X.translate(540, 960); X.scale(1.12 - tl * 0.03, 1.12 - tl * 0.03); X.translate(-540, -960);
  paisaje(X, 1400, 1000);
  X.fillStyle = '#6e8f34'; X.fillRect(0, 1300, W, H);
  mango(X, 200, 1480, 0.55, { sway: Math.sin(tg * 2) });
  caminante(X, 420, 1720, 1.0, { phase: tg * 14, walk: 0.15, look: 'laugh', inside: true, phone: false, headTilt: Math.sin(tg * 18) * 0.06 });
  const gone = d * 0.45;
  if (tl < gone) duende(X, 900, 1870, 0.7, { step: tg * 2, grin: 0.2 - tl, arms: -1, flip: true, hatTilt: -0.2 });
  puf(X, 830, 1600, 1.4, (tl - gone + 0.05) / 0.6);
  for (let k = 0; k < 5; k++) { const q = clamp((tl - gone) / 0.8); if (q > 0 && q < 1) chispa(X, 830 + Math.cos(k * 1.3) * q * 260, 1550 - q * 300 - k * 30, 20 * (1 - q), q * 5); }
  // "¡JA, JA!" del caminante
  if (tl > 0.3) { const q = back((tl - 0.3) / 0.3); X.save(); X.translate(260, 560); X.rotate(-0.15); X.scale(q, q); bigText(X, ['¡JA JA!'], 0, 0, 120, { fill: '#fff3a8' }); X.restore(); }
  X.restore();
  return { warm: 0.3 + 0.7 * cl, purple: 1 - cl };
});
// E1 · sigue tranquilo hacia la casa; en una rama, dos ojitos miran a cámara
S(K.e1, K.end, (tl, d, tg) => {
  const pull = 1.15 - ease(tl / d) * 0.12;
  X.save(); X.translate(540, 1000); X.scale(pull, pull); X.translate(-540, -1000);
  paisaje(X, 1500 + tl * 60, 1000);
  camino(X, 1000, 1500 + tl * 200);
  casita(X, 540, 1060, 0.55);
  letrero(X, 300, 1400, 0.75, Math.PI, 'CASA');
  caminante(X, 560, 1500 - tl * 40, 0.55 - tl * 0.025, { phase: tg * 6, look: 'calm', inside: true, phone: false, flip: false });
  // rama en la esquina superior con dos ojitos (lado izquierdo, debajo de las opciones)
  X.save(); X.translate(-40, 560);
  X.beginPath(); X.moveTo(0, 0); X.quadraticCurveTo(300, -40, 520, 30); X.lineWidth = 46; X.strokeStyle = INK; X.stroke(); X.lineWidth = 32; X.strokeStyle = '#6b4128'; X.stroke();
  for (let k = 0; k < 5; k++) { ell(X, 80 + k * 100, -30 + (k % 2) * 30, 90, 60); ink(X, '#1f5e34', 8); }
  const bl = (tg % 2.2) < 0.12 ? 0.15 : 1;
  for (const dx of [250, 310]) { ell(X, dx, 20, 20, 16 * bl); X.fillStyle = '#ffe766'; X.shadowColor = '#fff27a'; X.shadowBlur = 30; X.fill(); X.shadowBlur = 0; ell(X, dx + 2, 22, 8, 8 * bl); X.fillStyle = INK; X.fill(); }
  X.restore();
  X.restore();
  return { warm: 1, purple: 0.08 };
});
// cierre escrito (placa con sello e invitación a seguir, sin voz)
S(K.end, T.total, (tl, d, tg) => {
  X.fillStyle = lin(X, [0, 0], [0, H], [[0, '#3b2a6e'], [0.55, '#c4537a'], [1, '#ff9a4d']]); X.fillRect(0, 0, W, H);
  // rayos que giran
  X.save(); X.translate(540, 800); X.rotate(tg * 0.3); for (let k = 0; k < 16; k++) { X.rotate(Math.PI / 8); X.beginPath(); X.moveTo(0, 0); X.lineTo(1400, -120); X.lineTo(1400, 120); X.closePath(); X.fillStyle = k % 2 ? 'rgba(255,220,150,.12)' : 'rgba(255,255,255,.04)'; X.fill(); } X.restore();
  // sombrerito que cruza rodando abajo
  const hx = lerp(-200, 1300, tl / d); hat(X, hx, 1720, 0.55, Math.sin(tg * 10) * 0.15);
  return { warm: 0.4, placa: tl };
});

// ---------- composición de un cuadro ----------
function shotAt(t) { for (let i = P.length - 1; i >= 0; i--) if (t >= P[i].a) return [i, P[i]]; return [0, P[0]]; }
function frame(f) {
  const t = f / FPS;
  const [i, sh] = shotAt(t);
  X.save();
  // sacudón en los cortes fuertes
  const sinceCut = t - sh.a, shk = sinceCut < 0.18 && i > 0 ? (1 - sinceCut / 0.18) * 14 : 0;
  X.translate(Math.sin(t * 90) * shk, Math.cos(t * 70) * shk);
  const r = sh.fn(t - sh.a, sh.b - sh.a, t) || {};
  X.restore();
  grade(r.warm || 0, r.purple || 0);
  magia(t, r.purple || 0);
  // gancho escrito desde el cuadro 0 (arriba, sin tapar el sombrerito ni el sello)
  if (t < K.b1 - 0.1) {
    const out = clamp((t - (K.b1 - 0.45)) / 0.3);
    X.save(); X.globalAlpha = 1 - out; X.translate(540, 250 + Math.sin(t * 4) * 6);
    const pop = t < 0.001 ? 1 : 1 + 0.06 * Math.sin(t * 5);
    X.scale(pop, pop); bigText(X, ['EL DUENDE QUE', 'TE ROBA EL RUMBO'], 0, 0, 118, { cols: ['#fff3d6', '#ffd23f'], lh: 1.05 }); X.restore();
  }
  // sello de marca que cae al decir "Pecuador"
  if (t >= K.sello && t < K.b1) { const out = clamp((t - (K.b1 - 0.35)) / 0.35); X.save(); X.globalAlpha = 1 - out; sello(t - K.sello, 540, 960 - out * 60, 560 * (1 - 0.3 * out)); X.restore(); }
  // nombre del duende
  if (r.titulo != null && r.titulo > 0.5) {
    const q = r.titulo - 0.5, ent = back(q / 0.45);
    X.save(); X.translate(540, 360); X.rotate(-0.06 + Math.sin(t * 3) * 0.02); X.scale(ent, ent);
    rr(X, -330, -110, 660, 170, 30); ink(X, '#2f8f4e', 10); bigText(X, ['EL TIN TIN'], 0, 30, 130, { fill: '#ffd23f' });
    X.restore();
  }
  // contador de vueltas (en cifras)
  if (r.vuelta) {
    X.save(); X.translate(540, 330); const b = 1 + 0.12 * Math.max(0, Math.sin((r.vueltaT * 9)));
    X.scale(b, b); rr(X, -300, -110, 600, 170, 30); ink(X, 'rgba(255,243,214,.95)', 10); bigText(X, [`VUELTA ${r.vuelta}`], 0, 34, 130, { fill: '#c8102e', strokeCol: '#fff3d6', stroke: 6 }); X.restore();
  }
  // sello de cierre al decir "Esto fue Ecuador Pecuador"
  if (t >= K.selloFin && t < K.end) sello(t - K.selloFin, 790, 680, 400);
  // placa final escrita
  if (r.placa != null) {
    const q = r.placa;
    sello(q, 540, 740, 620);
    const e1 = back((q - 0.3) / 0.4), e2 = back((q - 0.55) / 0.4);
    X.save(); X.translate(540, 1250); X.scale(e1, e1); bigText(X, ['SIGUE A', 'ECUADOR PECUADOR'], 0, 0, 104, { cols: ['#fff3d6', '#ffd23f'] }); X.restore();
    X.save(); X.translate(540, 1520); X.scale(e2, e2); bigText(X, ['para más leyendas como esta'], 0, 0, 84, { font: 'Serif', fill: '#fff3d6', stroke: 10 }); X.restore();
  }
  // transición: destello blanco corto en cada corte
  const tr = t - sh.a; if (i > 0 && tr < 0.12) flash(0.55 * (1 - tr / 0.12), i === P.length - 1 ? '#ffe7b0' : '#fff');
  grano(f);
}

module.exports = { frame, X, cv, FPS };
if (require.main === module) {
  const a = process.argv;
  if (a[3] === '--frame') { // cuadros sueltos para revisar
    const { execSync } = require('child_process');
    for (let k = 4; k < a.length - 1; k += 1) { const s = parseFloat(a[k]); frame(Math.round(s * FPS)); fs.writeFileSync(`${a[a.length - 1]}-${s.toFixed(2)}.png`, cv.toBuffer('image/png')); }
  } else {
    const f0 = Math.round(parseFloat(a[3] || 0) * FPS), f1 = Math.round(parseFloat(a[4] || T.total) * FPS);
    for (let f = f0; f < f1; f++) { frame(f); const buf = X.getImageData(0, 0, W, H).data; process.stdout.write(Buffer.from(buf.buffer, buf.byteOffset, buf.byteLength)); }
  }
}
