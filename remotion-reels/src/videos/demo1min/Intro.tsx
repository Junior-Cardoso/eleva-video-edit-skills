import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { EASE_IN, EASE_OUT, prog } from "../../anim/anim";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const LOGO = staticFile("demo1min/logo.png"); // 1117×384, branco com alfa
const W = 900, H = (384 / 1117) * 900;

/** Abertura de 5 s: logo do Grupo Eleva montando em partes, brilho em degradê, frase do vídeo, saída por aproximação. */
export function Intro() {
  const f = useCurrentFrame();
  const t = f / 30;
  const icon = prog(t, 0.2, 0.9);
  const elev = prog(t, 0.75, 0.8);
  const grupo = prog(t, 1.35, 0.7);
  const brilho = interpolate(t, [2.2, 3.4], [-0.3, 1.3], { ...clamp, easing: EASE_IN });
  const frase = prog(t, 2.5, 0.7);
  const sai = interpolate(t, [4.2, 4.9], [0, 1], { ...clamp, easing: EASE_OUT });
  const fundo = 1 - interpolate(t, [4.55, 4.95], [0, 1], clamp);
  const glow = 0.55 + 0.45 * Math.sin(t * 1.6);
  const camada = (clip: string, style: React.CSSProperties = {}) => (
    <Img src={LOGO} style={{ position: "absolute", inset: 0, width: W, height: H, clipPath: clip, ...style }} />
  );
  return (
    <AbsoluteFill style={{ background: `oklch(0.1 0 0 / ${fundo})`, overflow: "hidden" }}>
      {/* brilho do fundo e grade, como o glow-bg / grid-lines do Radar */}
      <AbsoluteFill style={{ opacity: fundo, background: `radial-gradient(45% 55% at 50% 48%, color-mix(in oklab, var(--brand-coral) ${10 + 8 * glow}%, transparent), transparent 70%)` }} />
      <AbsoluteFill style={{ opacity: 0.6 * fundo, backgroundImage: "linear-gradient(oklch(1 0 0 / 6%) 1px, transparent 1px), linear-gradient(90deg, oklch(1 0 0 / 6%) 1px, transparent 1px)", backgroundSize: "56px 56px", maskImage: "radial-gradient(ellipse at center, black 25%, transparent 70%)", transform: `scale(${1 + t * 0.01})` }} />

      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", transform: `scale(${1 + 0.18 * sai})`, opacity: 1 - sai, filter: `blur(${16 * sai}px)` }}>
        <div style={{ position: "relative", width: W, height: H }}>
          {/* brilho atrás do símbolo */}
          <div style={{ position: "absolute", left: W * 0.885 - 160, top: H * 0.64 - 160, width: 320, height: 320, borderRadius: "50%", opacity: icon * (0.5 + 0.3 * glow), background: "radial-gradient(circle, color-mix(in oklab, var(--brand-coral) 45%, transparent), transparent 65%)" }} />
          {/* símbolo (o "A" no círculo) */}
          {camada("inset(29% 0 0 76.5%)", {
            opacity: icon, filter: `blur(${12 * (1 - icon)}px)`,
            transform: `rotate(${-120 * (1 - icon)}deg) scale(${0.45 + 0.55 * icon})`, transformOrigin: "88.5% 64%",
          })}
          {/* ELEV, revelado da esquerda */}
          {camada(`inset(29% ${100 - 74 * elev}% 0 0)`, { opacity: Math.min(1, elev * 2), transform: `translateX(${-24 * (1 - elev)}px)` })}
          {/* GRUPO */}
          {camada("inset(0 0 86% 0)", { opacity: grupo, transform: `translateY(${12 * (1 - grupo)}px)`, letterSpacing: 0 })}
          {/* brilho em degradê correndo dentro do logo */}
          <div style={{
            position: "absolute", inset: 0, WebkitMaskImage: `url(${LOGO})`, maskImage: `url(${LOGO})`, WebkitMaskSize: "100% 100%", maskSize: "100% 100%",
            background: `linear-gradient(105deg, transparent ${brilho * 100 - 18}%, var(--brand-coral) ${brilho * 100 - 6}%, var(--brand-platform-pink) ${brilho * 100}%, transparent ${brilho * 100 + 10}%)`,
            opacity: brilho > -0.25 && brilho < 1.25 ? 0.95 : 0,
          }} />
        </div>
        <div style={{ marginTop: 56, fontSize: 34, fontWeight: 600, letterSpacing: "-0.01em", color: "oklch(1 0 0 / 82%)", opacity: frase, transform: `translateY(${16 * (1 - frase)}px)`, filter: `blur(${6 * (1 - frase)}px)` }}>
          Como fazer sua empresa crescer{" "}
          <span style={{ background: "var(--gradient-platform)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", fontWeight: 800 }}>sem você trabalhar o dobro</span>
        </div>
        <div style={{ marginTop: 26, height: 4, width: 220 * frase, borderRadius: 4, background: "var(--gradient-platform)" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
