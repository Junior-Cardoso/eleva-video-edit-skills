/**
 * Legenda palavra por palavra dos cortes verticais (/editcuts), 1080×1920, fundo transparente.
 * Base: a LegendaCinetica dos Reels Eleva. A frase inteira é diagramada antes (quebra equilibrada em até 3 linhas,
 * cada linha centrada); cada palavra SURGE NO LUGAR FINAL na hora em que é dita (fade + desfoque, ~0,4 s), sem empurrar
 * as outras. Palavra-chave em laranja (800). A frase sai (desfoque + fade, 8 f) antes da próxima começar.
 * Sombra suave atrás das letras para ler sobre o vídeo (sem caixa).
 * Props: { dur, frases: [{id, f0, f1, palavras: [{w, f0, f1, chave}]}], top, tamanho, largura }  (frames do corte)
 */
import { useEffect, useState } from "react";
import type { CalculateMetadataFunction } from "remotion";
import { AbsoluteFill, Easing, continueRender, delayRender, interpolate, useCurrentFrame } from "remotion";

export type Palavra = { w: string; f0: number; f1: number; chave: boolean };
export type Frase = { id: string; f0: number; f1: number; palavras: Palavra[] };
export type PropsLegenda = { dur: number; frases: Frase[]; top?: number; tamanho?: number; largura?: number };

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = {
  p2out: Easing.bezier(0.33, 1, 0.68, 1),
  p3in: Easing.bezier(0.55, 0.055, 0.675, 0.19),
  p2inout: Easing.bezier(0.45, 0, 0.55, 1),
};
const prog = (f: number, a: number, dur: number, e: (x: number) => number) =>
  interpolate(f, [a, a + Math.max(1, dur)], [0, 1], { ...clamp, easing: e });
const r2 = (v: number) => Math.round(v * 100) / 100;

const pesoN = 700, pesoC = 800;

export const legendaMetadata: CalculateMetadataFunction<PropsLegenda> = ({ props }) => ({ durationInFrames: Math.max(1, props.dur) });

function medir(frases: Frase[], tam: number) {
  const ctx = document.createElement("canvas").getContext("2d")!;
  const fonte = (p: number) => `${p} ${tam}px Manrope`;
  ctx.font = fonte(pesoN);
  const espaco = ctx.measureText(" ").width;
  const larguras = frases.map((fr) => fr.palavras.map((p) => { ctx.font = fonte(p.chave ? pesoC : pesoN); return ctx.measureText(p.w).width; }));
  return { espaco, larguras };
}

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

function equilibrada(ws: number[], esp: number, W: number) {
  const n = quebra(ws, esp, W).length;
  let lo = Math.max(...ws), hi = W;
  for (let k = 0; k < 24; k++) { const m = (lo + hi) / 2; if (quebra(ws, esp, m).length <= n) hi = m; else lo = m; }
  return quebra(ws, esp, hi);
}

export function LegendaVertical({ dur, frases, top = 1180, tamanho = 64, largura = 900 }: PropsLegenda) {
  const f = useCurrentFrame();
  const [handle] = useState(() => delayRender("legenda: fontes"));
  const [med, setMed] = useState<ReturnType<typeof medir> | null>(null);
  useEffect(() => {
    Promise.all([document.fonts.load(`${pesoN} ${tamanho}px Manrope`), document.fonts.load(`${pesoC} ${tamanho}px Manrope`)])
      .then(() => { setMed(medir(frases, tamanho)); continueRender(handle); });
  }, [frases, tamanho, handle]);
  if (!med) return null;
  const esquerda = (1080 - largura) / 2;
  const lh = tamanho * 1.22;
  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <div style={{ position: "absolute", left: esquerda, top, width: largura, height: lh * 3 }}>
        {frases.map((fr, k) => {
          const prox = frases[k + 1];
          const ini = fr.f0 - 3;
          // sai antes da próxima começar: a saída (6 f) termina quando as palavras da próxima começam a surgir (nunca sobrepõe)
          const sai = prox ? Math.min(Math.max(fr.f1 + 2, prox.f0 - 11), prox.f0 - 9) : dur + 1;
          if (f < ini || f > sai + 6) return null;
          const pOut = prog(f, sai, 6, ease.p3in);
          const ws = med.larguras[k];
          const linhas = equilibrada(ws, med.espaco, largura);
          return (
            <div key={fr.id} style={{ position: "absolute", inset: 0, opacity: 1 - pOut, filter: `blur(${r2(8 * pOut)}px)`, transform: `translateY(${r2(-10 * pOut)}px)` }}>
              {linhas.map((idx, li) => {
                const W = idx.reduce((a, i, j) => a + ws[i] + (j ? med.espaco : 0), 0);
                let x = (largura - W) / 2;
                return idx.map((i, j) => {
                  const p = fr.palavras[i];
                  if (j) x += med.espaco;
                  const xi = x;
                  x += ws[i];
                  const a = p.f0 - 3;
                  const op = prog(f, a, 12, ease.p2inout);
                  if (op <= 0) return null;
                  const foco = prog(f, a, 10, ease.p2out);
                  return (
                    <span key={i} style={{
                      position: "absolute", left: r2(xi), top: li * lh, lineHeight: `${lh}px`, whiteSpace: "nowrap",
                      fontFamily: "Manrope, sans-serif", fontSize: tamanho, fontWeight: p.chave ? pesoC : pesoN,
                      color: p.chave ? "var(--brand-coral)" : "#ffffff",
                      textShadow: "0 2px 14px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.35)",
                      opacity: r2(op), filter: `blur(${r2(7 * (1 - foco))}px)`,
                    }}>{p.w}</span>
                  );
                });
              })}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
}
