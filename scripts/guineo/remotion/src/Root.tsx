import React from "react";
import { Composition } from "remotion";
import { Capa, CapaProps, EJEMPLO } from "./Capa";
import { Animacion, AnimacionProps, EJEMPLO_ANIMACION } from "./Animacion";
import { CapaStickers, StickerRM } from "./Stickers";
import { EJEMPLO_3D, Escena3D, Escena3DProps } from "./Escena3D";

// 18/12: un sticker solo, 400 x 400 y transparente, para sacarlo como GIF (gif.mjs --sticker) en los colores del club.
type StickerProps = { nombre: StickerRM["nombre"]; acento: string; claro: string };
const StickerSolo: React.FC<StickerProps> = ({ nombre, acento, claro }) => (
  <CapaStickers stickers={[{ ini: 0, fin: 99, nombre, x: 200, y: 200, size: 400, loop: false }]} c={{ acento, acentoClaro: claro }} detras={false} />
);

// CapaGuineo: la capa grafica transparente que generar.py monta encima del reel.
// AnimacionCine: el pulido de Guineo Animacion (color, luces en los cortes y efectos Lottie sobre el fondo animado).
// La duracion de cada una sale de sus props.
export const Root: React.FC = () => (
  <>
  <Composition
    id="CapaGuineo"
    component={Capa}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={EJEMPLO.frames}
    defaultProps={EJEMPLO}
    calculateMetadata={({ props }: { props: CapaProps }) => ({ durationInFrames: Math.max(1, props.frames) })}
  />
  <Composition
    id="StickerGuineo"
    component={StickerSolo}
    width={400}
    height={400}
    fps={30}
    durationInFrames={60}
    defaultProps={{ nombre: "alerta", acento: "#F6C90E", claro: "#FFE680" } as StickerProps}
    calculateMetadata={({ props }: { props: StickerProps }) => ({ durationInFrames: props.nombre === "confeti" ? 45 : props.nombre === "check" || props.nombre === "equis" ? 50 : 60 })}
  />
  <Composition
    id="Informe3D"
    component={Escena3D}
    width={1920}
    height={1080}
    fps={25}
    durationInFrames={150}
    defaultProps={EJEMPLO_3D}
    calculateMetadata={({ props }: { props: Escena3DProps }) => ({ durationInFrames: Math.round((props.segundos ?? 6) * 25) })}
  />
    <Composition
      id="AnimacionCine"
      component={Animacion}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={EJEMPLO_ANIMACION.frames}
      defaultProps={EJEMPLO_ANIMACION}
      calculateMetadata={({ props }: { props: AnimacionProps }) => ({
        durationInFrames: Math.max(1, props.frames),
        fps: props.fps || 30,
      })}
    />
  </>
);
