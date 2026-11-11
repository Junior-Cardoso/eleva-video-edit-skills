---
name: edit-cortes
description: "Faz o corte do vídeo longo: respeita a decupagem, escolhe os takes, tira erros, regravações, notas faladas e pausas, e monta a estrutura gancho → vinheta → aula (gancho do bruto, da decupagem ou 2–3 sugestões). Mostra a prévia no chat. Use em /edit-cortes, após a edit-preparar."
---

# edit-cortes

O corte limpo e a estrutura do vídeo: takes escolhidos; erros, falsas largadas, notas faladas e pausas fora;
**gancho → abertura → aula → encerramento**.
Sem componente, zoom ou efeito.

- **Lê:** `_CLAUDE/preparar/frases.md`, blocos `decupagem`, `notas_edicao`, `silencios`, `inicio` do estado; `palavras.json` só por script;
  `_CLAUDE/briefing.md` (observações de cortes).
- **Escreve:** blocos `cortes` (segmentos `s001`…, `vin01`, `fec01`, com `parte` = gancho | vinheta | aula | fechamento) e `marcadores`;
  `_CLAUDE/cortes/decisoes_vNN.json` e `relatorio_vNN.txt`; prévia em `_CLAUDE/previas/`.
- **Próximo passo:** `/edit-motion-mapa`

Se `preparar` não estiver `concluido`, pare e sugira terminá-la.

## Ofício
- **Leia por frase, decida por frase.** O arquivo por palavra só é aberto por script.
- **Decupagem manda:** o que está fora de MANTER/GANCHO ou dentro de CORTAR nunca entra (o script garante e avisa).
- **Takes:** frases repetidas ou parecidas, recomeços, frases abandonadas, "pera", "de novo". O Drebes regrava a frase inteira quando erra.
  Escolha nesta ordem: 1) nota falada sobre o trecho; 2) o último take completo; 3) um anterior limpo, se o último tropeçou.
  Antes de descartar uma frase como incompleta, procure outro take dela entre os `recuperado`.
- Escolhe e descarta entre ideias e takes, **nunca no meio da frase**. Na dúvida, não corta e marca (`dúvida de take`).
- **Pausas e hesitações:** respiro e limite do perfil; hesitação colada na fala fica e ganha marcador.
- **Notas faladas:** o trecho inteiro sai.
- **Calls e podcasts:** corte mais leve (perfil); com falantes identificados, não cortar no meio da troca entre duas pessoas.

## Estrutura: gancho → abertura → aula → encerramento
- **Gancho** = 15–40 s que resumem o vídeo ou o recorte mais chamativo do meio. De onde vem, nesta ordem:
  1. a decupagem marcou `GANCHO` → usar esse trecho (afinar as bordas nas frases);
  2. o bruto já começa com o gancho (a pessoa disse no iniciar, ou a primeira fala é claramente o resumo) → ele fica onde está, como `gancho`;
  3. nenhum dos dois → **sugira 2–3 opções**, cada uma com tempo, texto e por que funciona (promessa clara, número forte, pergunta
     provocativa, frase de impacto do meio), mostre a prévia curta de cada uma (`previa.py --de/--ate` depois de um corte de teste) e
     deixe a pessoa escolher uma ou uma montagem de duas.
  O gancho pode repetir um trecho que também está na aula (é o padrão do YouTube): no relatório aparece duas vezes.
- **Vinheta:** entra sozinha depois do gancho, se houver arquivo em `kit/marca/<perfil>/vinheta/`. Sem arquivo: o estado marca
  `vinheta_faltando` e o vídeo segue sem ela (avise; quando o arquivo chegar, é só rodar o `cortes.py` de novo com as mesmas decisões).
  `"vinheta": false` nas decisões tira a vinheta deste vídeo.
- **Aula:** na ordem gravada. Reordenar, só sugerir no resumo, e só se for forte.
- **Encerramento** (`fec01`): entra sozinho no fim, se houver arquivo em `kit/marca/<perfil>/fechamento/` (o da Eleva já vem no kit).
  A última fala da aula deve fechar a ideia (o CTA falado, se houver): o encerramento vem logo depois. `"fechamento": false` nas
  decisões tira ele deste vídeo.

## Bordas (script)
O Claude dá as palavras de início e fim; o `cortes.py` ajusta cada borda pela energia do áudio, aplica a folga e o respiro do perfil e
arredonda para frames. Voz colada na borda (muleta que a transcrição não escreveu) vira marcador `hesitação`.

## Perfil
`perfis/eleva/estilo-cortes.md` — decupagem, respiro, limite de pausa, folga, hesitações, calls e podcasts, como o Drebes grava.

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `cortes.py` | `<pasta> _CLAUDE/cortes/decisoes_vNN.json` | decisões: `{"gancho": [[i_ini, i_fim, "obs"]], "vinheta": true, "fechamento": true, "manter": [[i_ini, i_fim, "f001-f005 obs"], …], "marcadores": [{"tipo", "i" ou "t", "texto"}]}` com índices de `palavras.json` (`i_ini`/`i_fim` em `frases.json`); pular uma palavra recuperada no começo/fim tira falso começo; nunca comer sílaba |
| `previa.py` | `<pasta> --etapa cortes [--de --ate] [--quadros …]` | por trecho; vídeo longo: gancho + primeiros minutos primeiro |
| `fala_sequencia.py` | `<pasta>` | a fala no tempo da sequência (usado pelas próximas etapas) |

## Passo a passo
1. Status. `cortes` = `em_andamento`.
2. Ler `frases.md` inteiro (o corte olha o vídeo todo). Decidir o gancho (acima). Montar as decisões por frase.
3. `cortes.py` → segmentos, estrutura e marcadores. Ler o relatório e os avisos.
4. `fala_sequencia.py`. Prévia: o gancho + vinheta + começo da aula primeiro (~2–3 min), depois o resto por trechos se a pessoa quiser ver.

## Resumo no chat
Curto: duração do bruto → duração do corte; de onde veio o gancho; abertura e encerramento (ok ou faltando); marcadores por tipo; sugestões fortes;
prévia enviada. Etapa `aguardando_aprovacao`.

## Revisão
Pelo tempo da prévia ou pelo id (`s012`): "tira o s012", "volta a frase 'X'", "gancho mais curto". Converter para palavras, nova versão
das decisões, nova prévia só do trecho. Aprendizados no caderno.

## Aprovação
Marque `concluido`: **o corte trava.** Se mudar depois, as próximas etapas avisam o que refazer. Diga quantos aprendizados ficaram
anotados e: **"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nenhum corte é destrutivo: os segmentos apontam para o bruto inteiro. Nunca mover, renomear ou apagar arquivos da pessoa.
- Falar em português, de forma curta.
