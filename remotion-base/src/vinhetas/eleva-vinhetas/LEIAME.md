# Vinhetas Eleva — código (Remotion)

Entrada (5s) e encerramento (6,2s) do Grupo Eleva, **horizontal 1920×1080** e vertical 1080×1920, 30 fps, nas cores vivas. Cada composição já sai com imagem, trilha lo-fi (fade de entrada e saída) e efeitos sonoros. A pasta é independente: não depende de nada do projeto de origem.

Os vídeos prontos estão um nível acima (`Vinhetas Eleva\Eleva_*.mp4`). Este código serve para renderizar de novo ou ajustar no outro projeto.

## O que tem aqui
| Arquivo | O que é |
|---|---|
| `Composicoes.tsx` | `<ElevaVinhetas />` com as 4 composições + trilha e efeitos (`EntradaEleva`, `EncerramentoEleva`) |
| `EntradaVisual.tsx` | Imagem da entrada: degradê que aparece e cresce, logo nascendo do desfoque com halo e brilho, fio de luz, chip do site, clique, grow lento, encerramento com desfoque |
| `EncerramentoVisual.tsx` | Imagem do encerramento: quadro de seguir sobre o fundo, saída com desfoque |
| `MgCta.tsx` | O card de seguir (logo, @eleva_grupo, pílulas, botão "+ Seguir" → "Seguindo", site) |
| `Fundo.tsx` | Fundo Eleva (brilho quente da base); no horizontal, `largo` 1,4 e `desce` 6 |
| `marca.tsx`, `tempo.ts`, `fontes.ts` | Cores e peças da marca, curvas, fontes (Unbounded e Manrope) |
| `assets/` | Logo, as duas trilhas e os 9 efeitos (Mixkit Free License) |
| `tipos.d.ts` | Deixa importar `.png` e `.wav` no TypeScript |

## Como colocar em outro projeto Remotion
1. Copie a pasta `eleva-vinhetas` para dentro de `src/` do projeto.
2. Dependências (as mesmas versões do Remotion do projeto):
   ```
   npm install lucide-react @remotion/google-fonts
   ```
3. No `src/Root.tsx`, registre:
   ```tsx
   import { ElevaVinhetas } from "./eleva-vinhetas/Composicoes";
   // dentro do <>…</> do Root:
   <ElevaVinhetas />
   ```
   Se o projeto já tem um `tipos.d.ts` (ou `*.d.ts`) para imagens, apague o daqui para não duplicar.
4. Renderize:
   ```
   npx remotion render src/index.ts eleva-entrada-horizontal out/Eleva_entrada_horizontal.mp4
   npx remotion render src/index.ts eleva-encerramento-horizontal out/Eleva_encerramento_horizontal.mp4
   ```
   (vertical: `eleva-entrada-vertical`, `eleva-encerramento-vertical`).

## Ajustes rápidos
- **Volume geral:** `MASTER` em `Composicoes.tsx` (em 1, o render fica em ~−18 a −19 LUFS, um pouco abaixo de um vídeo com voz).
- **Cores:** prop `vivo` (1 = cores vivas, o padrão; 0 = o look antigo, mais contido).
- **Textos:** site em `EntradaVisual.tsx` (`SITE`); @ e site do card em `EncerramentoVisual.tsx`.
- **Tempos** (frames, 30 fps): roteiro no topo de `EntradaVisual.tsx`; batidas do card em `T` de `EncerramentoVisual.tsx`; efeitos em `SFX_ENTRADA` / `SFX_ENCERRAMENTO`.

Testado em 11/11/2026 no Remotion 4.0.541 (React 19): renderiza igual às versões aprovadas.
