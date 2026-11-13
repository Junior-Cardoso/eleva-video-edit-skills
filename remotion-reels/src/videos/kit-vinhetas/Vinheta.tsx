/**
 * Vinheta de abertura Eleva (kit) — 5 s, vertical 1080×1920 ou horizontal 1920×1080 (pela composição).
 *
 * Roteiro (30 fps, 150 f):
 *  0–60    fundo: o degradê da base aparece e depois cresce um pouco (até o fim)
 *  10–44   logo nasce do desfoque (escala .9→1), com halo quente atrás e um brilho que atravessa o logo
 *  38–72   fio de luz fino se abre sob o logo
 *  54–80   chip com o site nasce do desfoque
 *  44–130  grow lento no logo e no chip
 *  76–98   cursor entra e clica no chip (ondinha + chip acende)
 *  116–150 encerramento: tudo desfoca e some, em cascata; o fundo escurece no fim
 * Sem texto de exemplo; a trilha e os efeitos entram na mixagem (fora do Remotion).
 */
import { AbsoluteFill, Img, useCurrentFrame, useVideoConfig } from "remotion";
import { Globe, MousePointer2 } from "lucide-react";
import { Fundo } from "../../vertical/Palco";
import { ease, mix, prog } from "../../vertical/tempo";
import logo from "@marca/eleva/logo-eleva-claro.png";

export const VINHETA_TOTAL = 150;
const SITE = "elevamentoria.com.br";
const r = (x: number, d = 2) => Number(x.toFixed(d));

/** Pino suave 0→1→0 entre a e b (pico em p). */
const pino = (f: number, a: number, p: number, b: number) =>
  f <= a || f >= b ? 0 : f < p ? ease.p2out((f - a) / (p - a)) : 1 - ease.p2inout((f - p) / (b - p));

export function Vinheta({ vivo = 1 }: { vivo?: number }) {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const vert = H > W;
  // layout
  const cx = W / 2;
  const logoW = vert ? 600 : 640;
  const logoY = vert ? 880 : 455;
  const chipY = vert ? 1115 : 680;
  const fio = vert ? 430 : 560;

  // fundo: aparece e depois cresce um pouco
  const base = mix(0.15, 0.85, prog(f, 0, 60, ease.p2inout)) + 0.15 * prog(f, 60, 80, ease.p2inout);
  const k = 0.55 * prog(f, 20, 120, ease.p2inout);
  const fimTudo = prog(f, 136, 14, ease.p2inout); // o fundo escurece no fim

  // logo
  const lIn = prog(f, 10, 34, ease.expoOut);
  const lFoco = prog(f, 10, 26, ease.expoOut);
  const lOut = prog(f, 124, 18, ease.p3in);
  const lGrow = 1 + 0.05 * prog(f, 30, 100, ease.linear);
  const lEsc = mix(0.9, 1, lIn) * lGrow * (1 + 0.03 * lOut);
  const lOp = lIn * (1 - lOut);
  const lBlur = 18 * (1 - lFoco) + 12 * lOut;
  const brilho = prog(f, 44, 34, ease.p2inout); // faixa de luz atravessando o logo

  // halo e fio de luz
  const halo = pino(f, 12, 54, 150) * (1 - lOut);
  const fioP = prog(f, 38, 34, ease.expoOut) * (1 - prog(f, 118, 16, ease.p3in));

  // chip
  const cIn = prog(f, 54, 26, ease.expoOut);
  const cFoco = prog(f, 54, 20, ease.expoOut);
  const cOut = prog(f, 116, 18, ease.p3in);
  const clique = 96;
  const aperta = pino(f, clique - 3, clique + 1, clique + 10);
  const aceso = prog(f, clique, 10, ease.p2out);
  const cGrow = 1 + 0.04 * prog(f, 70, 60, ease.linear);
  const cEsc = mix(0.92, 1, cIn) * cGrow * (1 - 0.05 * aperta) * (1 + 0.03 * cOut);
  const cOp = cIn * (1 - cOut);
  const cBlur = 16 * (1 - cFoco) + 12 * cOut;
  const cY = chipY + 18 * (1 - cIn);

  // cursor
  const alvoX = cx + (vert ? 210 : 190), alvoY = chipY + 14;
  const ida = prog(f, 76, clique - 78, ease.p3out);
  const sai = prog(f, clique + 8, 22, ease.p2inout);
  const kx = mix(mix(alvoX + 240, alvoX, ida), alvoX + 90, sai), ky = mix(mix(alvoY + 260, alvoY, ida), alvoY + 120, sai);
  const kOp = prog(f, 76, 8, ease.p2out) * (1 - prog(f, clique + 18, 12, ease.p3in));
  const onda = prog(f, clique, 22, ease.expoOut);

  return (
    <AbsoluteFill style={{ background: "#0f0e0e", overflow: "hidden" }}>
      <AbsoluteFill style={{ opacity: 1 - 0.85 * fimTudo }}>
        <Fundo f={f} k={k} base={base} vivo={vivo} largo={vert ? 1 : 1.4} desce={vert ? 0 : 6} />
      </AbsoluteFill>

      {/* halo quente atrás do logo */}
      <div style={{
        position: "absolute", left: cx - 520, top: logoY - 360, width: 1040, height: 720, borderRadius: "50%",
        background: `radial-gradient(closest-side, rgba(${vivo ? "236,128,40" : "231,124,32"},${r(0.2 * halo + 0.06 * vivo * halo)}), rgba(185,37,78,${r(0.07 * halo)}) 55%, transparent 100%)`,
        transform: `scale(${r(0.85 + 0.25 * halo, 4)})`, filter: "blur(10px)",
      }} />

      {/* logo */}
      <div style={{
        position: "absolute", left: cx - logoW / 2, top: logoY - (logoW * 630) / 1835 / 2, width: logoW,
        opacity: r(lOp, 3), transform: `scale(${r(lEsc, 4)})`, filter: lBlur > 0.2 ? `blur(${r(lBlur, 1)}px)` : undefined,
      }}>
        <Img src={logo} style={{ width: "100%", display: "block" }} />
        {/* brilho que atravessa o logo (mascarado pelo próprio logo) */}
        {brilho > 0 && brilho < 1 && (
          <div style={{
            position: "absolute", inset: 0, WebkitMaskImage: `url(${logo})`, WebkitMaskSize: "100% 100%", maskImage: `url(${logo})`, maskSize: "100% 100%",
            background: `linear-gradient(105deg, transparent ${r(-30 + 130 * brilho)}%, rgba(255,214,170,.95) ${r(-18 + 130 * brilho)}%, transparent ${r(-6 + 130 * brilho)}%)`,
          }} />
        )}
      </div>

      {/* fio de luz sob o logo */}
      <div style={{
        position: "absolute", left: cx - (fio * fioP) / 2, top: logoY + (logoW * 630) / 1835 / 2 + (vert ? 42 : 34), width: fio * fioP, height: 2,
        background: "linear-gradient(90deg, transparent, rgba(231,124,32,.9), rgba(207,73,107,.6), transparent)", opacity: r(0.8 * fioP, 3),
        boxShadow: "0 0 18px rgba(231,124,32,.45)",
      }} />

      {/* chip com o site */}
      <div style={{
        position: "absolute", left: cx, top: cY, transform: `translate(-50%, -50%) scale(${r(cEsc, 4)})`,
        opacity: r(cOp, 3), filter: cBlur > 0.2 ? `blur(${r(cBlur, 1)}px)` : undefined,
      }}>
        <div style={{
          display: "flex", alignItems: "center", gap: 16, padding: vert ? "22px 38px" : "18px 34px", borderRadius: 999,
          background: aceso > 0 ? `linear-gradient(145deg, rgba(240,141,53,${r(0.22 * aceso)}), rgba(28,28,31,.82))` : "rgba(28,28,31,.78)",
          border: `1.5px solid rgba(231,124,32,${r(0.35 + 0.45 * aceso)})`,
          boxShadow: `0 18px 40px -18px rgba(0,0,0,.9), 0 0 ${r(30 * aceso)}px rgba(231,124,32,${r(0.35 * aceso)})`,
          backdropFilter: "blur(18px)", color: "#fff", fontFamily: "Manrope, sans-serif", fontWeight: 600, fontSize: vert ? 34 : 30, letterSpacing: "0.01em",
        }}>
          <Globe size={vert ? 32 : 28} color="#f6a05a" strokeWidth={2} />
          <span>{SITE}</span>
        </div>
      </div>

      {/* ondinha do clique */}
      {onda > 0 && onda < 1 && (
        <div style={{
          position: "absolute", left: alvoX - 70, top: alvoY - 70, width: 140, height: 140, borderRadius: "50%",
          border: "2px solid rgba(246,160,90,.9)", transform: `scale(${r(0.2 + 0.9 * onda, 3)})`, opacity: r(1 - onda, 3),
        }} />
      )}

      {/* cursor */}
      {kOp > 0 && (
        <div style={{ position: "absolute", left: kx, top: ky, opacity: r(kOp, 3), transform: `scale(${r(1 - 0.14 * aperta, 3)})`, transformOrigin: "0 0", filter: "drop-shadow(0 6px 10px rgba(0,0,0,.7))" }}>
          <MousePointer2 size={vert ? 60 : 54} strokeWidth={1.8} fill="#fff" color="#111" />
        </div>
      )}
    </AbsoluteFill>
  );
}
