/**
 * EXEMPLO do padrão de um vídeo (não é asset): como uma composição usa as peças do formato.
 * Cada vídeo real fica em src/videos/<projeto>/index.tsx, exporta `composicoes` e é listado sozinho
 * em registro.ts pelo render_motion.py. Id: v<AAAAMMDD>-<item>. Props: { dur, b } (b = frames das batidas).
 * Texto e fonte reais sempre por props (aqui, um exemplo neutro).
 */
import { useCurrentFrame } from "remotion";
import { Entra, cascata, prog, r2 } from "@base/anim";
import { Grifo } from "@base/Grifo";
import { Em, Palco } from "@base/Palco";
import type { CompDef, PropsItem } from "@base/tipos";
import { Kicker, Vidro } from "@base/Vidro";

type PropsCitacao = PropsItem & { data: string; antes: string; grifo: string; depois: string; fonte: string };

function CitacaoExemplo({ dur, b, data, antes, grifo, depois, fonte }: PropsCitacao) {
  const f = useCurrentFrame();
  const emGrifo = b[0] ?? 20; // batida 0 = a palavra-chave sendo dita
  const pFonte = prog(f, cascata(2, 14, 6), 12);
  return (
    <Palco>
      <Em x={56} y={120}>
        <Entra de="esquerda" ate={dur}>
          <Vidro w={680} faixa="esquerda" pad="32px 44px 28px 44px">
            <Kicker>Pesquisa · {data}</Kicker>
            <p style={{ margin: "24px 0 0", fontSize: 42, fontWeight: 600, lineHeight: 1.32, letterSpacing: "-0.01em" }}>
              “{antes} <Grifo em={emGrifo}>{grifo}</Grifo> {depois}”
            </p>
            <div style={{ marginTop: 30, paddingTop: 22, borderTop: "1px solid var(--vidro-borda)", fontSize: 22,
              color: "oklch(1 0 0 / 75%)", opacity: pFonte, transform: `translateY(${r2((1 - pFonte) * 8)}px)` }}>
              Fonte: <b style={{ color: "var(--foreground)" }}>{fonte}</b>
            </div>
          </Vidro>
        </Entra>
      </Em>
    </Palco>
  );
}

export const composicoes: CompDef[] = [
  {
    id: "exemplo-citacao", component: CitacaoExemplo, durationInFrames: 240,
    defaultProps: { dur: 240, b: [40], data: "11.NOV.2026", antes: "Texto transcrito da", grifo: "notícia ou pesquisa",
      depois: "com a palavra-chave grifada.", fonte: "site.com.br" },
  },
];
