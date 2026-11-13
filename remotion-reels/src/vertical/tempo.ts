/**
 * Tempo e curvas das peças verticais (fluxo mg-*).
 * O relógio é o áudio da voz aprovada: frame 0 = início da voz.
 * quadro() é a única conversão segundos → frame (igual ao mg_dados.py).
 */
import { Easing, interpolate } from "remotion";

export const FPS = 30;
export const quadro = (seg: number) => Math.round(seg * FPS);

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// Curvas (equivalentes GSAP do ofício de motion + Radar)
export const ease = {
  radar: Easing.bezier(0.22, 1, 0.36, 1), // entrada do Radar (easeOutQuint)
  p2out: Easing.bezier(0.33, 1, 0.68, 1),
  p3out: Easing.bezier(0.215, 0.61, 0.355, 1),
  p3in: Easing.bezier(0.55, 0.055, 0.675, 0.19),
  p2inout: Easing.bezier(0.45, 0, 0.55, 1),
  p4inout: Easing.bezier(0.76, 0, 0.24, 1),
  expoOut: Easing.bezier(0.16, 1, 0.3, 1),
  pop: Easing.bezier(0.34, 1.35, 0.64, 1), // pop discreto (overshoot pequeno)
  linear: (x: number) => x,
};

/** 0→1 entre o frame a e a+dur com a curva dada. */
export const prog = (f: number, a: number, dur: number, e: (x: number) => number = ease.radar) =>
  dur <= 0 ? (f >= a ? 1 : 0) : interpolate(f, [a, a + dur], [0, 1], { ...clamp, easing: e });

/** Mistura linear. */
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;

/**
 * Visibilidade padrão de um elemento: entra em `em` (posição ~16 f, foco/opacidade ~10 f)
 * e sai em `sai` (~8 f, mais rápido). Devolve opacidade, desfoque (px) e progresso de posição.
 */
export function vis(f: number, em: number, sai = Infinity, o: { durIn?: number; durOut?: number; blur?: number } = {}) {
  const durIn = o.durIn ?? 16, durOut = o.durOut ?? 8, blur = o.blur ?? 8;
  const foco = prog(f, em, Math.round(durIn * 0.62), ease.expoOut);
  const pos = prog(f, em, durIn, ease.radar);
  const out = sai === Infinity ? 0 : prog(f, sai, durOut, ease.p3in);
  const op = foco * (1 - out);
  return { op, blur: blur * (1 - foco) + blur * out, pos, out };
}

/** Pico assimétrico 0→1→0 entre a e b, com o topo em `pico` (fração). */
export function bump(f: number, a: number, b: number, pico = 0.3) {
  const x = interpolate(f, [a, b], [0, 1], clamp);
  if (x <= 0 || x >= 1) return 0;
  return x < pico ? ease.p2inout(x / pico) : 1 - ease.p2inout((x - pico) / (1 - pico));
}
