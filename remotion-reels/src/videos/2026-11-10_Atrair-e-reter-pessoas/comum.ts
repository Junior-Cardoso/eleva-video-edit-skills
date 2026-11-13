import dadosJson from "./dados.json";
import type { Frase } from "../../vertical/LegendaCinetica";

export type Dados = {
  projeto: string; fps: number; frames: number;
  voz: { versao: number; arquivo: string; frames: number };
  frases: Frase[];
  cenas: { id: string; f0: number; f1: number; batidas: { palavra: string; f: number; acao: string }[] }[];
};
export const dados = dadosJson as Dados;

/** Antecipação da batida em relação à palavra (~0,07 s), para a percepção casar. */
export const ANTES = 2;

export const cena = (id: string) => {
  const c = dados.cenas.find((x) => x.id === id);
  if (!c) throw new Error(`cena ${id} não está no dados.json`);
  return c;
};

/** Frame da batida (palavra da cena), já antecipado. */
export const bat = (id: string, palavra: string) => {
  const b = cena(id).batidas.find((x) => x.palavra === palavra);
  if (!b) throw new Error(`batida "${palavra}" não está na cena ${id}`);
  return b.f - ANTES;
};
