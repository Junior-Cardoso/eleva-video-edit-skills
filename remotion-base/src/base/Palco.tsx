import type { ReactNode } from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

/**
 * Palco 1920×1080 com fundo TRANSPARENTE (o render sai com alfa e entra sobre o vídeo na montagem).
 * `fundo`: só para conferir um still (um quadro do bruto em public/); nunca no render de verdade.
 * Coordenadas em px do quadro: margens de 56 px nas laterais e 48 px no topo e na base;
 * zona do rosto x 620–1300, y 0–700 nunca coberta.
 */
export function Palco({ children, fundo }: { children: ReactNode; fundo?: string }) {
  return (
    <AbsoluteFill style={{ backgroundColor: "transparent", fontFamily: "Manrope, sans-serif", color: "var(--foreground)" }}>
      {fundo ? <Img src={staticFile(fundo)} style={{ position: "absolute", inset: 0, width: 1920, height: 1080, objectFit: "cover" }} /> : null}
      {children}
    </AbsoluteFill>
  );
}

/** Posiciona um elemento num ponto do palco (px), sem medir o DOM. */
export function Em({ x, y, children, ancora = "topo-esquerda" }: {
  x: number; y: number; children: ReactNode; ancora?: "topo-esquerda" | "topo-direita" | "base-esquerda" | "base-direita" | "centro";
}) {
  const t = {
    "topo-esquerda": "translate(0, 0)", "topo-direita": "translate(-100%, 0)", "base-esquerda": "translate(0, -100%)",
    "base-direita": "translate(-100%, -100%)", centro: "translate(-50%, -50%)",
  }[ancora];
  return <div style={{ position: "absolute", left: x, top: y, transform: t }}>{children}</div>;
}
