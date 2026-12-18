import React from "react";
import { Composition } from "remotion";
import { Capa, CapaProps, EJEMPLO } from "./Capa";
import { Animacion, AnimacionProps, EJEMPLO_ANIMACION } from "./Animacion";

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
