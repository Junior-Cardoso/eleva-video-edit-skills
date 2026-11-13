/**
 * c01 + c02 — o currículo inspecionado pela lupa, o selo "Só isso?",
 * e o mesmo card que gira e mostra o Passo 1 (a lógica literalmente vira).
 * Mundo da câmera: card no centro (540, 1120), eixo do quadro.
 */
import { CARD, CurriculoFace, LINHAS_LIDAS, Lupa, PassoFace, SeloPergunta } from "../../vertical/mg/gancho";
import { No } from "../../vertical/Palco";
import { bump, ease, mix, prog, vis } from "../../vertical/tempo";
import { bat, cena } from "./comum";

export const CENTRO: [number, number] = [540, 1055]; // revisão 10/11: mais perto da legenda, longe da interface das redes
const TOPO = CENTRO[1] - CARD.h / 2;
const ESQ = CENTRO[0] - CARD.w / 2;

const c1 = cena("c01"), c2 = cena("c02");
const B = {
  doc: bat("c01", "contrata"),
  lupa: bat("c01", "unicamente"),
  selo: bat("c01", "currículo"),
  chip: bat("c02", "primeiro"),
  titulo: bat("c02", "sucesso"),
  seta: bat("c02", "inverte"),
};
// giro do card: termina de passar de lado na troca c01→c02
const GIRO = { a: c1.f1 - 8, dur: 16 };
const SAI_DETALHES = GIRO.a - 6;
const SAI_CARD = c2.f1 - 12;

/** Trajeto da lupa (mundo): desce lendo as três linhas de Experiência. */
function lupaPos(f: number) {
  const u = prog(f, B.lupa, 40, ease.p2inout);
  return { x: mix(ESQ + 250, ESQ + 330, u), y: mix(TOPO + 380, TOPO + LINHAS_LIDAS[2] + 8, u) };
}
// frame em que a lente chega a cada linha
const CHEGA = LINHAS_LIDAS.map((ly) => { for (let f = B.lupa; f < B.lupa + 60; f++) if (lupaPos(f).y >= TOPO + ly - 16) return f; return B.lupa + 40; });

/** Câmera das duas cenas: recuo lento 1,12→1 (power2.out) + leve aproximação no giro (pico ~30%). */
export function cameraC01C02(f: number) {
  const recuo = 1 + 0.12 * (1 - ease.p2out(prog(f, 0, c1.f1, ease.linear)));
  const giro = 0.05 * bump(f, GIRO.a - 8, GIRO.a + 52, 0.3);
  return recuo + giro;
}

export function C01C02({ f }: { f: number }) {
  const doc = vis(f, B.doc, SAI_CARD, { durIn: 18, durOut: 12, blur: 8 });
  const sEntra = mix(0.92, 1, doc.pos);
  const abre = prog(f, SAI_CARD, 12, ease.p3in); // o card "se abre" ao sair (c03 nasce do desfoque)

  const g = prog(f, GIRO.a, GIRO.dur, ease.p4inout);
  const blurGiro = 6 * Math.sin(Math.PI * g);
  const frente = g < 0.5;

  const lidas = CHEGA.map((fc) => prog(f, fc, 10, ease.p3out));
  const lupa = vis(f, B.lupa, SAI_DETALHES, { durIn: 14 });
  const lp = lupaPos(f);
  const selo = prog(f, B.selo, 14, ease.linear);
  const seloSai = prog(f, SAI_DETALHES, 8, ease.p3in);
  const brilho = bump(f, B.seta - 2, B.seta + 34, 0.25);

  return (
    <>
      <No x={CENTRO[0]} y={CENTRO[1]} style={{ perspective: 1800 }}>
        <div style={{
          width: CARD.w, height: CARD.h, position: "relative", opacity: doc.op,
          filter: `blur(${doc.blur + blurGiro}px)`,
          transform: `scale(${sEntra * mix(1, 1.06, abre)}, ${sEntra * mix(1, 0.97, abre)}) rotateY(${frente ? 180 * g : 180 * g - 180}deg)`,
        }}>
          {frente
            ? <CurriculoFace lidas={lidas} />
            : <PassoFace f={f} emChip={B.chip} emTitulo={B.titulo} emSeta={B.seta} chip="Passo 1" titulo={[["Construção"], ["do", "time"]]} brilho={brilho} />}
        </div>
      </No>
      {lupa.op > 0 && (
        <div style={{ position: "absolute", left: lp.x, top: lp.y, transform: `translate(${30 * (1 - lupa.pos)}px, ${24 * (1 - lupa.pos)}px) scale(${mix(0.9, 1, lupa.pos)})` }}>
          <Lupa op={lupa.op} blur={lupa.blur} rot={-6 * (1 - lupa.pos)} />
        </div>
      )}
      {selo > 0 && seloSai < 1 && (
        <No x={ESQ + CARD.w - 120} y={TOPO + 640}>
          <SeloPergunta texto="Só isso?" p={selo} sai={seloSai} />
        </No>
      )}
    </>
  );
}
