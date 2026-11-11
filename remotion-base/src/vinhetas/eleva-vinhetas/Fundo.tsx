/**
 * Fundo Eleva: brilho quente da base (laranja amarronzado), vinho nas laterais, topo escuro, movimento lento.
 * `vivo` 1 = cores vivas (padrão); `largo`/`desce` = abrir e baixar o brilho no quadro horizontal (1,4 / 6).
 */
import { AbsoluteFill } from "remotion";

/** Mistura duas cores hex (#rrggbb) — usado pelo `vivo` do Fundo. */
const mixHex = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return "#" + pa.map((x, i) => Math.round(x + (pb[i] - x) * t).toString(16).padStart(2, "0")).join("");
};

/**
 * `vivo` 0→1 = cores do brilho mais vivas e menos opacas (pedido de 11/11: "um pouco mais vivas, sem exagero").
 * 1 = padrão desde 11/11/2026 (laranja e vinho mais saturados e presentes); 0 = o look do piloto de 10/11.
 */
export function Fundo({ f = 0, k = 0, base = 1, vivo = 1, largo = 1, desce = 0 }: { f?: number; k?: number; base?: number; vivo?: number; largo?: number; desce?: number }) {
  const V = (a: string, b: string) => mixHex(a, b, vivo);
  const t = f / 30;
  const resp = Math.sin((2 * Math.PI * t) / 7.2);            // respiração lenta
  const resp2 = Math.sin((2 * Math.PI * t) / 11.3 + 1.3);    // segunda onda, fora de fase
  const cx = 50 + 2.2 * Math.sin((2 * Math.PI * t) / 13.7);  // balanço lateral sutil
  // largo = abre o brilho na horizontal; desce = baixa o centro (em % da altura). Quadro horizontal: largo ~1,4, desce ~6.
  const nx = largo * 62 * (1 + 0.32 * k) * (1 + 0.025 * resp2), ny = 40 * (1 + 0.75 * k) * (1 + 0.04 * resp);
  const mx = largo * 120 * (1 + 0.15 * k), my = 58 * (1 + 0.55 * k) * (1 + 0.025 * resp2);
  const escuro = 55 - 22 * k; // a sombra do topo recua quando o brilho ganha espaço
  return (
    <AbsoluteFill style={{ background: "oklch(0.115 0.004 30)" }}>
      {/* manto vinho largo na base (laterais) */}
      <AbsoluteFill style={{ opacity: base, background: `radial-gradient(${mx}% ${my}% at ${100 - cx}% ${100 + desce}%, ${V("#4a1a26", "#74203f")} 0%, ${V("#3a1520", "#5a1a32")} 38%, ${V("#22100f", "#2c1114")} 62%, transparent 85%)` }} />
      {/* núcleo quente no centro da base */}
      <AbsoluteFill style={{ opacity: base, background: `radial-gradient(${nx}% ${ny}% at ${cx}% ${102 + desce}%, ${V("#7a4219", "#b3591b")} 0%, ${V("#66361a", "#93461a")} 22%, ${V("#4d2618", "#642c18")} 45%, rgba(60,28,24,0.5) 65%, transparent 85%)` }} />
      {/* calor extra que entra com a intensidade */}
      <AbsoluteFill style={{ opacity: k * (0.92 + 0.08 * resp), background: `radial-gradient(${largo * 48 * (1 + 0.5 * k)}% ${30 * (1 + 0.8 * k)}% at ${cx}% ${104 + desce}%, ${V("#a35a22", "#d9701f")} 0%, rgba(${Math.round(140 + 50 * vivo)},${Math.round(72 + 10 * vivo)},30,${(0.55 + 0.1 * vivo).toFixed(2)}) 40%, transparent 80%)` }} />
      {/* topo escuro */}
      <AbsoluteFill style={{ background: `linear-gradient(to bottom, #0f0e0e 0%, rgba(15,14,14,0.85) ${escuro * 0.55}%, transparent ${escuro}%)` }} />
      {/* cantos fechados */}
      <AbsoluteFill style={{ background: "radial-gradient(140% 90% at 50% 60%, transparent 60%, oklch(0 0 0 / 35%) 100%)" }} />
    </AbsoluteFill>
  );
}
