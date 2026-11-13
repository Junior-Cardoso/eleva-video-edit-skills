import type { CSSProperties, ReactNode } from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

// Curvas do manifesto do Radar (animacoes.ts)
export const EASE_IN = Easing.bezier(0.22, 1, 0.36, 1); // entrada (easeOutQuint)
export const EASE_OUT = Easing.bezier(0.64, 0, 0.78, 0); // saída

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 0→1 entre os frames a e b com a curva de entrada. */
export const prog = (f: number, a: number, dur: number, ease = EASE_IN) =>
  interpolate(f, [a, a + dur], [0, 1], { ...clamp, easing: ease });

type Lado = "esquerda" | "direita" | "cima" | "baixo";

/**
 * Entrada padrão Eleva: fade + 40 px vindo da borda + blur 8→0 (500–700 ms);
 * saída inversa (300–400 ms). `ate` = frame em que a saída termina (duração do item).
 */
export function Entra({
  de = "esquerda", em = 0, durIn = 18, ate, durOut = 11, dist = 40, escala, children, style,
}: { de?: Lado; em?: number; durIn?: number; ate?: number; durOut?: number; dist?: number; escala?: number; children: ReactNode; style?: CSSProperties }) {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const fim = ate ?? durationInFrames;
  const pin = prog(f, em, durIn);
  const pout = interpolate(f, [fim - durOut, fim], [0, 1], { ...clamp, easing: EASE_OUT });
  const p = pin * (1 - pout);
  const d = (1 - pin) * dist + pout * dist;
  const sx = de === "esquerda" ? -1 : de === "direita" ? 1 : 0;
  const sy = de === "cima" ? -1 : de === "baixo" ? 1 : 0;
  const s = escala != null ? escala + (1 - escala) * pin : 1;
  return (
    <div style={{ ...style, opacity: p, transform: `translate(${sx * d}px, ${sy * d}px) scale(${s})`, filter: `blur(${(1 - p) * 8}px)` }}>
      {children}
    </div>
  );
}

/** Número que conta 0→valor. */
export const conta = (f: number, a: number, valor: number, dur = 30) => Math.round(valor * prog(f, a, dur));
