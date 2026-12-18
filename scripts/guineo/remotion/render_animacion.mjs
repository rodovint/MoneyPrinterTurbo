// Pulido de Guineo Animación con Remotion (composición AnimacionCine).
// Uso: node render_animacion.mjs props.json carpeta_fondo salida.mp4
//   props.json: frames, fps, cortes, fx, grado, leak (ver src/Animacion.tsx)
//   carpeta_fondo: cuadros del fondo animado f-00000.jpg... (sin textos)
// Sale un mp4 sin audio; cine3d.py / animar.py le montan encima los textos y la voz con ffmpeg.
// Los efectos (light leak, color, viñeta, grano) usan WebGL: en servidores sin GPU va "swangle" (por software).
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";

const aqui = path.dirname(fileURLToPath(import.meta.url));
const [, , propsPath, fondoDir, salida] = process.argv;
if (!propsPath || !fondoDir || !salida) {
  console.error("Uso: node render_animacion.mjs props.json carpeta_fondo salida.mp4");
  process.exit(2);
}
const props = JSON.parse(fs.readFileSync(propsPath, "utf8"));
const t0 = Date.now();

// Carpeta pública temporal: fuentes y Lottie del proyecto + una copia de los cuadros del fondo.
const pub = fs.mkdtempSync(path.join(os.tmpdir(), "guineo-anim-pub-"));
for (const f of fs.readdirSync(path.join(aqui, "public"))) {
  fs.cpSync(path.join(aqui, "public", f), path.join(pub, f), { recursive: true });
}
fs.cpSync(path.resolve(fondoDir), path.join(pub, "fondo"), { recursive: true, dereference: true });
props.fondo = "fondo";
props.ext = props.ext || (fs.readdirSync(fondoDir).find((f) => f.startsWith("f-")) || "f.jpg").split(".").pop();

const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "guineo-anim-bundle-"));
const serveUrl = await bundle({ entryPoint: path.join(aqui, "src/index.ts"), outDir, publicDir: pub });
const browserExecutable = process.env.REMOTION_CHROME || null;
const chromiumOptions = { gl: process.env.REMOTION_GL || "swangle" };
const composition = await selectComposition({ serveUrl, id: "AnimacionCine", inputProps: props, browserExecutable, chromiumOptions });
let ultimo = -1;
await renderMedia({
  composition,
  serveUrl,
  inputProps: props,
  browserExecutable,
  chromiumOptions,
  codec: "h264",
  crf: 15,
  pixelFormat: "yuv420p",
  muted: true,
  outputLocation: salida,
  concurrency: Number(process.env.REMOTION_CONCURRENCY) || Math.max(1, os.cpus().length),
  timeoutInMilliseconds: 120000,
  onProgress: ({ progress }) => {
    const p = Math.floor(progress * 10);
    if (p !== ultimo) {
      ultimo = p;
      console.log(`pulido ${p * 10}% (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
    }
  },
  logLevel: "error",
});
fs.rmSync(pub, { recursive: true, force: true });
fs.rmSync(outDir, { recursive: true, force: true });
console.log(`pulido listo: ${salida} (${composition.durationInFrames} cuadros en ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
