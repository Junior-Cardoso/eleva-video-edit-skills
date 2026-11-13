/**
 * Legenda cinética vertical (base: .short-caption do Radar Shorts, 56 px; centrada no eixo do quadro).
 * A frase inteira é diagramada antes (quebra equilibrada em até 3 linhas, cada linha centrada).
 * Cada palavra SURGE NO LUGAR FINAL na hora em que é dita: só fade + desfoque saindo (~0,4 s),
 * sem subir e sem empurrar as outras (preferência da pessoa, 10/11). Palavra-chave em laranja (800).
 * A frase sai (desfoque + fade, 8 f) antes da próxima começar.
 */
import { useEffect, useState } from "react";
import { continueRender, delayRender, useCurrentFrame } from "remotion";
import { ease, prog } from "./tempo";

export type Palavra = { w: string; f0: number; f1: number; chave: boolean };
export type Frase = { id: string; f0: number; f1: number; palavras: Palavra[] };

type Op = { top?: number; esquerda?: number; largura?: number; tamanho?: number; entrelinha?: number; maxLinhas?: number; fimVideo: number };

const pesoN = 600, pesoC = 800;

function medir(frases: Frase[], tam: number) {
  const ctx = document.createElement("canvas").getContext("2d")!;
  const fonte = (p: number) => `${p} ${tam}px Manrope`;
  ctx.font = fonte(pesoN);
  const espaco = ctx.measureText(" ").width;
  const larguras = frases.map((fr) => fr.palavras.map((p) => { ctx.font = fonte(p.chave ? pesoC : pesoN); return ctx.measureText(p.w).width; }));
  return { espaco, larguras };
}

/** Quebra gulosa com largura W; devolve índices de início de linha. */
function quebra(ws: number[], esp: number, W: number) {
  const linhas: number[][] = [[]];
  let atual = 0;
  ws.forEach((w, i) => {
    const l = linhas[linhas.length - 1];
    const novo = l.length ? atual + esp + w : w;
    if (l.length && novo > W) { linhas.push([i]); atual = w; } else { l.push(i); atual = novo; }
  });
  return linhas;
}

/** Quebra equilibrada: a menor largura que mantém o mesmo número de linhas. */
function equilibrada(ws: number[], esp: number, W: number) {
  const n = quebra(ws, esp, W).length;
  let lo = Math.max(...ws), hi = W;
  for (let k = 0; k < 24; k++) { const m = (lo + hi) / 2; if (quebra(ws, esp, m).length <= n) hi = m; else lo = m; }
  return quebra(ws, esp, hi);
}

export function LegendaCinetica({ frases, top = 330, esquerda = 100, largura = 880, tamanho = 56, entrelinha = 1.25, fimVideo }: Op & { frases: Frase[] }) {
  const f = useCurrentFrame();
  const [handle] = useState(() => delayRender("legenda: fontes"));
  const [med, setMed] = useState<ReturnType<typeof medir> | null>(null);
  useEffect(() => {
    Promise.all([document.fonts.load(`${pesoN} ${tamanho}px Manrope`), document.fonts.load(`${pesoC} ${tamanho}px Manrope`)])
      .then(() => { setMed(medir(frases, tamanho)); continueRender(handle); });
  }, [frases, tamanho, handle]);
  if (!med) return null;

  const lh = tamanho * entrelinha;
  return (
    <div style={{ position: "absolute", left: esquerda, top, width: largura, height: lh * 3 }}>
      {frases.map((fr, k) => {
        const prox = frases[k + 1];
        const ini = fr.f0 - 3;
        // sai antes da próxima começar (sem palavras sobrepostas), mas nunca antes da última palavra assentar
        const sai = prox ? Math.max(fr.f1 + 2, prox.f0 - 11) : fimVideo + 1;
        if (f < ini || f > sai + 8) return null;
        const pOut = prog(f, sai, 8, ease.p3in);
        const ws = med.larguras[k];
        const linhas = equilibrada(ws, med.espaco, largura);
        return (
          <div key={fr.id} style={{ position: "absolute", inset: 0, opacity: 1 - pOut, filter: `blur(${8 * pOut}px)`, transform: `translateY(${-10 * pOut}px)` }}>
            {linhas.map((idx, li) => {
              // posição final fixa: a linha inteira já centrada desde a primeira palavra
              const W = idx.reduce((a, i, j) => a + ws[i] + (j ? med.espaco : 0), 0);
              let x = (largura - W) / 2;
              return idx.map((i, j) => {
                const p = fr.palavras[i];
                if (j) x += med.espaco;
                const xi = x;
                x += ws[i];
                // surge no lugar: opacidade suave (sine) e foco um pouco mais rápido
                const a = p.f0 - 3;
                const op = prog(f, a, 12, ease.p2inout);
                if (op <= 0) return null;
                const foco = prog(f, a, 10, ease.p2out);
                return (
                  <span key={i} style={{
                    position: "absolute", left: xi, top: li * lh, lineHeight: `${lh}px`, whiteSpace: "nowrap",
                    fontSize: tamanho, fontWeight: p.chave ? pesoC : pesoN, color: p.chave ? "var(--brand-coral)" : "var(--foreground)",
                    opacity: op, filter: `blur(${7 * (1 - foco)}px)`,
                  }}>{p.w}</span>
                );
              });
            })}
          </div>
        );
      })}
    </div>
  );
}
