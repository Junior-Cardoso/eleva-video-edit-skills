/**
 * Vídeo de motion vertical — 2026-11-10 Atrair e reter pessoas (fluxo mg-*).
 * Dados (frases, palavras, cenas, batidas) vêm de dados.json, gerado do estado pelo mg_dados.py.
 * A voz entra só como guia; o áudio final é da mg-som.
 * Diagramação (revisão 10/11): tudo no eixo x = 540; logo fixo no topo (y 190) até o fecho;
 * legenda a partir de y 330; ilustração na faixa y 610–1500 (gancho centrado em 1055), sem encostar na legenda nem na interface das redes.
 * c03–c13: componentes do exemplo "soft skills" do Radar (escolha da pessoa, 10/11).
 */
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame } from "remotion";
import { CameraVirtual, Cena, Fundo, MarcaFixa, Palco9x16 } from "../../vertical/Palco";
import { LegendaCinetica } from "../../vertical/LegendaCinetica";
import { ease, prog } from "../../vertical/tempo";
import { dados, cena, bat } from "./comum";
import { C01C02, CENTRO, cameraC01C02 } from "./C01C02";
import { C03aC13 } from "./C03aC13";

export const TOTAL = dados.frames;
const LOGO = staticFile(`${dados.projeto}/logo-eleva-claro.png`);
// o logo fixo sai quando o fecho começa ("Quer o passo a passo?"); o fecho assume a marca
const LOGO_SAI = bat("c13", "quer");

export function Video() {
  const f = useCurrentFrame();
  const c1 = cena("c01"), c2 = cena("c02");
  // câmera: aproximação/recuo por fora (por cena), deriva linear por dentro (vídeo inteiro)
  const externa = f < c2.f1 + 12 ? cameraC01C02(f) : 1;
  const deriva = 1 + 0.03 * (f / TOTAL);
  // fundo (revisão 10/11): começa com degradê presente e clareia aos poucos até o fim do vídeo;
  // o ponto final é o look de ~0:42 da prévia anterior (base 1, k 0,3), sem crescimento extra no fecho
  const u = f / TOTAL;
  const baseFundo = 0.6 + 0.4 * ease.p2inout(u); // começo com degradê presente (revisão 10/11: "ficou muito escuro")
  const kFundo = 0.3 * Math.pow(u, 1.5);
  const fimFade =interpolate(f, [TOTAL - 9, TOTAL - 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Palco9x16>
      <Fundo f={f} k={kFundo} base={baseFundo} vivo={0} />
      <AbsoluteFill style={{ opacity: fimFade }}>
        <CameraVirtual externa={{ s: externa }} interna={{ s: deriva }} origem={CENTRO}>
          <Cena f0={c1.f0} f1={c2.f1} depois={12}>{(fr) => <C01C02 f={fr} />}</Cena>
          <C03aC13 logo={LOGO} />
        </CameraVirtual>
        <LegendaCinetica frases={dados.frases} fimVideo={TOTAL} />
        <MarcaFixa src={LOGO} f={f} sai={LOGO_SAI} />
      </AbsoluteFill>
      <Audio src={staticFile(dados.voz.arquivo)} />
    </Palco9x16>
  );
}
