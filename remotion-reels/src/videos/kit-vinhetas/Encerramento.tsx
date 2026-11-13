/**
 * Encerramento Eleva (kit) — o quadro de seguir (mg-cta) do piloto 2026-11-10_Atrair-e-reter-pessoas,
 * sem narração e sem legenda, com o fundo do vídeo. Vertical 1080×1920 ou horizontal 1920×1080.
 * Tempos das batidas = os do piloto (c13), deslocados para começar no frame 0; fecho com tudo desfocando.
 */
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Fundo } from "../../vertical/Palco";
import { MgCta } from "../../vertical/mg/softskills";
import { ease, prog } from "../../vertical/tempo";
import logo from "@marca/eleva/logo-eleva-claro.png";

export const ENCERRAMENTO_TOTAL = 186;
// batidas do piloto (c13: card 1405, pílulas 1419, botão 1448, cursor 1462, clique 1497, site 1515), com início em 1400
const T = { card: 5, pilulas: 19, botao: 48, cursor: 62, clique: 97, site: 115 };

export function Encerramento({ vivo = 1 }: { vivo?: number }) {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const vert = H > W;
  const base = 0.8 + 0.2 * prog(f, 0, 40, ease.p2inout);
  const k = 0.3 + 0.15 * prog(f, 0, 150, ease.p2inout);
  const sai = prog(f, 160, 22, ease.p3in);
  // o componente foi desenhado no quadro vertical (centro em 540, 1055); no horizontal o quadro é recentrado
  const palco = vert ? {} : { transform: `translate(${W / 2 - 540}px, ${H / 2 - 1055 + 10}px)` };
  return (
    <AbsoluteFill style={{ background: "#0f0e0e", overflow: "hidden" }}>
      <AbsoluteFill style={{ opacity: 1 - 0.85 * prog(f, 168, 18, ease.p2inout) }}>
        <Fundo f={f + 1400} k={k} base={base} vivo={vivo} largo={vert ? 1 : 1.4} desce={vert ? 0 : 6} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, ...palco }}>
        <div style={{
          position: "absolute", inset: 0, transformOrigin: "540px 1055px", opacity: 1 - sai,
          transform: `scale(${(1 + 0.03 * sai).toFixed(4)})`, filter: sai > 0.01 ? `blur(${(12 * sai).toFixed(1)}px)` : undefined,
        }}>
          <MgCta f={f} t={T} logo={logo} arroba="@eleva_grupo" site="elevamentoria.com.br" />
        </div>
      </div>
    </AbsoluteFill>
  );
}
