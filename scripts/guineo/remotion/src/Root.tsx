import React from "react";
import { Composition } from "remotion";
import { Capa, CapaProps, EJEMPLO } from "./Capa";
import { CapaStickers, StickerRM } from "./Stickers";

// 18/12: un sticker solo, 400 x 400 y transparente, para sacarlo como GIF (gif.mjs --sticker) en los colores del club.
type StickerProps = { nombre: StickerRM["nombre"]; acento: string; claro: string };
const StickerSolo: React.FC<StickerProps> = ({ nombre, acento, claro }) => (
  <CapaStickers stickers={[{ ini: 0, fin: 99, nombre, x: 200, y: 200, size: 400, loop: false }]} c={{ acento, acentoClaro: claro }} detras={false} />
);

// Una sola composicion: la capa grafica transparente que generar.py monta encima del reel.
// La duracion sale de los props que escribe generar.py (capa.json).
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
  </>
);
