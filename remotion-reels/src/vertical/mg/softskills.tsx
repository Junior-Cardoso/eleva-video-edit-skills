/**
 * Componentes mg- do vídeo "Atrair e reter pessoas" (10/11), nativos do Remotion.
 * Inspirados no exemplo "soft skills" do Radar (Shorts 9:16), refeitos com tamanho fixo e
 * centrados no eixo do quadro. Reutilizáveis: textos e tempos chegam por props.
 * Cada componente recebe `f` (frame global) e `t` (frames das batidas, já antecipados).
 */
import type { ReactNode } from "react";
import {
  ArrowRight, BookOpen, ChartBar, Check, ClipboardList, Gauge, Heart, House, MessageSquare, Monitor,
  MousePointer2, Plus, Search, Shield, Star, TrendingUp, User, UserPlus, UserRound, Users, Wrench,
} from "lucide-react";
import { bump, ease, mix, prog } from "../tempo";
import { abs, ap, recua, Barra, Centro, COR, conta, DEGRADE, FAIXA, FONTE, Icone, Pilula, Rotulo, Titulo, Vidro } from "./kit";

const ic = (I: typeof Check, tam: number, sw = 2.2) => <I size={tam} strokeWidth={sw} />;

// ---------------------------------------------------------------- mg-soft-hard
type CardSH = { x: number; tom: "laranja" | "vinho"; icone: ReactNode; ordem: string; rotulo: string; titulo: [string, string]; pilula: ReactNode };
function CardSoftHard({ c, estilo }: { c: CardSH; estilo: React.CSSProperties }) {
  const corOrdem = c.tom === "laranja" ? COR.laranjaClaro : COR.rosaClaro;
  return (
    <div style={{ ...abs(c.x, 0, 366, 440), ...estilo }}>
      <Vidro tom={c.tom} style={{ width: 366, height: 440, padding: "34px 32px", boxSizing: "border-box" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
          <Icone tom={c.tom} tam={96} raio={26}>{c.icone}</Icone>
          <Titulo tam={36} cor={corOrdem}>{c.ordem}</Titulo>
        </div>
        <Rotulo style={{ marginTop: 32 }}>{c.rotulo}</Rotulo>
        <Titulo tam={52} style={{ marginTop: 8, lineHeight: 1.08 }}>{c.titulo[0]}<br />{c.titulo[1]}</Titulo>
        <div style={{ marginTop: 30 }}><Pilula tom={c.tom}>{c.pilula}</Pilula></div>
      </Vidro>
    </div>
  );
}
/** Dois cards (1º soft · 2º hard) e a barra Contratar → Desenvolver. 760×510. */
export function MgSoftHard({ f, t }: { f: number; t: { soft: number; hard: number; barra: number } }) {
  const pb = prog(f, t.barra + 2, 44, ease.p2inout);
  return (
    <Centro w={760} h={510}>
      <CardSoftHard estilo={{ ...ap(f, t.soft, "left", 56), ...recua(f, t.hard - 2, t.hard + 22, 3, 0.7) }} c={{ x: 0, tom: "laranja", icone: ic(Users, 52), ordem: "1º", rotulo: "Contrate por", titulo: ["Soft", "skills"], pilula: <>{ic(Check, 26, 2.6)} Na entrada</> }} />
      <CardSoftHard estilo={ap(f, t.hard, "right", 56)} c={{ x: 394, tom: "vinho", icone: ic(Wrench, 50), ordem: "2º", rotulo: "Desenvolva as", titulo: ["Hard", "skills"], pilula: <>{ic(TrendingUp, 26, 2.6)} No dia a dia</> }} />
      <div style={{ ...abs(20, 478, 720, 32), display: "flex", alignItems: "center", gap: 16, ...ap(f, t.barra) }}>
        <Rotulo cor={COR.laranjaClaro}>Contratar</Rotulo>
        <Barra p={pb} h={10} fundo={`linear-gradient(90deg,${COR.laranja},${COR.rosa})`} style={{ flex: 1 }} />
        <span style={{ color: COR.rosaClaro, display: "flex", opacity: prog(f, t.barra + 36, 10, ease.p2out) }}>{ic(ArrowRight, 30, 2.4)}</span>
        <Rotulo cor={COR.rosaClaro}>Desenvolver</Rotulo>
      </div>
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-tecnicas
const TECNICAS: [typeof Check, string, number][] = [[ChartBar, "Planilhas", 0.72], [Monitor, "Sistemas", 0.58], [TrendingUp, "Vendas", 0.8], [ClipboardList, "Processos", 0.64]];
/** Card "Hard skills · A técnica" com 4 técnicas (barras de nível) + pílula. 760×692. */
export function MgTecnicas({ f, t }: { f: number; t: { card: number; tiles: number[]; pilula: number; tecnica: number } }) {
  const acende = prog(f, t.tecnica, 10, ease.p2out);
  return (
    <Centro w={760} h={692}>
      <div style={{ ...abs(0, 0, 760, 606), ...ap(f, t.card) }}>
        <Vidro style={{ width: 760, height: 606, padding: 40, boxSizing: "border-box" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 22, height: 88 }}>
            <Icone tom="vinho" tam={88}>{ic(Wrench, 46)}</Icone>
            <div><Rotulo>Hard skills</Rotulo><Titulo tam={40} cor={`color-mix(in oklab, ${COR.laranjaClaro} ${Math.round(100 * acende)}%, #fff)`} style={{ marginTop: 6 }}>A técnica</Titulo></div>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 22, marginTop: 36 }}>
            {TECNICAS.map(([I, nome, nivel], k) => (
              <div key={nome} style={ap(f, t.tiles[k], "pop")}>
                <Vidro raio={24} style={{ height: 190, padding: 26, boxSizing: "border-box", background: "rgba(255,255,255,.04)", boxShadow: "none", display: "flex", flexDirection: "column" }}>
                  <Icone tom="cinza" tam={54} raio={16}>{ic(I, 28)}</Icone>
                  <div style={{ fontFamily: FONTE.texto, fontWeight: 700, fontSize: 30, marginTop: 14 }}>{nome}</div>
                  {/* barra presa embaixo, com o respiro do padding (26 px) */}
                  <Barra p={prog(f, t.tiles[k] + 6, 36, ease.p2inout)} ate={nivel} fundo={DEGRADE.barraV} style={{ marginTop: "auto" }} />
                </Vidro>
              </div>
            ))}
          </div>
        </Vidro>
      </div>
      <div style={{ ...abs(0, 636, 760, 56), display: "flex", justifyContent: "center", ...ap(f, t.pilula, "pop") }}>
        <Pilula tom="vinho">{ic(Wrench, 24, 2.4)} O que a pessoa sabe fazer</Pilula>
      </div>
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-trilha
const LinhaCheck = ({ texto, destaque = false }: { texto: string; destaque?: boolean }) => (
  <div style={{
    height: 104, boxSizing: "border-box", padding: "0 24px", borderRadius: 22, display: "flex", alignItems: "center", gap: 22,
    background: destaque ? "rgba(231,124,32,.12)" : "rgba(255,255,255,.05)", border: `1.5px solid ${destaque ? "rgba(231,124,32,.38)" : "transparent"}`,
  }}>
    <Icone tam={56} raio={16}>{ic(Check, 30, 2.8)}</Icone>
    <span style={{ fontFamily: FONTE.texto, fontWeight: 600, fontSize: 30 }}>{texto}</span>
  </div>
);
/** Trilha de treinamento: barra + contador até 100% e três itens. 740×624. */
export function MgTrilha({ f, t }: { f: number; t: { card: number; barra: number; itens: number[] } }) {
  const p = prog(f, t.barra, 40, ease.p2inout);
  return (
    <Centro w={740} h={624}>
      <div style={{ ...abs(0, 0, 740, 624), ...ap(f, t.card) }}>
        <Vidro tom="laranja" style={{ width: 740, height: 624, padding: 44, boxSizing: "border-box" }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", height: 90 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
              <Icone tam={90}>{ic(BookOpen, 46)}</Icone>
              <div><Rotulo>Trilha de treinamento</Rotulo><Titulo tam={34} style={{ marginTop: 6 }}>Padrão da empresa</Titulo></div>
            </div>
            <Titulo tam={52} cor={COR.laranja} style={{ fontVariantNumeric: "tabular-nums" }}>{conta(100, p)}%</Titulo>
          </div>
          <Barra p={p} h={18} style={{ marginTop: 36 }} />
          <div style={{ marginTop: 40, display: "flex", flexDirection: "column", gap: 20 }}>
            {["Ferramentas do dia a dia", "Processos internos", "Do jeito da casa"].map((tx, k) => (
              <div key={tx} style={ap(f, t.itens[k], "left", 40)}><LinhaCheck texto={tx} destaque={k === 2} /></div>
            ))}
          </div>
        </Vidro>
      </div>
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-orbita
const TAGS: [string, "laranja" | "vinho"][] = [["Atitude", "laranja"], ["Empatia", "vinho"], ["Iniciativa", "laranja"], ["Escuta", "vinho"], ["Respeito", "laranja"], ["Postura", "vinho"]];
/**
 * Pessoa no centro e seis atitudes numa elipse em volta, girando devagar (sempre de pé).
 * 820×660; centro da elipse em (410, 290).
 */
export function MgOrbita({ f, t }: { f: number; t: { centro: number; tags: number[]; pilula: number; giro0: number } }) {
  const CX = 410, CY = 290, RX = 330, RY = 232;
  const giro = -0.2 * (f - t.giro0); // graus: ~16° na cena, linear (deriva)
  const linha = prog(f, t.centro + 4, 20, ease.p2out);
  return (
    <Centro w={820} h={660}>
      <svg width={820} height={580} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", opacity: 0.9 * linha }}>
        <ellipse cx={CX} cy={CY} rx={RX} ry={RY} fill="none" stroke="rgba(255,255,255,.14)" strokeWidth={2} strokeDasharray="6 12" />
      </svg>
      <div style={{ ...abs(CX - 150, CY - 150, 300, 300), ...ap(f, t.centro, "pop") }}>
        <Vidro tom="laranja" raio={150} style={{ width: 300, height: 300, display: "grid", placeItems: "center" }}>
          <Icone tam={180} raio={90}>{ic(UserRound, 96, 2)}</Icone>
        </Vidro>
      </div>
      {TAGS.map(([nome, tom], k) => {
        const a = ((-90 + 30 + 60 * k + giro) * Math.PI) / 180;
        const x = CX + RX * Math.cos(a), y = CY + RY * Math.sin(a);
        return (
          <div key={nome} style={{ position: "absolute", left: x, top: y, transform: "translate(-50%, -50%)" }}>
            <div style={ap(f, t.tags[k], "pop")}><Pilula tom={tom} style={{ background: "rgba(30,30,32,.92)" }}>{nome}</Pilula></div>
          </div>
        );
      })}
      <div style={{ ...abs(0, 604, 820, 56), display: "flex", justifyContent: "center", ...ap(f, t.pilula, "pop") }}>
        <Pilula>{ic(Heart, 24, 2.4)} Como a pessoa se comporta</Pilula>
      </div>
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-soft-medidas
function Medidor({ p }: { p: number }) {
  const ang = -80 + 130 * p;
  return (
    <div style={{ position: "relative", width: 150, height: 90, flex: "none" }}>
      <svg width={150} height={90} viewBox="0 0 150 90">
        <path d="M 15 80 A 60 60 0 0 1 135 80" fill="none" stroke="rgba(255,255,255,.12)" strokeWidth={12} strokeLinecap="round" />
        <path d="M 15 80 A 60 60 0 0 1 135 80" fill="none" stroke={COR.laranja} strokeWidth={12} strokeLinecap="round" strokeDasharray={`${(188.5 * p).toFixed(1)} 400`} />
      </svg>
      <div style={{ position: "absolute", left: 73, top: 28, width: 4, height: 52, background: "#fff", borderRadius: 2, transformOrigin: "50% 100%", transform: `rotate(${ang.toFixed(2)}deg)` }} />
      <div style={{ position: "absolute", left: 67, top: 72, width: 16, height: 16, borderRadius: 8, background: "#fff" }} />
    </div>
  );
}
/** Três soft skills medidas: comunicação, equipe e pressão (medidor). 740×516. */
export function MgSoftMedidas({ f, t }: { f: number; t: { cards: number[]; barras: number[] } }) {
  const linhas: { icone: ReactNode; tom: "laranja" | "vinho"; nome: string; extra: ReactNode }[] = [
    { icone: ic(MessageSquare, 48), tom: "laranja", nome: "Comunicação", extra: <Barra p={prog(f, t.barras[0], 36, ease.p2inout)} ate={0.86} style={{ marginTop: 18 }} /> },
    { icone: ic(Users, 48), tom: "vinho", nome: "Trabalho em equipe", extra: <Barra p={prog(f, t.barras[1], 36, ease.p2inout)} ate={0.78} fundo={DEGRADE.barraV} style={{ marginTop: 18 }} /> },
    { icone: ic(Gauge, 48), tom: "laranja", nome: "Lidar com pressão", extra: <Rotulo tam={22} style={{ marginTop: 10 }}>Equilíbrio sob prazo</Rotulo> },
  ];
  return (
    <Centro w={740} h={516}>
      {linhas.map((l, k) => (
        <div key={l.nome} style={{ ...abs(0, k * 180, 740, 156), ...ap(f, t.cards[k], "left", 48) }}>
          <Vidro tom={k === 2 ? "laranja" : undefined} raio={28} style={{ height: 156, padding: "0 34px", boxSizing: "border-box", display: "flex", alignItems: "center", gap: 24 }}>
            <Icone tom={l.tom} tam={96}>{l.icone}</Icone>
            <div style={{ flex: 1 }}><Titulo tam={k === 2 ? 30 : 34} style={{ whiteSpace: "nowrap" }}>{l.nome}</Titulo>{l.extra}</div>
            {k === 2 && <Medidor p={prog(f, t.barras[2], 40, ease.p2inout)} />}
          </Vidro>
        </div>
      ))}
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-entrevista
/** Ficha da entrevista: 1º Comportamento (estrelas + atitudes) e 2º Técnica. 740×588. */
export function MgEntrevista({ f, t }: { f: number; t: { card: number; item1: number; estrelas: number; item2: number } }) {
  return (
    <Centro w={740} h={588}>
      <div style={{ ...abs(0, 0, 740, 588), ...ap(f, t.card) }}>
        <Vidro style={{ width: 740, height: 588, padding: 44, boxSizing: "border-box" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 22, height: 90 }}>
            <Icone tom="cinza" tam={90}>{ic(Search, 44)}</Icone>
            <div><Rotulo>Entrevista</Rotulo><Titulo tam={34} style={{ marginTop: 6 }}>O que avaliar</Titulo></div>
          </div>
          <div style={{ marginTop: 36, ...ap(f, t.item1, "pop") }}>
            <div style={{ height: 240, boxSizing: "border-box", padding: "30px 34px", borderRadius: 26, background: "rgba(231,124,32,.1)", border: "1.5px solid rgba(231,124,32,.32)" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 18, height: 48 }}><Titulo tam={40} cor={COR.laranja}>1º</Titulo><Titulo tam={34}>Comportamento</Titulo></div>
              <div style={{ display: "flex", gap: 12, marginTop: 20, height: 40 }}>
                {[0, 1, 2, 3, 4].map((k) => {
                  const p = prog(f, t.estrelas + 3 * k, 10, ease.p3out);
                  return <span key={k} style={{ display: "flex", color: COR.laranja, opacity: mix(0.2, 1, p), transform: `scale(${mix(0.7, 1, ease.pop(p)).toFixed(3)})` }}><Star size={40} strokeWidth={2} fill={p > 0.5 ? COR.laranja : "none"} /></span>;
                })}
              </div>
              <div style={{ display: "flex", gap: 12, marginTop: 22 }}>{["Atitude", "Escuta", "Postura"].map((x) => <Pilula key={x} tam={22}>{x}</Pilula>)}</div>
            </div>
          </div>
          <div style={{ marginTop: 22, ...ap(f, t.item2), ...(f >= t.item2 + 12 ? recua(f, t.item2 + 12, Infinity, 1.5, 0.75) : {}) }}>
            <div style={{ height: 112, boxSizing: "border-box", padding: "0 34px", borderRadius: 26, background: "rgba(255,255,255,.04)", border: `1.5px solid ${COR.borda}`, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 18 }}><Titulo tam={36} cor="rgba(255,255,255,.6)">2º</Titulo><Titulo tam={30}>Técnica</Titulo></div>
              <Pilula tom="cinza" tam={22}>a empresa ensina</Pilula>
            </div>
          </div>
        </Vidro>
      </div>
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-time
const POS = {
  ini: [[70, 132], [240, 132], [70, 302], [240, 302], [410, 132], [580, 132], [410, 302], [580, 302]],
  fim: [[70, 132], [410, 132], [240, 302], [580, 302], [240, 132], [580, 132], [70, 302], [410, 302]],
};
/** Novos (laranja) e da casa (vinho) separados por uma linha; no "casa" se misturam em tabuleiro. 780×494. */
export function MgTime({ f, t }: { f: number; t: { card: number; novos: number; antigos: number; mistura: number } }) {
  const m = prog(f, t.mistura, 26, ease.p4inout);
  const sai = prog(f, t.mistura, 10, ease.p3in);
  const vN = prog(f, t.novos, 12, ease.expoOut) * (1 - sai), vA = prog(f, t.antigos, 12, ease.expoOut) * (1 - sai);
  const vT = prog(f, t.mistura + 12, 16, ease.expoOut);
  const fade = (v: number) => ({ opacity: v, filter: v < 1 ? `blur(${(8 * (1 - v)).toFixed(1)}px)` : undefined });
  return (
    <Centro w={780} h={494}>
      <div style={{ ...abs(0, 0, 780, 494), ...ap(f, t.card) }}>
        <Vidro style={{ width: 780, height: 494 }}>
          <Rotulo cor={COR.laranjaClaro} tam={26} style={{ ...abs(70, 50, 300), textAlign: "center", ...fade(vN) }}>Novos</Rotulo>
          <Rotulo cor={COR.rosaClaro} tam={26} style={{ ...abs(410, 50, 300), textAlign: "center", ...fade(vA) }}>Da casa</Rotulo>
          <div style={{ ...abs(0, 40, 780), textAlign: "center", ...fade(vT) }}><Titulo tam={36}>Time integrado</Titulo></div>
          <div style={{ ...abs(389, 120, 2, 330), background: "repeating-linear-gradient(180deg,rgba(255,255,255,.25) 0 12px,transparent 12px 24px)", opacity: vA, transform: `scaleY(${mix(0.4, 1, vA).toFixed(3)})` }} />
          {POS.ini.map((_, k) => {
            const em = (k < 4 ? t.novos : t.antigos) + 3 * (k % 4);
            const v = prog(f, em, 11, ease.expoOut), p = prog(f, em, 18, ease.p3out);
            const arco = 26 * Math.sin(Math.PI * m) * (k < 4 ? -1 : 1);
            const x = mix(POS.ini[k][0], POS.fim[k][0], m), y = mix(POS.ini[k][1], POS.fim[k][1], m) + arco;
            return (
              <div key={k} style={{ ...abs(x, y, 130, 130), opacity: v, filter: v < 1 ? `blur(${(8 * (1 - v)).toFixed(1)}px)` : undefined, transform: `scale(${mix(0.85, 1, p).toFixed(4)})` }}>
                <Icone tom={k < 4 ? "laranja" : "vinho"} tam={130} raio={65} style={{ boxShadow: "0 16px 30px -16px rgba(0,0,0,.9)" }}>{ic(k < 4 ? UserPlus : User, 64)}</Icone>
              </div>
            );
          })}
        </Vidro>
      </div>
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-mentoria
/** A técnica passa de quem já sabe para quem chega: pacotes viajando + barra até 85%. 780×536. */
export function MgMentoria({ f, t }: { f: number; t: { card: number; sabe: number; chega: number; linha: number; barra: number; pilula: number; check: number } }) {
  const pb = prog(f, t.barra, 45, ease.p2inout);
  const ck = prog(f, t.check, 14, ease.p3out);
  return (
    <Centro w={780} h={536}>
      <div style={{ ...abs(0, 0, 780, 450), ...ap(f, t.card) }}>
        <Vidro style={{ width: 780, height: 450 }}>
          {[{ x: 150, tom: "vinho" as const, I: UserRound, nome: "Quem já sabe", em: t.sabe }, { x: 630, tom: "laranja" as const, I: UserPlus, nome: "Quem chega", em: t.chega }].map((a) => (
            <div key={a.nome} style={{ ...abs(a.x - 110, 50, 220, 250), textAlign: "center", ...ap(f, a.em, "pop") }}>
              <Icone tom={a.tom} tam={170} raio={85} style={{ margin: "0 auto" }}>{ic(a.I, 84, 2)}</Icone>
              <Titulo tam={26} style={{ marginTop: 22 }}>{a.nome}</Titulo>
            </div>
          ))}
          {/* selo de check em quem chega */}
          <div style={{ ...abs(630 + 44, 50 - 4, 56, 56), borderRadius: 28, background: "#fff", color: COR.laranja, display: "grid", placeItems: "center", opacity: ck, transform: `scale(${mix(0.6, 1, ease.pop(ck)).toFixed(3)})`, boxShadow: "0 8px 18px -8px rgba(0,0,0,.8)" }}>{ic(Check, 32, 3)}</div>
          <div style={{ ...abs(250, 133, 280, 4), background: "repeating-linear-gradient(90deg,rgba(255,255,255,.3) 0 12px,transparent 12px 24px)", ...ap(f, t.linha, "fade") }} />
          {[0, 1, 2].map((k) => {
            const tt = f - t.linha - 4 - 10 * k;
            if (tt < 0) return null;
            const u = (tt % 30) / 30;
            return (
              <div key={k} style={{ ...abs(mix(252, 470, ease.p2inout(u)), 106, 58, 58), opacity: Math.sin(Math.PI * u) ** 0.6 }}>
                <Icone tam={58} raio={16} style={{ background: "linear-gradient(145deg,#d9567a,#e77c20)" }}>{ic(Wrench, 28)}</Icone>
              </div>
            );
          })}
          <div style={{ ...abs(50, 334, 680), ...ap(f, t.barra - 4) }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
              <Rotulo>Técnica aprendida</Rotulo><Titulo tam={28} cor={COR.laranja} style={{ fontVariantNumeric: "tabular-nums" }}>{conta(85, pb)}%</Titulo>
            </div>
            <Barra p={pb} ate={0.85} />
          </div>
        </Vidro>
      </div>
      <div style={{ ...abs(0, 480, 780, 56), display: "flex", justifyContent: "center", ...ap(f, t.pilula, "pop") }}>
        <Pilula tom="vinho">{ic(Users, 24, 2.4)} Conhecimento passa adiante</Pilula>
      </div>
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-pesquisa
/**
 * Pesquisa BCG 2018 em barras horizontais: menos diversa 26% × mais diversa 45%, marca tracejada
 * nos 26% e selo "+19 p.p." (escala: 50% = barra cheia). 820×608.
 */
export function MgPesquisa({ f, t, y }: { f: number; y: number; t: { card: number; grafico: number; b26: number; b45: number; marca: number; grifo: number; fonte: number } }) {
  const p26 = prog(f, t.b26, 39, ease.p2inout), p45 = prog(f, t.b45, 45, ease.p2inout);
  const g = bump(f, t.grifo, t.grifo + 26, 0.3);
  const linha = (destaque: string, cor: string, p: number, ate: number, valor: number, fundo: string, corNum: string) => (
    <div style={{ height: 86 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", height: 34, marginBottom: 12 }}>
        <span style={{ fontFamily: FONTE.texto, fontSize: 25, color: "rgba(255,255,255,.7)" }}>Liderança <b style={{ color: cor }}>{destaque}</b></span>
        <Titulo tam={36} cor={corNum} style={{ fontVariantNumeric: "tabular-nums" }}>{conta(valor, p)}%</Titulo>
      </div>
      <Barra p={p} ate={ate} h={40} fundo={fundo} />
    </div>
  );
  return (
    <Centro w={820} h={608} y={y}>
      <div style={{ ...abs(0, 0, 820, 520), ...ap(f, t.card) }}>
        <Vidro tom="laranja" style={{ width: 820, height: 520, padding: "34px 38px", boxSizing: "border-box" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18, height: 72 }}>
            <Icone tom="cinza" tam={72} raio={18}>{ic(BookOpen, 36)}</Icone>
            <div><Rotulo tam={20}>Estudo · 2018</Rotulo><Titulo tam={28} style={{ marginTop: 4 }}>Boston Consulting Group</Titulo></div>
          </div>
          <div style={{ ...abs(820 - 38 - 200, 38, 200), display: "flex", justifyContent: "flex-end", ...ap(f, t.marca, "pop") }}>
            <Titulo tam={34} style={{ padding: "14px 22px", borderRadius: 20, background: DEGRADE.vinho, transform: `scale(${(1 + 0.08 * g).toFixed(4)})`, boxShadow: `0 12px 24px -14px rgba(0,0,0,.8), 0 0 ${(46 * g).toFixed(1)}px ${(-6 + 4 * g).toFixed(1)}px rgba(231,124,32,${(0.75 * g).toFixed(3)})` }}>+19 p.p.</Titulo>
          </div>
          <div style={{ marginTop: 28, paddingTop: 28, borderTop: "1.5px solid rgba(255,255,255,.1)", ...ap(f, t.grafico) }}>
            <Titulo tam={32}>Receita de inovação</Titulo>
            <div style={{ fontFamily: FONTE.texto, fontSize: 22, color: "rgba(255,255,255,.58)", marginTop: 8 }}>% da receita vinda de produtos lançados nos últimos 3 anos</div>
            <div style={{ position: "relative", marginTop: 30, display: "flex", flexDirection: "column", gap: 28 }}>
              <div style={recua(f, t.marca + 4, t.grifo + 16, 1.2, 0.65)}>{linha("menos diversa", "#fff", p26, 0.52, 26, "linear-gradient(90deg,#6b6b73,#a3a3ab)", "rgba(255,255,255,.85)")}</div>
              {linha("mais diversa", COR.laranjaClaro, p45, 0.9, 45, DEGRADE.barraL, "#fff")}
              <div style={{ position: "absolute", left: "52%", top: 40, height: 168, width: 0, borderLeft: "2.5px dashed rgba(236,127,155,.95)", ...ap(f, t.marca, "fade") }} />
            </div>
          </div>
        </Vidro>
      </div>
      <div style={{ ...abs(6, 540, 808), fontFamily: FONTE.texto, fontSize: 23, lineHeight: 1.42, color: "rgba(255,255,255,.6)", ...ap(f, t.fonte, "fade") }}>
        Fonte: <b style={{ color: "rgba(255,255,255,.85)" }}>BCG, “How Diverse Leadership Teams Boost Innovation”</b> (jan. 2018). Associação observada no estudo, não prova de causa.
      </div>
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-valores
/** "O time ganha" + três valores empilhados. 640×664. */
export function MgValores({ f, t }: { f: number; t: { titulo: number; valores: number[] } }) {
  const vals: [typeof Check, string, "laranja" | "vinho"][] = [[Heart, "Companheirismo", "laranja"], [House, "Pertencimento", "vinho"], [Shield, "Lealdade", "laranja"]];
  return (
    <Centro w={640} h={664}>
      <div style={{ ...abs(0, 0, 640, 108), display: "flex", justifyContent: "center", ...ap(f, t.titulo, "pop") }}>
        <Vidro raio={999} style={{ height: 108, boxSizing: "border-box", padding: "0 34px", display: "flex", alignItems: "center", gap: 18 }}>
          <Icone tom="cinza" tam={64} raio={32}>{ic(Users, 32)}</Icone><Titulo tam={30}>O time ganha</Titulo>
        </Vidro>
      </div>
      {vals.map(([I, nome, tom], k) => (
        <div key={nome} style={{ ...abs(0, 148 + 180 * k, 640, 156), ...ap(f, t.valores[k], "up", 40) }}>
          <Vidro tom={tom} raio={30} style={{ height: 156, boxSizing: "border-box", padding: "0 36px", display: "flex", alignItems: "center", gap: 26 }}>
            <Icone tom={tom} tam={96}>{ic(I, 48)}</Icone><Titulo tam={36}>{nome}</Titulo>
          </Vidro>
        </div>
      ))}
    </Centro>
  );
}

// ---------------------------------------------------------------- mg-cta
/** CTA: logo, @, etapas, botão Seguir → Seguindo com cursor, e o site. 700×730. */
export function MgCta({ f, t, logo, arroba, site }: { f: number; logo: string; arroba: string; site: string; t: { card: number; pilulas: number; botao: number; cursor: number; clique: number; site: number } }) {
  const clicou = f >= t.clique;
  const aperta = bump(f, t.clique - 3, t.clique + 9, 0.35);
  // botão: top 472 no card, 420×100, centrado (x 140–560) → alvo do cursor
  const BX = 350 + 60, BY = 472 + 56;
  const ida = prog(f, t.cursor, t.clique - t.cursor - 2, ease.p3out), volta = prog(f, t.clique + 10, 22, ease.p2inout);
  const cx = mix(mix(BX + 230, BX, ida), BX + 120, volta), cy = mix(mix(BY + 300, BY, ida), BY + 170, volta);
  const cop = prog(f, t.cursor, 8, ease.p2out) * (1 - prog(f, t.clique + 24, 12, ease.p3in));
  return (
    <Centro w={700} h={730}>
      <div style={{ ...abs(0, 0, 700, 640), ...ap(f, t.card, "pop") }}>
        <Vidro tom="laranja" style={{ width: 700, height: 640 }}>
          <div style={{ ...abs(265, 56, 170, 170), borderRadius: 85, background: "#141414", border: `3px solid ${COR.laranja}`, display: "grid", placeItems: "center", boxShadow: "0 20px 40px -20px rgba(0,0,0,.9)" }}>
            <img src={logo} style={{ width: 132 }} />
          </div>
          <Titulo tam={44} style={{ ...abs(0, 256, 700), textAlign: "center" }}>{arroba}</Titulo>
          <div style={{ ...abs(0, 318, 700), textAlign: "center", fontFamily: FONTE.texto, fontSize: 28, color: COR.texto2 }}>Gestão de sucesso, passo a passo</div>
          <div style={{ ...abs(0, 386, 700), display: "flex", justifyContent: "center", gap: 16, ...ap(f, t.pilulas) }}>
            <Pilula tom="cinza" tam={22}>01 Contratação</Pilula><Pilula tom="cinza" tam={22}>02 Integração</Pilula>
          </div>
          <div style={{ ...abs(140, 472, 420, 100), ...ap(f, t.botao, "pop") }}>
            <div style={{
              width: 420, height: 100, borderRadius: 50, display: "flex", alignItems: "center", justifyContent: "center", gap: 14,
              fontFamily: FONTE.display, fontWeight: 600, fontSize: 34, transform: `scale(${(1 - 0.06 * aperta).toFixed(4)})`,
              background: clicou ? "rgba(231,124,32,.16)" : DEGRADE.laranja, color: clicou ? COR.laranjaClaro : "#fff",
              border: `2px solid ${clicou ? "rgba(231,124,32,.7)" : "transparent"}`, boxShadow: "0 16px 30px -16px rgba(0,0,0,.85)",
            }}>{clicou ? <>{ic(Check, 34, 2.8)} Seguindo</> : <>{ic(Plus, 34, 2.8)} Seguir</>}</div>
          </div>
        </Vidro>
      </div>
      <div style={{ ...abs(0, 668, 700, 62), display: "flex", justifyContent: "center", ...ap(f, t.site, "up") }}>
        <Pilula tom="cinza" tam={28}>{site}</Pilula>
      </div>
      {cop > 0 && (
        <div style={{ ...abs(cx, cy, 70, 70), opacity: cop, color: "#fff", transform: `scale(${(1 - 0.12 * aperta).toFixed(4)})`, transformOrigin: "0 0", filter: "drop-shadow(0 6px 10px rgba(0,0,0,.7))" }}>
          <MousePointer2 size={62} strokeWidth={1.8} fill="#fff" color="#111" />
        </div>
      )}
    </Centro>
  );
}

export { FAIXA };
