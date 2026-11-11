/** Curvas e tempo (30 fps) usados pelas vinhetas Eleva. */
import { Easing, interpolate } from "remotion";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const ease = {
  radar: Easing.bezier(0.22, 1, 0.36, 1),
  p2out: Easing.bezier(0.33, 1, 0.68, 1),
  p3out: Easing.bezier(0.215, 0.61, 0.355, 1),
  p3in: Easing.bezier(0.55, 0.055, 0.675, 0.19),
  p2inout: Easing.bezier(0.45, 0, 0.55, 1),
  p4inout: Easing.bezier(0.76, 0, 0.24, 1),
  expoOut: Easing.bezier(0.16, 1, 0.3, 1),
  pop: Easing.bezier(0.34, 1.35, 0.64, 1),
  linear: (x: number) => x,
};

/** 0→1 entre o frame a e a+dur com a curva dada. */
export const prog = (f: number, a: number, dur: number, e: (x: number) => number = ease.radar) =>
  dur <= 0 ? (f >= a ? 1 : 0) : interpolate(f, [a, a + dur], [0, 1], { ...clamp, easing: e });

export const mix = (a: number, b: number, t: number) => a + (b - a) * t;

/** Pico assimétrico 0→1→0 entre a e b, com o topo em `pico` (fração). */
export function bump(f: number, a: number, b: number, pico = 0.3) {
  const x = interpolate(f, [a, b], [0, 1], clamp);
  if (x <= 0 || x >= 1) return 0;
  return x < pico ? ease.p2inout(x / pico) : 1 - ease.p2inout((x - pico) / (1 - pico));
}
