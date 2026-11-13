/**
 * Variações animadas dos componentes do Radar Eleva (src/components/video-assets/youtube).
 * Mesmo material (`vidro`), tokens e tipografia; layout inspirado na referência
 * drebes-eleva-30s.mp4 (cards à esquerda com barra em degradê, kicker com ponto,
 * título com palavra em degradê, grifos que varrem). Animação pelo frame, nunca por CSS.
 * Origem de cada um anotada no comentário. Não alteram o radar-eleva.
 */
import type { CSSProperties, ReactNode } from "react";
import { interpolate } from "remotion";
import { vidro } from "@radar/Palco16x9";
import { EASE_IN, EASE_OUT, prog } from "../anim/anim";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Visibilidade do card inteiro: entra da borda com blur, sai inverso. t = segundos desde o início. */
export function Card({ t, dur, de = "esquerda", w = 560, children, barra = true, style }: {
  t: number; dur: number; de?: "esquerda" | "direita"; w?: number; children: ReactNode; barra?: boolean; style?: CSSProperties;
}) {
  const pin = prog(t, 0, 0.6);
  const pout = interpolate(t, [dur - 0.38, dur], [0, 1], { ...clamp, easing: EASE_OUT });
  const p = pin * (1 - pout);
  const sx = de === "esquerda" ? -1 : 1;
  const bar = prog(t, 0.05, 0.3);
  return (
    <div
      className={`relative overflow-hidden rounded-3xl ${vidro}`}
      style={{ width: w, opacity: p, transform: `translateX(${sx * 40 * (1 - p)}px)`, filter: `blur(${8 * (1 - p)}px)`, ...style }}
    >
      {barra && (
        <div className="absolute inset-y-0 w-2" style={{ [de === "esquerda" ? "left" : "right"]: 0, background: "var(--gradient-platform)", transform: `scaleY(${bar})`, transformOrigin: "top" } as CSSProperties} />
      )}
      <div className="px-10 pb-8 pt-8">{children}</div>
    </div>
  );
}

/** Kicker com ponto (referência: "• A VERDADE"). */
export function Kicker({ t, at = 0.1, children }: { t: number; at?: number; children: ReactNode }) {
  const p = prog(t, at, 0.45);
  return (
    <div className="flex items-center gap-3 text-[19px] font-bold uppercase tracking-[0.22em] text-[var(--brand-coral)]" style={{ opacity: p, transform: `translateY(${8 * (1 - p)}px)` }}>
      <span className="h-2.5 w-2.5 rounded-full bg-[var(--brand-coral)]" />
      {children}
    </div>
  );
}

const gradTxt: CSSProperties = { background: "var(--gradient-platform)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" };

/** Palavras que entram no tempo da fala (sobem de dentro de uma máscara). */
export function Palavras({ t, palavras, size = 42 }: { t: number; palavras: { w: string; at: number; grad?: boolean; br?: boolean }[]; size?: number }) {
  return (
    <p className="font-bold tracking-tight" style={{ fontSize: size, lineHeight: 1.18 }}>
      {palavras.map((p, i) => {
        const k = prog(t, p.at - 0.12, 0.45);
        return (
          <span key={i}>
            {p.br && <br />}
            <span className="inline-block overflow-hidden align-bottom" style={{ paddingBottom: size * 0.12, marginBottom: -size * 0.12 }}>
              <span className="inline-block" style={{ transform: `translateY(${(1 - k) * 105}%)`, opacity: k, ...(p.grad ? gradTxt : {}) }}>{p.w}</span>
            </span>{" "}
          </span>
        );
      })}
    </p>
  );
}

/** Grifo do Radar com varredura (componentes.tsx › Grifo + manifesto: background-size 0→100%). */
export function GrifoAnim({ p, children }: { p: number; children: ReactNode }) {
  return (
    <mark
      className="rounded-md bg-transparent px-1 text-foreground"
      style={{
        backgroundImage: "linear-gradient(110deg, color-mix(in oklab, var(--brand-coral) 75%, transparent), color-mix(in oklab, var(--brand-platform-pink) 65%, transparent))",
        backgroundSize: `${p * 100}% 100%`, backgroundRepeat: "no-repeat", boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone",
      }}
    >
      {children}
    </mark>
  );
}

/** Lista de crenças que depois são riscadas (variação de Comparativo › coluna "Sem processo" + lista da referência). */
export function CardCrencas({ t, dur, kicker, titulo, itens, riscarEm }: {
  t: number; dur: number; kicker: string; titulo: { w: string; at: number; grad?: boolean; br?: boolean }[];
  itens: { txt: string; at: number }[]; riscarEm: number;
}) {
  return (
    <Card t={t} dur={dur}>
      <Kicker t={t}>{kicker}</Kicker>
      <div className="mt-4"><Palavras t={t} palavras={titulo} size={38} /></div>
      <ul className="mt-6 space-y-4">
        {itens.map((it, i) => {
          const k = prog(t, it.at - 0.12, 0.5);
          const r = prog(t, riscarEm + i * 0.08, 0.35);
          return (
            <li key={it.txt} className="flex items-center gap-4 text-[28px] font-semibold" style={{ opacity: k, transform: `translateX(${-24 * (1 - k)}px)` }}>
              <span className="relative grid h-9 w-9 shrink-0 place-items-center rounded-full" style={{ background: `color-mix(in oklab, var(--brand-coral) ${18 * (1 - r)}%, color-mix(in oklab, var(--brand-wine) ${30 * r}%, transparent))` }}>
                <span className="h-3 w-3 rounded-full" style={{ background: "var(--brand-coral)", opacity: 1 - r, transform: `scale(${1 - r})` }} />
                <span className="absolute text-[22px] font-black" style={{ color: "var(--brand-wine)", opacity: r, transform: `scale(${0.5 + 0.5 * r}) rotate(${(1 - r) * -90}deg)` }}>✕</span>
              </span>
              <span className="relative" style={{ color: `oklch(1 0 0 / ${100 - 45 * r}%)` }}>
                {it.txt}
                <span className="absolute left-0 top-1/2 h-[3px] rounded-full" style={{ width: `${r * 100}%`, background: "var(--brand-wine)" }} />
              </span>
            </li>
          );
        })}
      </ul>
    </Card>
  );
}

/** Número em destaque (variação de CartaoDado: prefixo + contador, sem a régua 1–10). */
export function CardNumero({ t, dur, kicker, prefixo, valor, rotulo, contaEm, de = "direita" }: {
  t: number; dur: number; kicker: string; prefixo?: string; valor: number; rotulo: string; contaEm: number; de?: "esquerda" | "direita";
}) {
  const c = prog(t, contaEm, 1.0, EASE_IN);
  const n = Math.round(valor * c);
  return (
    <Card t={t} dur={dur} de={de} w={500}>
      <Kicker t={t}>{kicker}</Kicker>
      <div className="mt-3 flex items-baseline gap-2">
        <span className="text-[130px] font-black leading-none tabular-nums" style={gradTxt}>{prefixo}{n}</span>
      </div>
      <p className="mt-3 text-[30px] font-semibold leading-snug" style={{ opacity: prog(t, contaEm + 0.5, 0.5) }}>{rotulo}</p>
      <div className="mt-6 h-2 overflow-hidden rounded-full bg-[oklch(1_0_0/12%)]">
        <div className="h-full rounded-full" style={{ width: `${c * 100}%`, background: "var(--gradient-platform)" }} />
      </div>
    </Card>
  );
}

/** Frase-chave com grifo (variação de CitacaoPesquisa: barra lateral, kicker, texto, grifo sincronizado). */
export function CardVerdade({ t, dur, kicker, linhas }: {
  t: number; dur: number; kicker: string;
  linhas: { at: number; partes: { txt: string; grifoEm?: number }[] }[];
}) {
  return (
    <Card t={t} dur={dur} w={640}>
      <Kicker t={t}>{kicker}</Kicker>
      <div className="mt-5 space-y-1 text-[40px] font-semibold leading-[1.3] tracking-tight">
        {linhas.map((l, i) => {
          const k = prog(t, l.at - 0.1, 0.5);
          return (
            <p key={i} style={{ opacity: k, transform: `translateY(${14 * (1 - k)}px)` }}>
              {l.partes.map((pt, j) => pt.grifoEm != null
                ? <GrifoAnim key={j} p={prog(t, pt.grifoEm, 0.55)}>{pt.txt}</GrifoAnim>
                : <span key={j}>{pt.txt}</span>)}
            </p>
          );
        })}
      </div>
    </Card>
  );
}

/** Duas linhas: horas do dono sobem, empresa fica parada (variação de GraficoLinha). */
export function CardTeto({ t, dur, kicker, titulo, horas, empresa, selo }: {
  t: number; dur: number; kicker: string; titulo: ReactNode;
  horas: [number, number, number, number]; // [início1, fim1, início2, fim2] em s
  empresa: [number, number]; selo: number;
}) {
  const W = 420, H = 190;
  const h1 = prog(t, horas[0], horas[1] - horas[0]);
  const h2 = prog(t, horas[2], horas[3] - horas[2]);
  const ph = 0.55 * h1 + 0.45 * h2; // quanto da linha das horas já foi desenhado
  const pe = prog(t, empresa[0], empresa[1] - empresa[0]);
  const ps = prog(t, selo, 0.45);
  const dH = `M0,${H - 20} C${W * 0.3},${H - 40} ${W * 0.55},${H * 0.45} ${W},12`;
  const dE = `M0,${H - 60} C${W * 0.3},${H - 58} ${W * 0.6},${H - 64} ${W},${H - 60}`;
  return (
    <Card t={t} dur={dur} de="direita" w={520}>
      <Kicker t={t}>{kicker}</Kicker>
      <p className="mt-3 text-[32px] font-bold leading-tight" style={{ opacity: prog(t, 0.2, 0.5) }}>{titulo}</p>
      <svg viewBox={`0 0 ${W} ${H}`} className="mt-6 w-full overflow-visible" style={{ height: H }}>
        <defs>
          <linearGradient id="teto-h" x1="0" x2="1"><stop offset="0" stopColor="var(--brand-coral)" /><stop offset=".8" stopColor="var(--brand-coral)" /><stop offset="1" stopColor="var(--brand-platform-pink)" /></linearGradient>
        </defs>
        {[0.25, 0.5, 0.75].map((g) => <line key={g} x1="0" x2={W} y1={H * g} y2={H * g} stroke="oklch(1 0 0 / 10%)" strokeDasharray="4 6" />)}
        <path d={dE} fill="none" stroke="oklch(1 0 0 / 55%)" strokeWidth="5" strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - pe} />
        <path d={dH} fill="none" stroke="url(#teto-h)" strokeWidth="6" strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - ph} />
      </svg>
      <div className="mt-4 flex items-center gap-6 text-[19px] font-semibold">
        <span className="flex items-center gap-2" style={{ opacity: prog(t, horas[0], 0.4) }}><span className="h-2 w-6 rounded-full" style={{ background: "var(--gradient-platform)" }} />Horas do dono</span>
        <span className="flex items-center gap-2 text-[oklch(1_0_0/70%)]" style={{ opacity: prog(t, empresa[0], 0.4) }}><span className="h-2 w-6 rounded-full bg-[oklch(1_0_0/55%)]" />Tamanho da empresa</span>
      </div>
      <span className="absolute right-10 top-[248px] rounded-full px-4 py-1.5 text-[18px] font-bold" style={{ background: "oklch(0.14 0 0 / 85%)", border: "1px solid oklch(1 0 0 / 18%)", opacity: ps, transform: `scale(${0.85 + 0.15 * ps})` }}>mesmo tamanho</span>
    </Card>
  );
}

/** Linha do tempo vertical numerada (variação de EtapasMetodo no layout da referência "Em 30 dias você sai com"). */
export function CardEtapas({ t, dur, kicker, titulo, etapas }: {
  t: number; dur: number; kicker: string; titulo: { w: string; at: number; grad?: boolean }[];
  etapas: { rot: string; txt: string; at: number }[];
}) {
  const atual = etapas.reduce((a, e, i) => (t >= e.at ? i : a), -1);
  return (
    <Card t={t} dur={dur} barra={false}>
      <Kicker t={t}>{kicker}</Kicker>
      <div className="mt-3"><Palavras t={t} palavras={titulo} size={40} /></div>
      <div className="relative mt-6 space-y-3">
        {etapas.map((e, i) => {
          const k = prog(t, e.at - 0.15, 0.5);
          const on = i === atual;
          const ativo = prog(t, e.at, 0.35) * (i === atual ? 1 : 1 - prog(t, (etapas[i + 1]?.at ?? 1e9), 0.35));
          return (
            <div key={e.txt} className="relative flex items-center gap-5 rounded-2xl px-4 py-3" style={{ opacity: k, transform: `translateY(${12 * (1 - k)}px)`, background: `linear-gradient(45deg, color-mix(in oklab, var(--brand-coral) ${ativo * 100}%, transparent) 0%, color-mix(in oklab, var(--brand-coral) ${ativo * 100}%, transparent) 62%, color-mix(in oklab, var(--brand-platform-pink) ${ativo * 100}%, transparent) 100%)` }}>
              <span className="grid h-10 w-10 shrink-0 place-items-center rounded-full text-[17px] font-bold" style={on ? { background: "var(--foreground)", color: "oklch(0.2 0 0)" } : { border: "3px solid var(--brand-coral)" }}>{i + 1}</span>
              <div>
                <div className={`text-[16px] font-bold uppercase tracking-[0.18em] ${on ? "" : "text-[var(--brand-coral)]"}`}>{e.rot}</div>
                <div className="mt-0.5 text-[28px] font-semibold leading-tight">{e.txt}</div>
              </div>
              {i < etapas.length - 1 && <span className="absolute left-[35px] top-[62px] h-[18px] w-[3px]" style={{ background: "var(--gradient-platform)", opacity: prog(t, etapas[i + 1].at - 0.3, 0.3) }} />}
            </div>
          );
        })}
      </div>
    </Card>
  );
}

/** Rodapé com nome (variação de RodapeNome sem o @, como na referência; "falando agora" anima). */
export function Rodape({ t, falando }: { t: number; falando: boolean }) {
  const p = prog(t, 0.3, 0.6);
  return (
    <div id="rodape-nome" className={`flex items-center gap-5 rounded-2xl py-4 pl-4 pr-9 ${vidro}`} style={{ opacity: p, transform: `translateX(${-40 * (1 - p)}px)`, filter: `blur(${8 * (1 - p)}px)` }}>
      <div className="grid h-16 w-16 place-items-center rounded-xl text-[26px] font-bold" style={{ background: "var(--gradient-platform)" }}>DJ</div>
      <div>
        <div className="flex items-center gap-3 text-[30px] font-bold leading-none">
          Drebes Jr.
          <span className="flex items-end gap-[4px]" aria-label="falando agora">
            {[0, 1, 2].map((i) => {
              const h = falando ? 6 + 6 * (0.5 + 0.5 * Math.sin(t * 7 + i * 1.9)) : 6;
              return <span key={i} className="w-[6px] rounded-full bg-[var(--brand-coral)]" style={{ height: h }} />;
            })}
          </span>
        </div>
        <div className="mt-2 text-[20px] text-[oklch(1_0_0/70%)]">Fundador do <span className="text-[var(--brand-coral)]">Grupo Eleva</span></div>
      </div>
    </div>
  );
}

export { EASE_IN };
