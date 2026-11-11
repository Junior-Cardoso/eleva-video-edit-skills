import type { CSSProperties, ReactNode } from "react";

/**
 * Cartão de vidro Eleva (fundo escuro translúcido + borda fina + sombra). SEM backdrop-filter:
 * o desfoque do que está atrás é feito na montagem (o render sai com alfa e não vê o vídeo).
 * `faixa`: barra lateral em degradê (citação, tarja). Tamanho sempre fixo (nada de medir o DOM).
 */
export function Vidro({ children, w, h, raio = 28, pad = 40, faixa, style }: {
  children: ReactNode; w?: number; h?: number; raio?: number; pad?: number | string; faixa?: "esquerda" | "topo"; style?: CSSProperties;
}) {
  return (
    <div style={{
      position: "relative", width: w, height: h, borderRadius: raio, overflow: "hidden", padding: pad,
      background: "var(--vidro-fundo)", border: "1px solid var(--vidro-borda)",
      boxShadow: "0 20px 60px -20px oklch(0 0 0 / 70%)", color: "var(--foreground)", fontFamily: "Manrope, sans-serif",
      ...style,
    }}>
      {faixa === "esquerda" && <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: 8, background: "var(--gradient-platform)" }} />}
      {faixa === "topo" && <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 6, background: "var(--gradient-platform)" }} />}
      {children}
    </div>
  );
}

/** Kicker: ponto laranja + texto em caixa alta espaçada ("PESQUISA · 10.NOV.2026"). */
export function Kicker({ children, tam = 20 }: { children: ReactNode; tam?: number }) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: tam, fontWeight: 600, letterSpacing: "0.2em",
      textTransform: "uppercase", color: "var(--brand-coral)" }}>
      <span style={{ width: 10, height: 10, borderRadius: 99, background: "var(--brand-coral)" }} />
      {children}
    </div>
  );
}
