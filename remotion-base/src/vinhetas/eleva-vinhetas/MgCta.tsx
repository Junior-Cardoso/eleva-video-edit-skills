/**
 * Quadro final de seguir (mg-cta) do Grupo Eleva: card com logo, @, pílulas, botão "+ Seguir" com cursor e clique
 * (vira "Seguindo") e o site. 700×730, centrado em (centroX, centroY). `t` = frames das batidas.
 */
import { Check, MousePointer2, Plus } from "lucide-react";
import { bump, ease, mix, prog } from "./tempo";
import { abs, ap, Centro, COR, DEGRADE, FONTE, Pilula, Titulo, Vidro } from "./marca";

const ic = (I: typeof Check, tam: number, sw = 2.2) => <I size={tam} strokeWidth={sw} />;

export function MgCta({ f, t, logo, arroba, site, centroX, centroY }: { f: number; logo: string; arroba: string; site: string; centroX: number; centroY: number; t: { card: number; pilulas: number; botao: number; cursor: number; clique: number; site: number } }) {
  const clicou = f >= t.clique;
  const aperta = bump(f, t.clique - 3, t.clique + 9, 0.35);
  // botão: top 472 no card, 420×100, centrado (x 140–560) → alvo do cursor
  const BX = 350 + 60, BY = 472 + 56;
  const ida = prog(f, t.cursor, t.clique - t.cursor - 2, ease.p3out), volta = prog(f, t.clique + 10, 22, ease.p2inout);
  const cx = mix(mix(BX + 230, BX, ida), BX + 120, volta), cy = mix(mix(BY + 300, BY, ida), BY + 170, volta);
  const cop = prog(f, t.cursor, 8, ease.p2out) * (1 - prog(f, t.clique + 24, 12, ease.p3in));
  return (
    <Centro w={700} h={730} x={centroX} y={centroY}>
      <div style={{ ...abs(0, 0, 700, 640), ...ap(f, t.card, "pop") }}>
        <Vidro style={{ width: 700, height: 640 }}>
          <div style={{ ...abs(265, 56, 170, 170), borderRadius: 85, background: "#141414", border: `3px solid ${COR.laranja}`, display: "grid", placeItems: "center", boxShadow: "0 20px 40px -20px rgba(0,0,0,.9)" }}>
            <img src={logo} style={{ width: 132 }} />
          </div>
          <Titulo tam={44} style={{ ...abs(0, 256, 700), textAlign: "center" }}>{arroba}</Titulo>
          <div style={{ ...abs(0, 318, 700), textAlign: "center", fontFamily: FONTE.texto, fontSize: 28, color: COR.texto2 }}>Gestão de sucesso, passo a passo</div>
          <div style={{ ...abs(0, 386, 700), display: "flex", justifyContent: "center", gap: 16, ...ap(f, t.pilulas) }}>
            <Pilula tam={22}>01 Contratação</Pilula><Pilula tam={22}>02 Integração</Pilula>
          </div>
          <div style={{ ...abs(140, 472, 420, 100), ...ap(f, t.botao, "pop") }}>
            <div style={{
              width: 420, height: 100, borderRadius: 50, display: "flex", alignItems: "center", justifyContent: "center", gap: 14,
              fontFamily: FONTE.display, fontWeight: 600, fontSize: 34, transform: `scale(${(1 - 0.06 * aperta).toFixed(4)})`,
              background: clicou ? "rgba(231,124,32,.16)" : DEGRADE.laranja, color: clicou ? COR.laranjaClaro : "#fff",
              border: `2px solid ${clicou ? "rgba(231,124,32,.7)" : "transparent"}`, boxShadow: "0 16px 30px -16px rgba(0,0,0,.85)",
            }}>{clicou ? <>{ic(Check, 34, 2.8)} Seguindo</> : <>{ic(Plus, 34, 2.8)} Seguir</>}</div>
          </div>
        </Vidro>
      </div>
      <div style={{ ...abs(0, 668, 700, 62), display: "flex", justifyContent: "center", ...ap(f, t.site, "up") }}>
        <Pilula tam={28}>{site}</Pilula>
      </div>
      {cop > 0 && (
        <div style={{ ...abs(cx, cy, 70, 70), opacity: cop, color: "#fff", transform: `scale(${(1 - 0.12 * aperta).toFixed(4)})`, transformOrigin: "0 0", filter: "drop-shadow(0 6px 10px rgba(0,0,0,.7))" }}>
          <MousePointer2 size={62} strokeWidth={1.8} fill="#fff" color="#111" />
        </div>
      )}
    </Centro>
  );
}
