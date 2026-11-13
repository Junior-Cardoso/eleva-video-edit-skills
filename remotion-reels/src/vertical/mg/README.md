# Kit mg — componentes nativos do motion vertical (9:16)

Assets do formato **motion vertical narrado** (fluxo mg-*). Nasceram no vídeo
`2026-11-10_Atrair-e-reter-pessoas`, inspirados nos Shorts do Radar Eleva e refeitos para o Remotion.
O Radar é inspiração: nunca injetar o HTML dele, nunca alterá-lo daqui.

## Arquivos
- `kit.tsx` — peças: `Centro`, `Vidro`, `Icone`, `Pilula`, `Rotulo`, `Titulo`, `Barra`, `conta`;
  animação: `ap` (entrada), `recua` (perda de foco), `saida` (troca de cena); tokens `COR`, `DEGRADE`, `FONTE`, `FAIXA`.
- `gancho.tsx` — mg-curriculo-lupa, mg-selo-pergunta, mg-card-passo.
- `softskills.tsx` — mg-soft-hard, mg-tecnicas, mg-trilha, mg-orbita, mg-soft-medidas, mg-entrevista,
  mg-time, mg-mentoria, mg-pesquisa, mg-valores, mg-cta.

## Regras do formato (as que valem para todo vídeo)
1. **Diagramação.** Logo fixo no topo (y 190) até o fecho; legenda a partir de y 330; componentes numa
   faixa própria **y 610–1500**, centrados no eixo do quadro (**x 540**). Nunca encostar na legenda nem na
   interface das redes (base e direita). Legenda de 4 linhas → a faixa começa mais abaixo (ex.: 680).
2. **Tamanho fixo.** Cada componente declara largura e altura (até 820 de largura) e entra por `<Centro>`.
   Nada de medir o DOM durante o render (varia entre abas e o componente pula).
3. **Sem espaço sobrando.** Card justo ao conteúdo; se sobrar vazio, apertar ou reorganizar.
4. **Fluidez.** Entrada `ap`: movimento 20 f (cubic out) + foco 12 f (desfoque 10→0). Cascata 3–5 f.
   Troca de cena `saida`: desfoque 0→14 px + fade + leve encolhimento em 14 f, começando 8 f antes do fim;
   a próxima nasce do desfoque (sobreposição). Nada de corte seco, quique forte ou pulsação contínua.
5. **Desfoque estratégico.** Só onde o foco muda: quem perde o protagonismo `recua` (desfoque leve + esmaece)
   e volta quando faz sentido. Nunca deixar texto importante desfocado por muito tempo.
6. **Sem tremor.** Nada de zoom por cena sobre texto; valores de transformação e desfoque arredondados;
   o filtro sai de vez quando o elemento assenta. A câmera fica na deriva global lenta.
7. **Tempo.** Tudo pelo frame da voz (frame 0 = início da voz); batida ~2 f antes da palavra.
8. **Fundo.** Brilho quente da base (laranja amarronzado, vinho nas laterais, topo escuro), movimento lento;
   começa com degradê presente e cresce aos poucos até o fim.
9. **Componentes novos** ganham id `mg-…`, moram aqui e recebem textos e tempos por props.
