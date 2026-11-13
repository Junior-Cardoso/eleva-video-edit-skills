/**
 * Kit de peças nativas do motion vertical (fluxo mg-*), inspirado no vocabulário dos Shorts do Radar
 * (vidro escuro, caixa de ícone em degradê, pílulas, barras), mas desenhado para o Remotion:
 *  - tamanhos FIXOS (nada de medir o DOM na hora do render: medir varia entre abas e faz o componente pular);
 *  - todo componente é centrado no eixo do quadro (x = 540) por <Centro>;
 *  - animação só pelo frame (props), nunca por CSS; sem backdrop-filter.
 * Reutilizável em outros vídeos. Não altera o Radar.
 */
import type { CSSProperties, ReactNode } from "react";
import { ease, mix, prog } from "../tempo";

export const COR = {
  laranja: "#e77c20", laranjaClaro: "#f8a862", vinho: "#b9254e", rosa: "#cf496b", rosaClaro: "#f08aa5",
  texto: "#fff", texto2: "rgba(255,255,255,.62)", texto3: "rgba(255,255,255,.5)",
  borda: "rgba(255,255,255,.11)", vidro: "rgba(28,28,31,.86)",
};
// Cores vivas por padrão (aprovado em 11/11/2026: "a versão mais viva ficou ótima"); a marca continua #e77c20 / #b9254e.
export const DEGRADE = {
  laranja: "linear-gradient(145deg,#f39438,#d2640f)",
  vinho: "linear-gradient(145deg,#e25c82,#a91f49)",
  cinza: "linear-gradient(145deg,#3a3a3e,#232326)",
  barraL: "linear-gradient(90deg,#d2640f,#f39438)",
  barraV: "linear-gradient(90deg,#a91f49,#e25c82)",
};
export const FONTE = { display: "Unbounded, sans-serif", texto: "Manrope, sans-serif" };

/** Faixa dos componentes: entre a legenda (até ~y 540) e a interface das redes (a partir de ~y 1590). */
export const FAIXA = { top: 610, bottom: 1500, cy: 1055 } as const;

export type Fx = "pop" | "left" | "right" | "up" | "fade";

/**
 * Entrada padrão: movimento 20 f (cubic out) e foco 12 f (desfoque 10→0, expo out). Antes de `em`, invisível.
 * Valores arredondados (0,1 px) para não tremer; o filtro some de vez quando assenta.
 */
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

/**
 * Perda de foco (desfoque estratégico): quando outra coisa vira protagonista, o elemento recua
 * (desfoque até `px` e esmaece um pouco) entre `de` e `ate`, e volta se `ate` < Infinity.
 */
export function recua(f: number, de: number, ate = Infinity, px = 4, op = 0.55): CSSProperties {
  const ida = prog(f, de, 14, ease.p2inout), volta = ate === Infinity ? 0 : prog(f, ate, 14, ease.p2inout);
  const k = ida * (1 - volta);
  if (k <= 0) return {};
  return { filter: `blur(${(px * k).toFixed(1)}px)`, opacity: 1 - (1 - op) * k };
}

/**
 * Saída da cena inteira (troca de cena): desfoque 0→14 px, leve encolhimento e fade em 14 f.
 * A próxima cena começa a nascer do desfoque no meio dessa saída (sobreposição ~6 f).
 */
export function saida(f: number, em: number): CSSProperties {
  const o = prog(f, em, 14, ease.p3in);
  if (o <= 0) return {};
  return { opacity: 1 - o, filter: `blur(${(14 * o).toFixed(1)}px)`, transform: `scale(${(1 - 0.04 * o).toFixed(4)})` };
}

/** Caixa de tamanho fixo centrada em (x, y) do quadro. */
export function Centro({ w, h, x = 540, y = FAIXA.cy, children, style }: { w: number; h: number; x?: number; y?: number; children: ReactNode; style?: CSSProperties }) {
  return <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, ...style }}>{children}</div>;
}

/** Posição absoluta dentro de um componente. */
export const abs = (left: number, top: number, w?: number, h?: number): CSSProperties => ({ position: "absolute", left, top, width: w, height: h });

/** Painel de vidro escuro. `tom` = cor da borda (glow laranja/vinho) ou neutra. */
export function Vidro({ children, tom, raio = 32, style }: { children?: ReactNode; tom?: "laranja" | "vinho"; raio?: number; style?: CSSProperties }) {
  const borda = tom === "laranja" ? "rgba(231,124,32,.36)" : tom === "vinho" ? "rgba(207,73,107,.36)" : COR.borda;
  return (
    <div style={{
      position: "relative", borderRadius: raio, border: `1.5px solid ${borda}`,
      background: `linear-gradient(180deg, rgba(255,255,255,.04), rgba(255,255,255,0) 42%), ${COR.vidro}`,
      boxShadow: "0 30px 60px -28px rgba(0,0,0,.9), 0 8px 18px -10px rgba(0,0,0,.6)", ...style,
    }}>{children}</div>
  );
}

/** Caixa de ícone em degradê (laranja, vinho ou cinza). */
export function Icone({ children, tam = 96, raio, tom = "laranja", style }: { children: ReactNode; tam?: number; raio?: number; tom?: "laranja" | "vinho" | "cinza"; style?: CSSProperties }) {
  return (
    <div style={{
      width: tam, height: tam, borderRadius: raio ?? tam * 0.24, flex: "none", display: "grid", placeItems: "center", color: "#fff",
      background: DEGRADE[tom], border: tom === "cinza" ? `1.5px solid ${COR.borda}` : undefined, ...style,
    }}>{children}</div>
  );
}

/** Pílula (laranja, vinho ou neutra). */
export function Pilula({ children, tom = "laranja", tam = 26, style }: { children: ReactNode; tom?: "laranja" | "vinho" | "cinza"; tam?: number; style?: CSSProperties }) {
  const t = {
    laranja: { bg: "rgba(231,124,32,.18)", c: COR.laranjaClaro, b: "rgba(231,124,32,.48)" },
    vinho: { bg: "rgba(207,73,107,.18)", c: COR.rosaClaro, b: "rgba(207,73,107,.48)" },
    cinza: { bg: "rgba(255,255,255,.06)", c: "rgba(255,255,255,.68)", b: COR.borda },
  }[tom];
  return (
    <span style={{
      display: "inline-flex", alignItems: "center", gap: 12, padding: `${Math.round(tam * 0.46)}px ${Math.round(tam * 0.92)}px`, borderRadius: 999,
      fontFamily: FONTE.texto, fontWeight: 700, fontSize: tam, whiteSpace: "nowrap", background: t.bg, color: t.c, border: `1.5px solid ${t.b}`, ...style,
    }}>{children}</span>
  );
}

/** Rótulo em caixa alta. */
export const Rotulo = ({ children, cor = COR.texto3, tam = 24, style }: { children: ReactNode; cor?: string; tam?: number; style?: CSSProperties }) => (
  <div style={{ fontFamily: FONTE.texto, fontWeight: 600, fontSize: tam, letterSpacing: "0.08em", textTransform: "uppercase", color: cor, ...style }}>{children}</div>
);

/** Título display (Unbounded 600). */
export const Titulo = ({ children, tam = 40, cor = COR.texto, style }: { children: ReactNode; tam?: number; cor?: string; style?: CSSProperties }) => (
  <div style={{ fontFamily: FONTE.display, fontWeight: 600, fontSize: tam, lineHeight: 1.12, letterSpacing: "-0.01em", color: cor, ...style }}>{children}</div>
);

/** Barra de progresso: `p` 0→1 enche até `ate` (fração do trilho). */
export function Barra({ p, ate = 1, h = 14, fundo = DEGRADE.barraL, style }: { p: number; ate?: number; h?: number; fundo?: string; style?: CSSProperties }) {
  return (
    <div style={{ height: h, borderRadius: h / 2, background: "rgba(255,255,255,.08)", overflow: "hidden", ...style }}>
      <div style={{ height: "100%", width: `${(100 * ate * p).toFixed(2)}%`, borderRadius: h / 2, background: fundo }} />
    </div>
  );
}

/** Número que conta até `valor`. */
export const conta = (valor: number, p: number) => Math.round(valor * p);
