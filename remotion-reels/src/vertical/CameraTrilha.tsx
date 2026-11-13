/**
 * Câmera do formato Reels (etapas motion-camera / videomotion-camera).
 *
 * Move o "mundo" dos componentes (não a legenda, o logo nem o fundo) a partir de uma lista de
 * movimentos numerados (cam01…) gerada pelo mg_camera.py em camera.json. Ofício: guia
 * fluxo-de-edicao/etapa-camera + oficio-motion §3–§4, adaptado ao motion vertical.
 *
 * Regras embutidas:
 * - Todo movimento parte de onde a câmera está (a pose é encadeada, nunca "pula").
 * - Duas camadas: movimentos desenhados por fora, deriva linear por dentro (não engasga).
 * - Desfoque de movimento direcional (filtro SVG) proporcional à velocidade, só nos rápidos.
 * - Transições (chicote, atravessa) mudam de pose no frame do corte, na mesma direção.
 */
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import type { ReactNode } from "react";
import { PALCO } from "./Palco";

export type TipoMov = "vai" | "aproxima" | "recua" | "desliza" | "segue" | "revela" | "punch" | "chicote" | "atravessa";
export type Dir = "esq" | "dir" | "cima" | "baixo";

export type MovCamera = {
  id: string;
  tipo: TipoMov;
  f: number; // frame de início (global, relógio da voz/corte)
  dur: number; // frames
  /** escala alvo (vai/aproxima/recua/revela/desliza/segue) */
  s?: number;
  /** ponto do mundo (1080×1920) que deve ficar no centro do quadro ao fim do movimento */
  alvo?: [number, number];
  /** punch: quanto acima da escala atual (0.06 = +6%); chicote: distância em px; atravessa: fator de zoom */
  forca?: number;
  /** chicote/atravessa: direção da viagem */
  dir?: Dir;
  /** desfoque de movimento máximo (px); 0 desliga */
  blur?: number;
  /** curva (nome do ease); padrão por tipo */
  curva?: keyof typeof CURVAS;
};

export type CameraDados = {
  origem?: [number, number];
  deriva?: { de: number; para: number }; // escala da camada interna do início ao fim
  inicio?: { s?: number; alvo?: [number, number] }; // pose no frame 0 (ex.: começar aproximado e revelar)
  movimentos: MovCamera[];
};

type Pose = { s: number; ax: number; ay: number }; // escala + ponto do mundo no centro

export const CURVAS = {
  linear: (x: number) => x,
  p2out: Easing.bezier(0.33, 1, 0.68, 1),
  p2inout: Easing.bezier(0.45, 0, 0.55, 1),
  p4in: Easing.bezier(0.5, 0, 0.75, 0),
  p4inout: Easing.bezier(0.76, 0, 0.24, 1),
  expoOut: Easing.bezier(0.16, 1, 0.3, 1),
  circOut: Easing.bezier(0, 0.55, 0.45, 1),
  sineOut: Easing.bezier(0.61, 1, 0.88, 1),
};

const PADRAO: Record<TipoMov, keyof typeof CURVAS> = {
  vai: "p2inout", aproxima: "expoOut", recua: "p2out", desliza: "p4inout", segue: "linear",
  revela: "circOut", punch: "expoOut", chicote: "p4in", atravessa: "p4in",
};

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const r4 = (x: number) => Math.round(x * 10000) / 10000;
const r1 = (x: number) => Math.round(x * 10) / 10;

/** Pino assimétrico do punch: sobe rápido (pico em ~30%) e assenta devagar. */
function formaPunch(t: number) {
  if (t <= 0 || t >= 1) return 0;
  return t < 0.3 ? CURVAS.expoOut(t / 0.3) : 1 - CURVAS.p2inout((t - 0.3) / 0.7);
}

const DIRV: Record<Dir, [number, number]> = { esq: [-1, 0], dir: [1, 0], cima: [0, -1], baixo: [0, 1] };

/** Pose da câmera no frame f, encadeando os movimentos em ordem (cada um parte da pose anterior). */
export function poseCamera(dados: CameraDados, f: number): Pose {
  const c = dados.origem ?? [PALCO.centroX, 960];
  const ini = dados.inicio ?? {};
  let pose: Pose = { s: ini.s ?? 1, ax: ini.alvo ? ini.alvo[0] : c[0], ay: ini.alvo ? ini.alvo[1] : c[1] };
  const movs = [...dados.movimentos].sort((a, b) => a.f - b.f);
  for (const m of movs) {
    if (f < m.f) break;
    const t = clamp01((f - m.f) / Math.max(1, m.dur));
    const e = CURVAS[m.curva ?? PADRAO[m.tipo]];
    const fim: Pose = { s: m.s ?? pose.s, ax: m.alvo ? m.alvo[0] : pose.ax, ay: m.alvo ? m.alvo[1] : pose.ay };
    if (m.tipo === "punch") {
      const k = m.forca ?? 0.06;
      if (t < 1) return { ...pose, s: pose.s * (1 + k * formaPunch(t)) };
      continue; // o punch volta à pose em que estava
    }
    if (m.tipo === "chicote") {
      // a cena acelera numa direção, corta no meio e a próxima chega na mesma direção e freia
      const [dx, dy] = DIRV[m.dir ?? "esq"];
      const D = m.forca ?? 520;
      if (t < 1) {
        const sai = t < 0.5;
        const u = sai ? CURVAS.p4in(t / 0.5) : 1 - CURVAS.expoOut((t - 0.5) / 0.5);
        const sinal = sai ? 1 : -1; // depois do corte vem do lado oposto
        return { ...fim, ax: fim.ax - sinal * dx * D * u / fim.s, ay: fim.ay - sinal * dy * D * u / fim.s };
      }
      pose = fim;
      continue;
    }
    if (m.tipo === "atravessa") {
      // zoom para dentro, corte, a cena nova chega crescendo (mesma direção: continua entrando)
      const k = m.forca ?? 1.5;
      if (t < 1) {
        if (t < 0.5) return { ...pose, s: pose.s * mix(1, k, CURVAS.p4in(t / 0.5)) };
        return { ...fim, s: fim.s * mix(1 / Math.sqrt(k), 1, CURVAS.expoOut((t - 0.5) / 0.5)) };
      }
      pose = fim;
      continue;
    }
    const u = e(t);
    const atual: Pose = { s: mix(pose.s, fim.s, u), ax: mix(pose.ax, fim.ax, u), ay: mix(pose.ay, fim.ay, u) };
    if (t < 1) return atual;
    pose = fim;
  }
  return pose;
}

/** Movimento que está acontecendo no frame (para o desfoque). */
function movAtivo(dados: CameraDados, f: number) {
  return dados.movimentos.find((m) => f >= m.f && f < m.f + m.dur);
}

export function CameraTrilha({ dados, total, children }: { dados: CameraDados; total: number; children: ReactNode }) {
  const f = useCurrentFrame();
  const c = dados.origem ?? [PALCO.centroX, 960];
  const p = poseCamera(dados, f);
  const q = poseCamera(dados, Math.max(0, f - 1));
  // velocidade em px de tela por frame → desfoque direcional (só onde o movimento pede)
  const m = movAtivo(dados, f);
  const maxBlur = m ? (m.blur ?? (m.tipo === "chicote" || m.tipo === "atravessa" ? 18 : m.tipo === "desliza" ? 6 : 0)) : 0;
  const vx = (q.ax - p.ax) * p.s, vy = (q.ay - p.ay) * p.s;
  const vs = Math.abs(p.s - q.s) * 900;
  const bx = r1(Math.min(maxBlur, Math.abs(vx) * 0.12 + vs * 0.04));
  const by = r1(Math.min(maxBlur, Math.abs(vy) * 0.12 + vs * 0.04));
  const tx = r1(c[0] - p.ax), ty = r1(c[1] - p.ay);
  const deriva = dados.deriva ? mix(dados.deriva.de, dados.deriva.para, f / Math.max(1, total)) : 1;
  const idf = `cam-mblur-${f}`;
  const usaBlur = bx > 0.2 || by > 0.2;
  const o = `${c[0]}px ${c[1]}px`;
  return (
    <AbsoluteFill>
      {usaBlur && (
        <svg width="0" height="0" style={{ position: "absolute" }}>
          <filter id={idf} x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation={`${bx} ${by}`} />
          </filter>
        </svg>
      )}
      <AbsoluteFill style={{ transform: `translate(${tx}px, ${ty}px) scale(${r4(p.s)})`, transformOrigin: `${p.ax}px ${p.ay}px`, filter: usaBlur ? `url(#${idf})` : undefined }}>
        <AbsoluteFill style={{ transform: `scale(${r4(deriva)})`, transformOrigin: o }}>{children}</AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
