---
name: editar
description: "Ponto de entrada da edição de vídeos longos do YouTube (16:9, formato aula, Eleva): no primeiro uso escolhe a pasta base e instala o que falta (Python, WhisperX, Remotion, sons); depois mostra onde o vídeo está (etapas, pendências, alertas, aprendizados, espaço em disco) e abre a skill da etapa certa. Também aplica os aprendizados (/editar aprendizados), organiza o kit e limpa temporários. Use em /editar, ao abrir ou retomar um vídeo, depois de um /clear, ou quando a pessoa perguntar em que pé está o vídeo."
---

# editar

Fluxo: edit-iniciar → edit-preparar → edit-cortes → edit-motion-mapa → edit-assets → edit-motion-render → edit-camera → edit-cor → edit-sfx → edit-final

Antes de tudo, leia `regras-comuns.md` (nesta pasta), uma vez por sessão.

| Etapa | Skill | O que entrega | Revisão (no chat) |
|---|---|---|---|
| iniciar | `/edit-iniciar` | pasta do vídeo, estado, briefing; primeiro a minutagem dos cortes, depois as perguntas iniciais (formato, apoio, legenda, rodapé) | briefing |
| preparar | `/edit-preparar` | minutagem conferida antes de transcrever, decupagem aplicada, transcrição só do que fica, silêncios, notas faladas | tabela da decupagem, amostra das frases |
| cortes | `/edit-cortes` | corte limpo + estrutura gancho → vinheta → aula | prévia |
| motion_mapa | `/edit-motion-mapa` | plano dos componentes (2–3/min), apoio no roteiro, intenção de câmera | tabela |
| assets | `/edit-assets` | logos, ícones, apoio preparado, textos de notícia com fonte | folha de contato |
| motion_render | `/edit-motion-render` | componentes animados (Remotion, fundo transparente) + logo/rodapé, por trecho | prévia + quadros |
| camera | `/edit-camera` | troca de plano, punches, aproximação, transições | prévia |
| cor | `/edit-cor` | LUT (aplicada na hora, sem cópia do bruto) | quadros antes/depois |
| sfx | `/edit-sfx` | efeitos sonoros alinhados às animações | prévia |
| final | `/edit-final` | render final 16:9 −14 LUFS + legenda .srt + promover ao kit + limpeza | vídeo final |

## /editar
1. **Primeiro uso** (não existe `config.json` nesta pasta, ou o `primeiro_uso.py verificar` lista o que falta): siga `primeiro-uso.md`.
   Uma coisa de cada vez, sempre explicando e esperando o "sim" antes de instalar.
2. **Sem projeto:** se a pasta atual não tem `_CLAUDE/projeto.json`, diga que o vídeo ainda não foi iniciado e ofereça a `/edit-iniciar`
   (ela cria a pasta em `<base>/videos/`). Se a pessoa estiver na pasta base, liste os vídeos de `<base>/videos/` com o status de cada um
   e pergunte qual abrir.
3. **Status:** `<PY> <S>/estado.py <pasta> status` e `<PY> <S>/limpeza.py verificar`. Mostre curto: etapas, o que já foi feito por
   trecho, pendências, alertas, quantos aprendizados (`- [ ]`) estão anotados. Disco abaixo de 20% e sugestão ainda não feita:
   sugira a limpeza uma vez (regras comuns, seção 10).
4. **Próximo passo:** diga qual é e pergunte se segue. Com o "sim", abra a skill da etapa e siga as instruções dela.
   - Etapa aguardando revisão: o próximo passo é continuar essa mesma etapa, nunca pular.
   - Alerta de algo desatualizado (o corte mudou depois do plano dos componentes): mostre primeiro e espere a decisão.
   - A pessoa pediu outra etapa ou um trecho ("sim, até 5:00"): abra essa etapa e passe o trecho.
   - Pedido de ajuste depois do final: regras comuns, seção 11.
5. **Uma etapa por vez.** Não encadear etapas sozinho e não dar `/clear` (isso é sempre da pessoa).
6. **Modelo:** lembre, numa linha, o modelo sugerido para a etapa (regras comuns, seção 12).

## Os outros fluxos do repositório (o mesmo bruto, um projeto de cada vez)
- **`/editcuts`** — cortes 9:16 só com a pessoa, legenda e o encerramento vertical (começo: `/editcuts-iniciar`). Se o status mostrar o bloco
  "Cortes para Reels", o próximo passo dos cortes é com o `/editcuts`.
- **`/videomotion`** — Reels 9:16 com motion em cima e a pessoa embaixo (começo: `/videomotion-iniciar`).
- **`/motion`** — Reels 9:16 só de animação, narrado (começo: `/motion-iniciar`).
Reaproveitar bruto, transcrição, briefing e referências entre eles: `reaproveitar.md` (nesta pasta) e o `derivar.py`. Se o status mostrar
projetos `derivados`, liste-os com a pasta de cada um (cada derivado é aberto na pasta dele, com a mestra do fluxo).

## /editar aprendizados
Siga a seção 9 das regras comuns.

## Pedidos avulsos (a qualquer momento)
- **"limpa os temporários"**: `limpeza.py relatorio` → mostrar a lista com tamanhos → com o "sim", `limpeza.py apagar … --confirmado`.
- **Kit:** "o que tem no kit?" (`kit.py listar`), "quanto pesa?" (`kit.py tamanho`), "tira o kit-xyz" (`kit.py remover kit-xyz --confirmado`,
  só com o "sim"; itens base são protegidos), "esvazia o lixo do kit" (`kit.py esvaziar-lixo --confirmado`).
- **Vinheta / fechamento novos:** a pessoa coloca o arquivo em `kit/marca/<perfil>/vinheta/` (ou `fechamento/`); refazer o cálculo do corte.

## Regras
- Não editar vídeo nem rodar scripts de etapa: isso é das skills de cada etapa (salvo os pedidos avulsos acima).
- Nunca mover, renomear ou apagar arquivos do projeto sem o "sim".
- Mudar o fluxo em si (etapas, decisões): com o "sim" da pessoa, nos arquivos deste repositório (`<base>/_sistema/`).
