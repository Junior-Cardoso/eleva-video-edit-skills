/**
 * Assets de vídeo YouTube — leia ./README.md e ./animacoes.ts (manifesto por id:
 * contexto, quando usar, entrada/saída e duração) antes de animar.
 */
import { Calendar, Check, Hand, Instagram, MessageCircle, Globe, Play, Sparkles, Star, X } from "lucide-react";
import type { ReactNode } from "react";
import { vidro } from "./Palco16x9";

const laranja = "text-[var(--brand-coral)]";
const kick = `text-[18px] font-semibold uppercase tracking-[0.2em] ${laranja}`;

export function SeloNovo() {
  return (
    <div id="selo-novo" className={`flex items-center gap-3 rounded-full px-6 py-3 text-[20px] font-bold uppercase tracking-widest ${vidro}`}>
      <Sparkles className={`h-6 w-6 ${laranja}`} /> Novo episódio
    </div>
  );
}

export function TituloEpisodio({ ep, children }: { ep: string; children: ReactNode }) {
  return (
    <div id="titulo-episodio" className="w-[760px]">
      <div className="mb-4 inline-flex rounded-xl px-5 py-2 text-[22px] font-black" style={{ background: "var(--gradient-platform-button)" }}>EP. {ep}</div>
      <h3 className="text-[92px] font-black leading-[0.98] tracking-tight [text-shadow:0_6px_40px_oklch(0_0_0/60%)]">{children}</h3>
    </div>
  );
}

export function ListaTopicos({ itens }: { itens: { t: string; tempo: string }[] }) {
  return (
    <div id="lista-topicos" className={`w-[520px] rounded-3xl p-8 ${vidro}`}>
      <div className={kick}>Neste vídeo você vai ver</div>
      <ul className="mt-5 space-y-4">
        {itens.map((i, n) => (
          <li key={i.t} className="flex items-center gap-4 text-[26px] font-semibold">
            <span className="grid h-10 w-10 shrink-0 place-items-center rounded-full text-[18px] font-bold" style={{ background: n === 0 ? "var(--gradient-platform)" : "oklch(1 0 0 / 10%)" }}>{n + 1}</span>
            <span className="flex-1 leading-tight">{i.t}</span>
            <span className="font-mono text-[20px] text-[oklch(1_0_0/55%)]">{i.tempo}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function BarraProgressoVideo({ pct, marcas }: { pct: number; marcas: number[] }) {
  return (
    <div id="barra-progresso-video" className={`w-full rounded-full px-8 py-5 ${vidro}`}>
      <div className="flex items-center gap-6">
        <Play className="h-7 w-7 fill-current" />
        <span className="font-mono text-[20px]">00:42</span>
        <div className="relative h-2.5 flex-1 rounded-full bg-[oklch(1_0_0/15%)]">
          <div className="absolute inset-y-0 left-0 rounded-full" style={{ width: `${pct}%`, background: "var(--gradient-platform)" }} />
          {marcas.map((m) => <span key={m} className="absolute top-[-3px] h-4 w-1 rounded bg-foreground/80" style={{ left: `${m}%` }} />)}
          <span className="absolute top-1/2 h-6 w-6 -translate-x-1/2 -translate-y-1/2 rounded-full bg-foreground shadow-[0_0_20px_var(--brand-coral)]" style={{ left: `${pct}%` }} />
        </div>
        <span className="font-mono text-[20px] text-[oklch(1_0_0/60%)]">09:30</span>
      </div>
    </div>
  );
}

export function Comparativo({ linhas }: { linhas: [string, string][] }) {
  return (
    <div id="comparativo" className={`grid w-[720px] grid-cols-2 overflow-hidden rounded-3xl ${vidro}`}>
      <div className="p-8">
        <div className="text-[18px] font-semibold uppercase tracking-[0.2em] text-[oklch(1_0_0/55%)]">Sem processo</div>
        <ul className="mt-5 space-y-4">{linhas.map(([a]) => <li key={a} className="flex gap-3 text-[24px] text-[oklch(1_0_0/70%)]"><X className="mt-1 h-7 w-7 shrink-0" style={{ color: "var(--brand-wine)" }} />{a}</li>)}</ul>
      </div>
      <div className="border-l border-[oklch(1_0_0/12%)] p-8" style={{ background: "linear-gradient(160deg, color-mix(in oklab, var(--brand-coral) 22%, transparent), transparent 70%)" }}>
        <div className={kick}>Com a Eleva</div>
        <ul className="mt-5 space-y-4">{linhas.map(([, b]) => <li key={b} className="flex gap-3 text-[24px] font-semibold"><Check className={`mt-1 h-7 w-7 shrink-0 ${laranja}`} />{b}</li>)}</ul>
      </div>
    </div>
  );
}

export function EtapasMetodo({ etapas, atual }: { etapas: { t: string; d: string }[]; atual: number }) {
  return (
    <div id="etapas-metodo" className={`flex items-stretch gap-3 rounded-3xl p-4 ${vidro}`}>
      {etapas.map((e, i) => (
        <div key={e.t} className="flex items-center gap-3">
          <div className={`w-[230px] rounded-2xl px-5 py-4 ${i === atual ? "" : "bg-[oklch(1_0_0/6%)]"}`} style={i === atual ? { background: "var(--gradient-platform-button)" } : undefined}>
            <div className={`text-[16px] font-bold uppercase tracking-widest ${i === atual ? "" : laranja}`}>{String(i + 1).padStart(2, "0")} · {e.t}</div>
            <div className={`mt-1 text-[21px] font-semibold leading-tight ${i > atual ? "text-[oklch(1_0_0/60%)]" : ""}`}>{e.d}</div>
          </div>
          {i < etapas.length - 1 && <span className={`text-[28px] ${laranja}`}>→</span>}
        </div>
      ))}
    </div>
  );
}

export function NotificacaoCall({ nome }: { nome: string }) {
  return (
    <div id="notificacao-call" className={`flex items-center gap-4 rounded-2xl py-4 pl-4 pr-7 ${vidro}`}>
      <span className="grid h-14 w-14 place-items-center rounded-xl" style={{ background: "var(--gradient-platform-button)" }}><Hand className="h-7 w-7" /></span>
      <div><div className="text-[22px] font-bold">{nome} levantou a mão</div><div className="text-[18px] text-[oklch(1_0_0/60%)]">agora · tem uma pergunta</div></div>
    </div>
  );
}

export function EnqueteAoVivo({ pergunta, opcoes }: { pergunta: string; opcoes: { t: string; p: number }[] }) {
  const max = Math.max(...opcoes.map((o) => o.p));
  return (
    <div id="enquete-ao-vivo" className={`w-[500px] rounded-3xl p-7 ${vidro}`}>
      <div className={kick}>Enquete ao vivo</div>
      <p className="mt-3 text-[28px] font-bold leading-snug">{pergunta}</p>
      <div className="mt-5 space-y-3">
        {opcoes.map((o) => (
          <div key={o.t} className="relative overflow-hidden rounded-xl bg-[oklch(1_0_0/7%)] px-5 py-3.5">
            <div className="absolute inset-y-0 left-0" style={{ width: `${o.p}%`, background: o.p === max ? "var(--gradient-platform)" : "oklch(1 0 0 / 12%)" }} />
            <div className="relative flex justify-between text-[21px] font-semibold"><span>{o.t}</span><span>{o.p}%</span></div>
          </div>
        ))}
      </div>
    </div>
  );
}

function QR() {
  const cel = Array.from({ length: 121 }, (_, i) => ((i * 7919) % 13) % 3 !== 0);
  const canto = (r: number, c: number) => (r < 3 && c < 3) || (r < 3 && c > 7) || (r > 7 && c < 3);
  return (
    <div className="grid h-[170px] w-[170px] grid-cols-11 gap-[2px] rounded-xl bg-foreground p-2.5">
      {cel.map((on, i) => { const r = Math.floor(i / 11), c = i % 11; return <span key={i} className="rounded-[2px]" style={{ background: canto(r, c) || on ? "oklch(0.14 0 0)" : "transparent" }} />; })}
    </div>
  );
}

export function CartaoCTA() {
  return (
    <div id="cartao-cta" className={`flex w-[700px] items-center gap-8 rounded-3xl p-8 ${vidro}`}>
      <div className="flex-1">
        <div className={kick}>Próximo passo</div>
        <p className="mt-3 text-[44px] font-black leading-[1.05]">Agende seu <span className="text-gradient">diagnóstico</span></p>
        <span className="mt-6 inline-flex items-center gap-3 rounded-xl px-7 py-4 text-[24px] font-bold" style={{ background: "var(--gradient-platform-button)" }}><Calendar className="h-7 w-7" /> Quero agendar</span>
      </div>
      <div className="text-center"><QR /><div className="mt-2 text-[15px] text-[oklch(1_0_0/55%)]">QR ilustrativo</div></div>
    </div>
  );
}

export function CartaoProximoVideo({ src, titulo }: { src: string; titulo: string }) {
  return (
    <div id="cartao-proximo-video" className={`w-[460px] overflow-hidden rounded-3xl p-3 ${vidro}`}>
      <div className="relative overflow-hidden rounded-2xl">
        <img src={src} alt={titulo} className="h-[230px] w-full object-cover" />
        <span className="absolute inset-0 grid place-items-center"><span className="grid h-20 w-20 place-items-center rounded-full" style={{ background: "var(--gradient-platform-button)" }}><Play className="ml-1 h-9 w-9 fill-current" /></span></span>
        <span className="absolute bottom-3 right-3 rounded-md bg-[oklch(0_0_0/75%)] px-2 py-0.5 font-mono text-[16px]">11:24</span>
      </div>
      <div className="px-2 pb-2 pt-4"><div className={kick}>Próximo vídeo</div><p className="mt-1 text-[24px] font-bold leading-snug">{titulo}</p></div>
    </div>
  );
}

export function CartaoDepoimento({ nome, segmento, texto }: { nome: string; segmento: string; texto: string }) {
  return (
    <div id="cartao-depoimento" className={`w-[560px] rounded-3xl p-7 ${vidro}`}>
      <div className="flex gap-1">{Array.from({ length: 5 }).map((_, i) => <Star key={i} className={`h-6 w-6 fill-current ${laranja}`} />)}</div>
      <p className="mt-4 text-[26px] font-semibold leading-snug">“{texto}”</p>
      <div className="mt-5 flex items-center gap-4">
        <span className="grid h-14 w-14 place-items-center rounded-full text-[20px] font-bold" style={{ background: "var(--gradient-platform)" }}>{nome.split(" ").map((p) => p[0]).join("").slice(0, 2)}</span>
        <div><div className="text-[22px] font-bold">{nome}</div><div className="text-[18px] text-[oklch(1_0_0/60%)]">{segmento} · exemplo</div></div>
      </div>
    </div>
  );
}

export function TarjaContato() {
  return (
    <div id="tarja-contato" className={`flex items-center gap-8 rounded-2xl px-8 py-5 text-[22px] ${vidro}`}>
      <span className="flex items-center gap-2"><Instagram className={`h-6 w-6 ${laranja}`} />@drebesjr</span>
      <span className="flex items-center gap-2"><Globe className={`h-6 w-6 ${laranja}`} />grupoeleva.com.br</span>
      <span className="flex items-center gap-2"><MessageCircle className={`h-6 w-6 ${laranja}`} />(00) 00000-0000</span>
    </div>
  );
}

export function ReacoesFlutuantes() {
  const r = [{ e: "👏", x: 0, y: 120, s: 64 }, { e: "🔥", x: 50, y: 40, s: 54 }, { e: "❤️", x: 10, y: 0, s: 46 }, { e: "👏", x: 70, y: 170, s: 40 }];
  return (
    <div id="reacoes-flutuantes" className="relative h-[240px] w-[140px]">
      {r.map((i, n) => <span key={n} className="absolute" style={{ left: i.x, top: i.y, fontSize: i.s, filter: "drop-shadow(0 6px 16px oklch(0 0 0 / 50%))" }}>{i.e}</span>)}
    </div>
  );
}
