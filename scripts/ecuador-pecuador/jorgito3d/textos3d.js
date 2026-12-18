// Capa de textos del corto 3D de Jorgito (fondo transparente, 1080x1920, 30 fps): gancho, ¡CHÚPALO!, VIRAL, saludos,
// Quito 2025, la cita "cosa del pasado", Cholito Forever / La Casa 593, contador de seguidores, destellos y placa final.
// Los subtítulos, el SÍ/NO y el botón van aparte en la capa de Remotion. Ninguno se cruza: estos textos van arriba (y < 760).
// Uso: node textos3d.js tiempos.json | ffmpeg -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - ...
// Marca: SERIE (variable de entorno); vacía = placa "SÍGUENOS" sin nombre.
const fs = require('fs');
const path = require('path');
const L = require(path.join(__dirname, '..', 'jorgito', 'lib.js'));
const { W, H, INK, clamp, lerp, ease, back, rng, mkCanvas, ink, ell, rr, lin, rad, bigText } = L;
const T = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const K = T.k, FPS = 30, SERIE = (process.env.SERIE || '').trim().toUpperCase();
const [cv, X] = mkCanvas();
const CELESTE = '#5BC2E7', AMARILLO = '#ffd23f', ROSA = '#e2366b';

function rayos(cx, cy, t, a) {
  X.save(); X.globalAlpha = a; X.translate(cx, cy); X.rotate(t * 0.5);
  for (let k = 0; k < 18; k++) { X.rotate(Math.PI * 2 / 18); X.beginPath(); X.moveTo(0, 0); X.lineTo(1400, -110); X.lineTo(1400, 110); X.closePath(); X.fillStyle = k % 2 ? 'rgba(255,255,255,.25)' : 'rgba(91,194,231,.3)'; X.fill(); }
  X.restore();
}
function pastilla(x, y, texto, fondo, color, size, e) {
  if (e <= 0) return; X.save(); X.translate(x, y); X.scale(e, e);
  X.font = `${size}px Anton`; const w = X.measureText(texto).width + size * 1.1;
  X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 24; X.shadowOffsetY = 10;
  rr(X, -w / 2, -size * 0.85, w, size * 1.5, size * 0.75); X.fillStyle = fondo; X.fill(); X.shadowBlur = 0; X.shadowOffsetY = 0;
  X.lineWidth = 7; X.strokeStyle = INK; X.stroke();
  X.fillStyle = color; X.textAlign = 'center'; X.fillText(texto, 0, size * 0.32); X.restore();
}
function noti(x, y, titulo, sub, tl) {
  const e = back(tl / 0.35); if (e <= 0) return;
  X.save(); X.translate(x + (1 - e) * 700, y);
  X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 30; X.shadowOffsetY = 12;
  rr(X, -440, -90, 880, 180, 40); X.fillStyle = 'rgba(255,255,255,.97)'; X.fill(); X.shadowBlur = 0; X.shadowOffsetY = 0;
  X.lineWidth = 7; X.strokeStyle = INK; X.stroke();
  ell(X, -340, 0, 56, 56); ink(X, '#fff', 6); X.fillStyle = INK; X.beginPath();
  for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + k * 2 * Math.PI / 5; X.lineTo(-340 + Math.cos(a) * 22, Math.sin(a) * 22); } X.closePath(); X.fill();
  X.textAlign = 'left'; X.fillStyle = '#6a6a75'; X.font = '40px InterBlack'; X.fillText(sub, -260, -22);
  X.fillStyle = INK; X.font = '64px Anton'; X.fillText(titulo, -260, 54);
  X.restore();
}
function flash(a) { if (a <= 0) return; X.save(); X.globalAlpha = clamp(a); X.fillStyle = '#fff'; X.fillRect(0, 0, W, H); X.restore(); }
function salida(t, fin, d = 0.25) { return 1 - clamp((t - (fin - d)) / d); }
function confeti(t, a) {
  const r = rng(21); X.save(); X.globalAlpha = a;
  for (let k = 0; k < 70; k++) { const x0 = r() * W, sp = 180 + r() * 260, y = ((t * sp + r() * H) % (H + 100)) - 50, x = x0 + Math.sin(t * 2 + k) * 50;
    X.save(); X.translate(x, y); X.rotate(t * 4 + k); X.fillStyle = [CELESTE, '#ffffff', AMARILLO][k % 3]; X.fillRect(-12, -6, 24, 12); X.restore(); }
  X.restore();
}
const CORTES = ['p2', 'p3', 'p4', 'p5', 'p6', 'p7', 'p8'].map(k => K[k]);

function frame(f) {
  const t = f / FPS;
  X.clearRect(0, 0, W, H);
  // gancho escrito desde el cuadro 0
  if (t < K.p2 - 0.05) {
    const a = salida(t, K.p2 - 0.05, 0.3), e = back(t / 0.35);
    X.save(); X.globalAlpha = a; X.translate(540, 330 + Math.sin(t * 4) * 6); X.scale(e, e);
    bigText(X, ['DE LAS ESCOBAS', 'A LA FAMA'], 0, 0, 124, { cols: ['#ffffff', AMARILLO], lh: 1.04 }); X.restore();
  }
  // ¡CHÚPALO! (sin voz): estalla escrito con rayos
  if (t >= K.chu && t < K.p3) {
    const tl = t - K.chu, a = salida(t, K.p3, 0.15);
    X.save(); X.globalAlpha = a; rayos(540, 520, tl, 0.8 * clamp(tl / 0.15)); X.restore();
    const q = back(tl / 0.25), w = 1 + 0.05 * Math.sin(tl * 18);
    X.save(); X.globalAlpha = a; X.translate(540, 560); X.rotate(-0.08); X.scale(q * w, q * w);
    bigText(X, ['¡CHÚPALO!'], 0, 60, 230, { fill: AMARILLO, stroke: 30 }); X.restore();
  }
  // VIRAL y saludos (solo texto, sin caras)
  if (t >= K.p3 && t < K.p4) {
    const a = salida(t, K.p4);
    X.save(); X.globalAlpha = a;
    const v = back((t - K.p3 - 0.3) / 0.3);
    if (v > 0 && t < K.james) { X.save(); X.translate(540, 380); X.rotate(-0.1); X.scale(v, v); rr(X, -220, -85, 440, 150, 30); ink(X, ROSA, 9); bigText(X, ['VIRAL'], 0, 40, 120, { fill: '#ffffff' }); X.restore(); }
    noti(540, 360, 'James Rodríguez', 'SALUDO DE', t - K.james);
    noti(540, 600, 'Marcelo', 'SALUDO DE', t - K.marcelo);
    X.restore();
  }
  // Quito 2025 e IShowSpeed
  if (t >= K.p4 && t < K.p5) {
    const a = salida(t, K.p5); X.save(); X.globalAlpha = a;
    pastilla(540, 300, 'QUITO · 2025', CELESTE, INK, 84, back((t - K.p4 - 0.15) / 0.3));
    pastilla(540, 470, 'IShowSpeed', '#7b3fe4', '#ffffff', 96, back((t - K.speed) / 0.3));
    X.restore();
  }
  // la cita de él mismo
  if (t >= K.pasado && t < K.p6) {
    const e = back((t - K.pasado) / 0.4), a = salida(t, K.p6);
    X.save(); X.globalAlpha = a; X.translate(540, 470); X.scale(e, e);
    X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 30; rr(X, -460, -170, 920, 330, 40); X.fillStyle = 'rgba(255,255,255,.95)'; X.fill(); X.shadowBlur = 0;
    X.lineWidth = 7; X.strokeStyle = INK; X.stroke();
    X.fillStyle = INK; X.textAlign = 'center'; X.font = '82px Serif'; X.fillText('«Eso ya es cosa', 0, -40); X.fillText('del pasado»', 0, 50);
    X.font = '40px InterBlack'; X.fillStyle = '#6a6a75'; X.fillText('— JORGITO', 0, 125); X.restore();
  }
  // Cholito Forever y La Casa 593
  if (t >= K.p6 && t < K.p7) {
    const a = salida(t, K.p7); X.save(); X.globalAlpha = a;
    if (t < K.casa) pastilla(540, 320, 'CHOLITO FOREVER', '#e63946', '#ffffff', 92, back((t - K.cholito) / 0.3) * salida(t, K.casa, 0.15));
    else pastilla(540, 320, 'EL MÁS VIRAL DE LA CASA 593', AMARILLO, INK, 66, back((t - K.casa) / 0.3));
    X.restore();
  }
  // contador de seguidores
  if (t >= K.millon && t < K.p8) {
    const tl = t - K.millon, n = Math.round(979000 * ease(tl / 1.4)), e = back(tl / 0.35), a = salida(t, K.p8);
    X.save(); X.globalAlpha = a; X.translate(540, 360); X.scale(e, e);
    const txt = n >= 979000 ? '979 MIL' : n.toLocaleString('es-EC').replace(/,/g, '.');
    bigText(X, [txt], 0, 40, 170, { fill: '#ffffff' });
    bigText(X, ['SEGUIDORES EN INSTAGRAM'], 0, 130, 58, { fill: AMARILLO, stroke: 10 }); X.restore();
  }
  // destellos en cada corte (más fuerte en ¡CHÚPALO!)
  for (const c of CORTES) { const d = t - c; if (d >= 0 && d < 0.12) flash(0.45 * (1 - d / 0.12)); }
  if (t >= K.chu && t < K.chu + 0.2) flash(0.9 * (1 - (t - K.chu) / 0.2));
  // placa final escrita (sin voz)
  if (t >= K.end) {
    const tl = t - K.end;
    X.save(); X.globalAlpha = ease(tl / 0.4);
    X.fillStyle = lin(X, [0, 0], [0, H], [[0, 'rgba(13,43,69,.92)'], [0.6, 'rgba(28,106,156,.85)'], [1, 'rgba(91,194,231,.8)']]); X.fillRect(0, 0, W, H);
    X.restore();
    confeti(t, 0.6 * ease(tl / 0.4));
    const e1 = back((tl - 0.15) / 0.4), e2 = back((tl - 0.45) / 0.4);
    X.save(); X.translate(540, 820); X.scale(e1, e1);
    if (SERIE) bigText(X, ['SIGUE A', SERIE], 0, 0, SERIE.length > 14 ? 96 : 120, { cols: ['#ffffff', AMARILLO] });
    else bigText(X, ['SÍGUENOS'], 0, 40, 150, { fill: AMARILLO });
    X.restore();
    X.save(); X.translate(540, 1100); X.scale(e2, e2); bigText(X, ['para más historias', 'como esta'], 0, 0, 80, { font: 'Serif', cols: ['#ffffff', '#ffffff'], stroke: 10 }); X.restore();
  }
}

if (process.argv[3] === '--frame') {
  for (let k = 4; k < process.argv.length - 1; k++) { const s = parseFloat(process.argv[k]); frame(Math.round(s * FPS)); fs.writeFileSync(`${process.argv[process.argv.length - 1]}-${s.toFixed(2)}.png`, cv.toBuffer('image/png')); }
} else {
  const n = Math.round(T.total * FPS);
  for (let f = 0; f < n; f++) { frame(f); const buf = X.getImageData(0, 0, W, H).data; process.stdout.write(Buffer.from(buf.buffer, buf.byteOffset, buf.byteLength)); }
}
