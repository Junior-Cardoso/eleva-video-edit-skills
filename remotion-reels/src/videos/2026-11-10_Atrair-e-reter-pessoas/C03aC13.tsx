/**
 * c03–c13 — componentes mg- nativos (vertical/mg/softskills.tsx), inspirados no exemplo
 * "soft skills" do Radar e refeitos para o Remotion (revisão 10/11: centrados no eixo x = 540,
 * tamanho fixo, órbita de verdade, sem tremor). Tempos = batidas da NOSSA voz.
 * Troca de cena: a cena sai (desfoque 0→14 px, 14 f) a partir de f1−8; a próxima nasce do desfoque.
 * (A versão anterior, que injetava o HTML do Radar, está em _CLAUDE/_lixo do vídeo.)
 */
import type { ReactNode } from "react";
import { saida } from "../../vertical/mg/kit";
import {
  MgCta, MgEntrevista, MgMentoria, MgOrbita, MgPesquisa, MgSoftHard, MgSoftMedidas, MgTecnicas, MgTime, MgTrilha, MgValores,
} from "../../vertical/mg/softskills";
import { Cena } from "../../vertical/Palco";
import { ANTES, bat, cena, dados } from "./comum";

/** Frame (antecipado) da palavra `i` da frase `id`. */
const pal = (id: string, i: number) => dados.frases.find((x) => x.id === id)!.palavras[i].f0 - ANTES;
const SAI = 8;
const c = (id: string) => cena(id);
const B = (id: string, p: string) => bat(id, p);

type Def = { id: string; render: (f: number, logo: string) => ReactNode; ultima?: boolean };

export const CENAS: Def[] = [
  { id: "c03", render: (f) => <MgSoftHard f={f} t={{ soft: pal("f03", 0), barra: B("c03", "depois"), hard: B("c03", "hard") }} /> },
  { id: "c04", render: (f) => {
    const t0 = pal("f04", 2);
    return <MgTecnicas f={f} t={{ card: c("c04").f0 + 3, tiles: [0, 1, 2, 3].map((k) => t0 + 5 * k), pilula: B("c04", "fazer"), tecnica: B("c04", "técnica") }} />;
  } },
  { id: "c05", render: (f) => <MgTrilha f={f} t={{ card: c("c05").f0 + 3, barra: B("c05", "ensina"), itens: [B("c05", "ensina"), B("c05", "ensina") + 9, B("c05", "jeito")] }} /> },
  { id: "c06", render: (f) => {
    const p = B("c06", "pessoa");
    return <MgOrbita f={f} t={{ centro: c("c06").f0 + 3, tags: [0, 1, 2, 3, 4, 5].map((k) => p - 4 + 3 * k), pilula: B("c06", "comporta"), giro0: c("c06").f0 }} />;
  } },
  { id: "c07", render: (f) => <MgSoftMedidas f={f} t={{ cards: [B("c07", "comunica") - 4, B("c07", "equipe") - 4, B("c07", "pressão") - 6], barras: [B("c07", "comunica"), B("c07", "equipe"), B("c07", "pressão")] }} /> },
  // c08: o card entra junto de "entrevista" e o item 1 já em "olhe" (não fica vazio)
  { id: "c08", render: (f) => <MgEntrevista f={f} t={{ card: B("c08", "entrevista") - 4, item1: pal("f08", 3), estrelas: B("c08", "primeiro") + 4, item2: B("c08", "comportamento") }} /> },
  { id: "c09", render: (f) => <MgTime f={f} t={{ card: c("c09").f0 + 3, novos: B("c09", "novos"), antigos: B("c09", "antigos"), mistura: B("c09", "casa") }} /> },
  { id: "c10", render: (f) => <MgMentoria f={f} t={{ card: c("c10").f0 + 3, sabe: c("c10").f0 + 10, chega: B("c10", "chega"), linha: B("c10", "aprende") - 2, barra: pal("f10", 5), pilula: B("c10", "sabe") + 6, check: B("c10", "sabe") }} /> },
  // c11: legenda de 4 linhas (até ~y 610): faixa 680–1500, centro em 1090
  { id: "c11", render: (f) => <MgPesquisa f={f} y={1090} t={{ card: c("c11").f0 + 3, fonte: B("c11", "comprova"), grafico: pal("f13", 6) - 4, b26: B("c11", "receita"), b45: B("c11", "receita") + 9, marca: B("c11", "19"), grifo: B("c11", "maior") }} /> },
  { id: "c12", render: (f) => <MgValores f={f} t={{ titulo: c("c12").f0 + 3, valores: [B("c12", "companheirismo") - 4, B("c12", "pertencimento") - 4, B("c12", "lealdade") - 4] }} /> },
  { id: "c13", ultima: true, render: (f, logo) => <MgCta f={f} logo={logo} arroba="@eleva_grupo" site="elevamentoria.com.br" t={{ card: B("c13", "quer") - 6, pilulas: pal("f12", 2), botao: B("c13", "segue") - 4, cursor: B("c13", "segue") + 10, clique: B("c13", "@eleva_grupo"), site: B("c13", "@eleva_grupo") + 18 }} /> },
];

export function C03aC13({ logo }: { logo: string }) {
  return (
    <>
      {CENAS.map((d) => {
        const k = c(d.id);
        return (
          <Cena key={d.id} f0={k.f0} f1={k.f1} antes={4} depois={d.ultima ? 0 : 8}>
            {(f) => (
              <div style={{ position: "absolute", inset: 0, transformOrigin: "540px 1055px", ...(d.ultima ? {} : saida(f, k.f1 - SAI)) }}>
                {d.render(f, logo)}
              </div>
            )}
          </Cena>
        );
      })}
    </>
  );
}
