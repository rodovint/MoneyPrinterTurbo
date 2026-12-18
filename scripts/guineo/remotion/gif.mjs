// GIF livianos con gifenc (github.com/mattdesl/gifenc, MIT) — 18/12, pedido de Mui.
// Convierte una carpeta de PNG (con transparencia) en un GIF animado que conserva el fondo transparente.
//
//   node gif.mjs carpeta_png salida.gif [fps=30] [cada=1]
//       cada=2 usa 1 de cada 2 cuadros (GIF a 15 fps, la mitad de peso)
//   node gif.mjs --sticker alerta "#F6C90E" "#FFE680" salida.gif
//       dibuja el sticker Lottie con los colores del club (Remotion) y lo pasa a GIF (stickers para WhatsApp, web, juegos)
//
// Por que gifenc y no solo ffmpeg: ffmpeg ya hace GIF en los reels, pero gifenc tambien corre DENTRO del navegador,
// asi que sirve para que la web de Guineo o los juegos (El Profe, Golazo Pixel) exporten un GIF sin servidor.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import gifenc from "gifenc";
import { PNG } from "pngjs";

const { GIFEncoder, quantize, applyPalette } = gifenc;
const aqui = path.dirname(fileURLToPath(import.meta.url));

export function pngsAGif(archivos, salida, { fps = 30, cada = 1 } = {}) {
  const gif = GIFEncoder();
  const usados = archivos.filter((_, i) => i % cada === 0);
  const delay = Math.round((1000 / fps) * cada);
  for (const f of usados) {
    const png = PNG.sync.read(fs.readFileSync(f));
    const { width, height, data } = png;
    // paleta de 256 colores con alfa de 1 bit (cada pixel es opaco o transparente: lo que permite el GIF)
    const palette = quantize(data, 256, { format: "rgba4444", oneBitAlpha: true, clearAlpha: true, clearAlphaThreshold: 110 });
    const index = applyPalette(data, palette, "rgba4444");
    const transparentIndex = palette.findIndex((c) => c[3] === 0);
    gif.writeFrame(index, width, height, {
      palette,
      delay,
      transparent: transparentIndex >= 0,
      transparentIndex: Math.max(0, transparentIndex),
      dispose: 2, // borra el cuadro anterior: sin "fantasmas" en las partes transparentes
    });
  }
  gif.finish();
  fs.writeFileSync(salida, gif.bytes());
  return { cuadros: usados.length, kb: Math.round(gif.bytes().length / 1024) };
}

const listarPng = (dir) =>
  fs.readdirSync(dir).filter((f) => f.toLowerCase().endsWith(".png")).sort().map((f) => path.join(dir, f));

async function stickerAGif(nombre, acento, claro, salida) {
  const { bundle } = await import("@remotion/bundler");
  const { renderFrames, selectComposition } = await import("@remotion/renderer");
  const cache = path.join(aqui, "bundle");
  let serveUrl = cache;
  if (!fs.existsSync(path.join(cache, "index.html")) || process.env.GUINEO_REMOTION_REBUNDLE) {
    serveUrl = await bundle({ entryPoint: path.join(aqui, "src/index.ts"), outDir: cache, publicDir: path.join(aqui, "public") });
  }
  const inputProps = { nombre, acento, claro };
  const browserExecutable = process.env.REMOTION_CHROME || null;
  const composition = await selectComposition({ serveUrl, id: "StickerGuineo", inputProps, browserExecutable });
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "sticker-"));
  await renderFrames({ composition, serveUrl, inputProps, browserExecutable, imageFormat: "png", outputDir: tmp,
    imageSequencePattern: "s-[frame].[ext]", onStart: () => {}, onFrameUpdate: () => {}, logLevel: "error" });
  const r = pngsAGif(listarPng(tmp), salida, { fps: 30, cada: 2 });
  fs.rmSync(tmp, { recursive: true, force: true });
  return r;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  if (a[0] === "--sticker" && a.length >= 5) {
    const r = await stickerAGif(a[1], a[2], a[3], a[4]);
    console.log(`GIF listo: ${a[4]} (${r.cuadros} cuadros, ${r.kb} KB)`);
  } else if (a.length >= 2) {
    const r = pngsAGif(listarPng(a[0]), a[1], { fps: Number(a[2] || 30), cada: Number(a[3] || 1) });
    console.log(`GIF listo: ${a[1]} (${r.cuadros} cuadros, ${r.kb} KB)`);
  } else {
    console.error('Uso: node gif.mjs carpeta_png salida.gif [fps] [cada]  |  node gif.mjs --sticker nombre "#acento" "#claro" salida.gif');
    process.exit(2);
  }
}
