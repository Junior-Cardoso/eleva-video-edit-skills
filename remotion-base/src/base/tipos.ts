import type { ComponentType } from "react";

/** Uma composição de um vídeo (src/videos/<projeto>/index.tsx exporta `composicoes: CompDef[]`). */
export type CompDef = {
  id: string; // v<AAAAMMDD>-<item>, ex.: v20261111-mo04
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  component: ComponentType<any>;
  durationInFrames: number;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  defaultProps?: Record<string, any>;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  calculateMetadata?: any;
};

/** Props padrão de todo componente: dur (frames do item) e b (frames das batidas, na ordem do plano). */
export type PropsItem = { dur: number; b: number[] };

/** Palco: 1920×1080, margens e zona do rosto (README do Radar). */
export const PALCO = { w: 1920, h: 1080, margem: 56, topo: 48, base: 48, rosto: { x: [620, 1300], y: [0, 700] } } as const;
