/**
 * Demonstração da câmera do kit (CameraTrilha): revela, punch, chicote, desliza, volta e atravessa.
 * Serve de referência visual para a etapa motion-camera / videomotion-camera. Não é um vídeo de cliente.
 */
import { useCurrentFrame } from "remotion";
import { Cena, Fundo, Palco9x16 } from "../../vertical/Palco";
import { CameraTrilha, type CameraDados } from "../../vertical/CameraTrilha";
import { MgTime, MgTrilha } from "../../vertical/mg/softskills";
import cam from "./camera.json";

export const TOTAL = 216;

export function Demo() {
  const f = useCurrentFrame();
  return (
    <Palco9x16>
      <Fundo f={f} k={0.2} base={0.8} />
      <CameraTrilha dados={cam as CameraDados} total={TOTAL}>
        <Cena f0={0} f1={94}>{(fr) => <MgTrilha f={fr} t={{ card: 4, barra: 16, itens: [24, 34, 44] }} />}</Cena>
        <Cena f0={94} f1={199}>{(fr) => <MgTime f={fr} t={{ card: 94, novos: 104, antigos: 114, mistura: 170 }} />}</Cena>
        <Cena f0={199} f1={TOTAL}>{(fr) => <MgTrilha f={fr} t={{ card: 199, barra: 202, itens: [204, 206, 208] }} />}</Cena>
      </CameraTrilha>
    </Palco9x16>
  );
}
