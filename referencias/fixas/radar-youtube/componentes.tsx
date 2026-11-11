/**
 * Assets de vídeo YouTube — leia ./README.md e ./animacoes.ts (manifesto por id:
 * contexto, quando usar, entrada/saída e duração) antes de animar.
 */
import { Bell, Hand, Link2, Mic, MonitorUp, MoreHorizontal, PhoneOff, Users, Video, MessageSquare, Instagram, Youtube, Globe } from "lucide-react";
import type { ReactNode } from "react";
import { vidro } from "./Palco16x9";

/* Cada componente tem id próprio para ser extraído e animado separadamente. */

export function Grifo({ children }: { children: ReactNode }) {
  return (
    <mark className="rounded-md bg-transparent px-1 text-foreground" style={{ backgroundImage: "linear-gradient(110deg, color-mix(in oklab, var(--brand-coral) 75%, transparent), color-mix(in oklab, var(--brand-platform-pink) 65%, transparent))", boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone" }}>
      {children}
    </mark>
  );
}

export function CitacaoPesquisa({ data, children, site, url }: { data: string; children: ReactNode; site: string; url: string }) {
  return (
    <div id="citacao-pesquisa" className={`relative w-[680px] overflow-hidden rounded-3xl ${vidro}`}>
      <div className="absolute inset-y-0 left-0 w-2" style={{ background: "var(--gradient-platform)" }} />
      <div className="px-11 pb-7 pt-8">
        <div className="mb-6 flex items-center gap-3 text-[20px] font-semibold uppercase tracking-[0.2em] text-[var(--brand-coral)]">
          <span className="h-2.5 w-2.5 rounded-full bg-[var(--brand-coral)]" /> Pesquisa · {data}
        </div>
        <p className="text-[42px] font-semibold leading-[1.32] tracking-tight">“{children}”</p>
        <div className="mt-8 flex items-center gap-3 border-t border-[oklch(1_0_0/12%)] pt-6 text-[22px] text-[oklch(1_0_0/75%)]">
          <Link2 className="h-6 w-6 text-[var(--brand-coral)]" />
          <span className="font-semibold text-foreground">{site}</span>
          <span className="truncate">· {url}</span>
        </div>
      </div>
    </div>
  );
}

export function CartaoImagemApoio({ src, legenda }: { src: string; legenda: string }) {
  return (
    <div id="cartao-imagem-apoio" className={`w-[440px] overflow-hidden rounded-3xl p-3 ${vidro}`}>
      <div className="relative overflow-hidden rounded-2xl">
        <img src={src} alt={legenda} className="h-[180px] w-full object-cover" />
        <span className="absolute left-4 top-4 rounded-full bg-[oklch(0_0_0/60%)] px-4 py-1.5 text-[16px] font-semibold uppercase tracking-widest backdrop-blur-md">Exemplo</span>
      </div>
      <p className="px-2 pb-1 pt-3 text-[19px] leading-snug font-medium text-[oklch(1_0_0/85%)]">{legenda}</p>
    </div>
  );
}

export function RodapeNome({ nome, arroba, cargo }: { nome: string; arroba: string; cargo: string }) {
  return (
    <div id="rodape-nome" className={`flex items-center gap-5 rounded-2xl py-4 pl-4 pr-8 ${vidro}`}>
      <div className="grid h-16 w-16 place-items-center rounded-xl text-[26px] font-bold" style={{ background: "var(--gradient-platform)" }}>DJ</div>
      <div>
        <div className="flex items-center gap-3 text-[30px] font-bold leading-none">
          {nome}
          <span className="flex items-end gap-[3px]" aria-label="falando agora">
            {[10, 18, 13].map((h, i) => <span key={i} className="w-[5px] rounded-full bg-[var(--brand-coral)]" style={{ height: h }} />)}
          </span>
        </div>
        <div className="mt-2 text-[20px] text-[oklch(1_0_0/70%)]"><span className="text-[var(--brand-coral)]">{arroba}</span> · {cargo}</div>
      </div>
    </div>
  );
}

function Btn({ children, ativo, perigo }: { children: ReactNode; ativo?: boolean; perigo?: boolean }) {
  return (
    <span className={`grid h-16 w-16 place-items-center rounded-full ${perigo ? "" : ativo ? "" : "bg-[oklch(1_0_0/10%)]"}`} style={perigo ? { background: "var(--brand-wine)" } : ativo ? { background: "var(--gradient-platform-button)" } : undefined}>
      {children}
    </span>
  );
}

export function BarraControlesCall() {
  const i = "h-7 w-7";
  return (
    <div id="barra-controles-call" className={`flex items-center gap-3 rounded-full px-4 py-3 ${vidro}`}>
      <Btn><Mic className={i} /></Btn>
      <Btn><Video className={i} /></Btn>
      <Btn><MonitorUp className={i} /></Btn>
      <Btn ativo><Hand className={i} /></Btn>
      <Btn><MessageSquare className={i} /></Btn>
      <Btn><MoreHorizontal className={i} /></Btn>
      <span className="mx-1 h-9 w-px bg-[oklch(1_0_0/15%)]" />
      <Btn perigo><PhoneOff className={i} /></Btn>
    </div>
  );
}

export function BotaoInscrevase({ inscritos }: { inscritos: string }) {
  return (
    <div id="botao-inscrevase" className={`flex items-center gap-4 rounded-2xl p-3 pr-6 ${vidro}`}>
      <span className="flex items-center gap-3 rounded-xl px-7 py-4 text-[26px] font-bold" style={{ background: "var(--gradient-platform-button)" }}>
        <Youtube className="h-8 w-8" /> Inscreva-se
      </span>
      <span className="grid h-14 w-14 place-items-center rounded-xl bg-[oklch(1_0_0/10%)]"><Bell className="h-7 w-7" /></span>
      <span className="text-[20px] leading-tight text-[oklch(1_0_0/70%)]"><b className="block text-[26px] text-foreground">{inscritos}</b>inscritos</span>
    </div>
  );
}

export function SeloAoVivo({ tempo }: { tempo: string }) {
  return (
    <div id="selo-ao-vivo" className={`flex items-center gap-4 rounded-full py-3 pl-4 pr-6 ${vidro}`}>
      <span className="flex items-center gap-2 rounded-full px-4 py-1.5 text-[18px] font-bold uppercase tracking-widest" style={{ background: "var(--brand-wine)" }}>
        <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-foreground" /> Ao vivo
      </span>
      <span className="font-mono text-[22px] tabular-nums">{tempo}</span>
    </div>
  );
}

export function ContadorParticipantes({ total }: { total: number }) {
  return (
    <div id="contador-participantes" className={`flex items-center gap-4 rounded-full py-2.5 pl-3 pr-6 ${vidro}`}>
      <div className="flex -space-x-3">
        {["AL", "MR", "CS"].map((s, i) => (
          <span key={s} className="grid h-11 w-11 place-items-center rounded-full border-2 border-[oklch(0.14_0_0)] text-[15px] font-bold" style={{ background: i === 0 ? "var(--brand-coral)" : i === 1 ? "var(--brand-rose)" : "var(--brand-wine)" }}>{s}</span>
        ))}
      </div>
      <Users className="h-6 w-6 text-[var(--brand-coral)]" />
      <span className="text-[22px] font-semibold">{total}</span>
    </div>
  );
}

export function LogoCanto({ src }: { src: string }) {
  return (
    <div id="logo-canto" className={`rounded-2xl px-6 py-4 ${vidro}`}>
      <img src={src} alt="Grupo Eleva" className="h-10 w-auto" />
    </div>
  );
}

export function MiniaturaParticipante({ nome }: { nome: string }) {
  return (
    <div id="miniatura-participante" className={`relative grid h-[200px] w-[340px] place-items-center rounded-2xl ${vidro}`}>
      <span className="grid h-20 w-20 place-items-center rounded-full text-[28px] font-bold" style={{ background: "var(--gradient-platform)" }}>
        {nome.split(" ").map((p) => p[0]).slice(0, 2).join("")}
      </span>
      <span className="absolute bottom-3 left-3 rounded-lg bg-[oklch(0_0_0/60%)] px-3 py-1 text-[16px] font-medium">{nome}</span>
      <Mic className="absolute bottom-3 right-3 h-5 w-5 text-[oklch(1_0_0/60%)]" />
    </div>
  );
}

export function CartaoDado({ numero, de, rotulo, fonte }: { numero: number; de: number; rotulo: string; fonte: string }) {
  return (
    <div id="cartao-dado" className={`w-[600px] rounded-3xl p-10 ${vidro}`}>
      <div className="text-[18px] font-semibold uppercase tracking-[0.2em] text-[var(--brand-coral)]">Dado em foco</div>
      <div className="mt-4 flex items-baseline gap-4">
        <span className="text-[150px] font-black leading-none text-gradient">{numero}</span>
        <span className="text-[48px] font-bold text-[oklch(1_0_0/55%)]">de {de}</span>
      </div>
      <p className="mt-4 text-[32px] font-semibold leading-snug">{rotulo}</p>
      <div className="mt-7 flex gap-2">
        {Array.from({ length: de }).map((_, i) => (
          <span key={i} className="h-3 flex-1 rounded-full" style={{ background: i < numero ? "var(--gradient-platform)" : "oklch(1 0 0 / 12%)" }} />
        ))}
      </div>
      <div className="mt-6 text-[18px] text-[oklch(1_0_0/60%)]">Fonte: {fonte}</div>
    </div>
  );
}

const MSGS = [
  { n: "Ana · Clínica de estética", t: "Isso acontece direto aqui. Como delegar sem perder a qualidade?" },
  { n: "Marcos · Imobiliária", t: "Quanto tempo leva pra montar esse processo?" },
  { n: "Eleva Mentoria", t: "Em 30 dias você sai com o plano dos próximos 90.", eleva: true },
];

export function PainelChat() {
  return (
    <div id="painel-chat" className={`w-[460px] rounded-3xl p-6 ${vidro}`}>
      <div className="mb-5 flex items-center justify-between">
        <span className="text-[24px] font-bold">Chat</span>
        <span className="flex items-center gap-2 text-[16px] font-semibold uppercase tracking-widest text-[var(--brand-coral)]"><span className="h-2 w-2 rounded-full bg-[var(--brand-coral)]" /> 128 online</span>
      </div>
      <div className="space-y-4">
        {MSGS.map((m) => (
          <div key={m.n} className={m.eleva ? "ml-10" : ""}>
            <div className={`mb-1.5 text-[16px] font-semibold ${m.eleva ? "text-right text-[var(--brand-coral)]" : "text-[oklch(1_0_0/65%)]"}`}>{m.n}</div>
            <div className={`rounded-2xl px-5 py-3.5 text-[20px] leading-snug ${m.eleva ? "rounded-tr-sm" : "rounded-tl-sm bg-[oklch(1_0_0/9%)]"}`} style={m.eleva ? { background: "var(--gradient-platform-button)" } : undefined}>{m.t}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function TarjaTitulo({ kicker, titulo }: { kicker: string; titulo: ReactNode }) {
  return (
    <div id="tarja-titulo" className="flex items-stretch overflow-hidden rounded-2xl">
      <span className="w-3" style={{ background: "var(--gradient-platform)" }} />
      <div className={`rounded-r-2xl px-9 py-6 ${vidro}`}>
        <div className="text-[18px] font-semibold uppercase tracking-[0.2em] text-[var(--brand-coral)]">{kicker}</div>
        <div className="mt-2 text-[46px] font-bold leading-tight tracking-tight">{titulo}</div>
      </div>
    </div>
  );
}

export function ChipCapitulo({ bloco, tempo }: { bloco: string; tempo: string }) {
  return (
    <div id="chip-capitulo" className={`flex items-center gap-3 rounded-full px-6 py-3 text-[20px] font-semibold ${vidro}`}>
      <span className="text-[var(--brand-coral)]">{bloco}</span><span className="text-[oklch(1_0_0/40%)]">·</span><span className="font-mono">{tempo}</span>
    </div>
  );
}

export function RodapeRedes() {
  return (
    <div id="rodape-redes" className={`flex items-center gap-8 rounded-full px-8 py-4 text-[22px] ${vidro}`}>
      <span className="flex items-center gap-2"><Instagram className="h-6 w-6 text-[var(--brand-coral)]" />@drebesjr</span>
      <span className="flex items-center gap-2"><Youtube className="h-6 w-6 text-[var(--brand-coral)]" />/drebesjr</span>
      <span className="flex items-center gap-2"><Globe className="h-6 w-6 text-[var(--brand-coral)]" />grupoeleva.com.br</span>
    </div>
  );
}
