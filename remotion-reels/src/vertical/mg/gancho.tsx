/**
 * Componentes mg- do gancho (vídeo 2026-11-10 Atrair e reter pessoas), reutilizáveis.
 * Material e tokens do Radar Shorts (vidro escuro, short-label com ícone em degradê).
 * Não alteram o Radar. Toda animação vem por props (frames), nunca por CSS.
 *  - mg-curriculo-lupa (base documento-foco): face do documento + lupa que lê as linhas
 *  - mg-selo-pergunta (base selo-gargalo): selo com pop discreto
 *  - mg-card-passo (novo: vidro + short-label + chip): face do passo
 */
import type { CSSProperties, ReactNode } from "react";
import { ArrowDown, CircleHelp, FileText, UserRound } from "lucide-react";
import { ease, mix, prog } from "../tempo";

export const CARD = { w: 580, h: 760, raio: 36 };

/** Face de card de vidro (sem backdrop-filter: vai girar em 3D). */
export function Face({ children, verso = false, brilho = 0, style }: { children: ReactNode; verso?: boolean; brilho?: number; style?: CSSProperties }) {
  return (
    <div style={{
      position: "absolute", inset: 0, borderRadius: CARD.raio, overflow: "hidden",
      background: "linear-gradient(180deg, oklch(0.17 0 0 / 92%), oklch(0.13 0 0 / 92%))",
      border: `1.5px solid color-mix(in oklab, var(--brand-coral) ${Math.round(brilho * 70)}%, var(--video-glass-border))`,
      boxShadow: `var(--video-glass-shadow), 0 0 ${40 + 30 * brilho}px -12px color-mix(in oklab, var(--primary) ${Math.round(18 + 40 * brilho)}%, transparent)`,
      backfaceVisibility: "hidden", WebkitBackfaceVisibility: "hidden",
      transform: verso ? "rotateY(180deg)" : undefined, ...style,
    }}>
      {/* luz de borda no topo, como os painéis do Radar */}
      <div style={{ position: "absolute", top: 0, left: "12%", right: "12%", height: 1.5, background: "var(--video-edge-light)" }} />
      {children}
    </div>
  );
}

/** Ícone em caixa com degradê (short-label do Radar). */
export function IconeCaixa({ children, tam = 76 }: { children: ReactNode; tam?: number }) {
  return (
    <div style={{ width: tam, height: tam, borderRadius: tam * 0.26, display: "grid", placeItems: "center", background: "var(--gradient-platform-button)", color: "var(--primary-foreground)", boxShadow: "var(--video-edge-glow)", flexShrink: 0 }}>
      {children}
    </div>
  );
}

const barra = (w: number | string, cor = "oklch(1 0 0 / 13%)", h = 14): CSSProperties => ({ width: w, height: h, borderRadius: h / 2, background: cor });

/** Linhas lidas pela lupa: posição y (no card) de cada linha de Experiência. */
export const LINHAS_LIDAS = [418, 458, 498];
const LARG_LINHAS = [440, 400, 330];

/**
 * mg-curriculo-lupa — face do currículo. `lidas[k]` 0→1 = quanto a linha k já foi lida (acende em laranja).
 */
export function CurriculoFace({ lidas, titulo = "Currículo" }: { lidas: number[]; titulo?: string }) {
  return (
    <Face>
      <div style={{ position: "absolute", left: 56, top: 56, display: "flex", alignItems: "center", gap: 22 }}>
        <IconeCaixa><FileText size={40} strokeWidth={2.2} /></IconeCaixa>
        <span style={{ fontFamily: "var(--font-display)", fontWeight: 800, fontSize: 44, letterSpacing: "-0.01em" }}>{titulo}</span>
      </div>
      {/* identificação */}
      <div style={{ position: "absolute", left: 56, top: 186, display: "flex", alignItems: "center", gap: 26 }}>
        <div style={{ width: 118, height: 118, borderRadius: "50%", background: "var(--secondary)", border: "1.5px solid var(--video-glass-border)", display: "grid", placeItems: "center", color: "oklch(1 0 0 / 45%)" }}>
          <UserRound size={66} strokeWidth={1.8} />
        </div>
        <div style={{ display: "grid", gap: 16 }}>
          <div style={barra(230, "oklch(1 0 0 / 70%)", 18)} />
          <div style={barra(160)} />
        </div>
      </div>
      <Secao y={350} nome="Experiência" />
      {LINHAS_LIDAS.map((y, k) => (
        <div key={k} style={{ position: "absolute", left: 56, top: y, ...barra(LARG_LINHAS[k]), overflow: "hidden" }}>
          <div style={{ height: "100%", width: `${lidas[k] * 100}%`, background: "color-mix(in oklab, var(--brand-coral) 85%, transparent)", borderRadius: 7 }} />
        </div>
      ))}
      <Secao y={570} nome="Formação" />
      <div style={{ position: "absolute", left: 56, top: 638, ...barra(380) }} />
      <div style={{ position: "absolute", left: 56, top: 678, ...barra(270) }} />
    </Face>
  );
}

function Secao({ y, nome }: { y: number; nome: string }) {
  return <div style={{ position: "absolute", left: 56, top: y, fontSize: 24, fontWeight: 700, letterSpacing: "0.16em", textTransform: "uppercase", color: "var(--muted-foreground)" }}>{nome}</div>;
}

/** Lupa (círculo de vidro com borda laranja + cabo). Centro da lente na origem. */
export function Lupa({ op = 1, blur = 0, rot = 0 }: { op?: number; blur?: number; rot?: number }) {
  return (
    <svg width={260} height={260} viewBox="-90 -90 260 260" style={{ position: "absolute", left: -90, top: -90, opacity: op, filter: `blur(${blur}px) drop-shadow(0 18px 30px oklch(0 0 0 / 55%))`, transform: `rotate(${rot}deg)`, transformOrigin: "90px 90px", overflow: "visible" }}>
      <circle cx={0} cy={0} r={66} fill="color-mix(in oklab, var(--brand-coral) 10%, oklch(1 0 0 / 4%))" stroke="var(--brand-coral)" strokeWidth={13} />
      <path d="M -30 -38 A 46 46 0 0 1 22 -40" fill="none" stroke="oklch(1 0 0 / 35%)" strokeWidth={6} strokeLinecap="round" />
      <path d="M 50 50 L 112 112" stroke="var(--brand-coral)" strokeWidth={22} strokeLinecap="round" />
    </svg>
  );
}

/** mg-selo-pergunta — selo com ícone; `p` 0→1 = entrada (pop discreto). */
export function SeloPergunta({ texto, p, sai = 0 }: { texto: string; p: number; sai?: number }) {
  const s = mix(0.82, 1, ease.pop(p));
  const op = Math.min(1, p * 1.6) * (1 - sai);
  return (
    <div style={{
      display: "flex", alignItems: "center", gap: 16, padding: "22px 34px 22px 26px", borderRadius: 999, whiteSpace: "nowrap",
      background: "oklch(0.16 0 0 / 94%)", border: "2.5px solid var(--brand-coral)", color: "var(--brand-coral)",
      boxShadow: "var(--video-glass-shadow), 0 0 44px -12px color-mix(in oklab, var(--primary) 55%, transparent)",
      fontSize: 46, fontWeight: 800, opacity: op, filter: `blur(${8 * (1 - Math.min(1, p * 1.4)) + 8 * sai}px)`, transform: `scale(${s * (1 - 0.06 * sai)})`,
    }}>
      <CircleHelp size={48} strokeWidth={2.6} />{texto}
    </div>
  );
}

/**
 * mg-card-passo — verso: chip do passo, título por palavra, seta de ordem.
 * f = frame global; em* = frames das batidas.
 */
export function PassoFace({ f, emChip, emTitulo, emSeta, chip, titulo, brilho }: {
  f: number; emChip: number; emTitulo: number; emSeta: number; chip: string; titulo: string[][]; brilho: number;
}) {
  const pc = prog(f, emChip, 16), fc = prog(f, emChip, 10, ease.expoOut);
  const pa = prog(f, emChip + 6, 16), fa = prog(f, emChip + 6, 10, ease.expoOut);
  const giro = prog(f, emSeta, 20, ease.p4inout);
  const acende = prog(f, emSeta, 12, ease.expoOut);
  let n = 0;
  return (
    <Face brilho={brilho}>
      <div style={{ position: "absolute", left: 56, top: 64, opacity: fc, filter: `blur(${8 * (1 - fc)}px)`, transform: `translateY(${18 * (1 - pc)}px)` }}>
        <div style={{ display: "inline-flex", alignItems: "center", gap: 12, padding: "14px 26px", borderRadius: 999, background: "var(--gradient-platform-button)", color: "var(--primary-foreground)", fontSize: 28, fontWeight: 800, letterSpacing: "0.12em", textTransform: "uppercase", boxShadow: "var(--video-edge-glow)" }}>
          <span style={{ width: 12, height: 12, borderRadius: "50%", background: "var(--primary-foreground)" }} />{chip}
        </div>
      </div>
      <div style={{ position: "absolute", left: 56, top: 200, width: CARD.w - 112 }}>
        {titulo.map((linha, li) => (
          <div key={li} style={{ display: "flex", gap: 20, height: 84 }}>
            {linha.map((w) => {
              const a = emTitulo + 4 * n++;
              const k = prog(f, a, 15, ease.p3out), kf = prog(f, a, 9, ease.expoOut);
              return (
                <span key={w} style={{ display: "inline-block", overflow: "hidden", paddingBottom: 10 }}>
                  <span style={{ display: "inline-block", fontFamily: "var(--font-display)", fontWeight: 800, fontSize: 58, lineHeight: "74px", letterSpacing: "-0.02em", transform: `translateY(${100 * (1 - k)}%)`, opacity: kf, filter: `blur(${5 * (1 - kf)}px)` }}>{w}</span>
                </span>
              );
            })}
          </div>
        ))}
      </div>
      {/* seta de ordem: entra apagada, vira 180° e acende em "inverte" */}
      <div style={{ position: "absolute", left: 56, bottom: 64, display: "flex", alignItems: "center", gap: 24, opacity: fa, filter: `blur(${8 * (1 - fa)}px)`, transform: `translateY(${18 * (1 - pa)}px)` }}>
        <div style={{
          width: 132, height: 132, borderRadius: 36, display: "grid", placeItems: "center",
          background: `color-mix(in oklab, var(--brand-coral) ${Math.round(acende * 100)}%, var(--secondary))`,
          color: acende > 0.5 ? "var(--primary-foreground)" : "oklch(1 0 0 / 55%)",
          border: "1.5px solid var(--video-glass-border)", boxShadow: acende > 0 ? `0 0 ${50 * acende}px -10px color-mix(in oklab, var(--primary) 60%, transparent)` : undefined,
        }}>
          <ArrowDown size={72} strokeWidth={2.6} style={{ transform: `rotate(${180 * giro}deg)` }} />
        </div>
        <div style={{ display: "grid", gap: 14 }}>
          <div style={barra(200, `color-mix(in oklab, var(--brand-coral) ${Math.round(acende * 80)}%, oklch(1 0 0 / 13%))`)} />
          <div style={barra(140)} />
        </div>
      </div>
    </Face>
  );
}
