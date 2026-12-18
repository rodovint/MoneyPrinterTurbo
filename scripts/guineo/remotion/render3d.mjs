// Apertura 3D de un informe especial (three.js dentro de Remotion), 1920 x 1080 a 25 fps.
// Uso: node render3d.mjs props.json salida.mp4     (props: ver EJEMPLO_3D en src/Escena3D.tsx)
// Sin GPU (GitHub): Chrome dibuja el WebGL por software con "swangle"; tarda mas pero sale igual.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";

const aqui = path.dirname(fileURLToPath(import.meta.url));
const [, , propsPath, salida] = process.argv;
if (!salida) {
  console.error("Uso: node render3d.mjs props.json salida.mp4");
  process.exit(2);
}
const inputProps = propsPath && propsPath !== "-" ? JSON.parse(fs.readFileSync(propsPath, "utf8")) : undefined;
const t0 = Date.now();
const serveUrl = await bundle({ entryPoint: path.join(aqui, "src/index.ts"), publicDir: path.join(aqui, "public") });
const chromiumOptions = { gl: process.env.REMOTION_GL || "swangle" };
const composition = await selectComposition({ serveUrl, id: "Informe3D", inputProps, chromiumOptions });
await renderMedia({ composition, serveUrl, inputProps, chromiumOptions, codec: "h264", crf: 18, outputLocation: salida, concurrency: 2, logLevel: "error" });
console.log(`apertura 3D lista: ${salida} (${composition.durationInFrames} cuadros en ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
