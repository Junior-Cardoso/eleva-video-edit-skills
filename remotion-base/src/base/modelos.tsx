/**
 * Modelos fixos do Padrão Eleva (fluxo /eleva): componentes prontos, preenchidos só por props.
 * O eleva.py gera src/videos/<projeto>/index.tsx apontando cada item do plano para um modelo daqui,
 * sem escrever TSX novo por vídeo. Todos: { dur, b, lado } + os dados do modelo.
 *   b[0] = a palavra-chave sendo dita (grifo, número contando, destaque); lista: b[i] = item i.
 * Mudar um modelo muda todos os vídeos /eleva: só com o "sim" da pessoa.
 */
import type { ReactNode } from "react";
import { useCurrentFrame } from "remotion";
import { Entra, cascata, conta, prog, r2 } from "./anim";
import { Grifo } from "./Grifo";
import { Em, Palco } from "./Palco";
import type { PropsItem } from "./tipos";
import { Kicker, Vidro } from "./Vidro";

type Lado = "esquerda" | "direita";
type Base = PropsItem & { lado?: Lado };

const M = 56; // margem lateral
const TOPO = 120;

function Canto({ lado = "esquerda", y = TOPO, dur, children }: { lado?: Lado; y?: number; dur: number; children: ReactNode }) {
  const dir = lado === "direita";
  // à direita fica o logo fixo (canto superior): o card começa abaixo dele
  return (
    <Em x={dir ? 1920 - M : M} y={dir ? Math.max(y, 190) : y} ancora={dir ? "topo-direita" : "topo-esquerda"}>
      <Entra de={dir ? "direita" : "esquerda"} ate={dur}>{children}</Entra>
    </Em>
  );
}

function Rodape({ em, children }: { em: number; children: ReactNode }) {
  const f = useCurrentFrame();
  const p = prog(f, em, 12);
  return (
    <div style={{ marginTop: 28, paddingTop: 20, borderTop: "1px solid var(--vidro-borda)", fontSize: 22,
      color: "oklch(1 0 0 / 75%)", opacity: p, transform: `translateY(${r2((1 - p) * 8)}px)` }}>
      {children}
    </div>
  );
}

/** Citação de notícia/pesquisa (com fonte) ou frase forte da pessoa (sem fonte). */
export function Citacao({ dur, b, lado, kicker, antes = "", grifo, depois = "", fonte }: Base & {
  kicker?: string; antes?: string; grifo: string; depois?: string; fonte?: string;
}) {
  const em = b[0] ?? 20;
  return (
    <Palco>
      <Canto lado={lado} dur={dur}>
        <Vidro w={680} faixa="esquerda" pad="32px 44px 28px 44px">
          {kicker ? <Kicker>{kicker}</Kicker> : null}
          <p style={{ margin: kicker ? "24px 0 0" : 0, fontSize: 42, fontWeight: 600, lineHeight: 1.32, letterSpacing: "-0.01em" }}>
            {fonte ? "“" : ""}{antes} <Grifo em={em}>{grifo}</Grifo> {depois}{fonte ? "”" : ""}
          </p>
          {fonte ? <Rodape em={cascata(2, 14, 6)}>Fonte: <b style={{ color: "var(--foreground)" }}>{fonte}</b></Rodape> : null}
        </Vidro>
      </Canto>
    </Palco>
  );
}

/** Número em destaque que conta até o valor quando é dito. */
export function Dado({ dur, b, lado, kicker, valor, prefixo = "", sufixo = "", casas = 0, legenda, fonte }: Base & {
  kicker?: string; valor: number; prefixo?: string; sufixo?: string; casas?: number; legenda: string; fonte?: string;
}) {
  const f = useCurrentFrame();
  const em = b[0] ?? 12;
  return (
    <Palco>
      <Canto lado={lado} dur={dur}>
        <Vidro w={560} faixa="topo" pad="36px 44px 32px 44px">
          {kicker ? <Kicker>{kicker}</Kicker> : null}
          <div style={{ marginTop: kicker ? 18 : 0, fontFamily: "Unbounded, sans-serif", fontSize: 112, fontWeight: 700, lineHeight: 1,
            letterSpacing: "-0.03em", background: "var(--gradient-platform)", WebkitBackgroundClip: "text", color: "transparent" }}>
            {prefixo}{conta(f, em, valor, 30, casas)}{sufixo}
          </div>
          <p style={{ margin: "18px 0 0", fontSize: 32, fontWeight: 500, lineHeight: 1.3 }}>{legenda}</p>
          {fonte ? <Rodape em={em + 20}>Fonte: <b style={{ color: "var(--foreground)" }}>{fonte}</b></Rodape> : null}
        </Vidro>
      </Canto>
    </Palco>
  );
}

/** Tema do bloco (abertura de cada parte da aula). */
export function Tema({ dur, lado, kicker = "Neste bloco", titulo }: Base & { kicker?: string; titulo: string }) {
  return (
    <Palco>
      <Canto lado={lado} y={96} dur={dur}>
        <Vidro w={620} faixa="esquerda" pad="26px 40px 26px 44px">
          <Kicker>{kicker}</Kicker>
          <p style={{ margin: "14px 0 0", fontFamily: "Unbounded, sans-serif", fontSize: 44, fontWeight: 700, lineHeight: 1.15,
            letterSpacing: "-0.02em" }}>{titulo}</p>
        </Vidro>
      </Canto>
    </Palco>
  );
}

/** Lista de 2 a 5 itens; cada item entra quando é dito (b[i]) ou em cascata. */
export function Lista({ dur, b, lado, kicker, titulo, itens }: Base & { kicker?: string; titulo?: string; itens: string[] }) {
  const f = useCurrentFrame();
  return (
    <Palco>
      <Canto lado={lado} dur={dur}>
        <Vidro w={640} faixa="topo" pad="34px 44px 34px 44px">
          {kicker ? <Kicker>{kicker}</Kicker> : null}
          {titulo ? <p style={{ margin: kicker ? "16px 0 6px" : "0 0 6px", fontSize: 36, fontWeight: 700, lineHeight: 1.2 }}>{titulo}</p> : null}
          {itens.map((t, i) => {
            const p = prog(f, b[i] ?? cascata(i, 14, 8), 14);
            return (
              <div key={i} style={{ display: "flex", gap: 18, alignItems: "baseline", marginTop: 18, opacity: p,
                transform: `translateX(${r2((1 - p) * 24)}px)` }}>
                <span style={{ fontFamily: "Unbounded, sans-serif", fontSize: 26, fontWeight: 700, color: "var(--brand-coral)" }}>
                  {String(i + 1).padStart(2, "0")}
                </span>
                <span style={{ fontSize: 32, fontWeight: 500, lineHeight: 1.3 }}>{t}</span>
              </div>
            );
          })}
        </Vidro>
      </Canto>
    </Palco>
  );
}

/** Chamada para ação (inscrever, comentar, link na descrição). */
export function Cta({ dur, lado, kicker = "Próximo passo", titulo, sub }: Base & { kicker?: string; titulo: string; sub?: string }) {
  return (
    <Palco>
      <Canto lado={lado} y={640} dur={dur}>
        <Vidro w={600} faixa="esquerda" pad="28px 40px 28px 44px">
          <Kicker>{kicker}</Kicker>
          <p style={{ margin: "14px 0 0", fontSize: 38, fontWeight: 700, lineHeight: 1.2 }}>{titulo}</p>
          {sub ? <p style={{ margin: "10px 0 0", fontSize: 26, color: "oklch(1 0 0 / 75%)" }}>{sub}</p> : null}
        </Vidro>
      </Canto>
    </Palco>
  );
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const Modelos: Record<string, (p: any) => JSX.Element> = {
  citacao: Citacao, frase: Citacao, dado: Dado, tema: Tema, lista: Lista, cta: Cta,
};
