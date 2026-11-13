import "./radar-tema.css";
import "./fontes";
import { Composition } from "remotion";
import { Vinheta, VINHETA_TOTAL } from "./videos/kit-vinhetas/Vinheta";
import { Encerramento, ENCERRAMENTO_TOTAL } from "./videos/kit-vinhetas/Encerramento";
import { Demo as KitCameraDemo, TOTAL as KitCameraDemo_TOTAL } from "./videos/kit-camera-demo/Demo";
import { Demo, TOTAL } from "./videos/demo1min/Demo";
import { Video as V20261110AtrairEReterPessoas, TOTAL as V20261110AtrairEReterPessoas_TOTAL } from "./videos/2026-11-10_Atrair-e-reter-pessoas/Video";

export const Root = () => (
  <>
    <Composition id="v20261109-demo1min" component={Demo} durationInFrames={TOTAL} fps={30} width={1920} height={1080} />
    <Composition id="v20261110-atrair-e-reter-pessoas" component={V20261110AtrairEReterPessoas} durationInFrames={V20261110AtrairEReterPessoas_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="kit-camera-demo" component={KitCameraDemo} durationInFrames={KitCameraDemo_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="kit-vinheta-vertical" component={Vinheta} durationInFrames={VINHETA_TOTAL} fps={30} width={1080} height={1920} defaultProps={{ vivo: 1 }} />
    <Composition id="kit-vinheta-horizontal" component={Vinheta} durationInFrames={VINHETA_TOTAL} fps={30} width={1920} height={1080} defaultProps={{ vivo: 1 }} />
    <Composition id="kit-encerramento-vertical" component={Encerramento} durationInFrames={ENCERRAMENTO_TOTAL} fps={30} width={1080} height={1920} defaultProps={{ vivo: 1 }} />
    <Composition id="kit-encerramento-horizontal" component={Encerramento} durationInFrames={ENCERRAMENTO_TOTAL} fps={30} width={1920} height={1080} defaultProps={{ vivo: 1 }} />
  </>
);
