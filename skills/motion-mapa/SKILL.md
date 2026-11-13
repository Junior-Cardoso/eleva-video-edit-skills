---
name: motion-mapa
description: "Planeja as cenas do Reels de motion vertical: uma cena por ideia, com componente do kit (reaproveitado ou novo, inspirado no kit e no Radar), a palavra que dispara cada entrada, a câmera virtual e os assets que faltam. Não anima nada; aprova no chat. Use em /motion-mapa, após a motion-voz."
---

# motion-mapa

A etapa que mais decide a qualidade. Mudar aqui é barato; depois do render, um conceito fraco custa uma rodada inteira. Não anima nada.

- **Lê:** blocos `roteiro` e `voz` (frases com tempo; palavras sob demanda); perfil `identidade.md` e `estilo-motion-vertical.md`; **`<base>\kit\reels\LEIAME.md`** (o que já existe); `Assets\`.
- **Escreve:** bloco `cenas` (`itens`, `versao`, `base_voz_versao`); `_CLAUDE\motion\plano_vNN.md`.
- **Próximo passo:** `/motion-render`

Se `voz` não estiver `concluido`, pare e sugira terminá-la.

## Ofício
- **O conteúdo decide a cena.** Para cada frase, a forma visual que explica melhor *aquela* ideia.
- **Kit primeiro:** para cada cena, diga se usa um componente do kit **como está** (`mg-…`, só textos e tempos), **inspirado** num do kit (novo id), ou **novo**. Componentes do Radar e referências: só inspiração (regras comuns, seção 4). Se a pessoa cria assets no Radar (Lovable), puxar o Radar do GitHub antes de escolher.
- **Quadro fixo do formato** (perfil `estilo-motion-vertical.md`): logo fixo centralizado no topo até o fecho; legenda cinética no topo, sempre presente; **uma ilustração por vez** na faixa própria y 610–1500, centrada no eixo x 540; nunca encostar na legenda nem na interface das redes (base e direita).
- **Ritmo:** uma cena por frase (~2–4s). Cena acima de ~6s pede uma segunda batida (selo, contador, check).
- **Batidas:** cada cena tem palavras-gatilho com tempo exato da voz. Viram os pontos de som.
- **Gancho com storyboard:** as 1–2 primeiras cenas com conceito, camadas, câmera, batidas e saída. O conceito nasce desta fala ou serviria para qualquer vídeo?
- **Intenção de câmera** por cena, em palavras ("revela o card", "desliza até o 2º", "punch no 19", "chicote para a próxima"). O desenho fino (tempos, forças) é da `motion-camera`, depois do render.
- **Transições:** entre cenas, desfoque cruzado (quem sai desfoca e some, quem entra nasce do desfoque). Mundos contínuos (passos 1→2→3) podem usar deslize no mesmo mundo.
- **Tempo de leitura:** cena com texto segura ~1s depois da última palavra, salvo se a próxima entrar.
- **Fecho:** quadro de seguir do kit (`mg-cta`: logo, @, botão "+ Seguir" com cursor e clique, site), ~2–3s depois da última palavra. O logo fixo do topo sai quando ele entra. Se `cta` = false, fecho com a última ideia.
- **Assets:** peça o que faltar (logo específico, print) em vez de improvisar; ícones e formas o render desenha.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_plano.py` | Grava o plano (cenas com id, frases, ini, fim, componente, origem: kit/inspirado/novo, conceito, batidas, câmera, saída, assets, status) e gera `plano_vNN.md`. Confere cobertura da voz, batidas existentes, fecho com tempo de leitura. | Tempos no relógio da voz; preservar cenas aprovadas; ids `cNN` estáveis. |

## Passo a passo
1. Status; alerta se a voz mudou depois do último plano.
2. Ler o índice do kit e as frases com tempo.
3. Montar o plano; gravar com `mg_plano.py`.
4. Mostrar, uma linha por cena: `c03 · 0:07–0:10 · componente (kit / inspirado / novo) · ideia · câmera`. Gancho com storyboard. No fim, os assets que faltam.

## Revisão
Por id ("c04 usa o medidor", "c06 tira"). Regrave preservando o aprovado. Preferência que vale para outros vídeos vai para o caderno.

## Aprovação
`motion_mapa` = `concluido`; assets pedidos viram pendência. Diga quantos aprendizados ficaram anotados e, em destaque: **"Pode dar `/clear` e digitar `/motion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
