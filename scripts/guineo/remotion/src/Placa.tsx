import React from "react";
import { Easing, Img, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

// 18/12 (Mui: "mejorar los graficos que mas usamos en los videos"). Marcador (104 escenas) y partido (82)
// con el MISMO estilo de siempre: franja del color de cada club, escudo, nombre en Anton, caja del marcador
// clara con los goles, pildora de la hora y pie amarillo. Todas las medidas vienen de generar.py (las mismas de
// la version PIL). Lo nuevo es como ENTRAN: cada franja barre desde su lado, el escudo salta, los goles
// corren hasta su numero y la hora cae entre los dos equipos. La primera escena (gancho) se ve completa.
// Regla de Mui (17/11): o salen los escudos de todos los equipos o de ninguno (lo decide Python).

type Escudo = { src: string; w: number; h: number } | null;
type Equipo = { nombre: string[]; size: number; color: string; goles: string; escudo: Escudo; ex: number; ey: number; x: number; centro: boolean };
export type PlacaRM = {
  ini: number;
  fin: number;
  y: number; // borde de arriba de la tarjeta en el reel
  tipo: "marcador" | "partido";
  equipos: Equipo[];
  pie: { lineas: string[]; size: number; paso: number; alto: number; top: number };
  hora?: { texto: string; w: number };
  estatico?: boolean;
};
type Colores = { acento: string; acentoTexto: string; acentoClaro: string; ink: string; oscuro: string };

const W = 1080;
const suave = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const Fila: React.FC<{ p: PlacaRM; e: Equipo; i: number; c: Colores }> = ({ p, e, i, c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const top = p.y + 90 + i * 300;
  const ret = i * 5; // la segunda franja entra un poco despues
  const barre = p.estatico ? 1 : interpolate(frame - ret, [0, 10], [0, 1], { ...clamp, easing: suave });
  const lado = i % 2 ? 1 : -1; // la primera barre desde la izquierda, la segunda desde la derecha
  const salta = p.estatico ? 1 : spring({ frame: frame - ret - 6, fps, config: { damping: 10, stiffness: 180 } });
  const nombre = p.estatico ? 1 : interpolate(frame - ret - 8, [0, 9], [0, 1], { ...clamp, easing: suave });
  const recorte = lado < 0 ? `inset(0 ${(1 - barre) * 100}% 0 0)` : `inset(0 0 0 ${(1 - barre) * 100}%)`;
  return (
    <>
      <div style={{ position: "absolute", left: 60, top, width: W - 120, height: 280, background: e.color, clipPath: recorte }} />
      {e.escudo && (
        <Img src={e.escudo.src} style={{ position: "absolute", left: e.ex - e.escudo.w / 2, top: top + e.ey - e.escudo.h / 2, width: e.escudo.w, height: e.escudo.h,
          transform: `scale(${salta}) rotate(${(1 - salta) * lado * 25}deg)`, opacity: Math.min(1, salta * 2) }} />
      )}
      <div style={{ position: "absolute", top, height: 280, display: "flex", alignItems: "center", whiteSpace: "pre",
        left: e.centro ? e.x - 500 : e.x, width: e.centro ? 1000 : undefined, justifyContent: e.centro ? "center" : "flex-start",
        fontFamily: "Anton", fontSize: e.size, color: c.ink, opacity: nombre, transform: `translateX(${(1 - nombre) * lado * 80}px)` }}>
        <div style={{ lineHeight: `${e.size * 1.05}px`, textAlign: e.centro ? "center" : "left" }}>
          {e.nombre.map((t, k) => (
            <div key={k}>{t}</div>
          ))}
        </div>
      </div>
      {p.tipo === "marcador" && <Goles p={p} e={e} i={i} c={c} top={top} />}
    </>
  );
};

// Caja clara del marcador: se despliega desde arriba y los goles corren de 0 a su numero.
const Goles: React.FC<{ p: PlacaRM; e: Equipo; i: number; c: Colores; top: number }> = ({ p, e, i, c, top }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ret = 10 + i * 5;
  const caja = p.estatico ? 1 : interpolate(frame - ret, [0, 7], [0, 1], { ...clamp, easing: suave });
  const meta = /^\d+$/.test(e.goles) ? parseInt(e.goles, 10) : null;
  const pasos = meta === null ? 0 : Math.min(meta, 9);
  const corre = p.estatico || meta === null ? 1 : interpolate(frame - ret - 5, [0, 4 + pasos * 3], [0, 1], clamp);
  const valor = meta === null ? e.goles : String(Math.round(meta - pasos + pasos * corre));
  const golpe = p.estatico || meta === null ? 1 : spring({ frame: frame - ret - 9 - pasos * 3, fps, config: { damping: 8, stiffness: 220 } });
  return (
    <div style={{ position: "absolute", left: W - 300, top, width: 240, height: 280, background: c.ink, transformOrigin: "top", transform: `scaleY(${caja})`,
      display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden" }}>
      <span style={{ fontFamily: "Anton", fontSize: 210, color: c.oscuro, lineHeight: 1, opacity: caja > 0.6 ? 1 : 0,
        transform: `scale(${interpolate(golpe, [0, 1], [1.25, 1])})` }}>{valor}</span>
    </div>
  );
};

const Hora: React.FC<{ p: PlacaRM; c: Colores }> = ({ p, c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!p.hora) return null;
  // aparece en su lugar cuando los nombres ya estan quietos (si cayera desde arriba pasaria por encima del nombre)
  const e = p.estatico ? 1 : spring({ frame: frame - 18, fps, config: { damping: 9, stiffness: 170 } });
  return (
    <div style={{ position: "absolute", left: (W - p.hora.w) / 2, top: p.y + 325, width: p.hora.w, height: 110, background: c.acento,
      display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Anton", fontSize: 84, color: c.acentoTexto, whiteSpace: "pre",
      transform: `scale(${e})`, opacity: Math.min(1, e * 3) }}>
      {p.hora.texto}
    </div>
  );
};

const Pie: React.FC<{ p: PlacaRM; c: Colores }> = ({ p, c }) => {
  const frame = useCurrentFrame();
  const { paso, alto, size, top, lineas } = p.pie;
  return (
    <>
      {lineas.map((t, i) => {
        const e = p.estatico ? 1 : interpolate(frame - 22 - i * 3, [0, 8], [0, 1], { ...clamp, easing: suave });
        return (
          <div key={i} style={{ position: "absolute", left: 0, width: W, top: p.y + top + i * paso - (paso - alto) / 2, height: paso, lineHeight: `${paso}px`,
            textAlign: "center", fontFamily: "BeVietnam", fontWeight: 700, fontSize: size, color: c.acentoClaro, whiteSpace: "pre",
            opacity: e, transform: `translateY(${(1 - e) * 30}px)` }}>
            {t}
          </div>
        );
      })}
    </>
  );
};

export const CapaPlacas: React.FC<{ placas?: PlacaRM[]; c: Colores }> = ({ placas = [], c }) => {
  const { fps } = useVideoConfig();
  return (
    <>
      {placas.map((p, n) => {
        const from = Math.round(p.ini * fps);
        const dur = Math.max(1, Math.round(p.fin * fps) - from);
        return (
          <Sequence key={n} from={from} durationInFrames={dur} layout="none">
            {p.equipos.map((e, i) => (
              <Fila key={i} p={p} e={e} i={i} c={c} />
            ))}
            <Hora p={p} c={c} />
            <Pie p={p} c={c} />
          </Sequence>
        );
      })}
    </>
  );
};
