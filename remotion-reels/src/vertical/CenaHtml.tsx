/**
 * CenaHtml — anima, quadro a quadro, um componente do Radar entregue como HTML estático
 * congelado no estado final (ex.: radar-ext/soft-skills/cenas.ts). Peça-base reutilizável.
 *
 * O HTML traz marcadores do Radar: [data-in] (entra), [data-fx] (pop|left|right|up|fade),
 * [data-p] (barras/ponteiros que enchem via --p), [data-count] ("…,…,valor,sufixo").
 * Os tempos do Radar (segundos/palavras do vídeo de lá) são IGNORADOS: cada cena passa os
 * frames da NOSSA voz por ordem do DOM (`tempo.in[k]` = k-ésimo [data-in]).
 *
 * Diagramação: o conteúdo é medido uma vez (estado final) e centrado na faixa `zona`
 * (entre a legenda e a interface das redes), sem nunca encostar em nenhuma das duas.
 * Movimento: entrada 18 f (cubic out) com desfoque 8→0; saída da cena 11 f com desfoque
 * 0→10 + fade + leve encolhimento (preferência da pessoa: desfoque cruzado discreto).
 * Animação sempre pelo frame (estilos escritos no layout effect), nunca por CSS.
 */
import { useLayoutEffect, useMemo, useRef } from "react";
import { ease, mix, prog } from "./tempo";

export type TempoHtml = {
  /** frame global de entrada de cada [data-in], na ordem do DOM (null = já visível) */
  in: (number | null)[];
  /** [início, duração] (frames) de cada [data-p], na ordem do DOM */
  p?: [number, number][];
  /** [início, duração] (frames) de cada [data-count], na ordem do DOM */
  count?: [number, number][];
  /** frame em que a cena começa a sair (Infinity = não sai) */
  sai: number;
  /** aproximação lenta da câmera da cena: [f0, f1, escala final] */
  zoom?: [number, number, number];
};

export const ZONA = { top: 610, bottom: 1500 } as const;
const LARG = 820;

type Especial = (raiz: HTMLElement, f: number) => void;

function entrada(el: HTMLElement, f: number, a: number | null) {
  if (a === null) return;
  const k = prog(f, a, 18, ease.p3out);
  const foco = prog(f, a, 11, ease.expoOut);
  const fx = el.dataset.fx;
  const t =
    fx === "pop" ? `scale(${mix(0.9, 1, k)})` :
    fx === "left" ? `translateX(${-56 * (1 - k)}px)` :
    fx === "right" ? `translateX(${56 * (1 - k)}px)` :
    fx === "up" ? `translateY(${40 * (1 - k)}px)` :
    fx === "fade" ? "none" : `translateY(${28 * (1 - k)}px)`;
  el.style.opacity = String(foco);
  el.style.transform = t;
  el.style.filter = foco >= 1 ? "none" : `blur(${(8 * (1 - foco)).toFixed(2)}px)`;
}

export function CenaHtml({ html, f, tempo, especial, zona = ZONA, logo }: {
  html: string; f: number; tempo: TempoHtml; especial?: Especial; zona?: { top: number; bottom: number }; logo?: string;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const alt = useRef<number | null>(null);
  const conteudo = useMemo(() => ({ __html: logo ? html.split("__LOGO__").join(logo) : html }), [html, logo]);

  useLayoutEffect(() => {
    const raiz = ref.current;
    if (!raiz) return;
    const inner = raiz.querySelector<HTMLElement>(".inner");
    if (!inner) return;
    // 1) medir uma vez, no estado final congelado (sem transformações nossas)
    if (alt.current === null) {
      inner.style.transform = "none";
      const r0 = inner.getBoundingClientRect();
      const esc = r0.width / LARG || 1;
      let max = 0;
      inner.querySelectorAll<HTMLElement>("*").forEach((el) => {
        const r = el.getBoundingClientRect();
        if (r.height > 0) max = Math.max(max, (r.bottom - r0.top) / esc);
      });
      alt.current = Math.ceil(max);
    }
    const h = alt.current;
    const livre = zona.bottom - zona.top;
    // não cabe na faixa? reduz para caber (nunca invade a legenda nem a interface das redes)
    const caber = Math.min(1, livre / h);
    inner.style.top = `${Math.round(zona.top + Math.max(0, (livre - h * caber) / 2))}px`;
    inner.style.height = `${h}px`;
    const z = tempo.zoom ? mix(1, tempo.zoom[2], prog(f, tempo.zoom[0], tempo.zoom[1] - tempo.zoom[0], ease.linear)) : 1;
    inner.style.transform = `scale(${(caber * z).toFixed(5)})`;
    inner.style.transformOrigin = caber < 1 ? "50% 0" : "50% 45%";

    // 2) entradas, barras e contadores nos frames da nossa voz
    inner.querySelectorAll<HTMLElement>("[data-in]").forEach((el, k) => entrada(el, f, tempo.in[k] ?? null));
    inner.querySelectorAll<HTMLElement>("[data-p]").forEach((el, k) => {
      const [a, d] = tempo.p?.[k] ?? [-1, 0];
      el.style.setProperty("--p", prog(f, a, d, ease.p2inout).toFixed(4));
    });
    inner.querySelectorAll<HTMLElement>("[data-count]").forEach((el, k) => {
      const partes = (el.dataset.count ?? "").split(",");
      const valor = Number(partes[2] ?? 0), suf = partes[3] ?? "";
      const [a, d] = tempo.count?.[k] ?? [-1, 0];
      el.textContent = `${Math.round(valor * prog(f, a, d, ease.p2out))}${suf}`;
    });
    especial?.(inner, f);

    // 3) saída da cena inteira: desfoque cruzado discreto
    const o = tempo.sai === Infinity ? 0 : prog(f, tempo.sai, 11, ease.p3in);
    raiz.style.opacity = String(1 - o);
    raiz.style.filter = o > 0 ? `blur(${(10 * o).toFixed(2)}px)` : "none";
    raiz.style.transform = `scale(${1 - 0.03 * o})`;
  });

  return (
    <div ref={ref} style={{ position: "absolute", inset: 0, transformOrigin: "540px 1050px" }}>
      <div className="ss-canvas ss-video">
        <div className="ss-inner" dangerouslySetInnerHTML={conteudo} />
      </div>
    </div>
  );
}

/** Pega um elemento [data-ref] do componente. */
export const pegar = (raiz: HTMLElement, nome: string) => raiz.querySelector<HTMLElement>(`[data-ref="${nome}"]`);
