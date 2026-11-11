import "./tema.css";
import "@base/fontes";
import { Composition } from "remotion";
import { Fixos, fixosMetadata } from "@base/fixos";
import { composicoes } from "./videos/registro";

// Composições fixas do formato + as de cada vídeo (src/videos/<projeto>/index.tsx, listadas em registro.ts,
// que o render_motion.py regrava sozinho). Palco sempre 1920×1080, 30 fps, fundo transparente.
export const Root = () => (
  <>
    <Composition id="fixos" component={Fixos} durationInFrames={300} fps={30} width={1920} height={1080}
      defaultProps={{ dur: 300, logo: "marca/eleva/logo-eleva-claro.png", rodape: null }} calculateMetadata={fixosMetadata} />
    {composicoes.map((c) => (
      <Composition key={c.id} fps={30} width={1920} height={1080} {...c} />
    ))}
  </>
);
