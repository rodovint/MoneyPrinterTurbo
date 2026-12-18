import React from "react";
import { Easing, Img, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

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
  // 18/12: el mismo componente anima las tarjetas "escudo" y "cita" (mismas medidas que la version PIL)
  sobreY?: number; // y de la etiqueta dentro de la tarjeta (titular 110, escudo 470)
  cx?: number; // centro de las lineas (la cita va corrida 15 px por la barra)
  escudo?: { src: string; w: number; h: number; cy: number } | null;
  barra?: boolean; // cita: barra de acento a la izquierda que crece hacia abajo
  autor?: { lineas: string[]; size: number; paso: number; alto: number; top: number };
};
type Colores = { acento: string; acentoTexto: string; acentoClaro?: string; ink: string; oscuro: string };

const W = 1080;
const suave = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const Etiqueta: React.FC<{ k: TitularRM; c: Colores }> = ({ k, c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = k.estatico ? 1 : spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  return (
    <div style={{ position: "absolute", left: (W - k.sobreW) / 2, top: k.y + (k.sobreY ?? 110), width: k.sobreW, height: 76, background: c.acento,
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
  const base: React.CSSProperties = { position: "absolute", left: (k.cx ?? W / 2) - W / 2, width: W, top, height: alto, lineHeight: `${alto}px`, textAlign: "center",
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

// Tarjeta "escudo": el escudo grande salta con un leve giro antes que el texto
const EscudoGrande: React.FC<{ k: TitularRM }> = ({ k }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = k.estatico ? 1 : spring({ frame, fps, config: { damping: 11, stiffness: 150 } });
  const s = k.escudo!;
  return (
    <Img src={s.src} style={{ position: "absolute", left: W / 2 - s.w / 2, top: k.y + s.cy - s.h / 2, width: s.w, height: s.h,
      transform: `scale(${interpolate(e, [0, 1], [0.3, 1])}) rotate(${(1 - e) * -20}deg)`, opacity: Math.min(1, e * 2) }} />
  );
};

// Tarjeta "cita": la barra de acento crece de arriba hacia abajo y el autor entra al final
const Barra: React.FC<{ k: TitularRM; c: Colores }> = ({ k, c }) => {
  const frame = useCurrentFrame();
  const e = k.estatico ? 1 : interpolate(frame, [0, 10], [0, 1], { ...clamp, easing: suave });
  return <div style={{ position: "absolute", left: 60, top: k.y + 130, width: 16, height: 590, background: c.acento, transformOrigin: "top", transform: `scaleY(${e})` }} />;
};

const Autor: React.FC<{ k: TitularRM; c: Colores }> = ({ k, c }) => {
  const frame = useCurrentFrame();
  const a = k.autor!;
  const ret = 8 + k.lineas.length * 5;
  return (
    <>
      {a.lineas.map((t, i) => {
        const e = k.estatico ? 1 : interpolate(frame - ret - i * 3, [0, 8], [0, 1], { ...clamp, easing: suave });
        return (
          <div key={i} style={{ position: "absolute", left: (k.cx ?? W / 2) - W / 2, width: W, top: k.y + a.top + i * a.paso - (a.paso - a.alto) / 2,
            height: a.paso, lineHeight: `${a.paso}px`, textAlign: "center", fontFamily: "BeVietnam", fontWeight: 700, fontSize: a.size,
            color: c.acentoClaro ?? c.acento, whiteSpace: "pre", opacity: e, transform: `translateX(${(1 - e) * 40}px)` }}>
            {t}
          </div>
        );
      })}
    </>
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
            {k.escudo && <EscudoGrande k={k} />}
            {k.barra && <Barra k={k} c={c} />}
            {k.sobre ? <Etiqueta k={k} c={c} /> : null}
            {k.lineas.map((_, i) => (
              <Linea key={i} k={k} c={c} i={i} />
            ))}
            {k.autor && <Autor k={k} c={c} />}
          </Sequence>
        );
      })}
    </>
  );
};
