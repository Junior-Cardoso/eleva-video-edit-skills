/** Identidade Eleva (cores vivas, padrão desde 11/11/2026) e peças de interface usadas pelo encerramento. */
import type { CSSProperties, ReactNode } from "react";
import { ease, mix, prog } from "./tempo";

export const COR = {
  laranja: "#e77c20", laranjaClaro: "#f8a862", vinho: "#b9254e", rosa: "#cf496b", rosaClaro: "#f08aa5",
  texto: "#fff", texto2: "rgba(255,255,255,.62)", texto3: "rgba(255,255,255,.5)",
  borda: "rgba(255,255,255,.11)", vidro: "rgba(28,28,31,.86)",
};
export const DEGRADE = {
  laranja: "linear-gradient(145deg,#f39438,#d2640f)",
  vinho: "linear-gradient(145deg,#e25c82,#a91f49)",
  cinza: "linear-gradient(145deg,#3a3a3e,#232326)",
};
export const FONTE = { display: "Unbounded, sans-serif", texto: "Manrope, sans-serif" };

export type Fx = "pop" | "left" | "right" | "up" | "fade";

/** Entrada padrão: movimento 20 f + foco 12 f (desfoque 10→0). */
export function ap(f: number, em: number, fx: Fx = "up", dist = 30): CSSProperties {
  const foco = prog(f, em, 12, ease.expoOut);
  if (foco <= 0) return { opacity: 0 };
  const k = prog(f, em, 20, ease.p3out);
  const d = Math.round(dist * (1 - k) * 10) / 10;
  const transform =
    fx === "pop" ? `scale(${mix(0.9, 1, k).toFixed(4)})` :
    fx === "left" ? `translateX(${-d}px)` :
    fx === "right" ? `translateX(${d}px)` :
    fx === "up" ? `translateY(${d}px)` : undefined;
  return { opacity: foco, transform, filter: foco < 1 ? `blur(${(10 * (1 - foco)).toFixed(1)}px)` : undefined };
}

export const abs = (left: number, top: number, w?: number, h?: number): CSSProperties => ({ position: "absolute", left, top, width: w, height: h });

/** Caixa de tamanho fixo centrada em (x, y). */
export function Centro({ w, h, x, y, children }: { w: number; h: number; x: number; y: number; children: ReactNode }) {
  return <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h }}>{children}</div>;
}

/** Painel de vidro escuro com borda laranja. */
export function Vidro({ children, style }: { children?: ReactNode; style?: CSSProperties }) {
  return (
    <div style={{
      position: "relative", borderRadius: 32, border: "1.5px solid rgba(231,124,32,.36)",
      background: `linear-gradient(180deg, rgba(255,255,255,.04), rgba(255,255,255,0) 42%), ${COR.vidro}`,
      boxShadow: "0 30px 60px -28px rgba(0,0,0,.9), 0 8px 18px -10px rgba(0,0,0,.6)", ...style,
    }}>{children}</div>
  );
}

/** Pílula neutra. */
export function Pilula({ children, tam = 26 }: { children: ReactNode; tam?: number }) {
  return (
    <span style={{
      display: "inline-flex", alignItems: "center", gap: 12, padding: `${Math.round(tam * 0.46)}px ${Math.round(tam * 0.92)}px`, borderRadius: 999,
      fontFamily: FONTE.texto, fontWeight: 700, fontSize: tam, whiteSpace: "nowrap", background: "rgba(255,255,255,.06)", color: "rgba(255,255,255,.68)", border: `1.5px solid ${COR.borda}`,
    }}>{children}</span>
  );
}

export const Titulo = ({ children, tam = 40, style }: { children: ReactNode; tam?: number; style?: CSSProperties }) => (
  <div style={{ fontFamily: FONTE.display, fontWeight: 600, fontSize: tam, lineHeight: 1.12, letterSpacing: "-0.01em", color: COR.texto, ...style }}>{children}</div>
);
