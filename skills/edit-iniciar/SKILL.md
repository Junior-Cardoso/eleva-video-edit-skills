---
name: edit-iniciar
description: "Abre um vídeo novo do YouTube (16:9, formato aula): cria a pasta em <base>/videos/, o estado e o caderno; pergunta primeiro se já existe a minutagem dos cortes (decupagem: só o que fica é transcrito) e depois o formato (aula, call, podcast), quem fala, transcrição pronta, material de apoio, referências do vídeo e legenda; organiza o briefing (roteiro em forma de orientações, pesquisas, inserções). Não analisa mídia. Use em /edit-iniciar, no começo de cada vídeo."
---

# edit-iniciar

Abre o projeto e junta tudo o que as próximas etapas precisam saber. Não analisa nenhum arquivo de mídia (isso é da `edit-preparar`).

- **Lê:** `config.json` (pasta base); o que a pessoa disser; `Docs/` (só para saber o que existe).
- **Escreve:** `<base>/videos/AAAA-MM-DD_Nome/` com `Brutos/`, `Docs/`, `Apoio/`, `Referencias/`, `Renders/`, `_CLAUDE/`;
  `_CLAUDE/projeto.json` (estado), `_CLAUDE/briefing.md`, `_CLAUDE/aprendizados.md`; bloco `inicio` no estado.
- **Próximo passo:** `/edit-preparar`

## Passo a passo
0. **Reaproveitar?** Pergunte se este bruto já tem um projeto em outro fluxo (cortes, videomotion ou motion). Se sim:
   `<PY> <S>/derivar.py <origem> aula --nome <Tema>` (`~/.claude/skills/editar/reaproveitar.md`) e siga na pasta criada (transcrição, briefing e referências já vêm).
1. **Pasta do vídeo.** Pergunte o nome curto do vídeo (ou deduza do assunto) e crie `<base>/videos/AAAA-MM-DD_Nome/` com as subpastas
   (data de hoje). Se já existe `_CLAUDE/projeto.json`: não sobrescreva nada; mostre o status e pergunte se é só para atualizar o briefing.
   Peça para a pessoa **copiar** (não mover) o bruto para `Brutos/`, o roteiro e documentos para `Docs/`, vídeos e imagens de apoio para
   `Apoio/` e referências só deste vídeo para `Referencias/`. Nunca mova arquivos dela.
2. `<PY> <S>/estado.py init <pasta> --perfil eleva` → etapas `pendente`, `iniciar` = `em_andamento`.
3. **Minutagem dos cortes — a primeira pergunta, sozinha, antes de todas as outras.** É ela que decide quanto do bruto vai ser
   transcrito, e a transcrição é a parte mais cara do fluxo (tempo de máquina e o texto que todas as etapas leem). Pergunte assim:
   > "Antes de tudo: você já tem a minutagem dos cortes? Pode ser o que **fica** ("de 2:10 a 14:35 fica"), o que **sai** ("tira de 5:02
   > a 5:40") ou os dois. Com ela eu transcrevo só o que fica — num bruto longo isso poupa a maior parte do trabalho. Sem ela, transcrevo
   > o bruto inteiro e decido os cortes depois."
   - **Tem:** converta para o formato do passo 5, grave `_CLAUDE/decupagem.txt` e mostre a lista convertida para a pessoa conferir
     (a tabela com a duração de cada trecho sai na `edit-preparar`, que já tem a duração do bruto).
   - **Vai fazer depois** (ainda vai assistir): anote `decupagem: "depois"`; a `edit-preparar` pergunta de novo antes de transcrever.
   - **Não tem:** anote `decupagem: false`.
4. **Demais perguntas** — num bloco só, cada uma com a sugestão marcada, para a pessoa responder rápido:
   - **Formato:** aula (uma pessoa para a câmera) · call (Meet/Zoom; gravação única da tela, raramente mais de uma) · podcast
     (um arquivo só, já com as trocas de câmera) · outro. *Sugestão: aula.*
   - **Quem fala:** nome e cargo de cada pessoa. Rodapé com o nome: *sim, só com uma pessoa falando* (padrão "Drebes Jr. · Fundador do
     Grupo Eleva"); com mais de uma pessoa, sem rodapé.
   - **Transcrição pronta:** existe (SRT, VTT, texto do Meet/Zoom, JSON)? É raro; se existir, aproveito e só alinho o tempo das palavras.
   - **Material de apoio:** tem vídeos ou imagens para inserir (em `Apoio/`)? Uma linha sobre cada um ajuda a encaixar no roteiro.
   - **Referências deste vídeo:** algum print ou vídeo de estilo só para este (em `Referencias/`)?
   - **Gancho:** o bruto já começa com o gancho? Se não, ele está marcado na decupagem? *Sem nenhum dos dois: sugiro 2–3 opções nos cortes.*
   - **Legenda no vídeo** (queimada na imagem): *padrão: sem*. A legenda `.srt` é sempre gerada e guardada.
5. **Formato da decupagem** (a pessoa não precisa saber; é como você grava): uma linha por trecho, minutagem do **bruto**:
   ```
   MANTER 00:02:10 - 00:14:35 | abertura e bloco 1
   CORTAR 00:05:02 - 00:05:40 | erro, regravou
   MANTER 00:16:00 - fim
   GANCHO 00:41:12 - 00:41:38 | frase que resume o vídeo
   ```
   Tudo o que não está em MANTER/GANCHO sai e nem é transcrito; CORTAR tira um pedaço de dentro de um MANTER; GANCHO vai para o começo,
   antes da vinheta; `fim` = até o final do bruto. **Só o que sai** (lista só de CORTAR, sem MANTER) também vale: fica o bruto inteiro,
   menos esses trechos. Minutos podem passar de 59 (`75:30`). Aceito do jeito que vier ("de 2:10 até 14:35 fica", "tira 5:02–5:40"):
   eu converto. Grave em `_CLAUDE/decupagem.txt`. A leitura (e a conferência com a duração do bruto) é na `edit-preparar`.
6. **Briefing.** Peça numa mensagem curta, sem formulário: "Me conta, do jeito que vier, sobre o que é o vídeo e qualquer direcionamento."
   O roteiro costuma vir como **orientações, pesquisas e inserções**, não como texto exato. Organize sem inventar, preservando as palavras:
   - sobre o vídeo e o tema (a frase do tema vira o título de abertura);
   - pontos-chave e blocos (vão virar os temas de bloco);
   - **pesquisas e notícias citadas** (com a fonte, se veio; sem fonte, marque "pesquisar" — a `edit-assets` busca e mostra para aprovar);
   - **inserções pedidas** (apoio, gráfico, citação) e onde;
   - observações por etapa (cortes, componentes, câmera, som);
   - termos e nomes próprios (para a transcrição: Drebes, Eleva, Sebrae, PwC… e os do roteiro).
   Omita seções vazias. Salve em `_CLAUDE/briefing.md`, mostre e pergunte de volta só o que estiver realmente ambíguo.
7. Grave as respostas: `estado.py <pasta> --set inicio '{"formato": "aula", "pessoas": [{"nome": "...", "cargo": "..."}],
   "rodape": true, "decupagem": true, "transcricao_pronta": null, "apoio": true, "legenda_queimada": false, "gancho": "sugerir"}'`
   (`decupagem`: `true` · `"depois"` · `false`).
8. Crie `_CLAUDE/aprendizados.md` com o cabeçalho `# Caderno de aprendizados — <vídeo>` e o formato da linha (regras comuns, seção 7).
9. Diga o que falta para a próxima etapa (bruto em `Brutos/`, minutagem dos cortes se ficou para depois, apoio se houver).

## Resumo no chat
Curto: pasta criada, respostas, o briefing organizado, o que falta. Etapa `concluido` quando a pessoa aprovar o briefing.

## Revisão
Ajustes no briefing ou nas respostas pelo chat; regrave e mostre só o que mudou.

## Aprovação
Marque `iniciar` = `concluido` e diga: **"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos da pessoa.
- Falar em português, de forma curta.
