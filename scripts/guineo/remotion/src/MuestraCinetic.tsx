import React from "react";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import { at, ease, expo, live, logScale, mix, settle } from "./cinetic/motion";

// Muestra (Mui 17/12): la portada y la pantalla de cifra del reel de Deyverson rehechas con las curvas de Cinetic.
// La revision de ritmo de Cinetic marco esas dos partes casi quietas (1,4-3,9 s y 8-12 s).
// Solo la capa grafica: los subtitulos y la franja de abajo van igual que siempre (su zona queda libre: 1170-1470).

loadFont({ family: "BigS", url: staticFile("muestra/BigShoulders-Bold.ttf"), weight: "700" });
loadFont({ family: "GMono", url: staticFile("muestra/GeistMono-Bold.ttf"), weight: "700" });

const W = 1080;
const H = 1920;
const BLANCO = "#FFFFFF";
const ROJO = "#C50E2C";
const K = "#0E0F0D";

export type MuestraProps = { fotoPortada: string; fotoCifra: string; framesA: number; framesB: number };
export const MUESTRA: MuestraProps = { fotoPortada: "muestra/deyverson.jpg", fotoCifra: "muestra/estadio-ldu.jpg", framesA: 120, framesB: 136 };

// Letras que suben desde una mascara, una tras otra (entrada exponencial, cola larga, sin rebote).
const Letras: React.FC<{ texto: string; ini: number; paso: number; size: number; color: string; font: string; espacio?: number }> = ({
  texto, ini, paso, size, color, font, espacio = 0,
}) => {
  const f = useCurrentFrame();
  return (
    <div style={{ display: "flex", overflow: "hidden", height: size * 1.04, lineHeight: `${size * 1.04}px` }}>
      {Array.from(texto).map((ch, i) => {
        const p = at(f, ini + i * paso, 22, expo(6));
        return (
          <span key={i} style={{ fontFamily: font, fontSize: size, color, letterSpacing: espacio, display: "inline-block",
            transform: `translateY(${mix(p, size * 1.05, 0)}px) rotate(${mix(p, 6, 0)}deg)`, whiteSpace: "pre" }}>
            {ch}
          </span>
        );
      })}
    </div>
  );
};

// Linea que se descubre de izquierda a derecha (barrido con mascara), y luego respira.
const Barrido: React.FC<{ ini: number; children: React.ReactNode }> = ({ ini, children }) => {
  const f = useCurrentFrame();
  const p = at(f, ini, 20, ease.out);
  return <div style={{ clipPath: `inset(0 ${mix(p, 100, 0)}% 0 0)`, transform: `translateX(${mix(p, -40, 0)}px)` }}>{children}</div>;
};

const Portada: React.FC<{ foto: string; dur: number }> = ({ foto, dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  // foto: zoom parejo en escala logaritmica (1 -> 1.14) mas deriva lenta: nunca queda quieta
  const z = logScale(1.0, 1.26, f / dur);
  const lv = live(f, { fps, drift: 6, push: 0, roll: 0.15, seed: 3 });
  const bloque = at(f, 0, 24, expo(6)); // bloque de color baja desde arriba
  const banda = at(f, 10, 24, expo(6)); // franja de abajo sube
  const salida = at(f, dur - 14, 14, ease.expoIn); // al final el bloque se va hacia arriba (entrega a la escena 2)
  const grupo = live(f, { fps, drift: 2.5, push: 0.004, roll: 0.05, seed: 9 });
  const puntos: React.ReactNode[] = [];
  for (let y = 560; y < 900; y += 26) {
    for (let x = 0; x < W; x += 26) {
      const borde = 600 + (760 - 600) * (1 - x / W);
      if (y <= borde) continue;
      const base = 10 * Math.max(0, 1 - (y - borde) / 200);
      // la trama aparece en ola de izquierda a derecha y despues late suave
      const ola = at(f, 8 + (x / W) * 18, 16, ease.out);
      const late = 1 + 0.12 * Math.sin(f / 9 - x / 140);
      const r = base * ola * late;
      if (r > 0.8) puntos.push(<circle key={`${x}-${y}`} cx={x} cy={y} r={r} fill={BLANCO} />);
    }
  }
  return (
    <AbsoluteFill style={{ backgroundColor: K, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${lv.x}px, ${lv.y + 300}px) scale(${z * 1.2}) rotate(${lv.rotate}deg)`, transformOrigin: "75% 30%" }}>
        <Img src={staticFile(foto)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "75% 38%" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ transform: `translateY(${mix(salida, 0, -900)}px)` }}>
        <AbsoluteFill style={{ transform: `translateY(${mix(bloque, -820, 0)}px)` }}>
          <svg width={W} height={H} style={{ position: "absolute" }}>
            <polygon points={`0,0 ${W},0 ${W},600 0,760`} fill={BLANCO} />
            {puntos}
          </svg>
        </AbsoluteFill>
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 760, transform: grupo.transform }}>
          <div style={{ position: "absolute", left: 70, top: 96, fontFamily: "GMono", fontSize: 32, color: ROJO,
            opacity: at(f, 12, 14, ease.linear), transform: `translateY(${mix(at(f, 12, 18), 10, 0)}px)` }}>
            LIGAPRO · MERCADO
          </div>
          <div style={{ position: "absolute", right: 70, top: 96, fontFamily: "GMono", fontSize: 32, color: ROJO,
            opacity: at(f, 16, 14, ease.linear), transform: `translateY(${mix(at(f, 16, 18), 10, 0)}px)` }}>
            16.12.2026
          </div>
          <div style={{ position: "absolute", left: 60, top: 150 }}>
            <div style={{ position: "relative" }}>
              <Letras texto="DEYVERSON" ini={6} paso={2} size={230} color={ROJO} font="BigS" />
              {/* segundo golpe a mitad de la portada: un brillo cruza el nombre */}
              <div style={{ position: "absolute", inset: 0, overflow: "hidden", mixBlendMode: "screen", pointerEvents: "none" }}>
                <div style={{ position: "absolute", top: -40, bottom: -40, width: 180, left: mix(at(f, 52, 26, ease.inOut), -260, 1100),
                  background: "linear-gradient(100deg, transparent, rgba(255,210,215,.95), transparent)", transform: "skewX(-18deg)" }} />
              </div>
            </div>
            <Barrido ini={24}><div style={{ fontFamily: "BigS", fontSize: 120, lineHeight: "122px", color: ROJO }}>SE DESPIDIÓ</div></Barrido>
            <Barrido ini={31}><div style={{ fontFamily: "BigS", fontSize: 120, lineHeight: "122px", color: ROJO }}>DE LIGA</div></Barrido>
          </div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ transform: `translateY(${mix(banda, 520, 0) + mix(salida, 0, 520)}px)` }}>
        <svg width={W} height={H} style={{ position: "absolute" }}>
          <polygon points={`0,1560 ${W},1440 ${W},${H} 0,${H}`} fill={ROJO} />
        </svg>
        <div style={{ position: "absolute", left: 70, top: H - 260, display: "flex", gap: 22 }}>
          {["¿A", "QUIÉN", "LE", "HABLÓ?"].map((w, i) => {
            const p = at(f, 26 + i * 4, 18, expo(6));
            return (
              <span key={w} style={{ fontFamily: "BigS", fontSize: 84, color: BLANCO, display: "inline-block",
                opacity: Math.min(1, p * 2), transform: `translateY(${mix(p, 40, 0)}px) scale(${mix(p, 1.25, 1)})` }}>{w}</span>
            );
          })}
        </div>
        <div style={{ position: "absolute", left: 70, top: H - 168, height: 8, borderRadius: 4, background: BLANCO,
          width: mix(at(f, 64, 22, expo(6)), 0, 720) }} />
        <div style={{ position: "absolute", left: 70, top: H - 120, fontFamily: "GMono", fontSize: 32, color: BLANCO,
          opacity: at(f, 40, 14, ease.linear) }}>
          @GUINEOCOMUNICACIONES
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Ficha de la enumeracion: cae desde arriba de a una (regla de Mui) y aterriza firme, sin rebote (Cinetic: los datos no rebotan).
const Ficha: React.FC<{ ini: number; num: string; texto: string; x: number }> = ({ ini, num, texto, x }) => {
  const f = useCurrentFrame();
  const p = at(f, ini, 20, expo(7));
  const golpe = f >= ini + 9 ? 1 - settle(f, ini + 9, 4) : 0; // aplaste corto al tocar
  if (f < ini) return null;
  // carril propio debajo de "GOLES EN 2026": la ficha cae dentro de el y nunca pasa por encima del texto ni de la cifra
  return (
    <div style={{ position: "absolute", left: x - 20, top: 975, height: 190, width: 640, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 20, top: 35, height: 120, display: "flex", alignItems: "center", gap: 14,
        padding: "0 26px", borderRadius: 18, background: ROJO, boxShadow: "0 10px 30px rgba(0,0,0,.35)",
        transform: `translateY(${mix(p, -190, 0)}px) scale(${1 + 0.05 * golpe}, ${1 - 0.08 * golpe})`, transformOrigin: "50% 100%" }}>
        <span style={{ fontFamily: "BigS", fontSize: 100, color: BLANCO }}>{num}</span>
        <span style={{ fontFamily: "BigS", fontSize: 54, color: BLANCO, letterSpacing: 1 }}>{texto}</span>
      </div>
    </div>
  );
};

const Cifra: React.FC<{ foto: string; dur: number }> = ({ foto, dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  // paneo a la derecha con curva de viaje (sale y llega en reposo) mas deriva
  const pan = mix(at(f, 0, dur, ease.expoInOut), 0, -130); // con z >= 1.3 sobra margen: nunca asoma el borde negro
  const empuje = logScale(1, 1.1, at(f, 90, dur - 90, ease.inOut));
  const lv = live(f, { fps, drift: 4, push: 0, seed: 5 });
  const z = logScale(1.3, 1.4, f / dur);
  const cae = at(f, 4, 22, expo(7)); // el 8 cae y aterriza firme
  const aplaste = f >= 14 ? 1 - settle(f, 14, 5) : 0;
  const onda = at(f, 14, 26, ease.out); // anillo de luz al tocar
  const respira = live(f, { fps, drift: 3, push: 0.006, breath: 0.006, roll: 0.08, start: 26, seed: 11 });
  return (
    <AbsoluteFill style={{ backgroundColor: K, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${pan + lv.x}px, ${lv.y}px) scale(${z})`, filter: "brightness(.5)" }}>
        <Img src={staticFile(foto)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 0, top: 300, width: W, height: 520, display: "flex", justifyContent: "center", alignItems: "flex-end" }}>
        <div style={{ position: "absolute", left: W / 2 - 230, top: 260, width: 460, height: 460, borderRadius: "50%",
          border: `${mix(onda, 18, 0)}px solid rgba(255,255,255,${mix(onda, 0.7, 0)})`, transform: `scale(${mix(onda, 0.3, 1.5)})`,
          opacity: f >= 14 ? 1 : 0 }} />
        <div style={{ transform: `translateY(${mix(cae, -900, 0)}px) ${respira.transform} scale(${empuje})`, position: "relative" }}>
          {/* brillo solo sobre la cifra (texto recortado), no sobre el estadio */}
          <div style={{ position: "absolute", inset: 0, zIndex: 2, fontFamily: "BigS", fontSize: 430, lineHeight: "430px", color: "transparent",
            backgroundImage: "linear-gradient(100deg, transparent 40%, rgba(246,201,14,.95) 50%, transparent 60%)", backgroundSize: "300% 100%",
            backgroundPosition: `${mix(at(f, 102, 22, ease.inOut), 100, 0)}% 0`, WebkitBackgroundClip: "text", backgroundClip: "text",
            transform: `scale(${1 + 0.06 * aplaste}, ${1 - 0.12 * aplaste})`, transformOrigin: "50% 100%" }}>8</div>
          <div style={{ fontFamily: "BigS", fontSize: 430, lineHeight: "430px", color: BLANCO, textShadow: "0 12px 40px rgba(0,0,0,.45)",
            transform: `scale(${1 + 0.06 * aplaste}, ${1 - 0.12 * aplaste})`, transformOrigin: "50% 100%" }}>8</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, top: 880, width: W, display: "flex", justifyContent: "center" }}>
        <Letras texto="GOLES EN 2026" ini={18} paso={1.5} size={72} color={BLANCO} font="BigS" espacio={2} />
      </div>
      <Ficha ini={34} num="6" texto="LIGAPRO" x={90} />
      <Ficha ini={76} num="2" texto="LIBERTADORES" x={450} />
    </AbsoluteFill>
  );
};

export const MuestraCinetic: React.FC<MuestraProps> = ({ fotoPortada, fotoCifra, framesA, framesB }) => (
  <AbsoluteFill style={{ backgroundColor: K }}>
    <Sequence from={0} durationInFrames={framesA}>
      <Portada foto={fotoPortada} dur={framesA} />
    </Sequence>
    <Sequence from={framesA} durationInFrames={framesB}>
      <Cifra foto={fotoCifra} dur={framesB} />
    </Sequence>
  </AbsoluteFill>
);
