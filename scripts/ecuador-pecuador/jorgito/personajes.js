// Personajes virales · Jorgito el Guayaco — personajes y escenografía del suburbio (canvas 2D, contorno grueso)
// Caricatura amable: sin burlas al físico de nadie; Jorgito con camiseta celeste y blanca de Guayaquil.
const L = require('./lib');
const { INK, W, H, clamp, lerp, rng, mkCanvas, ink, ell, rr, lin, rad, bigText } = L;

const PIEL = '#c98c5a', PIEL2 = '#a8703f';

// escoba de paja (x,y = mano; ang = inclinación)
function escoba(c, x, y, s, ang) {
  c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s);
  rr(c, -9, -260, 18, 420, 8); ink(c, lin(c, [-9, 0], [9, 0], [[0, '#c98b4a'], [1, '#8a5528']]), 6);
  c.beginPath(); c.moveTo(-26, 150); c.lineTo(26, 150); c.lineTo(70, 330); c.quadraticCurveTo(0, 350, -70, 330); c.closePath();
  ink(c, lin(c, [0, 150], [0, 340], [[0, '#f2cf6a'], [1, '#c99a32']]), 7);
  c.strokeStyle = 'rgba(120,80,20,.55)'; c.lineWidth = 3;
  for (let k = -5; k <= 5; k++) { c.beginPath(); c.moveTo(k * 4, 160); c.lineTo(k * 12, 330); c.stroke(); }
  rr(c, -30, 150, 60, 22, 6); ink(c, '#d6372e', 5);
  c.restore();
}
// atado de escobas al hombro
function atado(c, x, y, s, ang) { for (let k = 0; k < 4; k++) escoba(c, x + k * 8, y - k * 6, s, ang + (k - 1.5) * 0.07); }

// micrófono de entrevista con cubo
function micro(c, x, y, s, ang = 0) {
  c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s);
  rr(c, -12, 0, 24, 140, 10); ink(c, '#2a2a33', 6);
  rr(c, -34, -10, 68, 56, 8); ink(c, '#d6372e', 6); c.fillStyle = '#fff'; c.font = '30px Anton'; c.textAlign = 'center'; c.fillText('TV', 0, 30);
  ell(c, 0, -40, 32, 36); ink(c, rad(c, -8, -50, 2, 40, [[0, '#7a7a88'], [1, '#2a2a33']]), 6);
  c.restore();
}

// celular (vertical) con pantalla que brilla y opcional "play"
function celu(c, x, y, s, ang = 0, o = {}) {
  c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s);
  rr(c, -50, -90, 100, 180, 16); ink(c, '#1e2230', 7);
  rr(c, -40, -76, 80, 150, 8); c.fillStyle = o.screen || lin(c, [0, -76], [0, 74], [[0, '#9fe3ff'], [1, '#5bc2e7']]); c.fill();
  if (o.play) { c.beginPath(); c.moveTo(-14, -22); c.lineTo(22, 0); c.lineTo(-14, 22); c.closePath(); c.fillStyle = '#fff'; c.fill(); }
  if (o.heart) { corazon(c, 0, 40, 0.35, '#e2366b'); }
  c.restore();
}
function corazon(c, x, y, s, col = '#e2366b') {
  c.save(); c.translate(x, y); c.scale(s, s);
  c.beginPath(); c.moveTo(0, 30); c.bezierCurveTo(-70, -20, -40, -70, 0, -36); c.bezierCurveTo(40, -70, 70, -20, 0, 30); ink(c, col, 6);
  c.restore();
}
function moneda(c, x, y, s, spin = 0) {
  c.save(); c.translate(x, y); c.scale(s * Math.max(0.15, Math.abs(Math.cos(spin))), s);
  ell(c, 0, 0, 40, 40); ink(c, lin(c, [0, -40], [0, 40], [[0, '#fff1a0'], [1, '#e0a92a']]), 6);
  c.fillStyle = '#b77a12'; c.font = '44px Anton'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('$', 0, 3);
  c.restore();
}

// ---------- persona (Jorgito, el youtuber y la gente) ----------
// x,y = pies; s = escala (1 → ~1050 px); o: {phase, walk, look, mouth, shirt, shirt2, stripe, cap, capCol, hair, flip, armL, armR, prop, propAng}
function persona(c, x, y, s, o = {}) {
  const ph = o.phase || 0, walk = o.walk == null ? 1 : o.walk;
  c.save(); c.translate(x, y); c.scale(s * (o.flip ? -1 : 1), s);
  ell(c, 0, 6, 170, 28); c.fillStyle = 'rgba(10,20,40,.33)'; c.fill();
  const bob = Math.abs(Math.cos(ph)) * 14 * walk + (o.jump || 0);
  c.translate(0, -(o.jump || 0));
  // piernas (jean) y zapatillas
  for (const [sgn, col] of [[1, '#2c4f7c'], [-1, '#386196']]) {
    const a = Math.sin(ph + (sgn > 0 ? 0 : Math.PI)) * 0.45 * walk;
    c.save(); c.translate(sgn * 32, -330 + bob * 0.5); c.rotate(a);
    rr(c, -32, 0, 64, 300, 28); ink(c, col, 9);
    c.save(); c.translate(0, 300); c.rotate(-a * 0.6);
    c.beginPath(); c.moveTo(-40, -34); c.lineTo(38, -34); c.quadraticCurveTo(50, -8, 92, -2); c.quadraticCurveTo(112, 12, 96, 28); c.lineTo(-46, 28); c.quadraticCurveTo(-54, -8, -40, -34);
    ink(c, o.shoe || '#f4f4f4', 8); rr(c, -48, 18, 150, 14, 6); ink(c, '#d6372e', 4);
    c.restore(); c.restore();
  }
  c.translate(0, bob); c.rotate(o.lean || 0);
  // torso / camiseta
  const sh = o.shirt || '#5bc2e7', sh2 = o.shirt2 || '#8fd8f5';
  c.beginPath(); c.moveTo(-100, -640); c.quadraticCurveTo(-118, -440, -94, -330); c.lineTo(94, -330); c.quadraticCurveTo(120, -440, 100, -640); c.quadraticCurveTo(0, -690, -100, -640);
  ink(c, lin(c, [-110, -650], [110, -330], [[0, sh2], [1, sh]]), 9);
  if (o.stripe) { // franja blanca horizontal (Guayaquil: celeste y blanco)
    c.save(); c.beginPath(); c.moveTo(-100, -640); c.quadraticCurveTo(-118, -440, -94, -330); c.lineTo(94, -330); c.quadraticCurveTo(120, -440, 100, -640); c.quadraticCurveTo(0, -690, -100, -640); c.clip();
    c.fillStyle = o.stripe; c.fillRect(-130, -545, 260, 70); c.fillStyle = sh; c.fillRect(-130, -520, 260, 20); c.restore();
  }
  if (o.logo) { rr(c, -46, -480, 92, 64, 18); ink(c, o.logo, 5); c.beginPath(); c.moveTo(-12, -466); c.lineTo(18, -448); c.lineTo(-12, -430); c.closePath(); c.fillStyle = '#fff'; c.fill(); }
  // brazos: armL (atrás) y armR (adelante) en radianes; mano adelante puede llevar prop
  const swing = Math.sin(ph + Math.PI) * 0.4 * walk;
  const brazo = (sx, ang, ang2, front) => {
    c.save(); c.translate(sx, -610); c.rotate(ang);
    rr(c, -25, 0, 50, 130, 25); ink(c, PIEL, 8); rr(c, -30, -10, 60, 90, 26); ink(c, sh, 8);
    c.translate(0, 125); c.rotate(ang2 || 0);
    rr(c, -23, 0, 46, 115, 23); ink(c, PIEL, 8);
    ell(c, 0, 122, 30, 28); ink(c, '#d99a66', 7);
    if (front && o.prop) { c.save(); c.translate(0, 122); c.rotate(o.propAng || 0); o.prop(c); c.restore(); }
    if (front && o.palm) { ell(c, 0, 140, 38, 18); ink(c, '#e2ab78', 6); }
    c.restore();
  };
  brazo(-82, o.armL != null ? o.armL : -swing + 0.1, o.armL2 || 0, false);
  // cuello y cabeza
  c.save(); c.translate(8, -690);
  rr(c, -28, -40, 56, 60, 20); ink(c, PIEL, 7);
  const lk = o.look || 'front';
  c.translate(0, -150); c.rotate(o.headTilt || 0);
  ell(c, -100, 10, 26, 34); ink(c, PIEL, 7);
  ell(c, 0, 0, 118, 126); ink(c, rad(c, -40, -50, 10, 160, [[0, '#e2a672'], [1, PIEL2]]), 9);
  // pelo corto
  c.beginPath(); c.moveTo(-118, -6); c.quadraticCurveTo(-128, -118, -30, -134); c.quadraticCurveTo(70, -150, 116, -50); c.quadraticCurveTo(60, -86, -10, -78); c.quadraticCurveTo(-80, -66, -118, -6);
  ink(c, o.hair || '#1d1418', 8);
  if (o.cap) { // gorra con visera adelante (de perfil, a la derecha)
    c.beginPath(); c.moveTo(-116, -40); c.quadraticCurveTo(-108, -152, 10, -152); c.quadraticCurveTo(110, -150, 118, -48); c.quadraticCurveTo(0, -70, -116, -40); ink(c, o.capCol || '#ffffff', 8);
    c.beginPath(); c.moveTo(100, -52); c.quadraticCurveTo(190, -50, 210, -26); c.quadraticCurveTo(160, -24, 110, -30); ink(c, o.capVis || o.capCol || '#ffffff', 7);
    if (o.capMark) { c.fillStyle = o.capMark; ell(c, 20, -110, 22, 18); c.fill(); }
  }
  // ojos
  const eyeY = -8, ex = [8, 70];
  const pd = { front: [6, 0], cam: [-2, 4], up: [6, -14], side: [14, 2], sly: [12, 4], wow: [0, 0], laugh: [0, 0] }[lk] || [6, 0];
  for (const e of ex) {
    if (lk === 'laugh' || o.blink) { c.beginPath(); c.moveTo(e - 22, eyeY + 6); c.quadraticCurveTo(e, eyeY - 16, e + 22, eyeY + 6); c.lineWidth = 8; c.strokeStyle = INK; c.stroke(); continue; }
    const big = lk === 'wow' ? 1.3 : 1, sq = lk === 'sly' ? 0.55 : 1;
    ell(c, e, eyeY, 25 * big, 30 * big * sq); ink(c, '#fffdf5', 6);
    ell(c, e + pd[0], eyeY + pd[1] * 0.5, 11, 12 * sq); c.fillStyle = INK; c.fill();
    ell(c, e + pd[0] + 4, eyeY + pd[1] * 0.5 - 5, 4, 4 * sq); c.fillStyle = '#fff'; c.fill();
    if (lk === 'sly') { c.beginPath(); c.moveTo(e - 28, eyeY - 12); c.lineTo(e + 28, eyeY - 16); c.lineWidth = 8; c.strokeStyle = PIEL2; c.stroke(); }
  }
  c.lineWidth = 9; c.strokeStyle = '#1d1418';
  const brow = lk === 'wow' ? -20 : lk === 'sly' ? 4 : -4;
  c.beginPath(); c.moveTo(-14, -50 + brow); c.lineTo(30, -56 + brow * 1.3); c.moveTo(50, -58 + brow * (lk === 'sly' ? -1.5 : 1.3)); c.lineTo(92, -50 + brow); c.stroke();
  // nariz
  c.beginPath(); c.moveTo(58, 2); c.quadraticCurveTo(120, 18, 108, 50); c.quadraticCurveTo(92, 66, 64, 50); ink(c, '#cf8a54', 7);
  // boca: smile, grin, open, talk (abre y cierra con mouthOpen 0..1)
  const m = o.mouth || 'smile';
  if (m === 'grin' || m === 'laugh') { c.beginPath(); c.moveTo(4, 66); c.quadraticCurveTo(58, 146, 112, 68); c.quadraticCurveTo(58, 84, 4, 66); ink(c, '#6e1622', 7); c.beginPath(); c.moveTo(14, 72); c.quadraticCurveTo(58, 86, 104, 74); c.lineTo(100, 86); c.quadraticCurveTo(58, 98, 18, 84); c.closePath(); c.fillStyle = '#fff'; c.fill(); }
  else if (m === 'shout') { ell(c, 58, 96, 44, 46); ink(c, '#6e1622', 7); ell(c, 58, 120, 26, 14); c.fillStyle = '#e2577a'; c.fill(); }
  else if (m === 'talk') { const op = o.mouthOpen == null ? 0.5 : o.mouthOpen; ell(c, 60, 86, 30, 6 + 22 * op); ink(c, '#6e1622', 6); }
  else if (m === 'smirk') { c.beginPath(); c.moveTo(28, 86); c.quadraticCurveTo(70, 100, 108, 70); c.lineWidth = 8; c.strokeStyle = INK; c.stroke(); }
  else { c.beginPath(); c.moveTo(22, 78); c.quadraticCurveTo(62, 108, 104, 76); c.lineWidth = 8; c.strokeStyle = INK; c.stroke(); }
  c.restore();
  brazo(84, o.armR != null ? o.armR : swing, o.armR2 || 0, true);
  c.restore();
}

// Jorgito: camiseta celeste con franja blanca, gorra blanca con visera celeste
function jorgito(c, x, y, s, o = {}) {
  persona(c, x, y, s, Object.assign({ shirt: '#3fb0e0', shirt2: '#8fd8f5', stripe: '#ffffff', cap: true, capCol: '#ffffff', capVis: '#3fb0e0', capMark: '#3fb0e0', mouth: 'smile' }, o));
}
// el youtuber: camiseta negra, gorra roja
function youtuber(c, x, y, s, o = {}) {
  persona(c, x, y, s, Object.assign({ shirt: '#22222c', shirt2: '#3a3a48', cap: true, capCol: '#d6372e', capVis: '#a8261f', hair: '#3a2418', logo: '#d6372e', prop: (cc) => micro(cc, 0, -10, 0.9, -0.4) }, o));
}
// gente sencilla (silueta con celular arriba)
function vecino(c, x, y, s, col, o = {}) {
  c.save(); c.translate(x, y); c.scale(s * (o.flip ? -1 : 1), s);
  rr(c, -70, -380, 140, 380, 60); ink(c, col, 8);
  ell(c, 0, -460, 82, 88); ink(c, o.skin || '#b97e4e', 8);
  c.beginPath(); c.moveTo(-82, -470); c.quadraticCurveTo(-70, -560, 0, -556); c.quadraticCurveTo(70, -560, 82, -480); c.quadraticCurveTo(0, -510, -82, -470); ink(c, o.hair || '#1d1418', 7);
  ell(c, 20, -470, 10, 12); c.fillStyle = INK; c.fill(); ell(c, 50, -470, 10, 12); c.fill();
  c.beginPath(); c.moveTo(14, -420); c.quadraticCurveTo(36, -400, 60, -422); c.lineWidth = 6; c.strokeStyle = INK; c.stroke();
  c.save(); c.translate(60, -330); c.rotate(-2.2 + (o.arm || 0)); rr(c, -22, 0, 44, 200, 22); ink(c, col, 7); c.translate(0, 200); celu(c, 0, 40, 0.7, 2.2, { screen: o.flashOn ? '#ffffff' : null }); c.restore();
  c.restore();
}

// ---------- suburbio guayaquileño ----------
const PAL = ['#f2c14e', '#e2483d', '#3fb0e0', '#7cc36b', '#f08a4b', '#c47ad6', '#f4e3c1', '#5bc2e7'];
function casaBarrio(c, x, y, w, h, col, r, o = {}) {
  // bloque de una o dos plantas, techo de zinc, ventana con reja, puerta
  rr(c, x, y - h, w, h, 4); ink(c, col, 7);
  c.fillStyle = 'rgba(0,0,0,.08)'; c.fillRect(x + w * 0.7, y - h, w * 0.3, h);
  // techo de zinc
  c.beginPath(); c.moveTo(x - 16, y - h); c.lineTo(x + w + 16, y - h - 18); c.lineTo(x + w + 16, y - h - 40); c.lineTo(x - 16, y - h - 22); c.closePath(); ink(c, '#9aa3ad', 6);
  c.strokeStyle = 'rgba(60,70,80,.5)'; c.lineWidth = 3; for (let k = x; k < x + w; k += 18) { c.beginPath(); c.moveTo(k, y - h - 22 - (k - x) * 18 / w); c.lineTo(k, y - h - (k - x) * 18 / w); c.stroke(); }
  // ventanas con reja
  const nv = Math.max(1, Math.floor(w / 130));
  for (let k = 0; k < nv; k++) {
    const wx = x + 24 + k * (w - 48) / nv, wy = y - h + 40;
    rr(c, wx, wy, 70, 70, 4); ink(c, o.night ? '#ffd77a' : '#2b3e55', 5);
    c.strokeStyle = INK; c.lineWidth = 4; for (let j = 1; j < 4; j++) { c.beginPath(); c.moveTo(wx + j * 17.5, wy); c.lineTo(wx + j * 17.5, wy + 70); c.stroke(); }
  }
  if (h > 200) { rr(c, x + w / 2 - 34, y - 150, 68, 150, 4); ink(c, '#6b3d22', 5); }
  if (r() < 0.5) { c.fillStyle = 'rgba(255,255,255,.75)'; c.font = '30px Anton'; c.textAlign = 'left'; c.fillText(['SE VENDE', 'TIENDA', 'BAZAR', 'BARRIO'][Math.floor(r() * 4)], x + 12, y - 14); }
}
function calleBarrio(seed, wid = 2600, hz = 1180) {
  const [cv, x] = mkCanvas(wid, 1920); const r = rng(seed);
  // cielo de la tarde guayaca
  x.fillStyle = lin(x, [0, 0], [0, hz], [[0, '#3aa7e0'], [0.6, '#9bd8f2'], [1, '#ffe2a8']]); x.fillRect(0, 0, wid, 1920);
  // cerro Santa Ana al fondo con casitas y faro
  x.beginPath(); x.moveTo(wid * 0.35, hz - 120); x.quadraticCurveTo(wid * 0.5, hz - 520, wid * 0.62, hz - 560); x.quadraticCurveTo(wid * 0.72, hz - 500, wid * 0.85, hz - 120); x.closePath(); x.fillStyle = '#7fae8e'; x.fill();
  for (let k = 0; k < 60; k++) { const px = wid * 0.38 + r() * wid * 0.45, py = hz - 140 - r() * 380; const top = hz - 120 - (1 - Math.abs((px - wid * 0.62) / (wid * 0.26))) * 420; if (py < top) continue; x.fillStyle = PAL[Math.floor(r() * PAL.length)]; x.fillRect(px, py, 22, 18); }
  x.save(); x.translate(wid * 0.62, hz - 560); rr(x, -14, -90, 28, 90, 4); ink(x, '#ffffff', 4); x.fillStyle = '#3fb0e0'; x.fillRect(-14, -60, 28, 16); x.restore();
  // casas
  let px = -40; while (px < wid) { const w = 170 + r() * 160, h = 220 + r() * 260; casaBarrio(x, px, hz + 120, w, h, PAL[Math.floor(r() * PAL.length)], r); px += w + 6; }
  // postes y cables
  for (let k = 0; k < wid; k += 420) { rr(x, k + 60, hz - 420, 18, 560, 4); ink(x, '#7a7d82', 5); }
  x.strokeStyle = '#2a2a33'; x.lineWidth = 4;
  for (let j = 0; j < 3; j++) { x.beginPath(); for (let k = 0; k < wid; k += 420) { x.moveTo(k + 69, hz - 400 + j * 22); x.quadraticCurveTo(k + 279, hz - 330 + j * 22, k + 489, hz - 400 + j * 22); } x.stroke(); }
  // vereda y calle
  x.fillStyle = '#c9c2b4'; x.fillRect(0, hz + 120, wid, 60); x.strokeStyle = INK; x.lineWidth = 6; x.beginPath(); x.moveTo(0, hz + 120); x.lineTo(wid, hz + 120); x.stroke();
  x.fillStyle = lin(x, [0, hz + 180], [0, 1920], [[0, '#8a8a8a'], [1, '#5f5f63']]); x.fillRect(0, hz + 180, wid, 1920);
  for (let k = 0; k < wid; k += 220) { x.fillStyle = '#f2e6b8'; x.fillRect(k, hz + 520, 120, 16); }
  for (let k = 0; k < 120; k++) { ell(x, r() * wid, hz + 200 + r() * 700, 6 + r() * 10, 3 + r() * 4); x.fillStyle = 'rgba(40,40,40,.25)'; x.fill(); }
  return cv;
}

// banderines celeste y blanco cruzando la calle
function banderines(c, y, off, n = 14, w = W) {
  c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.moveTo(-40, y); c.quadraticCurveTo(w / 2, y + 90, w + 40, y); c.stroke();
  for (let k = 0; k < n; k++) {
    const t = (k + 0.5) / n, px = lerp(-40, w + 40, t), py = y + 90 * 4 * t * (1 - t) * 0.5 * 2 * 0.5 + Math.sin(off + k) * 3;
    c.beginPath(); c.moveTo(px - 26, py); c.lineTo(px + 26, py); c.lineTo(px, py + 56); c.closePath(); ink(c, k % 2 ? '#ffffff' : '#3fb0e0', 4);
  }
}

module.exports = { escoba, atado, micro, celu, corazon, moneda, persona, jorgito, youtuber, vecino, calleBarrio, casaBarrio, banderines, PAL };
