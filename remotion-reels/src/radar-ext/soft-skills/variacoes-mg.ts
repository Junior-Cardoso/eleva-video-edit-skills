// Componentes mg- recriados a partir do exemplo "soft skills" do Radar (10/11), mais justos
// (pedido da pessoa: "espaços sobrando nos componentes, pode apertar"). Mesmo vocabulário
// visual (.glass, .ib, .pill, .bar, .lbl, .h de soft-skills.css). Moram no Remotion, não no Radar.
// Mantêm a ordem dos [data-in]/[data-p]/[data-count] usada pelo CenaHtml.

const svg = (d: string, extra = "") => `<svg viewBox="0 0 24 24" class="i" style="width:1.1em;height:1.1em${extra}">${d}</svg>`;
const I = {
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M22 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path>',
  wrench: '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"></path>',
  check: '<path d="M20 6 9 17l-5-5"></path>',
  trend: '<path d="m22 7-8.5 8.5-5-5L2 17"></path><path d="M16 7h6v6"></path>',
  arrow: '<path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path>',
  userPlus: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M19 8v6"></path><path d="M22 11h-6"></path>',
  user: '<circle cx="12" cy="8" r="4"></circle><path d="M4 21v-1a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v1"></path>',
  doc: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><path d="M14 2v6h6"></path><path d="M16 13H8"></path><path d="M16 17H8"></path><path d="M10 9H8"></path>',
};

/** mg-soft-hard — dois cards justos com a ordem (1º/2º) e a barra Contratar→Desenvolver logo abaixo. */
const card = (o: { left: number; glow: string; ib: string; icone: string; ordem: string; cor: string; lbl: string; titulo: string; pill: string; pillIcone: string; fx: string }) => `
 <div class="glass ${o.glow} abs" style="left:${o.left}px;top:0;width:395px;padding:34px 32px 36px" data-in data-fx="${o.fx}">
  <div class="row" style="justify-content:space-between;align-items:flex-start"><div class="ib ${o.ib}" style="width:96px;height:96px;border-radius:26px">${svg(o.icone)}</div><span class="h" style="font-size:36px;color:${o.cor}">${o.ordem}</span></div>
  <div class="lbl" style="margin-top:30px">${o.lbl}</div><div class="h" style="font-size:52px;margin-top:8px;line-height:1.08">${o.titulo}</div>
  <div style="margin-top:28px"><span class="pill ${o.pill}">${svg(o.pillIcone)} ${o.pillIcone === I.check ? "Na entrada" : "No dia a dia"}</span></div>
 </div>`;

export const MG_SOFT_HARD = `<div class="inner">${card({ left: 0, glow: "glow", ib: "", icone: I.users, ordem: "1º", cor: "#f6a05a", lbl: "Contrate por", titulo: "Soft<br>skills", pill: "", pillIcone: I.check, fx: "left" })}${card({ left: 425, glow: "wglow", ib: "w", icone: I.wrench, ordem: "2º", cor: "#ec7f9b", lbl: "Desenvolva as", titulo: "Hard<br>skills", pill: "w", pillIcone: I.trend, fx: "right" })}
 <div class="abs" style="left:24px;right:24px;top:478px" data-in><div class="row" style="gap:16px"><span class="lbl" style="color:#f6a05a">Contratar</span><div class="bar" style="flex:1 1 0%;height:10px" data-p><i style="background:linear-gradient(90deg,#e77c20,#cf496b)"></i></div><span style="color:#ec7f9b;display:inline-flex">${svg(I.arrow, ";width:30px;height:30px")}</span><span class="lbl" style="color:#ec7f9b">Desenvolver</span></div></div>
</div>`;

/**
 * mg-time — card mais baixo e cheio: "Novos" (laranja) à esquerda e "Da casa" (vinho) à direita,
 * separados por uma linha; no "casa" a linha some e viram um tabuleiro misturado ("Time integrado").
 * Posições (inicial/final) ficam em TIME_POS, usadas pela animação.
 */
export const TIME_POS = {
  ini: [[70, 132], [240, 132], [70, 302], [240, 302], [410, 132], [580, 132], [410, 302], [580, 302]],
  fim: [[70, 132], [410, 132], [240, 302], [580, 302], [240, 132], [580, 132], [70, 302], [410, 302]],
};
const tok = (k: number) => {
  const [l, t] = TIME_POS.fim[k];
  return `<div class="abs tok" data-k="${k}" style="left:${l}px;top:${t}px"><div class="ib ${k < 4 ? "" : "w"}" style="width:130px;height:130px;border-radius:65px;box-shadow:0 16px 30px -16px rgba(0,0,0,.9)">${svg(k < 4 ? I.userPlus : I.user)}</div></div>`;
};
export const MG_TIME = `<div class="inner">
 <div class="glass edge abs" style="left:20px;top:0;width:780px;height:494px" data-in>
  <div class="abs lbl" data-ref="lN" style="left:70px;width:300px;top:50px;text-align:center;color:#f6a05a;font-size:26px">Novos</div>
  <div class="abs lbl" data-ref="lA" style="left:410px;width:300px;top:50px;text-align:center;color:#ec7f9b;font-size:26px">Da casa</div>
  <div class="abs" data-ref="lT" style="left:0;right:0;top:40px;text-align:center"><span class="h" style="font-size:36px">Time integrado</span></div>
  <div class="abs" data-ref="div" style="left:389px;top:120px;width:2px;height:330px;background:repeating-linear-gradient(180deg,rgba(255,255,255,.25) 0 12px,transparent 12px 24px)"></div>
  <div data-ref="toks">${[0, 1, 2, 3, 4, 5, 6, 7].map(tok).join("")}</div>
 </div>
</div>`;

/**
 * mg-pesquisa — cartão único da pesquisa BCG com barras horizontais (cabe melhor no vertical):
 * menos diversa 26% (cinza) e mais diversa 45% (laranja); linha tracejada marca os 26% nas duas
 * barras e o selo "+19 p.p." mostra a diferença. Escala: 50% = barra cheia.
 * [data-in]: cartão, bloco do gráfico, marca dos 26%, selo, fonte · [data-p]: barra 26, barra 45 · [data-count]: 26, 45.
 */
const linha = (nome: string, destaque: string, cor: string, w: number, valor: number, fundo: string, numCor: string) => `
     <div><div class="row" style="justify-content:space-between;margin-bottom:12px"><span style="font-size:25px;color:rgba(255,255,255,.7)">Liderança <b style="color:${cor}">${destaque}</b></span><span class="h" style="font-size:36px;color:${numCor}" data-count="0,0,${valor},%">${valor}%</span></div>
      <div class="bar" style="height:40px;border-radius:12px" data-p><i style="--w:${w}%;border-radius:12px;background:${fundo}"></i></div></div>`;
export const MG_PESQUISA = `<div class="inner">
 <div class="glass glow" style="width:820px;padding:34px 38px 40px" data-in>
  <div class="row" style="gap:18px"><div class="ib g" style="width:72px;height:72px;border-radius:18px">${svg(I.doc)}</div><div><div class="lbl" style="font-size:20px">Estudo · 2018</div><div class="h" style="font-size:28px;margin-top:4px">Boston Consulting Group</div></div></div>
  <div style="margin-top:28px;padding-top:28px;border-top:1.5px solid rgba(255,255,255,.1)" data-in>
   <div class="h" style="font-size:32px">Receita de inovação</div><div style="font-size:22px;color:rgba(255,255,255,.58);margin-top:8px;line-height:1.35">% da receita vinda de produtos lançados nos últimos 3 anos</div>
   <div style="position:relative;margin-top:34px;display:flex;flex-direction:column;gap:30px">${linha("menos", "menos diversa", "#fff", 52, 26, "linear-gradient(90deg,#6b6b73,#a3a3ab)", "rgba(255,255,255,.8)")}${linha("mais", "mais diversa", "#f6a05a", 90, 45, "linear-gradient(90deg,#c95f12,#f08d35)", "#fff")}
    <div class="abs" style="left:52%;top:44px;bottom:-6px;width:0;border-left:2.5px dashed rgba(236,127,155,.95)" data-in data-fx="fade"></div>
   </div>
  </div>
  <div class="abs" style="right:38px;top:38px" data-in data-fx="pop"><div class="h" style="padding:14px 22px;border-radius:20px;background:linear-gradient(145deg,#d9567a,#9c1f43);font-size:34px;box-shadow:0 12px 24px -14px rgba(0,0,0,.8)">+19 p.p.</div></div>
 </div>
 <div style="margin:22px 6px 0;font-size:23px;line-height:1.42;color:rgba(255,255,255,.6)" data-in data-fx="fade">Fonte: <b style="color:rgba(255,255,255,.85)">BCG, “How Diverse Leadership Teams Boost Innovation”</b> (jan.&nbsp;2018). Associação observada no estudo, não prova de causa.</div>
</div>`;
