import type { CSSProperties, ReactNode } from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

// Curvas do manifesto do Radar (referencias/fixas/radar-youtube/animacoes.ts)
export const EASE_IN = Easing.bezier(0.22, 1, 0.36, 1); // entrada (easeOutQuint)
export const EASE_OUT = Easing.bezier(0.64, 0, 0.78, 0); // saída
export const EASE_INOUT = Easing.bezier(0.65, 0, 0.35, 1);

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 0→1 entre os frames a e a+dur com a curva de entrada. */
export const prog = (f: number, a: number, dur: number, ease = EASE_IN) =>
  interpolate(f, [a, a + Math.max(1, dur)], [0, 1], { ...clamp, easing: ease });

/** 1→0 na saída: termina em `fim`. */
export const saida = (f: number, fim: number, dur = 11) =>
  1 - interpolate(f, [fim - dur, fim], [0, 1], { ...clamp, easing: EASE_OUT });

/** Arredonda para evitar tremor (subpixel) em transform e blur. */
export const r2 = (v: number) => Math.round(v * 100) / 100;

export type Lado = "esquerda" | "direita" | "cima" | "baixo";

/**
 * Entrada padrão Eleva: fade + 40 px vindo da borda mais próxima + blur 8→0 (500–700 ms = 15–21 f);
 * saída inversa (300–400 ms = 9–12 f). `ate` = frame em que a saída termina (padrão: fim da composição).
 */
export function Entra({
  de = "esquerda", em = 0, durIn = 18, ate, durOut = 11, dist = 40, escala, children, style,
}: { de?: Lado; em?: number; durIn?: number; ate?: number; durOut?: number; dist?: number; escala?: number; children: ReactNode; style?: CSSProperties }) {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const fim = ate ?? durationInFrames;
  const pin = prog(f, em, durIn);
  const pout = 1 - saida(f, fim, durOut);
  const p = pin * (1 - pout);
  const d = (1 - pin) * dist + pout * dist;
  const sx = de === "esquerda" ? -1 : de === "direita" ? 1 : 0;
  const sy = de === "cima" ? -1 : de === "baixo" ? 1 : 0;
  const s = escala != null ? escala + (1 - escala) * pin : 1;
  return (
    <div style={{ ...style, opacity: p, transform: `translate(${r2(sx * d)}px, ${r2(sy * d)}px) scale(${r2(s)})`, filter: `blur(${r2((1 - p) * 8)}px)` }}>
      {children}
    </div>
  );
}

/** Filhos em cascata: atraso de cada um (60–90 ms = 2–3 f no Radar). */
export const cascata = (i: number, em: number, passo = 3) => em + i * passo;

/** Número que conta 0→valor (900–1200 ms = 27–36 f). */
export const conta = (f: number, a: number, valor: number, dur = 30, casas = 0) => {
  const v = valor * prog(f, a, dur);
  return casas ? v.toFixed(casas).replace(".", ",") : Math.round(v).toLocaleString("pt-BR");
};

/** Pulso suave contínuo (0..1), para "ao vivo" e barras de "falando agora". Nunca CSS animation. */
export const pulso = (f: number, periodo = 48, fase = 0) => 0.5 + 0.5 * Math.sin(((f + fase) / periodo) * Math.PI * 2);
