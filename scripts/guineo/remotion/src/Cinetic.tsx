import React from "react";
import { Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import { at, ease, expo, live, mix, settle } from "./cinetic/motion";

// Mui 17/12: movimiento de Cinetic (github.com/Leonxlnx/cinetic, MIT) en TODOS los reels de Guineo.
// La portada y la pantalla de cifra ya no son tarjetas quietas: aqui se dibujan encima del fondo que arma generar.py.
// Reglas que se mantienen: la portada se ve COMPLETA desde el fotograma 0 (gancho sin fundido, RECURSOS.md),
// nada tapa a nada (las fichas caen en su propio carril) y la zona del subtitulo queda libre.

loadFont({ family: "BigS", url: staticFile("BigShoulders-Bold.ttf"), weight: "700" });
loadFont({ family: "GMono", url: staticFile("GeistMono-Bold.ttf"), weight: "700" });

const W = 1080;
const H = 1920;
const FPS = 30;

export type PortadaRM = {
  ini: number; fin: number; sobre: string; fecha: string; pie: string;
  lineas: { t: string; size: number }[];
  bloque: string; tinta: string; franja: string; tinta2: string;
};
export type Ficha = { num: string; texto: string; t: number };
export type CifraRM = {
  ini: number; fin: number; y: number; valor: string; size: number;
  texto: string[]; textoSize: number; textoY: number; contar: boolean;
  fichas: Ficha[]; fichasY: number;
};
type Colores = { acento: string; acentoTexto: string; acentoClaro: string; ink: string; oscuro: string };

const claro = (hex: string) => {
  const n = parseInt(hex.replace("#", ""), 16);
  return ((n >> 16) & 255) * 0.299 + ((n >> 8) & 255) * 0.587 + (n & 255) * 0.114 > 200;
};

// Brillo que cruza un texto, recortado a las letras (no ensucia el fondo).
const Brillo: React.FC<{ texto: string; style: React.CSSProperties; p: number; color: string }> = ({ texto, style, p, color }) => (
  <div style={{ ...style, position: "absolute", inset: 0, color: "transparent", WebkitTextFillColor: "transparent",
    backgroundImage: `linear-gradient(100deg, transparent 42%, ${color} 50%, transparent 58%)`, backgroundSize: "300% 100%",
    backgroundPosition: `${mix(p, 100, 0)}% 0`, WebkitBackgroundClip: "text", backgroundClip: "text", pointerEvents: "none" }}>
    {texto}
  </div>
);

const Portada: React.FC<{ p: PortadaRM; dur: number }> = ({ p, dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const salida = dur > 50 ? at(f, dur - 12, 12, ease.in) : 0; // al final el bloque sube y la franja baja (entrega a la escena 2)
  const grupo = live(f, { fps, drift: 2.5, push: 0.004, roll: 0.04, seed: 9 }); // el titular respira, nunca quieto
  const glint1 = at(f, Math.min(18, dur * 0.2), 24, ease.inOut);
  const glint2 = at(f, Math.max(40, dur * 0.55), 24, ease.inOut);
  const brillo = claro(p.tinta) ? "rgba(246,201,14,.95)" : "rgba(255,255,255,.9)";
  const puntos: React.ReactNode[] = [];
  for (let y = 560; y < 900; y += 26) {
    for (let x = 0; x < W; x += 26) {
      const borde = 600 + (760 - 600) * (1 - x / W);
      if (y <= borde) continue;
      const base = 10 * Math.max(0, 1 - (y - borde) / 200);
      const r = base * (1 + 0.22 * Math.sin(f / 7 - x / 120 - y / 90)); // la trama late en ola
      if (r > 0.8) puntos.push(<circle key={`${x}-${y}`} cx={x} cy={y} r={r} fill={p.bloque} />);
    }
  }
  const pal = p.pie ? p.pie.split(/\s+/) : [];
  let y0 = 150;
  return (
    <>
      <div style={{ position: "absolute", inset: 0, transform: `translateY(${mix(salida, 0, -900)}px)` }}>
        <svg width={W} height={H} style={{ position: "absolute" }}>
          <polygon points={`0,0 ${W},0 ${W},600 0,760`} fill={p.bloque} />
          {puntos}
        </svg>
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 760, transform: grupo.transform }}>
          <div style={{ position: "absolute", left: 70, top: 96, fontFamily: "GMono", fontSize: 32, color: p.tinta }}>{p.sobre}</div>
          {p.fecha && <div style={{ position: "absolute", right: 70, top: 96, fontFamily: "GMono", fontSize: 32, color: p.tinta }}>{p.fecha}</div>}
          {p.lineas.map((l, k) => {
            const top = y0;
            y0 += Math.round(l.size * 1.02);
            const st: React.CSSProperties = { fontFamily: "BigS", fontSize: l.size, lineHeight: `${l.size * 1.04}px`, whiteSpace: "pre" };
            // segundo golpe: cada linea da un pequeno salto en cadena y la primera recibe dos brillos
            const salto = 1 - settle(f, 10 + k * 5, 5);
            return (
              <div key={k} style={{ position: "absolute", left: 60, top, transform: `translateY(${-6 * salto * (f >= 10 + k * 5 ? 1 : 0)}px)` }}>
                <div style={{ ...st, color: p.tinta }}>{l.t}</div>
                {k === 0 && <Brillo texto={l.t} style={st} p={glint1} color={brillo} />}
                {k === 0 && <Brillo texto={l.t} style={st} p={glint2} color={brillo} />}
              </div>
            );
          })}
        </div>
      </div>
      <div style={{ position: "absolute", inset: 0, transform: `translateY(${mix(salida, 0, 520)}px)` }}>
        <svg width={W} height={H} style={{ position: "absolute" }}>
          <polygon points={`0,1560 ${W},1440 ${W},${H} 0,${H}`} fill={p.franja} />
        </svg>
        {pal.length > 0 && (
          <div style={{ position: "absolute", left: 70, top: H - 260, display: "flex", gap: 22 }}>
            {pal.map((w, i) => {
              const golpe = 1 - settle(f, 8 + i * 4, 4); // las palabras laten de a una
              return (
                <span key={i} style={{ fontFamily: "BigS", fontSize: 84, color: p.tinta2, display: "inline-block",
                  transform: `scale(${1 + 0.14 * golpe * (f >= 8 + i * 4 ? 1 : 0)})`, transformOrigin: "50% 80%" }}>{w}</span>
              );
            })}
          </div>
        )}
        {pal.length > 0 && (
          <div style={{ position: "absolute", left: 70, top: H - 168, height: 8, borderRadius: 4, background: p.tinta2,
            width: mix(at(f, Math.min(30, dur * 0.35), 22, expo(6)), 0, 720) }} />
        )}
        <div style={{ position: "absolute", left: 70, top: H - 120, fontFamily: "GMono", fontSize: 32, color: p.tinta2 }}>@GUINEOCOMUNICACIONES</div>
      </div>
    </>
  );
};

// Ficha de una enumeracion: cae desde arriba en su propio carril (no pasa por encima del texto) y aterriza firme.
const FichaRM: React.FC<{ fi: Ficha; x: number; y: number; ini: number; c: Colores; num: number; txt: number }> = ({ fi, x, y, ini, c, num, txt }) => {
  const f = useCurrentFrame();
  if (f < ini) return null;
  const p = at(f, ini, 20, expo(7));
  const golpe = f >= ini + 7 ? 1 - settle(f, ini + 7, 4) : 0;
  return (
    <div style={{ position: "absolute", left: x - 20, top: y, height: 132, width: 700, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 20, top: 10, height: 110, display: "flex", alignItems: "center", gap: 12,
        padding: "0 24px", borderRadius: 18, background: c.acento, boxShadow: `0 8px 0 ${c.oscuro}`,
        transform: `translateY(${mix(p, -150, 0)}px) scale(${1 + 0.05 * golpe}, ${1 - 0.08 * golpe})`, transformOrigin: "50% 100%" }}>
        <span style={{ fontFamily: "Anton", fontSize: num, color: c.acentoTexto, lineHeight: 1 }}>{fi.num}</span>
        <span style={{ fontFamily: "BeVietnam", fontWeight: 700, fontSize: txt, color: c.acentoTexto }}>{fi.texto}</span>
      </div>
    </div>
  );
};

const Cifra: React.FC<{ k: CifraRM; c: Colores; dur: number }> = ({ k, c, dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cae = at(f, 2, 22, expo(7)); // la cifra cae y aterriza firme
  const toca = 10;
  const aplaste = f >= toca ? 1 - settle(f, toca, 5) : 0;
  const onda = at(f, toca, 26, ease.out); // anillo de luz al tocar
  const respira = live(f, { fps, drift: 3, push: 0.006, breath: 0.006, roll: 0.08, start: 24, seed: 11 });
  const empuje = 1 + 0.08 * at(f, 40, Math.max(1, dur - 40), ease.inOut);
  const n = Number(k.valor.replace(/\./g, "").replace(",", "."));
  const entero = /^\d{1,7}$/.test(k.valor.replace(/\./g, ""));
  let mostrar = k.valor;
  if (k.contar && entero && f < 26) {
    const v = Math.round(n * at(f, 0, 26, ease.out));
    mostrar = k.valor.includes(".") ? v.toLocaleString("es-EC") : String(v);
  }
  const st: React.CSSProperties = { fontFamily: "Anton", fontSize: k.size, lineHeight: `${k.size * 1.18}px`, whiteSpace: "pre", textAlign: "center" };
  const glint = at(f, Math.max(36, dur * 0.6), 22, ease.inOut);
  // fichas en fila; si no entran en 900 px, se achican
  const anchoDe = (fi: Ficha, s: number) => 48 + 12 + fi.num.length * s * 0.48 + fi.texto.length * s * 0.33;
  let s = 100;
  while (s > 60 && k.fichas.reduce((a, fi) => a + anchoDe(fi, s) + 30, 0) > 940) s -= 6;
  let x = 90;
  const xs = k.fichas.map((fi) => { const x0 = x; x += anchoDe(fi, s) + 30; return x0; });
  const centro = (W - (x - 30 - 90)) / 2 - 90; // la fila va centrada
  return (
    <>
      <div style={{ position: "absolute", left: W / 2 - 230, top: k.y + 60 + k.size * 0.6 - 230, width: 460, height: 460, borderRadius: "50%",
        border: `${mix(onda, 18, 0)}px solid ${c.acentoClaro}`, opacity: f >= toca ? mix(onda, 0.8, 0) : 0, transform: `scale(${mix(onda, 0.3, 1.5)})` }} />
      <div style={{ position: "absolute", left: 0, width: W, top: k.y + 60, display: "flex", justifyContent: "center" }}>
        <div style={{ position: "relative", transform: `translateY(${mix(cae, -900, 0)}px) ${respira.transform} scale(${empuje})` }}>
          <div style={{ transform: `scale(${1 + 0.06 * aplaste}, ${1 - 0.12 * aplaste})`, transformOrigin: "50% 100%", position: "relative" }}>
            <div style={{ ...st, color: c.acentoClaro, textShadow: `0 12px 40px rgba(0,0,0,.45)` }}>{mostrar}</div>
            <Brillo texto={mostrar} style={st} p={glint} color="rgba(255,255,255,.95)" />
          </div>
        </div>
      </div>
      {k.texto.map((l, i) => (
        <div key={i} style={{ position: "absolute", left: 0, width: W, top: k.textoY + i * k.textoSize * 1.4, display: "flex", justifyContent: "center",
          overflow: "hidden", height: k.textoSize * 1.4 }}>
          {Array.from(l).map((ch, j) => {
            const p = at(f, 12 + i * 6 + j * 1.2, 22, expo(6));
            return (
              <span key={j} style={{ fontFamily: "BeVietnam", fontWeight: 700, fontSize: k.textoSize, color: c.ink, whiteSpace: "pre", display: "inline-block",
                transform: `translateY(${mix(p, k.textoSize * 1.4, 0)}px)`, textShadow: `0 4px 0 ${c.oscuro}` }}>{ch}</span>
            );
          })}
        </div>
      ))}
      {k.fichas.map((fi, i) => (
        <FichaRM key={i} fi={fi} x={xs[i] + centro} y={k.fichasY} ini={Math.round((fi.t - k.ini) * FPS)} c={c} num={s} txt={Math.round(s * 0.5)} />
      ))}
    </>
  );
};

export const CapaCinetic: React.FC<{ portadas?: PortadaRM[]; cifras?: CifraRM[]; c: Colores }> = ({ portadas = [], cifras = [], c }) => (
  <>
    {portadas.map((p, i) => {
      const d = Math.max(1, Math.round((p.fin - p.ini) * FPS));
      return <Sequence key={`p${i}`} from={Math.round(p.ini * FPS)} durationInFrames={d} layout="none"><Portada p={p} dur={d} /></Sequence>;
    })}
    {cifras.map((k, i) => {
      const d = Math.max(1, Math.round((k.fin - k.ini) * FPS));
      return <Sequence key={`c${i}`} from={Math.round(k.ini * FPS)} durationInFrames={d} layout="none"><Cifra k={k} c={c} dur={d} /></Sequence>;
    })}
  </>
);
