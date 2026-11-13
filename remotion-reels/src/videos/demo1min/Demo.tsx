import type { ReactNode } from "react";
import { AbsoluteFill, Audio, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { LogoCanto } from "@radar/componentes";
import { Intro } from "./Intro";
import { CardNumero, CardVerdade, Rodape } from "../../radar-ext/variacoes";
import { Palavras, Card, Kicker } from "../../radar-ext/variacoes";

export const FPS = 30;
export const AROLL_IN = 142; // frame em que a fala começa (fim da abertura)
export const AROLL_DUR = 63.7;
export const TOTAL = AROLL_IN + Math.round(AROLL_DUR * FPS);
const g = (s: number) => AROLL_IN + Math.round(s * FPS); // tempo da A-roll (s) → frame global
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/* ───────── Câmera (tempo da A-roll, s) ─────────
   Troca de plano a cada corte (aberto 1.00 ↔ fechado ~1.08), aberto quando entra componente,
   punch curto na frase forte, aproximação lenta na pergunta. Origem no rosto (965, 300). */
type K = { t: number; s: number; e?: (x: number) => number };
const io = Easing.bezier(0.45, 0, 0.2, 1);
const out = Easing.out(Easing.exp);
const CAM: K[] = [
  { t: 0, s: 1.14 }, { t: 0.55, s: 1.0, e: out }, { t: 6.8, s: 1.02 },          // c0 aberto (chegada da abertura)
  { t: 6.8, s: 1.08 }, { t: 16.47, s: 1.09 },                                      // c1 fechado
  { t: 16.47, s: 1.0 }, { t: 23.81, s: 1.0 },                                      // c2 aberto (número à direita)
  { t: 23.81, s: 1.04 }, { t: 24.25, s: 1.04 }, { t: 24.55, s: 1.14, e: out },     // c3 punch em "o contrário"
  { t: 27.1, s: 1.14 }, { t: 27.5, s: 1.0, e: io }, { t: 31.69, s: 1.0 },          //    abre antes do card
  { t: 31.69, s: 1.08 }, { t: 34.19, s: 1.08 },                                    // c4 fechado
  { t: 34.19, s: 1.0 }, { t: 40.3, s: 1.0 }, { t: 44.0, s: 1.1, e: io },           // c5 aberto → aproxima na pergunta
  { t: 44.45, s: 1.0, e: io }, { t: 53.3, s: 1.0 }, { t: 53.6, s: 1.1, e: out },    //    punch em "friozinho na barriga"
  { t: 55.2, s: 1.1 }, { t: 57.0, s: 1.03, e: io }, { t: 63.7, s: 1.08, e: io },    //    volta suave e aproxima até o fim
];
function escala(ts: number) {
  for (let i = CAM.length - 1; i >= 0; i--) {
    if (ts >= CAM[i].t) {
      const a = CAM[i], b = CAM[i + 1];
      if (!b || b.t === a.t) return a.s;
      return interpolate(ts, [a.t, b.t], [a.s, b.s], { ...clamp, easing: b.e ?? ((x) => x) });
    }
  }
  return CAM[0].s;
}

/* ───────── Música: cheia na abertura, quase inaudível no começo da fala, some ───────── */
function volMusica(f: number) {
  const t = f / FPS;
  const base = 0.5;
  if (t < 4.35) return base;
  if (t < 5.6) return interpolate(t, [4.35, 5.6], [base, 0.045], { easing: Easing.inOut(Easing.quad) });
  if (t < 13) return 0.045;
  return interpolate(t, [13, 18.5], [0.045, 0], { ...clamp, easing: Easing.in(Easing.quad) });
}

/* ───────── Sons (tempo da A-roll, s; negativo = durante a abertura) ───────── */
const S = (n: string) => staticFile(`demo1min/sfx/${n}`);
const SFX: { at: number; src: string; v: number; dur?: number }[] = [
  { at: -4.53, src: S("movie-impact-intro-presentation__mk2902.wav"), v: 0.32, dur: 3.5 },
  { at: -2.3, src: S("modern-technology-select__mk3124.wav"), v: 0.10 },
  { at: -0.55, src: S("air-zoom-vacuum__mk2608.wav"), v: 0.22 },
  { at: 18.0, src: S("quick-swoosh-accent__mk1464.wav"), v: 0.13 },
  ...[18.35, 18.6, 18.85].map((at) => ({ at, src: S("typewriter-soft-click__mk1125.wav"), v: 0.12 })),
  { at: 19.25, src: S("short-bass-hit__mk2299.wav"), v: 0.24 },
  { at: 24.25, src: S("quick-zoom-impact__mk772.wav"), v: 0.12 },
  { at: 27.5, src: S("air-woosh__mk1489.wav"), v: 0.12, dur: 1.4 },
  { at: 30.1, src: S("explainer-light-pop__mk3005.wav"), v: 0.15 },
  { at: 44.45, src: S("air-woosh__mk1489.wav"), v: 0.12, dur: 1.4 },
  { at: 46.3, src: S("explainer-light-pop__mk3005.wav"), v: 0.12 },
  { at: 53.3, src: S("quick-zoom-impact__mk772.wav"), v: 0.12 },
];

/** Item que existe de t0 a t1 (tempo da A-roll); passa o tempo local em s para o filho. */
function Item({ t0, t1, children }: { t0: number; t1: number; children: (t: number, dur: number) => ReactNode }) {
  const f = useCurrentFrame();
  const t = (f - g(t0)) / FPS;
  if (t < 0 || t > t1 - t0) return null;
  return <>{children(t, t1 - t0)}</>;
}

const L = (y: number, c: ReactNode) => <div style={{ position: "absolute", left: 56, top: y }}>{c}</div>;
const R = (y: number, c: ReactNode) => <div style={{ position: "absolute", right: 56, top: y }}>{c}</div>;

export function Demo() {
  const f = useCurrentFrame();
  const ta = (f - AROLL_IN) / FPS; // tempo da A-roll
  const s = escala(Math.max(0, ta));
  return (
    <AbsoluteFill style={{ background: "black" }}>
      {/* A-roll com cor (ffmpeg) e câmera */}
      <Sequence from={AROLL_IN}>
        <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: "965px 300px" }}>
          <OffthreadVideo src={staticFile("demo1min/aroll_cor.mp4")} />
        </AbsoluteFill>
      </Sequence>

      {/* Fixos: logo (LogoCanto do Radar) e rodapé com nome */}
      <Item t0={0.3} t1={AROLL_DUR + 1}>{(t) => {
        const p = interpolate(t, [0, 0.6], [0, 1], { ...clamp, easing: Easing.bezier(0.22, 1, 0.36, 1) });
        return <div style={{ position: "absolute", right: 56, top: 48, opacity: p, transform: `translateY(${-20 * (1 - p)}px)` }}><LogoCanto src={staticFile("demo1min/logo.png")} /></div>;
      }}</Item>
      <Item t0={0} t1={AROLL_DUR + 1}>{(t) => <div style={{ position: "absolute", left: 56, bottom: 48 }}><Rodape t={t} falando /></div>}</Item>

      {/* mo03 · +300 lojas */}
      <Item t0={18.0} t1={23.65}>{(t, d) => R(140,
        <CardNumero t={t} dur={d} kicker="Na prática" prefixo="+" valor={300} contaEm={0.3} rotulo="lojas, sem o dono trabalhando o triplo" />)}</Item>

      {/* mo04 · a verdade, com grifo */}
      <Item t0={27.55} t1={32.9}>{(t, d) => L(170,
        <CardVerdade t={t} dur={d} kicker="A verdade" linhas={[
          { at: 0.2, partes: [{ txt: "Quanto mais o dono segura," }] },
          { at: 30.0 - 27.55, partes: [{ txt: "menor a empresa fica.", grifoEm: 30.15 - 27.55 }] },
        ]} />)}</Item>

      {/* mo06 · pergunta para o dono */}
      <Item t0={44.5} t1={53.0}>{(t, d) => L(150,
        <Card t={t} dur={d} w={600}>
          <Kicker t={t}>Pergunta para o dono</Kicker>
          <div className="mt-4"><Palavras t={t} size={44} palavras={[
            { w: "Se", at: 0.23 }, { w: "você", at: 0.4 }, { w: "sumisse", at: 0.55 }, { w: "por", at: 1.44, br: true }, { w: "30", at: 1.86, grad: true }, { w: "dias,", at: 2.0, grad: true },
            { w: "sua", at: 4.34 }, { w: "empresa", at: 4.5 }, { w: "continuaria", at: 5.46, br: true }, { w: "vendendo?", at: 5.88, grad: true },
          ]} /></div>
        </Card>)}</Item>

      {/* Abertura por cima (fundo some no fim e revela a A-roll) */}
      <Sequence durationInFrames={AROLL_IN + 12}><Intro /></Sequence>

      {/* Áudio */}
      <Sequence durationInFrames={Math.round(19 * FPS)}>
        <Audio src={staticFile("demo1min/lofi.wav")} volume={(fr) => volMusica(fr)} />
      </Sequence>
      {SFX.map((x, i) => (
        <Sequence key={i} from={g(x.at)} durationInFrames={x.dur ? Math.round(x.dur * FPS) : undefined}>
          <Audio src={x.src} volume={(fr) => x.v * (x.dur ? interpolate(fr, [x.dur * FPS - 8, x.dur * FPS], [1, 0], clamp) : 1)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
}
