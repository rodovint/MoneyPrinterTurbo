import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Img,
  Sequence,
  Solid,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Lottie, LottieAnimationData } from "@remotion/lottie";
import { colorCorrection } from "@remotion/effects/color-correction";
import { curves } from "@remotion/effects/curves";
import { vignette } from "@remotion/effects/vignette";
import { noise } from "@remotion/effects/noise";
import { lightLeak } from "@remotion/effects/light-leak";
import { zoomBlur } from "@remotion/effects/zoom-blur";

// Pulido de Guineo Animación (Cine 3D y plastilina).
// Toma los cuadros del fondo animado (solo el dibujo, sin textos) y les suma:
//  - colorimetría (colorCorrection + curva en S suave), viñeta y grano de cine,
//  - un destello de luz (light leak) en cada cambio de escena, en vez del flash blanco,
//  - efectos Lottie propios (polvo, chispas, anillos, destellos, rayos, confeti) en los golpes de la historia.
// Los textos y botones NO pasan por aquí: se montan después con ffmpeg encima de todo,
// así ningún efecto tapa una palabra (regla de Mui: solo el fondo puede quedar debajo).

export type Fx = {
  t: number; // segundo en que arranca
  tipo: string; // nombre del Lottie en public/lottie (polvo, chispas, anillo, destello, rayos, confeti_uruguay...)
  x?: number; // centro en px del cuadro 1080x1920 (por defecto el centro)
  y?: number;
  escala?: number; // ancho en px = ancho del Lottie * escala
  dur?: number; // segundos; por defecto lo que dura el Lottie (los que repiten, como rayos, necesitan dur)
  opacidad?: number;
  modo?: "screen" | "normal" | "lighten" | "overlay";
  giro?: number; // grados
  espejo?: boolean; // lo da vuelta de izquierda a derecha (rayos que entran desde la derecha)
  velocidad?: number;
  pista?: [number, number][]; // posiciones por cuadro desde el arranque (para seguir a la pelota o la moneda)
};

export type Grado = {
  exposure: number;
  contrast: number;
  saturation: number;
  vibrance: number;
  temperature: number;
  tint: number;
  shadows: number;
  highlights: number;
  curva: number; // 0 = sin curva en S, 1 = curva completa
  vineta: number;
  grano: number;
};

export type AnimacionProps = {
  frames: number;
  fps: number;
  fondo: string; // carpeta dentro de public con f-00000.jpg, f-00001.jpg...
  ext: string;
  cortes: number[]; // segundos de cada cambio de escena
  fx: Fx[];
  grado: Grado;
  leak: { dur: number; opacidad: number };
  golpe?: boolean; // golpe de cámara en los cortes (por defecto sí)
  sombraTitular?: number; // sombra suave arriba para que el titular se lea sobre cielos claros (0 = sin sombra)
};

export const GRADO_CINE: Grado = {
  exposure: 0.02,
  contrast: 1.08,
  saturation: 1.04,
  vibrance: 0.12,
  temperature: 0.06,
  tint: 0.0,
  shadows: -0.05,
  highlights: -0.06,
  curva: 0.6,
  vineta: 0.32,
  grano: 0.045,
};

export const EJEMPLO_ANIMACION: AnimacionProps = {
  frames: 90,
  fps: 30,
  fondo: "fondo",
  ext: "jpg",
  cortes: [1.5],
  fx: [{ t: 0.5, tipo: "chispas" }],
  grado: GRADO_CINE,
  leak: { dur: 0.7, opacidad: 0.85 },
};

const LOTTIES = [
  "polvo",
  "chispas",
  "anillo",
  "destello",
  "rayos",
  "confeti_uruguay",
  "confeti_guineo",
  "confeti_ecuador",
];

// Carga los JSON de Lottie una sola vez; el render espera (delayRender) hasta tenerlos.
const useLotties = (usados: string[]) => {
  const [datos, setDatos] = useState<Record<string, LottieAnimationData> | null>(null);
  const [handle] = useState(() => delayRender("cargando efectos Lottie"));
  useEffect(() => {
    const nombres = LOTTIES.filter((n) => usados.includes(n));
    Promise.all(
      nombres.map((n) =>
        fetch(staticFile(`lottie/${n}.json`))
          .then((r) => r.json())
          .then((j) => [n, j] as const),
      ),
    )
      .then((pares) => {
        setDatos(Object.fromEntries(pares));
        continueRender(handle);
      })
      .catch((err) => {
        console.error(err);
        continueRender(handle);
      });
  }, [handle, usados.join(",")]);
  return datos;
};

const Fondo: React.FC<{ p: AnimacionProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const n = Math.min(frame, p.frames - 1);
  const g = p.grado;
  const s = 0.06 * g.curva; // curva en S: baja un poco las sombras y sube las luces
  // Golpe de cámara en cada corte (transición con profundidad, idea de Cinetic): desenfoque radial y un empujón
  // de zoom que se apagan en 0,27 s.
  const ultimo = Math.max(-1e9, ...p.cortes.map((c) => Math.round(c * p.fps)).filter((c) => c <= frame));
  const q = frame - ultimo;
  const golpe = p.golpe !== false && q >= 0 && q < 8 ? Math.pow(1 - q / 8, 2) : 0;
  return (
    <Img
      src={staticFile(`${p.fondo}/f-${String(n).padStart(5, "0")}.${p.ext}`)}
      style={{ width: 1080, height: 1920, transform: golpe ? `scale(${1 + 0.05 * golpe})` : undefined }}
      effects={[
        ...(golpe > 0.02 ? [zoomBlur({ amount: 70 * golpe, samples: 24 })] : []),
        colorCorrection({
          exposure: g.exposure,
          contrast: g.contrast,
          saturation: g.saturation,
          vibrance: g.vibrance,
          temperature: g.temperature,
          tint: g.tint,
          shadows: g.shadows,
          highlights: g.highlights,
        }),
        curves({
          points: [
            [0, 0],
            [0.25, 0.25 - s],
            [0.75, 0.75 + s],
            [1, 1],
          ],
          amount: 1,
        }),
        vignette({ amount: g.vineta, radius: 0.7, feather: 0.45 }),
        noise({ amount: g.grano, seed: frame % 97 }),
      ]}
    />
  );
};

// Destello de luz cálida que entra y sale en cada corte (mitad antes, mitad después).
const Leak: React.FC<{ dur: number; seed: number; hue: number; opacidad: number }> = ({ dur, seed, hue, opacidad }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [0, dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ mixBlendMode: "screen", opacity: opacidad }}>
      <Solid color="#000000" width={1080} height={1920} effects={[lightLeak({ progress, seed, hueShift: hue })]} />
    </AbsoluteFill>
  );
};

const Efecto: React.FC<{ fx: Fx; data: LottieAnimationData }> = ({ fx, data }) => {
  const frame = useCurrentFrame();
  const escala = fx.escala ?? 1;
  const w = data.w * escala;
  const h = data.h * escala;
  const pos = fx.pista && fx.pista.length ? fx.pista[Math.min(frame, fx.pista.length - 1)] : [fx.x ?? 540, fx.y ?? 960];
  return (
    <div
      style={{
        position: "absolute",
        left: pos[0] - w / 2,
        top: pos[1] - h / 2,
        width: w,
        height: h,
        opacity: fx.opacidad ?? 1,
        mixBlendMode: fx.modo ?? "screen",
        transform: `${fx.giro ? `rotate(${fx.giro}deg)` : ""}${fx.espejo ? " scaleX(-1)" : ""}` || undefined,
        pointerEvents: "none",
      }}
    >
      <Lottie
        animationData={data}
        loop={fx.tipo === "rayos"}
        playbackRate={fx.velocidad ?? 1}
        style={{ width: w, height: h }}
      />
    </div>
  );
};

export const Animacion: React.FC<AnimacionProps> = (p) => {
  const lotties = useLotties([...new Set(p.fx.map((f) => f.tipo))]);
  const leakFr = Math.round(p.leak.dur * p.fps);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Fondo p={p} />
      {p.cortes.map((c, i) => (
        <Sequence key={`leak-${i}`} from={Math.max(0, Math.round(c * p.fps) - Math.round(leakFr / 2))} durationInFrames={leakFr} layout="none">
          <Leak dur={leakFr} seed={i * 3 + 1} hue={(i * 13) % 40} opacidad={p.leak.opacidad} />
        </Sequence>
      ))}
      {lotties &&
        p.fx.map((fx, i) => {
          const data = lotties[fx.tipo];
          if (!data) return null;
          const durLottie = (data.op / data.fr) / (fx.velocidad ?? 1);
          const dur = Math.max(1, Math.round((fx.dur ?? durLottie) * p.fps));
          return (
            <Sequence key={`fx-${i}`} from={Math.round(fx.t * p.fps)} durationInFrames={dur} layout="none">
              <Efecto fx={fx} data={data} />
            </Sequence>
          );
        })}
      {(p.sombraTitular ?? 0.35) > 0 ? (
        <AbsoluteFill
          style={{
            background: `linear-gradient(180deg, rgba(0,0,0,${p.sombraTitular ?? 0.35}) 0px, rgba(0,0,0,0) 640px)`,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
