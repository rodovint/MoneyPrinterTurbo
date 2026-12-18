import React, { useMemo } from "react";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { loadFont } from "@remotion/fonts";
import { AbsoluteFill, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";

// 18/12 (Mui: three.js para escenas 3D en los informes especiales). Apertura 3D de un informe, 16:9:
// estadio con las tribunas en los colores del club, torres de luz y un trofeo dorado que gira, con camara
// que entra en profundidad, luces y sombras. Encima, la etiqueta "INFORME ESPECIAL" y el titulo en verde y
// negro (regla de Mui del 13/12). Todo se mueve con useCurrentFrame (skill de Remotion: nada de useFrame).
loadFont({ family: "Anton", url: staticFile("Anton.ttf") });

export type Escena3DProps = {
  titulo: string;
  subtitulo?: string;
  objeto: "trofeo" | "estadio"; // trofeo: la copa al centro; estadio: vuelo sobre la cancha vacia
  acento: string; // color principal del club (tribunas)
  acento2: string; // segundo color del club (franjas de las tribunas)
  segundos?: number;
};

const VERDE = "#78C828";
const NEGRO = "#0D1411";
const ORO = "#E8B931";

// Perfil de la copa: se gira con LatheGeometry (como un torno).
const perfilCopa = () => {
  const p: [number, number][] = [
    [0, 0], [0.9, 0], [0.9, 0.18], [0.62, 0.26], [0.55, 0.42], [0.22, 0.55], [0.16, 0.9], [0.2, 1.05],
    [0.42, 1.18], [0.78, 1.5], [0.95, 1.95], [1.0, 2.35], [0.94, 2.4], [0.86, 2.36], [0.82, 1.98], [0.66, 1.6],
    [0, 1.45],
  ];
  return p.map(([x, y]) => new THREE.Vector2(x, y));
};

const Trofeo: React.FC<{ giro: number; subida: number }> = ({ giro, subida }) => {
  const perfil = useMemo(perfilCopa, []);
  return (
    <group position={[0, subida, 0]} rotation={[0, giro, 0]}>
      {/* pedestal negro */}
      <mesh position={[0, -0.35, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[1.25, 1.4, 0.7, 48]} />
        <meshStandardMaterial color="#141414" roughness={0.35} metalness={0.2} />
      </mesh>
      <mesh castShadow receiveShadow>
        <latheGeometry args={[perfil, 96]} />
        <meshStandardMaterial color={ORO} metalness={0.85} roughness={0.22} side={THREE.DoubleSide} />
      </mesh>
      {/* asas */}
      {[1, -1].map((l) => (
        <mesh key={l} position={[l * 1.02, 1.85, 0]} rotation={[0, 0, l * 0.25]} castShadow>
          <torusGeometry args={[0.36, 0.07, 16, 48, Math.PI * 1.25]} />
          <meshStandardMaterial color={ORO} metalness={0.85} roughness={0.22} />
        </mesh>
      ))}
    </group>
  );
};

// Tribunas: anillos de grada que suben hacia afuera, con franjas en los dos colores del club.
const Estadio: React.FC<{ acento: string; acento2: string; luces: number }> = ({ acento, acento2, luces }) => {
  const tramos = 24;
  return (
    <group>
      {/* cancha con franjas de corte de cesped */}
      {Array.from({ length: 10 }).map((_, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[-9 + i * 2 + 1, -0.7, 0]} receiveShadow>
          <planeGeometry args={[2, 13]} />
          <meshStandardMaterial color={i % 2 ? "#2F7D32" : "#37903A"} roughness={0.95} />
        </mesh>
      ))}
      {/* lineas de la cancha */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.69, 0]}>
        <ringGeometry args={[1.8, 1.9, 64]} />
        <meshBasicMaterial color="#F8F6EE" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.69, 0]}>
        <planeGeometry args={[0.1, 13]} />
        <meshBasicMaterial color="#F8F6EE" />
      </mesh>
      {/* gradas: 3 bandejas, cada una partida en tramos de dos colores */}
      {[0, 1, 2].map((b) =>
        Array.from({ length: tramos }).map((_, k) => (
          <mesh key={`${b}-${k}`} position={[0, -0.2 + b * 1.6, 0]} scale={[1.35, 1, 1]} receiveShadow castShadow>
            <cylinderGeometry args={[13.5 + b * 2.4, 12 + b * 2.4, 1.6, 6, 1, true, (k / tramos) * Math.PI * 2, (Math.PI * 2) / tramos]} />
            <meshStandardMaterial color={(k + b) % 2 ? acento : acento2} roughness={0.7} side={THREE.DoubleSide} />
          </mesh>
        )),
      )}
      {/* torres de luz en las 4 esquinas: se encienden una por una */}
      {/* fuera del recorrido de la camara (que barre de -0,9 a 0,35 rad): nunca le pasa por delante */}
      {[1.35, 2.3, -2.3, -1.75].map((a) => [Math.sin(a) * 26 / 19, Math.cos(a)]).map(([x, z], i) => {
        const on = interpolate(luces, [i * 0.18, i * 0.18 + 0.15], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return (
          <group key={i} position={[x * 19, 0, z * 19]}>
            <mesh position={[0, 5, 0]} castShadow>
              <boxGeometry args={[0.35, 11, 0.35]} />
              <meshStandardMaterial color="#2A2A2A" />
            </mesh>
            <mesh position={[0, 10.8, 0]} rotation={[0, Math.atan2(-x, -z), 0]}>
              <boxGeometry args={[2.4, 1.3, 0.3]} />
              <meshStandardMaterial color="#FFFFFF" emissive="#FFF6D8" emissiveIntensity={on * 2.2} />
            </mesh>
            <pointLight position={[-x * 1.5, 9.5, -z * 1.5]} intensity={on * 220} distance={45} decay={1.6} color="#FFF3D6" />
          </group>
        );
      })}
    </group>
  );
};

export const Escena3D: React.FC<Escena3DProps> = ({ titulo, subtitulo, objeto, acento, acento2 }) => {
  const frame = useCurrentFrame();
  const { width, height, fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const fin = durationInFrames / fps;
  const suave = Easing.bezier(0.16, 1, 0.3, 1);

  // camara: entra desde arriba y lejos, baja girando hacia el centro (profundidad, nunca quieta)
  const p = interpolate(t, [0, fin], [0, 1], { easing: Easing.bezier(0.45, 0, 0.2, 1), extrapolateRight: "clamp" });
  const ang = interpolate(p, [0, 1], [-0.9, 0.35]);
  const radio = interpolate(p, [0, 1], objeto === "trofeo" ? [30, 7.5] : [34, 18]);
  const alto = interpolate(p, [0, 1], objeto === "trofeo" ? [16, 2.8] : [20, 7]);
  const mira = objeto === "trofeo" ? 1.3 : 0;
  const luces = interpolate(t, [0.2, 1.4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const subida = objeto === "trofeo" ? interpolate(t, [0.6, 1.8], [-3.2, 0], { easing: suave, extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : -20;

  // textos: etiqueta y titulo entran despues de que se encienden las luces (sin tapar la copa: van abajo a la izquierda)
  const eTag = interpolate(t, [1.4, 1.8], [0, 1], { easing: suave, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const eTit = interpolate(t, [1.6, 2.1], [0, 1], { easing: suave, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const eSub = interpolate(t, [2.0, 2.5], [0, 1], { easing: suave, extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#06090A" }}>
      <ThreeCanvas
        width={width}
        height={height}
        shadows
        camera={{ fov: 38, near: 0.1, far: 200, position: [0, 16, 30] }}
        gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace }}
      >
        <CamaraQueMira x={Math.sin(ang) * radio} y={alto} z={Math.cos(ang) * radio} mira={mira} corre={objeto === "trofeo" ? 520 * eTit : 0} />
        <color attach="background" args={["#06090A"]} />
        <fog attach="fog" args={["#06090A", 25, 70]} />
        <ambientLight intensity={0.25 + 0.25 * luces} />
        <hemisphereLight args={["#BFD8FF", "#1B2A12", 0.35 * luces]} />
        <directionalLight position={[8, 14, 6]} intensity={1.6 * luces} castShadow shadow-mapSize={[2048, 2048]}
          shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} />
        {/* luz de borde calida detras de la copa: separa el objeto del fondo */}
        <pointLight position={[-4, 4, -5]} intensity={60 * luces} color="#FFD27A" />
        <Estadio acento={acento} acento2={acento2} luces={luces} />
        {objeto === "trofeo" && <Trofeo giro={t * 0.9} subida={subida} />}
      </ThreeCanvas>
      {/* viñeta para que el texto se lea */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.65) 100%)" }} />
      <div style={{ position: "absolute", left: 90, bottom: 120, display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 18 }}>
        <div style={{ fontFamily: "Anton", fontSize: 40, letterSpacing: 2, background: VERDE, color: NEGRO, padding: "6px 18px", borderRadius: 6,
          opacity: eTag, transform: `translateX(${(1 - eTag) * -60}px)` }}>INFORME ESPECIAL</div>
        <div style={{ fontFamily: "Anton", fontSize: 104, lineHeight: 1.05, background: VERDE, color: NEGRO, padding: "8px 30px 14px",
          border: `8px solid ${NEGRO}`, maxWidth: 1150, opacity: eTit, transform: `translateY(${(1 - eTit) * 50}px)` }}>{titulo.toUpperCase()}</div>
        {subtitulo ? (
          <div style={{ fontFamily: "Anton", fontSize: 46, color: "#F8F6EE", opacity: eSub, textShadow: "0 3px 10px rgba(0,0,0,0.8)" }}>{subtitulo.toUpperCase()}</div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

// La camara se mueve por props (cuadro a cuadro) y siempre mira al centro.
const CamaraQueMira: React.FC<{ x: number; y: number; z: number; mira: number; corre: number }> = ({ x, y, z, mira, corre }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const size = useThree((s) => s.size);
  // corre el encuadre a la derecha: el objeto queda en el tercio derecho y el titulo (abajo a la izquierda) no lo tapa
  if (corre) camera.setViewOffset(size.width, size.height, -corre, 0, size.width, size.height);
  else camera.clearViewOffset();
  camera.position.set(x, y, z);
  camera.lookAt(0, mira, 0);
  camera.updateProjectionMatrix();
  return null;
};

export const EJEMPLO_3D: Escena3DProps = {
  titulo: "¿Salvación o condena?",
  subtitulo: "Las SAD en el fútbol ecuatoriano",
  objeto: "trofeo",
  acento: "#78C828", // tema general: colores de Guineo (si el informe es de un club, sus colores)
  acento2: "#1B1F1C",
  segundos: 6,
};
