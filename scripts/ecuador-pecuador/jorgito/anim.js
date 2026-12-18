// Personajes virales · Jorgito el Guayaco — animación por planos (canvas 2D, 1080x1920, 30 cuadros por segundo)
// Uso: node anim.js tiempos.json [desde_seg hasta_seg | --frame seg... prefijo] > raw rgba (pipe a ffmpeg)
// Marca: el nombre de la serie va en la variable de entorno SERIE (vacío = placa sin nombre, solo "SÍGUENOS").
const L = require('./lib');
const PJ = require('./personajes');
const fs = require('fs');
const { W, H, INK, clamp, lerp, ease, eOut, eIn, back, elastic, rng, mkCanvas, ink, ell, rr, lin, rad, puf, chispa, bigText } = L;
const { escoba, atado, celu, corazon, moneda, jorgito, youtuber, vecino, calleBarrio, banderines } = PJ;
const FPS = 30;
const T = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const K = T.k;
const SERIE = (process.env.SERIE || '').trim().toUpperCase();
const CELESTE = '#3fb0e0', CEL2 = '#5bc2e7';

const [cv, X] = mkCanvas();
const CALLE = calleBarrio(4, 2800, 1180);
const GRAIN = Array.from({ length: 4 }, (_, i) => { const [c, x] = mkCanvas(540, 960); const img = x.createImageData(540, 960); const r = rng(100 + i);
  for (let p = 0; p < img.data.length; p += 4) { const v = r() * 255; img.data[p] = img.data[p + 1] = img.data[p + 2] = v; img.data[p + 3] = 20; } x.putImageData(img, 0, 0); return c; });

// fondo de calle con parallax: cam = desplazamiento en px
function calle(cam, zoom = 1, cy = 960) {
  X.save(); X.translate(540, cy); X.scale(zoom, zoom); X.translate(-540, -cy);
  const off = ((cam % 1700) + 1700) % 1700;
  X.drawImage(CALLE, -off - 200, 0);
  X.restore();
}
// rayos radiales de historieta
function rayos(cx, cy, rot, c1, c2, n = 18) {
  X.save(); X.fillStyle = c2; X.fillRect(0, 0, W, H); X.translate(cx, cy); X.rotate(rot);
  for (let k = 0; k < n; k++) { X.beginPath(); X.moveTo(0, 0); X.arc(0, 0, 2600, k * 2 * Math.PI / n, (k + 0.5) * 2 * Math.PI / n); X.closePath(); X.fillStyle = c1; X.fill(); }
  X.restore();
}
function semitono(a, col = 'rgba(255,255,255,.18)') {
  if (a <= 0) return; X.save(); X.globalAlpha = a; X.fillStyle = col;
  for (let y = 0; y < H; y += 36) for (let x = (y / 36) % 2 ? 18 : 0; x < W; x += 36) { ell(X, x, y, 6, 6); X.fill(); }
  X.restore();
}
function lineasVel(t, a, cx = 540, cy = 900) {
  if (a <= 0) return; const r = rng(3); X.save(); X.globalAlpha = a; X.strokeStyle = '#fff'; X.lineCap = 'round';
  for (let k = 0; k < 40; k++) { const ang = r() * Math.PI * 2, d0 = 420 + ((t * 900 + r() * 600) % 700), d1 = d0 + 120 + r() * 160;
    X.lineWidth = 4 + r() * 8; X.beginPath(); X.moveTo(cx + Math.cos(ang) * d0, cy + Math.sin(ang) * d0); X.lineTo(cx + Math.cos(ang) * d1, cy + Math.sin(ang) * d1); X.stroke(); }
  X.restore();
}
function confeti(t, a, seed = 5) {
  if (a <= 0) return; const r = rng(seed); X.save(); X.globalAlpha = a;
  for (let k = 0; k < 70; k++) { const x0 = r() * W, sp = 180 + r() * 260, y = ((t * sp + r() * H) % (H + 100)) - 50, x = x0 + Math.sin(t * 2 + k) * 50;
    X.save(); X.translate(x, y); X.rotate(t * 4 + k); X.fillStyle = [CELESTE, '#ffffff', '#ffd23f'][k % 3]; X.fillRect(-12, -6, 24, 12); X.restore(); }
  X.restore();
}
// tarjeta tipo notificación del celular
function noti(x, y, s, titulo, sub, t) {
  const e = back(t / 0.35); if (e <= 0) return;
  X.save(); X.translate(x + (1 - e) * 700, y); X.scale(s, s);
  X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 30; X.shadowOffsetY = 12;
  rr(X, -440, -90, 880, 180, 40); X.fillStyle = 'rgba(255,255,255,.97)'; X.fill(); X.shadowBlur = 0; X.shadowOffsetY = 0;
  X.lineWidth = 7; X.strokeStyle = INK; X.stroke();
  // ícono: pelota de fútbol dibujada
  ell(X, -340, 0, 56, 56); ink(X, '#fff', 6); X.fillStyle = INK; X.beginPath();
  for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + k * 2 * Math.PI / 5; X.lineTo(-340 + Math.cos(a) * 22, Math.sin(a) * 22); } X.closePath(); X.fill();
  X.textAlign = 'left'; X.fillStyle = '#6a6a75'; X.font = '40px InterBlack'; X.fillText(sub, -260, -22);
  X.fillStyle = INK; X.font = '64px Anton'; X.fillText(titulo, -260, 54);
  X.restore();
}

// ---------- planos ----------
const P = [];
const S = (a, b, fn) => P.push({ a, b, fn });

// A · gancho: Jorgito avanza con el atado de escobas (movimiento desde el cuadro 0, cámara que se acerca)
S(0, K.b1, (tl, d, tg) => {
  const z = 1.18 + tl * 0.05;
  calle(tg * 220, 1.25, 1200);
  X.save(); X.translate(540, 1500); X.scale(z, z); X.translate(-540, -1500);
  jorgito(X, 520, 1880, 1.05, { phase: tg * 7, walk: 1, look: 'cam', mouth: 'grin', armR: -2.55, armR2: 0.4, prop: (c) => atado(c, 0, 0, 0.9, 2.0) });
  X.restore();
  // hojas/banderines en primer plano
  banderines(X, 120, tg * 3);
  return { warm: 0.6 };
});
// B1 · paneo por el suburbio: él vende de casa en casa, la gente se asoma
S(K.b1, K.b2, (tl, d, tg) => {
  const cam = 300 + tl * 260;
  calle(cam, 1.0, 960);
  // vecinos que se asoman en la vereda
  vecino(X, 160 - tl * 60, 1420, 0.85, '#e2483d', { arm: -0.6 });
  vecino(X, 960 - tl * 40, 1440, 0.8, '#7cc36b', { flip: true, arm: -0.6, hair: '#3a2418' });
  jorgito(X, 560, 1760, 0.78, { phase: tg * 7.5, walk: 1, look: 'side', mouth: 'talk', mouthOpen: Math.abs(Math.sin(tg * 9)), armR: -2.6, armR2: 0.4, prop: (c) => atado(c, 0, 0, 0.9, 2.0) });
  // sello "GUAYAQUIL"
  const q = back((tl - 0.25) / 0.35);
  if (q > 0) { X.save(); X.translate(820, 300); X.rotate(-0.1); X.scale(q, q); rr(X, -250, -70, 500, 120, 24); ink(X, CELESTE, 9); bigText(X, ['GUAYAQUIL'], 0, 34, 96, { fill: '#ffffff' }); X.restore(); }
  return { warm: 0.5 };
});
// B2 · "cobraba hasta por una foto": flashes de celular y la moneda que cae en su mano
S(K.b2, K.c1, (tl, d, tg) => {
  const z = 1.05 + tl * 0.04;
  X.save(); X.translate(540, 1300); X.scale(z, z); X.translate(-540, -1300);
  calle(700, 1.1, 1100);
  vecino(X, 130, 1700, 1.1, '#f2c14e', { arm: -0.3, flashOn: (tl % 0.7) < 0.08 });
  vecino(X, 970, 1760, 1.0, '#c47ad6', { flip: true, arm: -0.3, hair: '#5a3018', flashOn: ((tl + 0.35) % 0.7) < 0.08 });
  jorgito(X, 540, 1840, 0.95, { phase: 1, walk: 0, look: 'cam', mouth: tl > d * 0.5 ? 'grin' : 'smile', armL: -0.3, armR: -1.2, armR2: -0.6, palm: true, headTilt: Math.sin(tg * 3) * 0.04 });
  // moneda que vuela a la mano
  const mq = clamp((tl - d * 0.35) / 0.5);
  if (mq > 0) { const mx = lerp(950, 690, eOut(mq)), my = lerp(700, 1080, eOut(mq)) - Math.sin(mq * Math.PI) * 200; moneda(X, mx, my, 1.2, tg * 12); }
  if (mq >= 1) for (let k = 0; k < 4; k++) chispa(X, 690 + Math.cos(tg * 3 + k) * 90, 1050 + Math.sin(tg * 3 + k) * 60, 16, tg * 2 + k);
  X.restore();
  // destello de cámara
  const fl = Math.max(0, 1 - (tl % 0.7) / 0.12) * 0.5; if (fl > 0) { X.save(); X.globalAlpha = fl; X.fillStyle = '#fff'; X.fillRect(0, 0, W, H); X.restore(); }
  return { warm: 0.5 };
});
// C · el youtuber lo para en plena calle con el micrófono: "?"
S(K.c1, K.d1, (tl, d, tg) => {
  const ent = eOut(tl / 0.5);
  calle(900, 1.15, 1100);
  jorgito(X, 380, 1820, 0.9, { phase: 1, walk: 0, look: 'side', mouth: 'smile', armR: -2.6, armR2: 0.4, prop: (c) => atado(c, 0, 0, 0.9, 2.0) });
  youtuber(X, lerp(1400, 790, ent), 1840, 0.88, { flip: true, phase: tg * 8, walk: 1 - ent, look: 'side', mouth: 'talk', mouthOpen: tl > 0.5 ? Math.abs(Math.sin(tg * 10)) : 0.2, armR: -1.5, armR2: -0.2 });
  // burbuja "?"
  const q = back((tl - 0.6) / 0.35);
  if (q > 0) { X.save(); X.translate(820, 420); X.scale(q, q); ell(X, 0, 0, 150, 120); ink(X, '#ffffff', 9); X.beginPath(); X.moveTo(-40, 100); X.lineTo(-80, 190); X.lineTo(10, 112); ink(X, '#ffffff', 0); bigText(X, ['?'], 0, 60, 180, { fill: CELESTE }); X.restore(); }
  return { warm: 0.4 };
});
// D · zoom lento a su cara: piensa la respuesta (suspenso)
S(K.d1, K.pal, (tl, d, tg) => {
  const z = lerp(1.0, 1.9, ease(tl / d));
  X.save(); X.translate(560, 820); X.scale(z, z); X.translate(-560, -820);
  calle(950, 1.2, 1100);
  jorgito(X, 480, 1900, 1.0, { phase: 1, walk: 0, look: tl > d * 0.5 ? 'sly' : 'side', mouth: tl > d * 0.6 ? 'smirk' : 'smile', armR: -2.6, armR2: 0.4, prop: (c) => atado(c, 0, 0, 0.9, 2.0) });
  X.restore();
  // micrófono que entra desde la derecha
  X.save(); X.translate(lerp(1250, 960, ease(tl / 0.6)), 1150); X.rotate(-0.5); PJ.micro(X, 0, 0, 1.6, 0); X.restore();
  // oscurece los bordes (suspenso)
  X.fillStyle = rad(X, 560, 800, 300, 1100, [[0, 'rgba(0,0,0,0)'], [1, `rgba(5,15,30,${0.25 + 0.4 * ease(tl / d)})`]]); X.fillRect(0, 0, W, H);
  return { warm: 0.2 };
});
// PAL · la palabra famosa estalla escrita (sin voz), rayos celeste y blanco
S(K.pal, K.e1, (tl, d, tg) => {
  rayos(540, 900, tg * 0.6, CELESTE, '#ffffff');
  semitono(0.7, 'rgba(10,60,100,.18)');
  lineasVel(tg, 0.8);
  const z = 1 + 0.08 * Math.sin(tl * 20) * clamp(1 - tl);
  X.save(); X.translate(540, 1200); X.scale(z, z); X.translate(-540, -1200);
  jorgito(X, 520, 2080, 1.25, { phase: 1, walk: 0, look: 'laugh', mouth: 'shout', armL: -2.3, armR: -2.5, armR2: -0.3, headTilt: -0.08 });
  X.restore();
  const q = back(tl / 0.25), w = 1 + 0.05 * Math.sin(tg * 18);
  X.save(); X.translate(540, 430); X.rotate(-0.08); X.scale(q * w, q * w);
  bigText(X, ['¡CHÚPALO!'], 0, 60, 230, { fill: '#ffd23f', stroke: 30 }); X.restore();
  return { warm: 0.3 };
});
// E1 · el clip vuela de celular en celular: lluvia de pantallas y corazones
S(K.e1, K.e2, (tl, d, tg) => {
  X.fillStyle = lin(X, [0, 0], [0, H], [[0, '#0d2b45'], [1, '#174f7a']]); X.fillRect(0, 0, W, H);
  semitono(0.5);
  const r = rng(12);
  for (let k = 0; k < 16; k++) {
    const x0 = 80 + r() * 920, sp = 260 + r() * 360, y = ((tg * sp + r() * 2400) % 2400) - 240, rot = Math.sin(tg * 2 + k) * 0.5;
    celu(X, x0 + Math.sin(tg * 1.5 + k) * 60, y, 0.9 + r() * 0.7, rot, { play: k % 3 !== 0, heart: k % 3 === 0 });
  }
  for (let k = 0; k < 10; k++) { const q = ((tl * 0.9 + k / 10) % 1); corazon(X, 140 + (k * 97) % 800 + Math.sin(tg * 3 + k) * 40, 1800 - q * 1700, 0.6 + 0.4 * Math.sin(k), k % 2 ? '#e2366b' : '#ff6b9a'); }
  // celular grande al centro con el clip
  const q = back(tl / 0.4);
  X.save(); X.translate(540, 900); X.scale(q * 3.2, q * 3.2); X.rotate(Math.sin(tg * 2) * 0.04); celu(X, 0, 0, 1, 0, { play: true }); X.restore();
  X.save(); X.translate(540, 900); X.scale(q, q); X.save(); X.beginPath(); X.rect(-128, -243, 256, 480); X.clip();
  jorgito(X, 0, 330, 0.42, { phase: 1, walk: 0, look: 'laugh', mouth: 'shout', armL: -2.3, armR: -2.5 }); X.restore(); X.restore();
  // sticker VIRAL
  const v = back((tl - 0.4) / 0.3); if (v > 0) { X.save(); X.translate(800, 380); X.rotate(0.14); X.scale(v, v); rr(X, -200, -80, 400, 140, 30); ink(X, '#e2366b', 9); bigText(X, ['VIRAL'], 0, 38, 110, { fill: '#ffffff' }); X.restore(); }
  return {};
});
// E2 · llegan los saludos de James Rodríguez y Marcelo (solo texto, sin caras)
S(K.e2, K.f1, (tl, d, tg) => {
  X.fillStyle = lin(X, [0, 0], [0, H], [[0, '#174f7a'], [1, '#3fb0e0']]); X.fillRect(0, 0, W, H);
  rayos(540, 1700, tg * 0.25, 'rgba(255,255,255,.07)', 'rgba(255,255,255,0)', 22); // (fondo ya pintado)
  // Jorgito mira su celular asombrado (abajo)
  X.save(); X.translate(540, 1900); X.scale(1.02 + tl * 0.02, 1.02 + tl * 0.02); X.translate(-540, -1900);
  jorgito(X, 520, 2150, 1.1, { phase: 1, walk: 0, look: 'wow', mouth: 'shout', armR: -1.4, armR2: -1.2, prop: (c) => celu(c, 0, 0, 1.0, 0.3, { play: true }) });
  X.restore();
  noti(540, 430, 1, 'James Rodríguez', 'SALUDO DE', tl - 0.1);
  noti(540, 670, 1, 'Marcelo', 'SALUDO DE', tl - d * 0.4);
  return {};
});
// F · REVELACIÓN: "Así nació Jorgito el Guayaco" — pose de héroe, franjas celeste y blanco, confeti
S(K.f1, K.g1, (tl, d, tg) => {
  rayos(540, 1100, tg * 0.5, CELESTE, '#ffffff', 16);
  semitono(0.4, 'rgba(10,60,100,.15)');
  const up = elastic(tl / 0.8);
  X.save(); X.translate(540, 1900); X.scale(0.9 + 0.12 * up, 0.9 + 0.12 * up); X.translate(-540, -1900);
  jorgito(X, 540, 1900, 1.08, { phase: 1, walk: 0, look: 'cam', mouth: 'grin', armL: -2.7, armR: -2.0, armR2: -0.8, prop: (c) => escoba(c, 0, 0, 1.0, 3.0), jump: Math.max(0, Math.sin(tl * 5)) * 30 * clamp(1 - tl / d) });
  X.restore();
  confeti(tg, clamp(tl / 0.3));
  const q = back((tl - 0.1) / 0.4);
  if (q > 0) { X.save(); X.translate(540, 330); X.rotate(-0.05 + Math.sin(tg * 3) * 0.02); X.scale(q, q);
    rr(X, -470, -190, 940, 330, 40); ink(X, '#0d2b45', 12);
    bigText(X, ['JORGITO', 'EL GUAYACO'], 0, -40, 140, { cols: ['#ffffff', CEL2], lh: 0.98 }); X.restore(); }
  return {};
});
// G1 · 2026: claqueta de Cholito Forever, luces de set
S(K.g1, K.g2, (tl, d, tg) => {
  X.fillStyle = lin(X, [0, 0], [0, H], [[0, '#1a1430'], [1, '#3a2a5e']]); X.fillRect(0, 0, W, H);
  // reflectores
  for (const [sx, ph] of [[120, 0], [960, 1.4]]) { X.save(); X.globalCompositeOperation = 'screen'; X.translate(sx, 0); X.rotate(Math.sin(tg * 1.2 + ph) * 0.35 + (sx < 540 ? -0.3 : 0.3));
    X.beginPath(); X.moveTo(-40, 0); X.lineTo(40, 0); X.lineTo(360, 1900); X.lineTo(-360, 1900); X.closePath(); X.fillStyle = lin(X, [0, 0], [0, 1900], [[0, 'rgba(255,240,190,.55)'], [1, 'rgba(255,240,190,0)']]); X.fill(); X.restore(); }
  // piso de set
  X.fillStyle = '#2a2040'; X.fillRect(0, 1500, W, H); X.strokeStyle = 'rgba(255,255,255,.15)'; X.lineWidth = 3; for (let k = -10; k < 20; k++) { X.beginPath(); X.moveTo(540, 1500); X.lineTo(540 + k * 160, H); X.stroke(); }
  jorgito(X, 700, 1760, 0.8, { phase: tg * 2, walk: 0, look: 'cam', mouth: 'grin', armR: -2.7 + Math.sin(tg * 10) * 0.3, armR2: -0.3 });
  // claqueta que se cierra
  const cl = ease((tl - 0.35) / 0.15);
  X.save(); X.translate(330, 720); X.rotate(-0.12 + Math.sin(tg * 2) * 0.03); X.scale(1.05, 1.05);
  rr(X, -280, 0, 560, 360, 16); ink(X, '#1e1e24', 9);
  X.fillStyle = '#fff'; X.font = '60px Anton'; X.textAlign = 'center'; X.fillText('CHOLITO', 0, 110); X.fillText('FOREVER', 0, 190);
  X.font = '82px Anton'; X.fillStyle = '#ffd23f'; X.fillText('2026', 0, 310);
  X.save(); X.translate(-280, 0); X.rotate(-0.55 * (1 - cl)); rr(X, 0, -80, 560, 80, 10); ink(X, '#1e1e24', 9);
  for (let k = 0; k < 6; k++) { X.beginPath(); X.moveTo(20 + k * 95, -80); X.lineTo(70 + k * 95, -80); X.lineTo(40 + k * 95, 0); X.lineTo(-10 + k * 95, 0); X.closePath(); X.fillStyle = '#fff'; X.fill(); }
  X.restore(); X.restore();
  return {};
});
// G2 · el reality La Casa 593: casa con letrero y reflectores
S(K.g2, K.h1, (tl, d, tg) => {
  const z = 1.12 - tl * 0.03;
  X.save(); X.translate(540, 1000); X.scale(z, z); X.translate(-540, -1000);
  X.fillStyle = lin(X, [0, 0], [0, H], [[0, '#0d1b3a'], [0.6, '#2c3f7a'], [1, '#4a5aa0']]); X.fillRect(0, 0, W, H);
  for (let k = 0; k < 40; k++) { const r = rng(k + 3); ell(X, r() * W, r() * 700, 3, 3); X.fillStyle = `rgba(255,255,255,${0.4 + 0.4 * Math.sin(tg * 3 + k)})`; X.fill(); }
  // casa moderna
  rr(X, 140, 820, 800, 640, 10); ink(X, '#f4efe4', 9);
  X.beginPath(); X.moveTo(100, 830); X.lineTo(540, 560); X.lineTo(980, 830); X.closePath(); ink(X, '#3a3a4a', 9);
  for (const [wx, wy] of [[200, 900], [700, 900], [200, 1130], [700, 1130]]) { rr(X, wx, wy, 180, 150, 8); ink(X, (Math.sin(tg * 4 + wx) > 0.2 ? '#ffd77a' : '#ffb24a'), 6); }
  rr(X, 450, 1180, 180, 280, 8); ink(X, '#6b3d22', 7);
  // letrero
  const q = back((tl - 0.1) / 0.35);
  X.save(); X.translate(540, 470); X.scale(q, q); rr(X, -330, -90, 660, 170, 26); ink(X, '#e2366b', 10); bigText(X, ['LA CASA 593'], 0, 36, 110, { fill: '#ffffff' }); X.restore();
  // piso y reflectores
  X.fillStyle = '#26304f'; X.fillRect(0, 1460, W, H);
  for (const [sx, ph] of [[60, 0], [1020, 2]]) { X.save(); X.globalCompositeOperation = 'screen'; X.translate(sx, 1900); X.rotate(Math.PI + Math.sin(tg * 1.4 + ph) * 0.5);
    X.beginPath(); X.moveTo(-30, 0); X.lineTo(30, 0); X.lineTo(260, 1900); X.lineTo(-260, 1900); X.closePath(); X.fillStyle = lin(X, [0, 0], [0, 1900], [[0, 'rgba(160,220,255,.5)'], [1, 'rgba(160,220,255,0)']]); X.fill(); X.restore(); }
  jorgito(X, 540, 1800, 0.6, { phase: tg * 6, walk: 0.3, look: 'cam', mouth: 'grin', armR: -2.6 + Math.sin(tg * 12) * 0.35, armR2: -0.2 });
  X.restore();
  return {};
});
// H · "De vender escobas a la fama": antes y después + la pregunta (deja libre la franja 700–900 para SÍ / NO)
S(K.h1, K.end, (tl, d, tg) => {
  const sp = ease(tl / 0.6);
  // mitad izquierda: barrio; mitad derecha: escenario
  X.save(); X.beginPath(); X.rect(0, 0, W / 2 + 6, H); X.clip();
  calle(200, 1.1, 960); X.fillStyle = 'rgba(255,200,120,.15)'; X.fillRect(0, 0, W, H);
  X.save(); X.translate(-200 * (1 - sp), 0); jorgito(X, 280, 1760, 0.62, { phase: tg * 6, walk: 0.5, look: 'side', mouth: 'smile', armR: -2.6, armR2: 0.4, prop: (c) => atado(c, 0, 0, 0.9, 2.0) }); X.restore();
  X.restore();
  X.save(); X.beginPath(); X.rect(W / 2 + 6, 0, W / 2, H); X.clip();
  rayos(810, 1300, tg * 0.4, CELESTE, '#ffffff', 14); confeti(tg, 0.8, 9);
  X.save(); X.translate(200 * (1 - sp), 0); jorgito(X, 800, 1760, 0.62, { phase: 1, walk: 0, look: 'cam', mouth: 'grin', armL: -2.6, armR: -2.6, prop: (c) => PJ.micro(c, 0, -10, 0.9, -0.4) }); X.restore();
  for (let k = 0; k < 5; k++) chispa(X, 810 + Math.cos(tg * 2 + k) * 220, 1000 + Math.sin(tg * 2.5 + k) * 120, 18, tg + k);
  X.restore();
  // divisor y flecha
  X.fillStyle = INK; X.fillRect(W / 2 - 4, 0, 14, H);
  const fq = back((tl - 0.3) / 0.35);
  if (fq > 0) { X.save(); X.translate(540, 1020); X.scale(fq, fq); X.beginPath(); X.moveTo(-90, -40); X.lineTo(20, -40); X.lineTo(20, -90); X.lineTo(110, 0); X.lineTo(20, 90); X.lineTo(20, 40); X.lineTo(-90, 40); X.closePath(); ink(X, '#ffd23f', 9); X.restore(); }
  // rótulos arriba (encima de la franja de SÍ / NO)
  const q1 = back((tl - 0.1) / 0.35), q2 = back((tl - 0.35) / 0.35);
  if (q1 > 0) { X.save(); X.translate(270, 300); X.scale(q1, q1); bigText(X, ['ESCOBAS'], 0, 30, 104, { fill: '#ffffff' }); X.restore(); }
  if (q2 > 0) { X.save(); X.translate(810, 300); X.scale(q2, q2); bigText(X, ['FAMA'], 0, 30, 120, { fill: '#ffd23f' }); X.restore(); }
  return {};
});
// placa final escrita (sin voz): invitación a seguir; el nombre de la serie va en SERIE
S(K.end, T.total, (tl, d, tg) => {
  X.fillStyle = lin(X, [0, 0], [0, H], [[0, '#0d2b45'], [0.6, '#1c6a9c'], [1, CELESTE]]); X.fillRect(0, 0, W, H);
  rayos(540, 900, tg * 0.3, 'rgba(255,255,255,.08)', 'rgba(255,255,255,0)', 16);
  confeti(tg, 0.6, 21);
  const e1 = back((tl - 0.15) / 0.4), e2 = back((tl - 0.45) / 0.4);
  X.save(); X.translate(540, 820); X.scale(e1, e1);
  if (SERIE) bigText(X, ['SIGUE A', SERIE], 0, 0, SERIE.length > 14 ? 96 : 120, { cols: ['#ffffff', '#ffd23f'] });
  else bigText(X, ['SÍGUENOS'], 0, 40, 150, { fill: '#ffd23f' });
  X.restore();
  X.save(); X.translate(540, 1100); X.scale(e2, e2); bigText(X, ['para más personajes', 'virales como este'], 0, 0, 80, { font: 'Serif', cols: ['#ffffff', '#ffffff'], stroke: 10 }); X.restore();
  // escoba que cruza abajo
  escoba(X, lerp(-200, 1300, tl / d), 1650, 0.9, 1.4 + Math.sin(tg * 6) * 0.1);
  return { placa: tl };
});

// ---------- composición de un cuadro ----------
function grade(warm) {
  if (warm > 0) { X.save(); X.globalCompositeOperation = 'overlay'; X.globalAlpha = 0.2 * warm; X.fillStyle = '#ffb04a'; X.fillRect(0, 0, W, H); X.restore(); }
  X.fillStyle = rad(X, 540, 960, 560, 1250, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(5,15,35,.45)']]); X.fillRect(0, 0, W, H);
}
function grano(f) { X.save(); X.globalCompositeOperation = 'overlay'; X.drawImage(GRAIN[f % 4], 0, 0, W, H); X.restore(); }
function flash(a, col = '#fff') { if (a <= 0) return; X.save(); X.globalAlpha = clamp(a); X.fillStyle = col; X.fillRect(0, 0, W, H); X.restore(); }
function shotAt(t) { for (let i = P.length - 1; i >= 0; i--) if (t >= P[i].a) return [i, P[i]]; return [0, P[0]]; }
const FUERTES = new Set([K.pal, K.f1]);
function frame(f) {
  const t = f / FPS;
  const [i, sh] = shotAt(t);
  X.fillStyle = '#0d2b45'; X.fillRect(0, 0, W, H);
  X.save();
  const since = t - sh.a, big = FUERTES.has(sh.a), dur = big ? 0.3 : 0.18, amp = big ? 26 : 12;
  const shk = since < dur && i > 0 ? (1 - since / dur) * amp : 0;
  X.translate(Math.sin(t * 90) * shk, Math.cos(t * 70) * shk);
  const r = sh.fn(t - sh.a, sh.b - sh.a, t) || {};
  X.restore();
  grade(r.warm || 0);
  // gancho escrito desde el cuadro 0
  if (t < K.b1 - 0.05) {
    const out = clamp((t - (K.b1 - 0.4)) / 0.3);
    X.save(); X.globalAlpha = 1 - out; X.translate(540, 360 + Math.sin(t * 4) * 6);
    const pop = 1 + 0.05 * Math.sin(t * 5); X.scale(pop, pop);
    bigText(X, ['UNA PALABRA', 'LO CAMBIÓ TODO'], 0, 0, 124, { cols: ['#ffffff', '#ffd23f'], lh: 1.04 }); X.restore();
  }
  const tr = t - sh.a; if (i > 0 && tr < (big ? 0.2 : 0.12)) flash((big ? 0.9 : 0.5) * (1 - tr / (big ? 0.2 : 0.12)));
  grano(f);
}

module.exports = { frame, X, cv, FPS };
if (require.main === module) {
  const a = process.argv;
  if (a[3] === '--frame') {
    for (let k = 4; k < a.length - 1; k += 1) { const s = parseFloat(a[k]); frame(Math.round(s * FPS)); fs.writeFileSync(`${a[a.length - 1]}-${s.toFixed(2)}.png`, cv.toBuffer('image/png')); }
  } else {
    const f0 = Math.round(parseFloat(a[3] || 0) * FPS), f1 = Math.round(parseFloat(a[4] || T.total) * FPS);
    for (let f = f0; f < f1; f++) { frame(f); const buf = X.getImageData(0, 0, W, H).data; process.stdout.write(Buffer.from(buf.buffer, buf.byteOffset, buf.byteLength)); }
  }
}
