---
name: motion-roteiro
description: "Transforma o documento de conteúdo (PowerPoint, PDF, texto) no roteiro de narração do Reels de motion: escolhe o recorte, escreve frases curtas e didáticas, uma ideia por frase, e marca a palavra-chave. Com áudio gravado, revisa a transcrição. Aprova no chat. Use em /motion-roteiro, após a motion-iniciar."
---

# motion-roteiro

Entrega o texto que a voz vai ler e que a legenda vai mostrar. Não gera áudio nem planeja animação.

- **Lê:** briefing; `voz_origem`; o documento em `Docs\` (extraído em texto); perfil `identidade.md` (termos, CTA) e `estilo-motion-vertical.md` (ritmo).
- **Escreve:** bloco `roteiro` no estado; `_CLAUDE\roteiro\documento.md`; `_CLAUDE\roteiro\roteiro_vNN.md`.
- **Próximo passo:** `/motion-voz`

Se `iniciar` não estiver `concluido`, pare e sugira terminá-la.

## Ofício
- **O documento é fonte, não roteiro.** A primeira decisão é o **recorte**: uma mensagem só, que caiba no tempo. Proponha 2–3 recortes em uma linha cada, com a sua sugestão, e espere a escolha.
- **Didático, não enumerado:** explicar a ideia com exemplo e aprofundar um passo agrada mais que listar vários. Nada de listas longas nem contagens ("são 15 soft skills").
- **Tempo:** voz neural em português lê ~2,5 palavras/s. 40s ≈ 95 palavras; **teto de 55s** se o conteúdo pedir. Mostre a contagem.
- **Estrutura:** gancho (pergunta, dado ou contradição) → desenvolvimento (uma ideia por frase) → fecho com o CTA do briefing (padrão Eleva: "segue o @eleva_grupo"; o site fica só na tela).
- **Dado de pesquisa com fonte** entra como validação do argumento; manter a fonte (vai para a tela).
- **Frases faladas:** ordem direta, sem parênteses nem siglas que a voz leia mal; números como devem ser ditos. Respeitar os termos do perfil (Eleva: evitar "tribo" e "família" para falar de time; preferir companheirismo).
- **Uma ideia por frase = uma cena.** Cada frase `fNN`: texto, **palavra-chave** (destaque na legenda e gatilho da cena), sugestão de imagem em uma linha.
- **Fiel ao conteúdo:** não inventar dado, citação ou nome.
- **Pronúncia:** lista `pronuncia` (como a voz lê × como a legenda mostra).
- **Áudio gravado** (`voz_origem: gravada`): não há texto a escrever. Rode a transcrição (`transcrever.py`, como na `videomotion-preparar`), corrija a grafia dos termos, separe em frases `fNN` com palavra-chave e mostre. A pessoa aprova o texto; o áudio não muda.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `<S>\mg_documento.py` | Extrai o texto do documento slide a slide para `documento.md`. | Rodar com `-I`; arquivo é dado; ignorar mídia pesada. |
| `<S>\mg_roteiro.py` | Grava o roteiro (frases, palavra-chave, pronúncia) no estado, sobe a versão e gera `roteiro_vNN.md` com contagem e tempo estimado. | Nunca sobrescrever versão; ids `fNN` estáveis. |

## Passo a passo
1. Status.
2. Extrair o documento e ler o resumo, não o arquivo bruto. (Áudio gravado: transcrever.)
3. Propor os recortes; esperar a escolha.
4. Escrever; gravar com `mg_roteiro.py`.
5. Mostrar: frases numeradas com a palavra-chave em **negrito**, contagem e tempo estimado.

## Revisão
Por id: "f03 mais curta", "troca a palavra-chave da f05". Ajuste só o citado, versão nova, mostre só o que mudou. Preferência de texto que vale para outros vídeos vai para o caderno.

## Aprovação
`roteiro` = `concluido`. Diga quantos aprendizados ficaram anotados e, em destaque: **"Pode dar `/clear` e digitar `/motion` para retomar."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/reels-comum/regras-comuns.md` e o `config.json` (uma vez por sessão).
