import React from "react";
import { Composition } from "remotion";
import { Capa, CapaProps, EJEMPLO } from "./Capa";

// Una sola composicion: la capa grafica transparente que generar.py monta encima del reel.
// La duracion sale de los props que escribe generar.py (capa.json).
export const Root: React.FC = () => (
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
);
