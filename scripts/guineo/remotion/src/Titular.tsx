import React from "react";
import { Easing, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

// 18/12 (Mui: "mejorar los graficos que mas usamos"). El titular es la tarjeta mas usada de los reels
// (490 escenas a la fecha). Mismo estilo de siempre (etiqueta amarilla arriba y titular en Anton, mismas medidas
// que la version PIL de generar.py), pero ahora ENTRA animado, y la forma de entrar cambia de escena en escena
// (regla de Mui del 13/12: no siempre el mismo deslizamiento). La primera escena (gancho) se ve completa desde el cuadro 0.

export type TitularRM = {
  ini: number;
  fin: number;
  y: number; // borde de arriba de la tarjeta en el reel (240 + baja)
  sobre: string;
  sobreW: number; // ancho de la etiqueta, medido en Python con la misma fuente
  lineas: string[];
  size: number;
  y0: number; // y de la primera linea dentro de la tarjeta
  estilo: "palabra" | "linea" | "caida" | "mascara";
  estatico?: boolean;
};
type Colores = { acento: string; acentoTexto: string; ink: string; oscuro: string };

const W = 1080;
const suave = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const Etiqueta: React.FC<{ k: TitularRM; c: Colores }> = ({ k, c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = k.estatico ? 1 : spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  return (
    <div style={{ position: "absolute", left: (W - k.sobreW) / 2, top: k.y + 110, width: k.sobreW, height: 76, background: c.acento,
      display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "BeVietnam", fontWeight: 700, fontSize: 40, color: c.acentoTexto,
      transform: `translateY(${(1 - e) * -40}px) scaleX(${interpolate(e, [0, 1], [0.4, 1])})`, opacity: Math.min(1, e * 2) }}>
      {k.sobre}
    </div>
  );
};

const Linea: React.FC<{ k: TitularRM; c: Colores; i: number }> = ({ k, c, i }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const alto = k.size * 1.16;
  const top = k.y + k.y0 + i * alto;
  const base: React.CSSProperties = { position: "absolute", left: 0, width: W, top, height: alto, lineHeight: `${alto}px`, textAlign: "center",
    fontFamily: "Anton", fontSize: k.size, color: c.ink, whiteSpace: "pre" };
  if (k.estatico) return <div style={base}>{k.lineas[i]}</div>;
  const ret = 4 + i * 5; // cada linea entra un poco despues que la anterior (cuadros)
  const f = frame - ret;
  if (k.estilo === "palabra") {
    const pal = k.lineas[i].split(" ");
    return (
      <div style={base}>
        {pal.map((p, j) => {
          const e = spring({ frame: f - j * 3, fps, config: { damping: 12, stiffness: 200 } });
          return (
            <React.Fragment key={j}>
              <span style={{ display: "inline-block", opacity: Math.min(1, e * 2), transform: `translateY(${(1 - e) * 60}px) scale(${interpolate(Math.min(e, 1), [0, 1], [0.6, 1])})` }}>
                {p}
              </span>
              {j < pal.length - 1 ? " " : ""}
            </React.Fragment>
          );
        })}
      </div>
    );
  }
  if (k.estilo === "linea") {
    const lado = i % 2 ? 1 : -1;
    const e = interpolate(f, [0, 9], [0, 1], { ...clamp, easing: suave });
    return <div style={{ ...base, opacity: e, transform: `translateX(${(1 - e) * lado * 260}px) skewX(${(1 - e) * lado * -12}deg)` }}>{k.lineas[i]}</div>;
  }
  if (k.estilo === "caida") {
    const e = spring({ frame: f, fps, config: { damping: 9, stiffness: 160 } });
    return <div style={{ ...base, opacity: Math.min(1, e * 3), transform: `translateY(${(1 - e) * -220}px) rotate(${(1 - e) * (i % 2 ? 4 : -4)}deg)` }}>{k.lineas[i]}</div>;
  }
  // mascara: la linea sube desde una ranura (se recorta por abajo), como un cartel que asoma
  const e = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: suave });
  const pad = k.size * 0.35; // margen arriba para que no se corten las tildes de las mayusculas
  return (
    <div style={{ ...base, top: top - pad, height: alto + pad, overflow: "hidden" }}>
      <div style={{ paddingTop: pad, transform: `translateY(${(1 - e) * (alto + pad)}px)` }}>{k.lineas[i]}</div>
    </div>
  );
};

export const CapaTitulares: React.FC<{ titulares?: TitularRM[]; c: Colores }> = ({ titulares = [], c }) => {
  const { fps } = useVideoConfig();
  return (
    <>
      {titulares.map((k, n) => {
        const from = Math.round(k.ini * fps);
        const dur = Math.max(1, Math.round(k.fin * fps) - from);
        return (
          <Sequence key={n} from={from} durationInFrames={dur} layout="none">
            <Etiqueta k={k} c={c} />
            {k.lineas.map((_, i) => (
              <Linea key={i} k={k} c={c} i={i} />
            ))}
          </Sequence>
        );
      })}
    </>
  );
};
