/**
 * Assets de vídeo YouTube — leia ./README.md e ./animacoes.ts (manifesto por id:
 * contexto, quando usar, entrada/saída e duração) antes de animar.
 */
import { ArrowUpRight, TrendingUp } from "lucide-react";
import { vidro } from "./Palco16x9";

/* Gráficos em HTML/SVG puro — cada um com id próprio para extrair e animar. */
const kick = "text-[18px] font-semibold uppercase tracking-[0.2em] text-[var(--brand-coral)]";
const sub = "text-[oklch(1_0_0/60%)]";

function Cab({ k, t }: { k: string; t: string }) {
  return <div className="mb-5"><div className={kick}>{k}</div><p className="mt-2 text-[30px] font-bold leading-tight">{t}</p></div>;
}

export function GraficoBarras({ dados }: { dados: { r: string; v: number }[] }) {
  const max = Math.max(...dados.map((d) => d.v));
  return (
    <div id="grafico-barras" className={`w-[620px] rounded-3xl p-8 ${vidro}`}>
      <Cab k="Leads por mês" t="Volume cresceu 3× em 6 meses" />
      <div className="flex h-[260px] items-end gap-4">
        {dados.map((d, i) => (
          <div key={d.r} className="flex flex-1 flex-col items-center gap-3">
            <span className="text-[20px] font-bold">{d.v}</span>
            <div className="w-full rounded-t-xl" style={{ height: `${(d.v / max) * 190}px`, background: i === dados.length - 1 ? "var(--gradient-platform)" : "oklch(1 0 0 / 14%)" }} />
            <span className={`text-[18px] ${sub}`}>{d.r}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function GraficoLinha({ pontos }: { pontos: number[] }) {
  const W = 560, H = 220, max = Math.max(...pontos), min = Math.min(...pontos);
  const xy = pontos.map((p, i) => [(i / (pontos.length - 1)) * W, H - ((p - min) / (max - min)) * (H - 20) - 10]);
  const d = xy.map(([x, y], i) => `${i ? "L" : "M"}${x},${y}`).join(" ");
  const [lx, ly] = xy[xy.length - 1] ?? [0, 0];
  return (
    <div id="grafico-linha" className={`w-[640px] rounded-3xl p-8 ${vidro}`}>
      <div className="flex items-start justify-between">
        <Cab k="Faturamento" t="Receita recorrente" />
        <span className="flex items-center gap-1 rounded-full px-4 py-1.5 text-[20px] font-bold" style={{ background: "var(--gradient-platform-button)" }}><TrendingUp className="h-5 w-5" />+62%</span>
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} className="h-[220px] w-full overflow-visible">
        <defs>
          <linearGradient id="gl-area" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="var(--brand-coral)" stopOpacity=".45" /><stop offset="1" stopColor="var(--brand-coral)" stopOpacity="0" /></linearGradient>
          <linearGradient id="gl-traco" x1="0" x2="1"><stop offset="0" stopColor="var(--brand-coral)" /><stop offset=".8" stopColor="var(--brand-coral)" /><stop offset="1" stopColor="var(--brand-platform-pink)" /></linearGradient>
        </defs>
        {[0.25, 0.5, 0.75].map((g) => <line key={g} x1="0" x2={W} y1={H * g} y2={H * g} stroke="oklch(1 0 0 / 10%)" strokeDasharray="4 6" />)}
        <path d={`${d} L${W},${H} L0,${H} Z`} fill="url(#gl-area)" />
        <path d={d} fill="none" stroke="url(#gl-traco)" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
        <circle cx={lx} cy={ly} r="11" fill="var(--foreground)" stroke="var(--brand-coral)" strokeWidth="5" />
      </svg>
    </div>
  );
}

export function GraficoRosca({ pct, rotulo }: { pct: number; rotulo: string }) {
  const r = 90, c = 2 * Math.PI * r;
  return (
    <div id="grafico-rosca" className={`flex w-[520px] items-center gap-7 rounded-3xl p-8 ${vidro}`}>
      <svg viewBox="0 0 220 220" className="h-[200px] w-[200px] shrink-0 -rotate-90">
        <defs><linearGradient id="gr-g" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stopColor="var(--brand-coral)" /><stop offset="1" stopColor="var(--brand-platform-pink)" /></linearGradient></defs>
        <circle cx="110" cy="110" r={r} fill="none" stroke="oklch(1 0 0 / 12%)" strokeWidth="22" />
        <circle cx="110" cy="110" r={r} fill="none" stroke="url(#gr-g)" strokeWidth="22" strokeLinecap="round" strokeDasharray={`${(pct / 100) * c} ${c}`} />
        <text x="110" y="122" textAnchor="middle" className="rotate-90" style={{ transformOrigin: "110px 110px" }} fill="currentColor" fontSize="46" fontWeight="900">{pct}%</text>
      </svg>
      <div><div className={kick}>Taxa de conversão</div><p className="mt-2 text-[28px] font-bold leading-snug">{rotulo}</p></div>
    </div>
  );
}

export function FunilVendas({ etapas }: { etapas: { t: string; v: string }[] }) {
  return (
    <div id="funil-vendas" className={`w-[600px] rounded-3xl p-8 ${vidro}`}>
      <Cab k="Funil de vendas" t="Do lead ao contrato" />
      <div className="flex flex-col items-center gap-2.5">
        {etapas.map((e, i) => (
          <div key={e.t} className="flex items-center justify-between rounded-xl px-6 py-3.5 text-[22px] font-semibold" style={{ width: `${100 - i * 15}%`, background: `color-mix(in oklab, var(--brand-coral) ${85 - i * 18}%, var(--brand-platform-pink))`, opacity: 1 - i * 0.08 }}>
            <span>{e.t}</span><span className="font-black">{e.v}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function CardsKPI({ itens }: { itens: { r: string; v: string; d: string }[] }) {
  return (
    <div id="cards-kpi" className="flex gap-4">
      {itens.map((k, i) => (
        <div key={k.r} className={`w-[260px] rounded-2xl p-6 ${vidro}`}>
          <div className={`text-[17px] font-semibold uppercase tracking-widest ${sub}`}>{k.r}</div>
          <div className={`mt-2 text-[52px] font-black leading-none ${i === 0 ? "text-gradient" : ""}`}>{k.v}</div>
          <div className="mt-3 flex items-center gap-1 text-[18px] font-semibold text-[var(--brand-coral)]"><ArrowUpRight className="h-5 w-5" />{k.d}</div>
        </div>
      ))}
    </div>
  );
}

export function RankingBarras({ itens }: { itens: { t: string; v: number }[] }) {
  const max = Math.max(...itens.map((i) => i.v));
  return (
    <div id="ranking-barras" className={`w-[600px] rounded-3xl p-8 ${vidro}`}>
      <Cab k="Ranking" t="Onde o dono perde mais tempo" />
      <div className="space-y-4">
        {itens.map((it, i) => (
          <div key={it.t}>
            <div className="mb-1.5 flex justify-between text-[21px] font-semibold"><span><span className="mr-3 text-[var(--brand-coral)]">{String(i + 1).padStart(2, "0")}</span>{it.t}</span><span>{it.v}h/sem</span></div>
            <div className="h-3.5 rounded-full bg-[oklch(1_0_0/10%)]"><div className="h-full rounded-full" style={{ width: `${(it.v / max) * 100}%`, background: i === 0 ? "var(--gradient-platform)" : "oklch(1 0 0 / 35%)" }} /></div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function GraficoPizzaLegenda({ fatias }: { fatias: { t: string; p: number }[] }) {
  const cores = ["var(--brand-coral)", "var(--brand-platform-pink)", "var(--brand-wine)", "oklch(1 0 0 / 30%)"];
  let acc = 0;
  const conic = fatias.map((f, i) => { const s = acc; acc += f.p; return `${cores[i]} ${s}% ${acc}%`; }).join(", ");
  return (
    <div id="grafico-pizza" className={`flex w-[560px] items-center gap-8 rounded-3xl p-8 ${vidro}`}>
      <div className="relative h-[190px] w-[190px] shrink-0 rounded-full" style={{ background: `conic-gradient(${conic})` }}>
        <div className="absolute inset-[38px] grid place-items-center rounded-full bg-[oklch(0.14_0_0)] text-[20px] font-bold">Origem</div>
      </div>
      <ul className="space-y-3">
        {fatias.map((f, i) => <li key={f.t} className="flex items-center gap-3 text-[22px] font-semibold"><span className="h-4 w-4 rounded" style={{ background: cores[i] }} />{f.t}<span className={sub}>{f.p}%</span></li>)}
      </ul>
    </div>
  );
}

export function MapaCalor() {
  const dias = ["S", "T", "Q", "Q", "S"];
  const val = (r: number, c: number) => ((r * 5 + c * 3 + r * c) % 7) / 6;
  return (
    <div id="mapa-calor" className={`rounded-3xl p-8 ${vidro}`}>
      <Cab k="Agenda do dono" t="Horas em reuniões operacionais" />
      <div className="flex gap-3">
        <div className={`flex flex-col justify-around pr-1 text-[16px] ${sub}`}>{["8h", "11h", "14h", "17h"].map((h) => <span key={h}>{h}</span>)}</div>
        {dias.map((d, c) => (
          <div key={c} className="flex flex-col items-center gap-2">
            {[0, 1, 2, 3].map((r) => <span key={r} className="h-12 w-12 rounded-lg" style={{ background: `color-mix(in oklab, var(--brand-coral) ${15 + val(r, c) * 85}%, oklch(1 0 0 / 6%))` }} />)}
            <span className={`text-[16px] ${sub}`}>{d}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function MedidorMeta({ pct }: { pct: number }) {
  const r = 120, meia = Math.PI * r;
  return (
    <div id="medidor-meta" className={`w-[420px] rounded-3xl p-8 text-center ${vidro}`}>
      <div className={kick}>Meta do trimestre</div>
      <svg viewBox="0 0 280 160" className="mx-auto mt-3 h-[160px] w-[280px]">
        <path d="M20,145 A120,120 0 0 1 260,145" fill="none" stroke="oklch(1 0 0 / 12%)" strokeWidth="22" strokeLinecap="round" />
        <path d="M20,145 A120,120 0 0 1 260,145" fill="none" stroke="var(--brand-coral)" strokeWidth="22" strokeLinecap="round" strokeDasharray={`${(pct / 100) * meia} ${meia}`} />
        <text x="140" y="135" textAnchor="middle" fill="currentColor" fontSize="52" fontWeight="900">{pct}%</text>
      </svg>
      <p className={`text-[20px] ${sub}`}>R$ 340 mil de R$ 470 mil</p>
    </div>
  );
}
