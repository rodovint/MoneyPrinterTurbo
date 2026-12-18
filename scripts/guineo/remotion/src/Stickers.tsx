import React, { useEffect, useMemo, useState } from "react";
import { Lottie, LottieAnimationData } from "@remotion/lottie";
import { Easing, Sequence, cancelRender, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

// 18/12 (Mui: sumar Lottie a los reels). Stickers animados PROPIOS de Guineo (dibujados con codigo en
// stickers/hacer_stickers.py, sin licencias de terceros). Se pintan con los colores del club del reel:
// el magenta del archivo pasa a ser el color del club y el cian su tono claro.
// Regla de siempre: nada tapa a nada. generar.py elige el lugar (esquina libre sobre el subtitulo, o detras de la cifra).

export type StickerRM = {
  ini: number; // segundo en que aparece
  fin: number; // segundo en que se va
  // stickers de reels (alerta, pregunta, flecha, check, equis, confeti) o cualquier efecto de public/lottie
  // (los 8 de Guineo Animacion, lottie_fx.py: confeti_ecuador, confeti_guineo, confeti_uruguay, chispas, anillo...)
  nombre: string;
  x: number; // centro del sticker en el reel (1080 x 1920)
  y: number;
  size: number; // lado del cuadro en px (ancho)
  alto?: number; // alto, si no es cuadrado (los confetis de pantalla completa: 1080 x 1920)
  voltear?: boolean; // espejo horizontal (la flecha apunta a la derecha)
  detras?: boolean; // va debajo de portada y cifras (el confeti sale por detras del numero)
  loop?: boolean;
};
type Colores = { acento: string; acentoClaro: string };

const aRGB = (hex: string) => {
  const n = parseInt(hex.replace("#", ""), 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
};

const igual = (a: unknown, b: number[]) =>
  Array.isArray(a) && a.length >= 3 && Math.abs(a[0] - b[0]) < 0.01 && Math.abs(a[1] - b[1]) < 0.01 && Math.abs(a[2] - b[2]) < 0.01;

// Cambia los colores comodin (magenta y cian) por los del club, en toda la animacion.
const pintar = (nodo: unknown, acento: number[], claro: number[]): unknown => {
  if (Array.isArray(nodo)) return nodo.map((x) => pintar(x, acento, claro));
  if (nodo && typeof nodo === "object") {
    const o = nodo as Record<string, unknown>;
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(o)) {
      if (k === "c" && v && typeof v === "object" && (v as { a?: number }).a === 0) {
        const kk = (v as { k: number[] }).k;
        if (igual(kk, [1, 0, 1])) out[k] = { a: 0, k: [...acento, 1] };
        else if (igual(kk, [0, 1, 1])) out[k] = { a: 0, k: [...claro, 1] };
        else out[k] = v;
      } else out[k] = pintar(v, acento, claro);
    }
    return out;
  }
  return nodo;
};

const cache: Record<string, Promise<LottieAnimationData>> = {};
const cargar = (nombre: string) => {
  if (!cache[nombre]) cache[nombre] = fetch(staticFile(`lottie/${nombre}.json`)).then((r) => r.json());
  return cache[nombre];
};

const Sticker: React.FC<{ s: StickerRM; c: Colores; dur: number }> = ({ s, c, dur }) => {
  const frame = useCurrentFrame();
  const [handle] = useState(() => delayRender(`Sticker ${s.nombre}`));
  const [data, setData] = useState<LottieAnimationData | null>(null);
  useEffect(() => {
    cargar(s.nombre)
      .then((d) => {
        setData(d);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [s.nombre, handle]);
  const pintado = useMemo(
    () => (data ? (pintar(data, aRGB(c.acento), aRGB(c.acentoClaro)) as LottieAnimationData) : null),
    [data, c.acento, c.acentoClaro],
  );
  if (!pintado) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: s.x - s.size / 2,
        top: s.y - (s.alto ?? s.size) / 2,
        width: s.size,
        height: s.alto ?? s.size,
        // sale achicandose en los ultimos 6 cuadros (nunca un corte seco)
        scale: interpolate(frame, [dur - 6, dur], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(0.5, 0, 0.75, 0),
        }),
        transform: s.voltear ? "scaleX(-1)" : undefined,
      }}
    >
      <Lottie animationData={pintado} loop={s.loop ?? !s.nombre.startsWith("confeti")} style={{ width: s.size, height: s.alto ?? s.size }} />
    </div>
  );
};

export const CapaStickers: React.FC<{ stickers?: StickerRM[]; c: Colores; detras: boolean }> = ({ stickers = [], c, detras }) => {
  const { fps } = useVideoConfig();
  return (
    <>
      {stickers
        .filter((s) => !!s.detras === detras)
        .map((s, i) => {
          const from = Math.round(s.ini * fps);
          const dur = Math.max(1, Math.round(s.fin * fps) - from);
          return (
            <Sequence key={`st${i}`} from={from} durationInFrames={dur} layout="none" name={`Sticker ${s.nombre}`}>
              <Sticker s={s} c={c} dur={dur} />
            </Sequence>
          );
        })}
    </>
  );
};
