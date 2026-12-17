import React from "react";
import { AbsoluteFill, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import { CapaCinetic, CifraRM, PortadaRM } from "./Cinetic";

// Capa grafica de Guineo Comunicaciones hecha con Remotion (regla de Mui, 13/12).
// Va con fondo transparente encima del video que arma generar.py. Plantillas:
//   1. Subtitulos kineticos palabra por palabra (la palabra que suena y las cifras en el color del reel).
//   2. Gancho: el primer subtitulo del reel entra mas grande, con golpe y sacudon.
//   3. Hora del partido (previas) que cae con rebote.
//   4. Opciones de la pregunta final cerrada (SI / NO) que saltan una tras otra y laten.
//   5. Boton SIGUENOS de los ultimos 3 s, con rebote, latido, mano y clic.

loadFont({ family: "Anton", url: staticFile("Anton.ttf") });
loadFont({ family: "BeVietnam", url: staticFile("BeVietnamPro-Bold.ttf"), weight: "700" });

export type Palabra = { w: string; t: number; clave?: boolean };
export type Sub = { ini: number; fin: number; y: number; gancho?: boolean; palabras: Palabra[] };
export type Hora = { ini: number; fin: number; y: number; texto: string };
export type Opciones = { ini: number; fin: number; y: number; items: string[] };
export type CapaProps = {
  frames: number;
  colores: { acento: string; acentoTexto: string; acentoClaro: string; ink: string; oscuro: string };
  subs: Sub[];
  horas: Hora[];
  opciones: Opciones[];
  boton: { t0: number; texto: string } | null;
  portadas?: PortadaRM[]; // 17/12: portada animada con Cinetic (se ve completa desde el fotograma 0)
  cifras?: CifraRM[]; // 17/12: cifra que cae, anillo, brillo y fichas de la enumeracion
};

const COL_OPC = ["#2E7DD7", "#D7263D", "#7DBA2F", "#F6C90E"];

const Subtitulo: React.FC<{ s: Sub; c: CapaProps["colores"] }> = ({ s, c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (t < s.ini || t >= s.fin) return null;
  const local = frame - Math.round(s.ini * fps);
  const largo = s.palabras.map((p) => p.w).join(" ").length;
  const base = s.gancho ? (largo > 26 ? 76 : 88) : largo > 34 ? 58 : 66;
  // gancho: entra con golpe (escala 1.35 -> 1) y sacudon corto
  const golpe = s.gancho ? spring({ frame: local, fps, config: { damping: 9, stiffness: 180 } }) : 1;
  const sac = s.gancho ? Math.sin(local * 2.2) * Math.max(0, 1 - local / 9) * 14 : 0;
  // la palabra que suena = la ultima que ya entro
  let actual = -1;
  s.palabras.forEach((p, i) => {
    if (t >= p.t) actual = i;
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 140,
        width: 800,
        top: s.y,
        height: 300,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        transform: `translateX(${sac}px) scale(${s.gancho ? interpolate(golpe, [0, 1], [1.35, 1]) : 1})`,
      }}
    >
      <div style={{ textAlign: "center", lineHeight: 1.12, fontFamily: "BeVietnam", fontWeight: 700, fontSize: base }}>
        {s.palabras.map((p, i) => {
          const f0 = Math.round(p.t * fps) - frame;
          const pop = spring({ frame: -f0, fps, config: { damping: 11, stiffness: 220 }, durationInFrames: 9 });
          // Estilo karaoke: toda la frase se lee desde el inicio (centrada, sin saltos) y la palabra que suena
          // salta y se pinta del color del reel. Las cifras siempre van en color y un poco mas grandes.
          const visible = true;
          const sonando = i === actual && !s.gancho;
          const destacada = p.clave || i === actual;
          const salto = sonando ? interpolate(pop, [0, 1], [1.28, 1.1]) : 1;
          const esc = salto * (p.clave ? 1.12 : 1);
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                // la escala no empuja a las vecinas: se compensa con margen (aprox. medio ancho de letra por letra)
                margin: `0 ${0.13 * base + (esc - 1) * p.w.length * base * 0.3}px`,
                opacity: visible ? 1 : 0,
                transform: `translateY(${sonando ? interpolate(pop, [0, 1], [-14, 0]) : 0}px) scale(${esc})`,
                color: destacada ? c.acentoClaro : c.ink,
                WebkitTextStroke: `${Math.round(base * 0.2)}px ${c.oscuro}`,
                paintOrder: "stroke fill",
                textShadow: `0 6px 0 ${c.oscuro}`,
              }}
            >
              {p.w}
            </span>
          );
        })}
      </div>
    </div>
  );
};

const HoraPartido: React.FC<{ h: Hora; c: CapaProps["colores"] }> = ({ h, c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (t < h.ini || t >= h.fin) return null;
  const local = frame - Math.round(h.ini * fps);
  const cae = spring({ frame: local, fps, config: { damping: 8, stiffness: 160 } });
  const late = 1 + 0.04 * Math.sin((local / fps) * Math.PI * 2 * 1.2) * (local > 15 ? 1 : 0);
  return (
    <div style={{ position: "absolute", top: h.y, left: 0, width: 1080, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          fontFamily: "Anton",
          fontSize: 78,
          lineHeight: 1,
          padding: "18px 36px",
          borderRadius: 24,
          background: c.acento,
          color: c.acentoTexto,
          transform: `translateY(${interpolate(cae, [0, 1], [-160, 0])}px) rotate(${interpolate(cae, [0, 1], [-8, 0])}deg) scale(${late})`,
          opacity: Math.min(1, local / 3),
          boxShadow: `0 10px 0 ${c.oscuro}`,
        }}
      >
        {h.texto}
      </div>
    </div>
  );
};

const OpcionesFinal: React.FC<{ o: Opciones; c: CapaProps["colores"] }> = ({ o, c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (t < o.ini || t >= o.fin) return null;
  const local = frame - Math.round(o.ini * fps);
  const items = o.items.slice(0, 3).map((x) => x.toUpperCase());
  const ancho = (1080 - 120 - 30 * (items.length - 1)) / Math.max(1, items.length);
  return (
    <div style={{ position: "absolute", top: o.y, left: 60, width: 960, height: 130, display: "flex", gap: 30 }}>
      {items.map((it, k) => {
        const p = spring({ frame: local - 6 - k * 5, fps, config: { damping: 14, stiffness: 200 } });
        const late = 1 + 0.035 * Math.max(0, Math.sin(((local - k * 8) / fps) * Math.PI * 2 * 0.9));
        return (
          <div
            key={k}
            style={{
              width: ancho,
              height: 110,
              marginTop: 10,
              borderRadius: 55,
              background: "rgba(13,20,17,0.9)",
              border: `4px solid ${c.ink}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 22,
              transform: `scale(${p * (local > 20 ? late : 1)})`,
            }}
          >
            <div style={{ width: 52, height: 52, borderRadius: 26, background: COL_OPC[k % 4] }} />
            <div style={{ fontFamily: "BeVietnam", fontWeight: 700, fontSize: it.length > 8 ? 42 : 56, color: c.ink }}>{it}</div>
          </div>
        );
      })}
    </div>
  );
};

const Boton: React.FC<{ t0: number; texto: string }> = ({ t0, texto }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const k = frame / fps - t0;
  if (k < 0) return null;
  const local = frame - Math.round(t0 * fps);
  const entra = spring({ frame: local, fps, config: { damping: 7, stiffness: 170 } });
  const clic = k > 1.1 && k < 1.45 ? 1 - 0.1 * Math.sin(((k - 1.1) / 0.35) * Math.PI) : 1;
  const late = k > 1.5 ? 1 + 0.05 * Math.sin((k - 1.5) * Math.PI * 2 * 1.4) : 1;
  const mano = Math.min(1, Math.max(0, (k - 0.55) / 0.5));
  const anillo = k > 1.1 && k < 1.6 ? (k - 1.1) / 0.5 : -1;
  return (
    <div style={{ position: "absolute", top: 72, right: 60 }}>
      <div
        style={{
          position: "relative",
          background: "#E62117",
          color: "#fff",
          fontFamily: "Anton",
          fontSize: 54,
          lineHeight: 1,
          padding: "21px 38px",
          borderRadius: 48,
          transform: `scale(${entra * clic * late})`,
          boxShadow: "0 8px 0 rgba(0,0,0,0.45)",
        }}
      >
        {texto}
      </div>
      {anillo >= 0 && (
        <div
          style={{
            position: "absolute",
            left: "62%",
            top: "62%",
            width: 60 + 140 * anillo,
            height: 60 + 140 * anillo,
            marginLeft: -(30 + 70 * anillo),
            marginTop: -(30 + 70 * anillo),
            borderRadius: "50%",
            border: "6px solid #fff",
            opacity: 1 - anillo,
          }}
        />
      )}
      {k > 0.55 && (
        <svg
          width="64"
          height="80"
          viewBox="0 0 64 80"
          style={{ position: "absolute", left: "62%", top: "62%", transform: `translate(${120 * (1 - mano)}px, ${90 * (1 - mano)}px) scale(${clic})` }}
        >
          <path d="M4 4 L26 70 L36 46 L60 58 Z" fill="#fff" stroke="#0D1411" strokeWidth="4" strokeLinejoin="round" />
        </svg>
      )}
    </div>
  );
};

export const Capa: React.FC<CapaProps> = (p) => (
  <AbsoluteFill style={{ backgroundColor: "transparent" }}>
    {/* primero portada y cifras: los subtitulos, la hora, las opciones y el boton van siempre encima */}
    <CapaCinetic portadas={p.portadas} cifras={p.cifras} c={p.colores} />
    {p.subs.map((s, i) => (
      <Subtitulo key={`s${i}`} s={s} c={p.colores} />
    ))}
    {p.horas.map((h, i) => (
      <HoraPartido key={`h${i}`} h={h} c={p.colores} />
    ))}
    {p.opciones.map((o, i) => (
      <OpcionesFinal key={`o${i}`} o={o} c={p.colores} />
    ))}
    {p.boton && <Boton t0={p.boton.t0} texto={p.boton.texto} />}
  </AbsoluteFill>
);

// Ejemplo para el Studio (npm run studio) y para la prueba de tiempos.
export const EJEMPLO: CapaProps = {
  frames: 150,
  colores: { acento: "#1F6FC5", acentoTexto: "#0A0A0A", acentoClaro: "#5FA8FF", ink: "#F8F6EE", oscuro: "#0D1411" },
  subs: [
    { ini: 0, fin: 1.6, y: 1170, gancho: true, palabras: [{ w: "IDV", t: 0 }, { w: "ya", t: 0.3 }, { w: "tiene", t: 0.5 }, { w: "DT", t: 0.8 }] },
    { ini: 1.6, fin: 5, y: 1170, palabras: [{ w: "El", t: 1.6 }, { w: "domingo", t: 1.8 }, { w: "a", t: 2.2 }, { w: "las", t: 2.3 }, { w: "15:30", t: 2.5, clave: true }] },
  ],
  horas: [{ ini: 1.6, fin: 5, y: 1050, texto: "DOM 15:30" }],
  opciones: [],
  boton: { t0: 2, texto: "SÍGUENOS" },
};
