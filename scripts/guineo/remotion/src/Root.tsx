import React from "react";
import { Composition } from "remotion";
import { Capa, CapaProps, EJEMPLO } from "./Capa";
import { MuestraCinetic, MuestraProps, MUESTRA } from "./MuestraCinetic";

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
  {/* Muestra de Cinetic (Mui 17/12): no la usa generar.py */}
  <Composition
    id="MuestraCinetic"
    component={MuestraCinetic}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={MUESTRA.framesA + MUESTRA.framesB}
    defaultProps={MUESTRA}
    calculateMetadata={({ props }: { props: MuestraProps }) => ({ durationInFrames: props.framesA + props.framesB })}
  />
  </>
);
