// Ecuador Pecuador · El Tin Tin — librería de dibujo en caricatura (canvas 2D, contorno grueso, luz cálida)
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas');
const path = require('path');
const FONTS = process.env.FONTS || path.join(__dirname, '..', '..', 'guineo', 'fonts');
GlobalFonts.registerFromPath(path.join(FONTS, 'Anton.ttf'), 'Anton');
GlobalFonts.registerFromPath(path.join(FONTS, 'BigShoulders-Bold.ttf'), 'BigShoulders');
GlobalFonts.registerFromPath(path.join(FONTS, 'InstrumentSerif-Italic.ttf'), 'Serif');
GlobalFonts.registerFromPath(path.join(FONTS, 'InterDisplay-Black.otf'), 'InterBlack');

const W = 1080, H = 1920, INK = '#24142c';
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => (t = clamp(t), t * t * (3 - 2 * t));
const eOut = t => (t = clamp(t), 1 - Math.pow(1 - t, 3));
const eIn = t => (t = clamp(t), t * t * t);
const back = t => { t = clamp(t); const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const elastic = t => { t = clamp(t); if (t === 0 || t === 1) return t; return Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * (2 * Math.PI / 3)) + 1; };
function rng(seed) { let s = seed % 2147483647; if (s <= 0) s += 2147483646; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

function mkCanvas(w = W, h = H) { const c = createCanvas(w, h); return [c, c.getContext('2d')]; }

// trazo con relleno y contorno de caricatura
function ink(c, fill, lw = 8, stroke = INK) {
  if (fill) { c.fillStyle = fill; c.fill(); }
  if (lw) { c.lineWidth = lw; c.strokeStyle = stroke; c.lineJoin = 'round'; c.lineCap = 'round'; c.stroke(); }
}
function ell(c, x, y, rx, ry, rot = 0) { c.beginPath(); c.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot, 0, Math.PI * 2); }
function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
function lin(c, a, b, cols) { const g = c.createLinearGradient(...a, ...b); cols.forEach(([o, col]) => g.addColorStop(o, col)); return g; }
function rad(c, x, y, r0, r1, cols) { const g = c.createRadialGradient(x, y, r0, x, y, r1); cols.forEach(([o, col]) => g.addColorStop(o, col)); return g; }

// ---------- sombrero del Tin Tin (paja, copa alta, cinta roja) ----------
function hat(c, x, y, s, rot = 0, opts = {}) {
  c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s);
  const sq = opts.squash || 1; c.scale(1 / sq, sq);
  // sombra propia del ala
  // ala
  ell(c, 0, 0, 170, 46); ink(c, lin(c, [0, -46], [0, 46], [[0, '#f8d77a'], [0.6, '#d9a441'], [1, '#a8742a']]), 9);
  // tejido del ala
  c.save(); ell(c, 0, 0, 162, 40); c.clip(); c.strokeStyle = 'rgba(120,70,20,.35)'; c.lineWidth = 3;
  for (let a = 0; a < 24; a++) { const t = a / 24 * Math.PI * 2; c.beginPath(); c.moveTo(Math.cos(t) * 70, Math.sin(t) * 20 - 6); c.lineTo(Math.cos(t) * 170, Math.sin(t) * 46); c.stroke(); }
  c.restore();
  // copa
  c.beginPath(); c.moveTo(-78, -6); c.bezierCurveTo(-82, -90, -60, -150, 0, -156); c.bezierCurveTo(60, -150, 82, -90, 78, -6);
  c.bezierCurveTo(40, 12, -40, 12, -78, -6); ink(c, lin(c, [-80, 0], [80, 0], [[0, '#c48a34'], [0.35, '#f6d074'], [0.7, '#e4b04e'], [1, '#a8742a']]), 9);
  // abolladura
  c.beginPath(); c.moveTo(-30, -146); c.quadraticCurveTo(0, -118, 30, -146); c.lineWidth = 6; c.strokeStyle = 'rgba(90,50,10,.55)'; c.stroke();
  // cinta
  c.beginPath(); c.moveTo(-80, -40); c.bezierCurveTo(-40, -22, 40, -22, 80, -40); c.lineTo(79, -16); c.bezierCurveTo(40, 2, -40, 2, -79, -16); c.closePath();
  ink(c, '#d6372e', 6);
  // pluma traviesa
  c.save(); c.translate(56, -36); c.rotate(-0.9 + (opts.feather || 0)); c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(30, -70, 8, -130); c.quadraticCurveTo(-14, -70, 0, 0);
  ink(c, '#3fa34d', 5); c.restore();
  // brillo
  c.beginPath(); c.moveTo(-50, -110); c.quadraticCurveTo(-58, -60, -52, -30); c.lineWidth = 8; c.strokeStyle = 'rgba(255,250,220,.6)'; c.stroke();
  c.restore();
}

// ---------- duende Tin Tin ----------
// x,y = pies; s = escala (1 → ~300 px de alto con sombrero); o: {step, grin, look, stretch, arms, blink, laugh}
function duende(c, x, y, s, o = {}) {
  const st = o.step || 0, str = o.stretch || 1;
  c.save(); c.translate(x, y); c.scale(s * (o.flip ? -1 : 1), s);
  // sombra
  ell(c, 0, 4, 90, 16); c.fillStyle = 'rgba(20,10,30,.35)'; c.fill();
  const legL = 70 * str, bob = Math.abs(Math.sin(st)) * 10 * str;
  c.translate(0, -bob);
  // piernas elásticas
  for (const sgn of [-1, 1]) {
    const sw = Math.sin(st + (sgn > 0 ? Math.PI : 0)) * 26;
    c.beginPath(); c.moveTo(sgn * 16, -legL); c.bezierCurveTo(sgn * 30 + sw, -legL * 0.6, sgn * 4 - sw, -legL * 0.3, sgn * 14 + sw, 0);
    c.lineWidth = 15; c.strokeStyle = INK; c.lineCap = 'round'; c.stroke(); c.lineWidth = 8; c.strokeStyle = '#6b3d8f'; c.stroke();
    // zapato curvo
    c.save(); c.translate(sgn * 14 + sw, 0); c.beginPath(); c.moveTo(-14, 0); c.quadraticCurveTo(10, -22, 34, -10); c.quadraticCurveTo(46, -26, 40, -34);
    c.quadraticCurveTo(54, -10, 30, 6); c.quadraticCurveTo(0, 10, -14, 0); ink(c, '#8b2c2c', 6); c.restore();
  }
  // cuerpo (barriguita + chaleco)
  c.save(); c.translate(0, -legL - 46);
  ell(c, 0, 0, 52, 56); ink(c, lin(c, [-50, -50], [50, 50], [[0, '#f3c98f'], [1, '#c98f55']]), 8);
  c.beginPath(); c.moveTo(-50, -14); c.quadraticCurveTo(-56, 40, -20, 54); c.lineTo(-10, -50); c.quadraticCurveTo(-40, -46, -50, -14); ink(c, '#2f8f4e', 6);
  c.beginPath(); c.moveTo(50, -14); c.quadraticCurveTo(56, 40, 20, 54); c.lineTo(10, -50); c.quadraticCurveTo(40, -46, 50, -14); ink(c, '#2f8f4e', 6);
  // bufanda roja
  c.beginPath(); c.moveTo(-36, -50); c.quadraticCurveTo(0, -30, 36, -50); c.lineTo(32, -36); c.quadraticCurveTo(0, -16, -32, -36); c.closePath(); ink(c, '#d6372e', 5);
  // brazos
  const arm = o.arms || 0; // 0 relajados, 1 arriba (festejo), -1 en jarra
  for (const sgn of [-1, 1]) {
    const up = arm === 1 ? -1 : 0, wv = Math.sin(st * 1.3 + sgn) * 0.2;
    c.beginPath(); c.moveTo(sgn * 42, -20);
    if (arm === -1) { c.quadraticCurveTo(sgn * 80, -10, sgn * 54, 26); }
    else c.quadraticCurveTo(sgn * 70, -10 + up * 40, sgn * (66 + 10 * wv) , 30 + up * 100 + wv * 30);
    c.lineWidth = 13; c.strokeStyle = INK; c.stroke(); c.lineWidth = 7; c.strokeStyle = '#f0c088'; c.stroke();
  }
  c.restore();
  // cabeza
  c.save(); c.translate(0, -legL - 140 + (o.laugh ? Math.sin(o.laugh * 40) * 4 : 0));
  // orejas puntiagudas
  for (const sgn of [-1, 1]) { c.beginPath(); c.moveTo(sgn * 40, -6); c.quadraticCurveTo(sgn * 110, -40, sgn * 120, -70); c.quadraticCurveTo(sgn * 80, 10, sgn * 36, 20); ink(c, '#f0b97c', 7); }
  ell(c, 0, 0, 58, 54); ink(c, rad(c, -20, -20, 5, 70, [[0, '#ffd9a6'], [1, '#d89a5a']]), 8);
  // sombra del ala sobre la cara
  c.save(); ell(c, 0, 0, 58, 54); c.clip(); c.fillStyle = 'rgba(40,10,60,.45)'; c.fillRect(-70, -60, 140, 52); c.restore();
  // ojos brillantes bajo el ala
  const bl = o.blink ? 0.15 : 1;
  for (const sgn of [-1, 1]) {
    ell(c, sgn * 20 + (o.look || 0) * 4, -16, 11, 9 * bl); c.fillStyle = '#ffe766'; c.fill();
    c.shadowColor = '#fff27a'; c.shadowBlur = 18; ell(c, sgn * 20 + (o.look || 0) * 6, -16, 5, 5 * bl); c.fillStyle = '#1a0d1f'; c.fill(); c.shadowBlur = 0;
  }
  // nariz
  ell(c, 6, 8, 14, 11); ink(c, '#e88c62', 5);
  // sonrisa pícara
  const g = o.grin == null ? 1 : o.grin;
  c.beginPath(); c.moveTo(-34, 18); c.quadraticCurveTo(0, 18 + 34 * g, 36, 12); c.quadraticCurveTo(0, 24 + 10 * g, -34, 18); ink(c, '#7a1d2a', 5);
  if (g > 0.4) { c.beginPath(); c.moveTo(-24, 22); c.lineTo(24, 18); c.lineTo(20, 26); c.lineTo(-20, 28); c.closePath(); c.fillStyle = '#fffbe8'; c.fill(); }
  // mejillas
  ell(c, -38, 14, 10, 6); c.fillStyle = 'rgba(230,90,90,.45)'; c.fill(); ell(c, 40, 10, 10, 6); c.fill();
  c.restore();
  // sombrero enorme (casi le tapa los ojos)
  hat(c, 4, -legL - 206, 1.05, Math.sin(st) * 0.05 + (o.hatTilt || 0), { feather: Math.sin(st * 2) * 0.2 });
  c.restore();
}

// ---------- caminante grande y exagerado ----------
// x,y = pies; s escala (1 → ~880 px). o: {phase, look:'phone'|'down'|'front'|'dizzy'|'laugh'|'scared'|'calm', inside, sweat, flip, freeze, armsUp, spin}
function caminante(c, x, y, s, o = {}) {
  const ph = o.phase || 0, walk = o.walk == null ? 1 : o.walk;
  c.save(); c.translate(x, y); c.scale(s * (o.flip ? -1 : 1), s);
  ell(c, 0, 6, 190, 30); c.fillStyle = 'rgba(20,10,30,.33)'; c.fill();
  const bob = Math.abs(Math.cos(ph)) * 14 * walk;
  const lean = (o.lean || 0);
  // piernas
  const legs = [[1, '#2f4f86'], [-1, '#3b62a6']];
  for (const [sgn, col] of legs) {
    const a = Math.sin(ph + (sgn > 0 ? 0 : Math.PI)) * 0.45 * walk;
    c.save(); c.translate(sgn * 34, -330 + bob * 0.5); c.rotate(a);
    rr(c, -34, 0, 68, 300, 30); ink(c, col, 9);
    // bota grande
    c.save(); c.translate(0, 300); c.rotate(-a * 0.6);
    c.beginPath(); c.moveTo(-42, -40); c.lineTo(40, -40); c.quadraticCurveTo(46, -10, 96, -4); c.quadraticCurveTo(118, 10, 100, 30); c.lineTo(-48, 30); c.quadraticCurveTo(-56, -10, -42, -40);
    ink(c, lin(c, [0, -40], [0, 30], [[0, '#8a5530'], [1, '#5a3218']]), 9);
    rr(c, -50, 20, 160, 16, 6); ink(c, '#2a1810', 5);
    c.restore(); c.restore();
  }
  c.translate(0, bob);
  c.rotate(lean);
  // mochila (detrás)
  rr(c, -150, -660, 110, 250, 40); ink(c, lin(c, [-150, -660], [-40, -410], [[0, '#4fae5a'], [1, '#2c7a3a']]), 9);
  rr(c, -146, -560, 60, 90, 18); ink(c, '#3c9649', 6);
  // torso / camiseta
  const shirt = o.inside ? '#e98a7c' : '#e2483d';
  c.beginPath(); c.moveTo(-100, -640); c.quadraticCurveTo(-120, -440, -96, -330); c.lineTo(96, -330); c.quadraticCurveTo(122, -440, 100, -640); c.quadraticCurveTo(0, -690, -100, -640);
  ink(c, lin(c, [-110, -650], [110, -330], [[0, o.inside ? '#f3b2a4' : '#ff6b5c'], [1, shirt]]), 9);
  if (o.inside) { // costuras a la vista y etiqueta: la camiseta al revés
    c.setLineDash([12, 10]); c.strokeStyle = '#a3362c'; c.lineWidth = 4;
    c.beginPath(); c.moveTo(-92, -620); c.quadraticCurveTo(-108, -450, -86, -340); c.moveTo(92, -620); c.quadraticCurveTo(108, -450, 86, -340); c.stroke(); c.setLineDash([]);
    rr(c, -24, -640, 48, 34, 4); ink(c, '#fffbe8', 4); c.fillStyle = '#a3362c'; c.fillRect(-14, -630, 28, 5); c.fillRect(-14, -620, 20, 5);
  } else {
    // número/raya de la camiseta
    c.fillStyle = '#ffd23f'; c.fillRect(-100, -520, 200, 26); c.strokeStyle = INK; c.lineWidth = 5; c.strokeRect(-100, -520, 200, 26);
  }
  // correas mochila
  c.beginPath(); c.moveTo(-70, -640); c.quadraticCurveTo(-40, -540, -60, -430); c.lineWidth = 16; c.strokeStyle = INK; c.stroke(); c.lineWidth = 9; c.strokeStyle = '#2c7a3a'; c.stroke();
  // brazos
  const armA = o.armsUp ? -2.6 : (o.look === 'phone' ? -1.2 : Math.sin(ph + Math.PI) * 0.4 * walk);
  // brazo de atrás
  c.save(); c.translate(-80, -610); c.rotate(o.armsUp ? 2.5 : -Math.sin(ph) * 0.4 * walk + 0.1);
  rr(c, -26, 0, 52, 230, 26); ink(c, '#c98c5a', 8); rr(c, -30, -10, 60, 90, 26); ink(c, shirt, 8); c.restore();
  // brazo delantero (con celular)
  c.save(); c.translate(86, -610); c.rotate(o.look === 'phone' ? -1.15 : o.armsUp ? -2.5 : armA);
  rr(c, -26, 0, 52, 120, 26); ink(c, '#c98c5a', 8); rr(c, -30, -10, 60, 90, 26); ink(c, shirt, 8);
  c.translate(0, 120); c.rotate(o.look === 'phone' ? 1.7 : 0);
  rr(c, -24, 0, 48, 120, 24); ink(c, '#c98c5a', 8);
  ell(c, 0, 128, 30, 28); ink(c, '#d99a66', 7);
  if (o.phone !== false && !o.armsUp) {
    c.save(); c.translate(10, 120); c.rotate(-0.3); rr(c, -26, -50, 52, 96, 10); ink(c, '#222a3a', 6);
    rr(c, -19, -42, 38, 78, 6); c.fillStyle = o.look === 'phone' ? '#9fe3ff' : '#3a4a6a'; c.fill(); c.restore();
  }
  c.restore();
  // cuello y cabeza
  c.save(); c.translate(10, -690);
  rr(c, -30, -40, 60, 60, 20); ink(c, '#c98c5a', 7);
  const hy = -150, lk = o.look || 'front';
  c.translate(0, hy); c.rotate(o.headTilt || (lk === 'phone' ? 0.22 : lk === 'down' ? 0.3 : lk === 'dizzy' ? Math.sin(ph * 3) * 0.15 : 0));
  // oreja
  ell(c, -100, 10, 26, 34); ink(c, '#c98c5a', 7);
  // cabeza grande
  ell(c, 0, 0, 120, 128); ink(c, rad(c, -40, -50, 10, 160, [[0, '#e8ac78'], [1, '#b47442']]), 9);
  // pelo
  c.beginPath(); c.moveTo(-120, -10); c.quadraticCurveTo(-130, -120, -40, -140); c.lineTo(-20, -170); c.lineTo(10, -138); c.lineTo(40, -176); c.lineTo(60, -130);
  c.quadraticCurveTo(130, -110, 118, -40); c.quadraticCurveTo(60, -90, -10, -80); c.quadraticCurveTo(-80, -70, -120, -10); ink(c, '#2b1b1f', 8);
  // gorra hacia atrás
  c.beginPath(); c.moveTo(-118, -40); c.quadraticCurveTo(-110, -150, 10, -150); c.quadraticCurveTo(110, -150, 118, -50); c.quadraticCurveTo(0, -70, -118, -40); ink(c, '#1f6fc5', 8);
  c.beginPath(); c.moveTo(-110, -50); c.quadraticCurveTo(-180, -40, -190, -10); c.quadraticCurveTo(-150, -20, -112, -22); ink(c, '#17549a', 7);
  // ojos
  const eyeY = -8, ex = [8, 70];
  const pd = { phone: [10, 26], down: [8, 30], front: [6, 0], dizzy: [0, 0], laugh: [0, 0], scared: [0, 0], calm: [10, 4] }[lk] || [6, 0];
  for (const e of ex) {
    const big = lk === 'scared' ? 1.35 : 1;
    if (lk === 'laugh') { c.beginPath(); c.moveTo(e - 22, eyeY + 6); c.quadraticCurveTo(e, eyeY - 18, e + 22, eyeY + 6); c.lineWidth = 8; c.strokeStyle = INK; c.stroke(); continue; }
    ell(c, e, eyeY, 26 * big, 32 * big); ink(c, '#fffdf5', 6);
    if (lk === 'dizzy') { // espirales
      c.beginPath(); for (let k = 0; k < 40; k++) { const a = k * 0.5 + ph * 4, r = k * 0.6; c.lineTo(e + Math.cos(a) * r, eyeY + Math.sin(a) * r); } c.lineWidth = 4; c.strokeStyle = INK; c.stroke();
    } else { ell(c, e + pd[0], eyeY + pd[1] * 0.5, 11 * (lk === 'scared' ? 0.7 : 1), 13 * (lk === 'scared' ? 0.7 : 1)); c.fillStyle = INK; c.fill(); ell(c, e + pd[0] + 4, eyeY + pd[1] * 0.5 - 5, 4, 4); c.fillStyle = '#fff'; c.fill(); }
  }
  // cejas
  c.lineWidth = 9; c.strokeStyle = '#2b1b1f';
  const brow = lk === 'scared' ? -22 : lk === 'dizzy' ? 6 : lk === 'calm' ? 0 : -6;
  c.beginPath(); c.moveTo(-14, -50 + brow); c.lineTo(30, -56 + brow * 1.3); c.moveTo(50, -56 + brow * 1.3); c.lineTo(92, -48 + brow); c.stroke();
  // nariz grande
  c.beginPath(); c.moveTo(60, 0); c.quadraticCurveTo(150, 20, 130, 60); c.quadraticCurveTo(110, 80, 70, 56); ink(c, '#d18a52', 8);
  // boca
  if (lk === 'laugh') { c.beginPath(); c.moveTo(10, 66); c.quadraticCurveTo(60, 140, 112, 70); c.quadraticCurveTo(60, 84, 10, 66); ink(c, '#6e1622', 7); ell(c, 60, 100, 22, 12); c.fillStyle = '#e2577a'; c.fill(); }
  else if (lk === 'scared') { ell(c, 60, 92, 22, 28); ink(c, '#6e1622', 7); }
  else if (lk === 'dizzy') { c.beginPath(); c.moveTo(20, 88); for (let k = 0; k <= 8; k++) c.lineTo(20 + k * 11, 88 + (k % 2 ? 10 : -6)); c.lineWidth = 7; c.strokeStyle = INK; c.stroke(); }
  else if (lk === 'calm') { c.beginPath(); c.moveTo(24, 80); c.quadraticCurveTo(64, 108, 106, 78); c.lineWidth = 8; c.strokeStyle = INK; c.stroke(); }
  else { c.beginPath(); c.moveTo(34, 86); c.quadraticCurveTo(64, 94, 96, 84); c.lineWidth = 8; c.strokeStyle = INK; c.stroke(); }
  // gotas de sudor
  if (o.sweat) {
    const sw = o.sweat;
    for (let k = 0; k < 3; k++) {
      const tt = (sw + k * 0.33) % 1, gx = -60 + k * 70 + tt * (k - 1) * 120, gy = -150 - Math.sin(tt * Math.PI) * 90 + tt * 120;
      c.save(); c.translate(gx, gy); c.globalAlpha = 1 - tt * 0.6; c.beginPath(); c.moveTo(0, -24); c.quadraticCurveTo(18, 4, 0, 14); c.quadraticCurveTo(-18, 4, 0, -24);
      ink(c, '#8fd8ff', 5); c.restore();
    }
  }
  c.restore();
  c.restore();
}

// ---------- árbol de mango con cara burlona ----------
function mango(c, x, y, s, o = {}) {
  c.save(); c.translate(x, y); c.scale(s, s);
  ell(c, 0, 8, 260, 40); c.fillStyle = 'rgba(20,10,30,.35)'; c.fill();
  // tronco
  c.beginPath(); c.moveTo(-90, 0); c.quadraticCurveTo(-60, -200, -80, -420); c.lineTo(80, -420); c.quadraticCurveTo(56, -200, 100, 0); c.quadraticCurveTo(0, 20, -90, 0);
  ink(c, lin(c, [-90, 0], [100, 0], [[0, '#5a3420'], [0.5, '#8a5a36'], [1, '#4a2a18']]), 10);
  // raíces
  for (const sgn of [-1, 1]) { c.beginPath(); c.moveTo(sgn * 70, -40); c.quadraticCurveTo(sgn * 140, -10, sgn * 170, 8); c.quadraticCurveTo(sgn * 100, 6, sgn * 60, 0); ink(c, '#6b4128', 8); }
  // cara burlona en el tronco
  if (o.face) {
    const m = o.face;
    ell(c, -30, -250, 20, 24 * (o.blink ? 0.2 : 1)); ink(c, '#fff4d6', 6); ell(c, 34, -250, 20, 24 * (o.blink ? 0.2 : 1)); ink(c, '#fff4d6', 6);
    ell(c, -24 + (o.eye || 0) * 6, -246, 8, 9); c.fillStyle = INK; c.fill(); ell(c, 40 + (o.eye || 0) * 6, -246, 8, 9); c.fill();
    c.beginPath(); c.moveTo(-50, -190); c.quadraticCurveTo(0, -150 - 20 * m, 56, -194); c.quadraticCurveTo(0, -170, -50, -190); ink(c, '#3a1414', 6);
    // lengua burlona
    c.beginPath(); c.moveTo(-6, -176); c.quadraticCurveTo(4, -140 - 10 * Math.sin(m * 9), 24, -176); ink(c, '#e2577a', 5);
  }
  // copa (masas de hojas con luz cálida)
  const blobs = [[-170, -480, 150], [160, -500, 160], [0, -600, 190], [-120, -660, 150], [140, -690, 150], [0, -780, 150], [-250, -580, 110], [260, -600, 110]];
  const sway = o.sway || 0;
  for (const [bx, by, br] of blobs) { ell(c, bx + sway * (1 + by / -800) * 10, by, br, br * 0.86); ink(c, '#1f5e34', 10); }
  for (const [bx, by, br] of blobs) { ell(c, bx + sway * 10 - br * 0.18, by - br * 0.2, br * 0.7, br * 0.55); c.fillStyle = '#2f8a46'; c.fill(); ell(c, bx - br * 0.35, by - br * 0.38, br * 0.32, br * 0.22); c.fillStyle = 'rgba(190,230,110,.55)'; c.fill(); }
  // mangos
  const ms = [[-160, -420], [120, -440], [40, -520], [-60, -560], [200, -560], [-220, -520], [90, -640]];
  for (const [mx, my] of ms) { c.save(); c.translate(mx, my + Math.sin(sway * 3 + mx) * 4); c.rotate(0.3); ell(c, 0, 0, 22, 30); ink(c, lin(c, [-20, -30], [20, 30], [[0, '#ffd23f'], [0.6, '#ff8a2a'], [1, '#d6372e']]), 5); c.restore(); }
  c.restore();
}

// ---------- letrero de madera ----------
function letrero(c, x, y, s, ang, label) {
  c.save(); c.translate(x, y); c.scale(s, s);
  ell(c, 0, 6, 60, 14); c.fillStyle = 'rgba(20,10,30,.35)'; c.fill();
  rr(c, -16, -360, 32, 360, 8); ink(c, '#7a4a28', 8);
  c.save(); c.translate(0, -320); c.rotate(ang);
  c.beginPath(); c.moveTo(-40, -46); c.lineTo(190, -46); c.lineTo(250, 0); c.lineTo(190, 46); c.lineTo(-40, 46); c.closePath();
  ink(c, lin(c, [0, -46], [0, 46], [[0, '#d9a05e'], [1, '#a5693a']]), 8);
  c.strokeStyle = 'rgba(90,50,20,.45)'; c.lineWidth = 3; for (let k = -30; k <= 30; k += 18) { c.beginPath(); c.moveTo(-34, k); c.lineTo(200, k + 4); c.stroke(); }
  c.fillStyle = INK; c.font = '64px Anton'; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.save(); if (Math.cos(ang) < 0) { c.translate(105, 0); c.scale(-1, -1); c.translate(-105, 0); } c.fillText(label, 100, 4); c.restore();
  ell(c, 0, 0, 10, 10); ink(c, '#555', 4);
  c.restore(); c.restore();
}

// ---------- casita a lo lejos ----------
function casita(c, x, y, s) {
  c.save(); c.translate(x, y); c.scale(s, s);
  rr(c, -110, -150, 220, 150, 6); ink(c, '#f2e2c4', 7);
  c.beginPath(); c.moveTo(-140, -140); c.lineTo(0, -250); c.lineTo(140, -140); c.closePath(); ink(c, '#b5452f', 7);
  rr(c, -24, -90, 48, 90, 6); ink(c, '#6b3d22', 5);
  rr(c, 46, -110, 44, 40, 4); ink(c, '#ffd77a', 5);
  c.restore();
}

// ---------- humo "puf" ----------
function puf(c, x, y, s, t, col = '#f6ecff') {
  if (t <= 0 || t >= 1) return;
  const r = rng(Math.floor(x + y));
  c.save(); c.translate(x, y); c.scale(s, s); c.globalAlpha = 0.75 * (1 - eIn(t));
  for (let k = 0; k < 9; k++) { const a = k / 9 * Math.PI * 2 + r(), d = 30 + eOut(t) * 150, rr_ = (38 + r() * 30) * (1 - t * 0.5);
    ell(c, Math.cos(a) * d, Math.sin(a) * d * 0.7 - t * 40, rr_, rr_); ink(c, col, 7, 'rgba(60,30,90,.6)'); }
  ell(c, 0, -t * 30, 70 * (1 - t * 0.8), 60 * (1 - t * 0.8)); ink(c, col, 7, 'rgba(60,30,90,.6)');
  c.restore();
}
// destellos
function chispa(c, x, y, r, rot = 0, col = '#fff6a8') {
  c.save(); c.translate(x, y); c.rotate(rot); c.beginPath();
  for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, rr_ = k % 2 ? r * 0.3 : r; c.lineTo(Math.cos(a) * rr_, Math.sin(a) * rr_); }
  c.closePath(); c.fillStyle = col; c.shadowColor = col; c.shadowBlur = 20; c.fill(); c.shadowBlur = 0; c.restore();
}

// texto grande con contorno (gancho, carteles)
function bigText(c, lines, x, y, size, o = {}) {
  c.save(); c.font = `${size}px ${o.font || 'Anton'}`; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
  lines.forEach((ln, i) => {
    const yy = y + i * size * (o.lh || 1.02);
    c.lineJoin = 'round'; c.lineWidth = o.stroke || size * 0.16; c.strokeStyle = o.strokeCol || INK; c.strokeText(ln, x, yy);
    c.fillStyle = (o.cols && o.cols[i]) || o.fill || '#ffd23f'; c.fillText(ln, x, yy);
  });
  c.restore();
}

module.exports = { W, H, INK, clamp, lerp, ease, eOut, eIn, back, elastic, rng, mkCanvas, ink, ell, rr, lin, rad, hat, duende, caminante, mango, letrero, casita, puf, chispa, bigText };
