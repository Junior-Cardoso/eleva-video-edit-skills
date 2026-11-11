import type { CalculateMetadataFunction } from "remotion";
import { Img, staticFile, useCurrentFrame } from "remotion";
import { Entra, prog, pulso, r2, saida } from "./anim";
import { Palco } from "./Palco";
import { Vidro } from "./Vidro";

/**
 * Fixos do formato aula (padrão Eleva): LOGO no canto superior direito (o vídeo todo) e, opcional,
 * RODAPÉ com o nome de quem fala (só quando há uma pessoa só; nos primeiros segundos e ao voltar de
 * trechos longos). Um render com alfa da duração da sequência (render_motion.py <pasta> fixos).
 */
export type Rodape = { nome: string; cargo?: string; arroba?: string; iniciais?: string; janelas: [number, number][] };
export type PropsFixos = { dur: number; logo: string | null; rodape: Rodape | null; logoDe?: number };

export const fixosMetadata: CalculateMetadataFunction<PropsFixos> = ({ props }) => ({ durationInFrames: Math.max(1, props.dur) });

export function LogoCanto({ src, em = 0 }: { src: string; em?: number }) {
  const f = useCurrentFrame();
  const p = prog(f, em, 18);
  return (
    <div style={{ position: "absolute", right: 56, top: 48, opacity: p, filter: `blur(${r2((1 - p) * 6)}px)` }}>
      <Vidro pad="14px 22px" raio={18}>
        <Img src={staticFile(src)} style={{ height: 44, width: "auto", display: "block" }} />
      </Vidro>
    </div>
  );
}

export function RodapeNome({ r }: { r: Rodape }) {
  const f = useCurrentFrame();
  const ativa = r.janelas.find(([a, b]) => f >= a - 1 && f < b);
  if (!ativa) return null;
  const [a, b] = ativa;
  const ini = r.iniciais ?? r.nome.split(/\s+/).map((x) => x[0]).join("").slice(0, 2).toUpperCase();
  return (
    <div style={{ position: "absolute", left: 56, bottom: 48 }}>
      <Entra de="esquerda" em={a} ate={b} durIn={18} durOut={11}>
        <Vidro pad="16px 32px 16px 16px" raio={20} style={{ display: "flex", alignItems: "center", gap: 20 }}>
          <div style={{ width: 64, height: 64, borderRadius: 14, display: "grid", placeItems: "center", fontSize: 26, fontWeight: 700,
            background: "var(--gradient-platform)" }}>{ini}</div>
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 30, fontWeight: 700, lineHeight: 1 }}>
              {r.nome}
              <span style={{ display: "flex", alignItems: "flex-end", gap: 3, height: 20 }}>
                {[0, 9, 17].map((fase, i) => (
                  <span key={i} style={{ width: 5, borderRadius: 9, background: "var(--brand-coral)", height: r2(7 + 12 * pulso(f, 27, fase)) }} />
                ))}
              </span>
            </div>
            {(r.arroba || r.cargo) && (
              <div style={{ marginTop: 8, fontSize: 20, color: "oklch(1 0 0 / 70%)" }}>
                {r.arroba ? <span style={{ color: "var(--brand-coral)" }}>{r.arroba}</span> : null}
                {r.arroba && r.cargo ? " · " : ""}{r.cargo}
              </div>
            )}
          </div>
        </Vidro>
      </Entra>
    </div>
  );
}

export function Fixos({ dur, logo, rodape, logoDe = 0 }: PropsFixos) {
  const f = useCurrentFrame();
  const fimLogo = saida(f, dur, 12);
  return (
    <Palco>
      {logo ? <div style={{ opacity: fimLogo }}><LogoCanto src={logo} em={logoDe} /></div> : null}
      {rodape ? <RodapeNome r={rodape} /> : null}
    </Palco>
  );
}
