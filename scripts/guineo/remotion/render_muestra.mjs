// Muestra de Cinetic (Mui 17/12). Uso: node render_muestra.mjs salida.mp4 [props.json]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
const aqui = path.dirname(fileURLToPath(import.meta.url));
const [, , salida, propsPath] = process.argv;
const inputProps = propsPath ? JSON.parse(fs.readFileSync(propsPath, "utf8")) : {};
const serveUrl = await bundle({ entryPoint: path.join(aqui, "src/index.ts"), outDir: path.join(aqui, "bundle-muestra"), publicDir: path.join(aqui, "public") });
const browserExecutable = process.env.REMOTION_CHROME || null;
const composition = await selectComposition({ serveUrl, id: "MuestraCinetic", inputProps, browserExecutable });
await renderMedia({ composition, serveUrl, inputProps, browserExecutable, codec: "h264", crf: 20, outputLocation: salida, logLevel: "error" });
console.log("muestra lista:", salida, composition.durationInFrames, "cuadros");
