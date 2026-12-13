// Renderiza la capa grafica transparente de un reel.
// Uso: node render.mjs capa.json carpeta_salida
// generar.py escribe capa.json y luego monta los PNG transparentes (c-0000.png...) encima del reel con ffmpeg.
// PNG sueltos y no ProRes 4444: la codificacion ProRes costaba mas que el dibujo (medido 13/12: 28 s vs 11 s por 150 cuadros).
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderFrames, selectComposition } from "@remotion/renderer";

const aqui = path.dirname(fileURLToPath(import.meta.url));
const [, , propsPath, salida] = process.argv;
if (!propsPath || !salida) {
  console.error("Uso: node render.mjs capa.json carpeta_salida");
  process.exit(2);
}
const inputProps = JSON.parse(fs.readFileSync(propsPath, "utf8"));
const t0 = Date.now();

// El paquete se arma una vez por corrida y se reutiliza para todos los reels del lote.
const cache = path.join(aqui, "bundle");
let serveUrl = cache;
if (!fs.existsSync(path.join(cache, "index.html")) || process.env.GUINEO_REMOTION_REBUNDLE) {
  serveUrl = await bundle({ entryPoint: path.join(aqui, "src/index.ts"), outDir: cache, publicDir: path.join(aqui, "public") });
}
const browserExecutable = process.env.REMOTION_CHROME || null;
const composition = await selectComposition({ serveUrl, id: "CapaGuineo", inputProps, browserExecutable });
fs.rmSync(salida, { recursive: true, force: true });
fs.mkdirSync(salida, { recursive: true });
await renderFrames({
  composition,
  serveUrl,
  inputProps,
  browserExecutable,
  imageFormat: "png",
  outputDir: salida,
  imageSequencePattern: "c-[frame].[ext]",
  concurrency: Math.max(1, os.cpus().length),
  onStart: () => {},
  onFrameUpdate: () => {},
  logLevel: "error",
});
console.log(`capa Remotion lista: ${salida} (${composition.durationInFrames} cuadros en ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
