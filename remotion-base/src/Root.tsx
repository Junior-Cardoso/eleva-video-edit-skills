import "./tema.css";
import "@base/fontes";
import { Composition } from "remotion";
import { Fixos, fixosMetadata } from "@base/fixos";
import { composicoes } from "./videos/registro";
import { ElevaVinhetas } from "@vinhetas/eleva-vinhetas/Composicoes";
import { LegendaVertical, legendaMetadata } from "@cuts/LegendaVertical";

// Composições fixas do formato + as de cada vídeo (src/videos/<projeto>/index.tsx, listadas em registro.ts,
// que o render_motion.py regrava sozinho). Palco sempre 1920×1080, 30 fps, fundo transparente.
export const Root = () => (
  <>
    <Composition id="fixos" component={Fixos} durationInFrames={300} fps={30} width={1920} height={1080}
      defaultProps={{ dur: 300, logo: "marca/eleva/logo-eleva-claro.png", rodape: null }} calculateMetadata={fixosMetadata} />
    {/* abertura e encerramento da marca (eleva-entrada-horizontal, eleva-encerramento-horizontal e as verticais):
        os mp4 prontos ficam em kit/marca/eleva/; renderizar de novo só para ajustar */}
    <ElevaVinhetas />
    {/* cortes verticais (/editcuts): legenda palavra por palavra, 1080×1920 transparente */}
    <Composition id="legenda-vertical" component={LegendaVertical} durationInFrames={300} fps={30} width={1080} height={1920}
      defaultProps={{ dur: 300, frases: [] }} calculateMetadata={legendaMetadata} />
    {composicoes.map((c) => (
      <Composition key={c.id} fps={30} width={1920} height={1080} {...c} />
    ))}
  </>
);
