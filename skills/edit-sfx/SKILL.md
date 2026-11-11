---
name: edit-sfx
description: "Coloca os efeitos sonoros por último, sobre corte, componentes, câmera e cor travados: whooshes, pops, cliques, risers e impactos discretos, decididos pelo Claude a partir das animações e dos movimentos de câmera, alinhados ao que se vê e com o nível abaixo da voz. Sem trilha de música (só a da vinheta). Mostra a prévia no chat. Use em /edit-sfx, após a edit-cor."
---

# edit-sfx

O som entra por último. O Claude decide **onde** entra som, **qual** e **como se empilha**, pelas animações e pela câmera.
**Não há trilha de música:** só a música que já vem na vinheta.

- **Lê:** `cortes`, `motions` (eventos do render), `camera` (eventos para o som) do estado; storyboards; `<base>/_ferramentas/sons/indice.json`.
- **Escreve:** bloco `sfx` (`sfx01`…); `_CLAUDE/sfx/` (`eventos.json`, `rascunho_vNN.json`, `plano.md`); `sons/faltando.md`; prévia.
- **Próximo passo:** `/edit-final`

Se `cor` não estiver `concluido` ou `nao_precisa`, pare e sugira terminá-la.

## Ofício
### 1. Eventos
`eventos_som.py` junta no tempo da sequência: cortes (com e sem troca de plano), câmera (punch, chegada), componentes (entrada,
crescimento, contagem, impacto, saída: os eventos anotados no render são os mais precisos), a vinheta. Cada evento com id estável e a
palavra dita no instante. Mede também a loudness da voz. O Claude lê essa lista, sem abrir quadros nem código.

### 2. Princípios
1. **O som segue o que se vê.** Jump cut sem troca de plano: sem som. Corte ou câmera sob tela cheia: sem som. A abertura e o encerramento já têm
   trilha e efeitos: nada em cima deles. Movimento visível de câmera (chegada rápida, punch, transição de bloco) conta como componente.
2. **Um protagonista por momento;** no máximo 3 camadas por evento.
3. **Camadas:** principal (whoosh, pop, clique, impacto); grave (só nos momentos fortes); apoio (riser que termina no evento); doce (agudo curto, baixo).
4. **Antecipação e resolução:** riser termina no evento; ~0,5 s de respiro antes de um impacto. Às vezes o melhor som é nenhum.
5. **Escalada:** o maior impacto vai no ápice do gancho; no corpo, nada maior que isso.
6. **Densidade** do perfil (discreta): vídeo longo, som só nos componentes e nos movimentos que chamam a atenção.
7. **Sincronia:** impacto no frame do evento; **pico** do whoosh no frame em que o componente freia (entrada: +8 f, padrão do `sfx.py`);
   pop, clique e ding começam no evento; camadas escalonadas em 1–2 frames.
8. **Combina com o movimento:** painel de vidro entrando → whoosh macio; barra crescendo → riser curto; número contando → ticks leves;
   grifo → nada ou um "doce" muito baixo; tema do bloco → transição + grave baixo.
9. **Variação:** não repetir o mesmo arquivo em ~20 s (o script avisa).
10. **Nível:** bem abaixo da voz (recuo por categoria, teto de pico). O render final normaliza o vídeo todo em −14 LUFS.

### 3. A biblioteca (`<base>/_ferramentas/sons/`)
- Por categoria (whoosh, impacto, grave, riser, pop, clique, ui, ding, transicao), com índice: duração útil, **tempo até o pico**, forma,
  brilho, loudness, "a conferir", fonte e licença.
- Vazia (o primeiro uso não instalou): `baixar_sons.py --lista` mostra ~30 sons do Mixkit (~15 MB, licença comercial sem crédito);
  baixe só com o "sim" (`baixar_sons.py`). Faltou som: use o melhor possível ou deixe sem, e anote em `faltando.md`. Som novo só de
  fonte de licença clara, com o "sim".

## Perfil
`perfis/eleva/estilo-som.md` — densidade, tipos, níveis, sem música.

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `eventos_som.py` | `<pasta> [--sem-lufs]` → `_CLAUDE/sfx/eventos.json` (ids `moNN.eK`, `moNN.saida`, `camNN`, `corte.sNNN`) | ids estáveis; a vinheta fica fora da medida da voz |
| `sfx.py` | `<pasta> [_CLAUDE/sfx/rascunho_vNN.json]` | rascunho: `{"itens": [{"id": "sfx07", "evento": "mo04.e1", "camada": "principal", "som": "whoosh/air-woosh", "alinhar": "pico\|inicio\|fim", "desloc_f": 0, "db": 0, "nota": "…"}], "eventos_frames": {…}}`; avisos: não achado, repetido < 20 s, sem principal, colados, sob tela cheia |
| `indexar_sons.py`, `baixar_sons.py` | biblioteca | risers que não sobem ficam "a conferir" |
| `previa.py` | `<pasta> --etapa sfx --de --ate` | os ids `sfxNN` aparecem no canto enquanto tocam |

## Passo a passo
1. Status. `sfx` = `em_andamento`. Biblioteca pronta?
2. `eventos_som.py` → ler a lista → rascunho (`sfx01`…: evento, camada, som, alinhamento, nota).
3. `sfx.py` → corrigir os avisos.
4. Prévia por trecho (começando pelo gancho). Envie no chat.

## Resumo no chat
Quantos sons, por categoria e por trecho, o ápice do gancho, sons que faltaram, a prévia. Etapa `aguardando_aprovacao`.

## Revisão
"sfx12 mais baixo" (−3 dB), "sfx05 tira", "troca o sfx07" (outro do mesmo papel), "sfx03 um frame antes". Nova versão do rascunho e
prévia só do trecho. Preferência que vale para outros vídeos → caderno.

## Aprovação
Marque `concluido`. Diga quantos aprendizados ficaram anotados e: **"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Baixar sons só com o "sim" da pessoa e só de fontes com licença clara.
- Nunca mover, renomear ou apagar arquivos da pessoa. Falar em português, de forma curta.
