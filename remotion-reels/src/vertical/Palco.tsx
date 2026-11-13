/**
 * Peças-base do motion vertical 9:16 (fluxo mg-*): Palco9x16, Fundo, CameraVirtual, Cena.
 * Reaproveitadas em todo vídeo. Animação sempre pelo frame, nunca por CSS.
 */
import "./tema-vertical.css";
import type { CSSProperties, ReactNode } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

export const PALCO = { largura: 1080, altura: 1920, util: { x0: 90, x1: 910, y0: 220, y1: 1590 }, centroX: 540 } as const;

/** Palco 1080×1920 com a fonte e as cores da marca. */
export function Palco9x16({ children, style }: { children: ReactNode; style?: CSSProperties }) {
  return (
    <AbsoluteFill style={{ width: PALCO.largura, height: PALCO.altura, overflow: "hidden", background: "var(--background)", color: "var(--foreground)", fontFamily: "var(--font-sans)", ...style }}>
      {children}
    </AbsoluteFill>
  );
}

/**
 * Fundo vertical (referência da pessoa, 10/11): brilho quente saindo da base no centro
 * (laranja amarronzado), puxando para vinho nas laterais e sumindo no escuro até ~metade da altura.
 * `k` 0→1 = intensidade: o brilho cresce (sobe e alarga) e esquenta; no fim do vídeo ganha espaço.
 * `f` = frame: movimento fluido e lento (respiração ~7 s e leve balanço lateral), nunca pulsação rápida.
 * `base` 0→1 = presença do brilho de base (manto + núcleo); 1 = o look aprovado. Abaixo de 1 o fundo
 * começa mais contido (revisão 10/11: começar contido e clarear aos poucos até o fim).
 */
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

export type Camada = { s?: number; x?: number; y?: number };

/**
 * Câmera virtual em dois contêineres aninhados:
 * `externa` = aproximação/recuo com ease-out; `interna` = deriva linear a cena inteira.
 * Assim a velocidade nunca cai a zero no meio (o zoom não "engasga").
 * `origem` = ponto do mundo que fica fixo no zoom.
 */
export function CameraVirtual({ externa = {}, interna = {}, origem = [PALCO.centroX, 960], children }: {
  externa?: Camada; interna?: Camada; origem?: [number, number]; children: ReactNode;
}) {
  const t = (c: Camada) => `translate(${c.x ?? 0}px, ${c.y ?? 0}px) scale(${c.s ?? 1})`;
  const o = `${origem[0]}px ${origem[1]}px`;
  return (
    <AbsoluteFill style={{ transform: t(externa), transformOrigin: o }}>
      <AbsoluteFill style={{ transform: t(interna), transformOrigin: o }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
}

/**
 * Janela de tempo de uma cena (frames globais). Só monta entre f0-antes e f1+depois
 * e passa o frame global ao filho (as batidas usam frames globais do dados.json).
 */
export function Cena({ f0, f1, antes = 0, depois = 0, children }: { f0: number; f1: number; antes?: number; depois?: number; children: (f: number) => ReactNode }) {
  const f = useCurrentFrame();
  if (f < f0 - antes || f > f1 + depois) return null;
  return <>{children(f)}</>;
}

/**
 * Marca fixa no topo, centrada no eixo do quadro, fora da câmera (não acompanha o zoom).
 * Fica o vídeo inteiro e sai (desfoque + fade) em `sai`, quando o fecho assume a marca.
 */
export function MarcaFixa({ src, f, sai = Infinity, largura = 240, y = 190, durSai = 10 }: { src: string; f: number; sai?: number; largura?: number; y?: number; durSai?: number }) {
  const entra = Math.min(1, Math.max(0, f / 8));
  const out = sai === Infinity ? 0 : Math.min(1, Math.max(0, (f - sai) / durSai));
  const o = out * out; // power2.in simples
  if (out >= 1) return null;
  return (
    <img src={src} style={{
      position: "absolute", left: PALCO.centroX, top: y, width: largura, transform: `translate(-50%, -50%) scale(${1 - 0.04 * o})`,
      opacity: entra * (1 - o), filter: `blur(${8 * o}px)`,
    }} />
  );
}

/** Posiciona um elemento pelo centro (x, y) no mundo 1080×1920. */
export function No({ x, y, children, style }: { x: number; y: number; children: ReactNode; style?: CSSProperties }) {
  return <div style={{ position: "absolute", left: x, top: y, transform: "translate(-50%, -50%)", ...style }}>{children}</div>;
}
