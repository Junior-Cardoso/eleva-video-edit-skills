/**
 * Vinhetas Eleva prontas para registrar no Root.tsx de qualquer projeto Remotion:
 *   <ElevaVinhetas />  → entrada e encerramento, horizontal (1920×1080) e vertical (1080×1920), 30 fps.
 * Cada composição já tem a imagem + a trilha lo-fi (fade de entrada e saída) + os efeitos sonoros.
 * Ajuste fino do volume geral: MASTER (o render bate em ~−18 LUFS, abaixo dos −16 de um vídeo com voz).
 */
import { AbsoluteFill, Audio, Composition, Sequence, interpolate } from "remotion";
import "./fontes";
import { ENTRADA_TOTAL, EntradaVisual } from "./EntradaVisual";
import { ENCERRAMENTO_TOTAL, EncerramentoVisual } from "./EncerramentoVisual";
import trilhaEntrada from "./assets/trilha-entrada.wav";
import trilhaEncerramento from "./assets/trilha-encerramento.wav";
import airWoosh from "./assets/sons/air-woosh.wav";
import shortWind from "./assets/sons/short-wind-swoosh.wav";
import chime from "./assets/sons/page-forward-single-chime.wav";
import dryPop from "./assets/sons/dry-pop-up.wav";
import deviceClick from "./assets/sons/interface-device-click.wav";
import confirm from "./assets/sons/confirmation-tone.wav";
import coolClick from "./assets/sons/cool-interface-click-tone.wav";
import longPop from "./assets/sons/long-pop.wav";
import lightPop from "./assets/sons/explainer-light-pop.wav";

const FPS = 30;
const MASTER = 1; // volume geral (0–1); em 1 o render fica em ~−19 LUFS
const db = (x: number) => Math.min(1, 10 ** (x / 20));

/** Efeito: `f` = frame do evento; `pico` = frames do início do som até o pico (para alinhar pelo pico). */
type Sfx = { f: number; src: string; vol: number; pico?: number };

function Trilha({ src, total, fadeIn, fadeOut }: { src: string; total: number; fadeIn: number; fadeOut: number }) {
  return (
    <Audio src={src} volume={(f) => MASTER * interpolate(f, [0, fadeIn, total - fadeOut, total], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
  );
}

function Efeitos({ lista }: { lista: Sfx[] }) {
  return (
    <>
      {lista.map((s, i) => (
        <Sequence key={i} from={Math.max(0, s.f - (s.pico ?? 0))} layout="none">
          <Audio src={s.src} volume={MASTER * s.vol} />
        </Sequence>
      ))}
    </>
  );
}

// Efeitos da entrada: whoosh no logo, brilho, pop do chip, clique + ding, whoosh do encerramento
const SFX_ENTRADA: Sfx[] = [
  { f: 22, src: shortWind, vol: db(-14), pico: 5 },
  { f: 50, src: chime, vol: db(-25) },
  { f: 58, src: dryPop, vol: db(-9) },
  { f: 96, src: deviceClick, vol: db(-10) },
  { f: 97, src: confirm, vol: db(-26) },
  { f: 128, src: airWoosh, vol: db(-16), pico: 19 },
];
// Efeitos do encerramento: pop do card, pílulas, botão, clique + ding, site, whoosh final
const SFX_ENCERRAMENTO: Sfx[] = [
  { f: 5, src: dryPop, vol: db(-8) },
  { f: 19, src: coolClick, vol: db(-6) },
  { f: 48, src: longPop, vol: db(-8) },
  { f: 97, src: deviceClick, vol: db(-10) },
  { f: 98, src: confirm, vol: db(-26) },
  { f: 115, src: lightPop, vol: db(-12) },
  { f: 170, src: airWoosh, vol: db(-17), pico: 19 },
];

export function EntradaEleva({ vivo = 1 }: { vivo?: number }) {
  return (
    <AbsoluteFill>
      <EntradaVisual vivo={vivo} />
      <Trilha src={trilhaEntrada} total={ENTRADA_TOTAL} fadeIn={21} fadeOut={39} />
      <Efeitos lista={SFX_ENTRADA} />
    </AbsoluteFill>
  );
}

export function EncerramentoEleva({ vivo = 1 }: { vivo?: number }) {
  return (
    <AbsoluteFill>
      <EncerramentoVisual vivo={vivo} />
      <Trilha src={trilhaEncerramento} total={ENCERRAMENTO_TOTAL} fadeIn={18} fadeOut={39} />
      <Efeitos lista={SFX_ENCERRAMENTO} />
    </AbsoluteFill>
  );
}

export const ElevaVinhetas = () => (
  <>
    <Composition id="eleva-entrada-horizontal" component={EntradaEleva} durationInFrames={ENTRADA_TOTAL} fps={FPS} width={1920} height={1080} defaultProps={{ vivo: 1 }} />
    <Composition id="eleva-encerramento-horizontal" component={EncerramentoEleva} durationInFrames={ENCERRAMENTO_TOTAL} fps={FPS} width={1920} height={1080} defaultProps={{ vivo: 1 }} />
    <Composition id="eleva-entrada-vertical" component={EntradaEleva} durationInFrames={ENTRADA_TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ vivo: 1 }} />
    <Composition id="eleva-encerramento-vertical" component={EncerramentoEleva} durationInFrames={ENCERRAMENTO_TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ vivo: 1 }} />
  </>
);
