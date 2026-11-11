---
name: edit-cor
description: "Faz a cor (color grading) da imagem da pessoa depois da imagem travada: correção natural (branco, exposição, contraste, pele) e o look sutil da Eleva, só no vídeo da câmera, nunca nos componentes. Gera só uma LUT .cube (leve, aplicada na hora em cada prévia e no final, sem cópia do bruto) e mostra antes e depois em quadros. Use em /edit-cor, após a edit-camera."
---

# edit-cor

A cor da imagem da pessoa, feita **depois** dos cortes, dos componentes e da câmera travados. Entrega **só uma LUT `.cube`** (kilobytes)
e a vinheta leve: a montagem aplica na hora, em cada prévia e no final. **Nunca gerar cópia do bruto com cor** (pesa gigabytes).
Os componentes e a vinheta da marca não recebem cor.

- **Lê:** `cortes`, `camera` (escala do plano fechado), `inicio.formato` do estado; o bruto (só quadros soltos);
  `perfis/eleva/estilo-cor.md` e `identidade.md`.
- **Escreve:** bloco `cor` (`lut`, `intensidade`, `vinheta_angulo`, correções por trecho `cor01`…, `base_cortes_versao`);
  `_CLAUDE/cor/` (folha antes/depois, pele, medições); LUT nova em `<base>/kit/luts/` (só se for diferente das que já existem).
- **Próximo passo:** `/edit-sfx`

Se `camera` não estiver `concluido` ou `nao_precisa`, pare e sugira terminá-la.

## Ofício
### 1. Correção antes do look
- Primeiro deixar a imagem **certa**: balanço de branco (neon e parede neutros), exposição (rosto bem exposto), contraste. Depois o look.
- **Pele é a referência:** natural, nem laranja nem rosada. Conferir no rosto, de perto.
- Câmera fixa e mesma luz: **um grade para o vídeo todo**. Se um trecho fugir (nuvem, fim de tarde), uma correção só para ele.

### 2. O look (sutil)
- Partir das LUTs do kit (`kit/luts/eleva_fraca_v01.cube`, `eleva_media_v01.cube`). No primeiro teste de cada vídeo, mostrar
  **fraca e média** lado a lado com o "antes". Na dúvida, a fraca (escolhida no 1º vídeo).
- Vinheta: espacial, fora da LUT, leve (`PI/7`) ou nenhuma. Nunca escurecer o rosto.
- **Calls e podcasts:** só correção (branco, exposição); o look só se a imagem for da câmera da Eleva. Imagem de tela de call: pode ser
  `nao_precisa`.
- Look novo (outra luz, outro cenário): `lut.py eleva <nome> --intensidade 0.5` gera uma LUT `_vNN` nova a partir do perfil.

### 3. Cuidados
- Não estourar os brancos (neon, janela) nem esmagar o preto da camiseta.
- Conferir também no plano fechado (o grade realça ruído e textura de pele).
- Medir, não chutar: os números do `cor_amostras.py` (luma, branco neutro, % estourado/esmagado) dizem se passou do ponto; o olho decide.

## Perfil
`perfis/eleva/estilo-cor.md` (look, intensidades, limites, nunca) e `identidade.md` (bloco "Nunca").

## Scripts
| Script | Uso | Armadilhas |
|---|---|---|
| `cor_amostras.py` | `<pasta> <nome> [--luts a.cube,b.cube --rotulos fraca,media] [--n 6]` → `_CLAUDE/cor/folha_<nome>.jpg`, `pele_<nome>.jpg`, `medicoes_<nome>.json` | quadros do bruto nos tempos do corte (aberto e fechado); sem render de vídeo |
| `lut.py` | `eleva <nome> [--intensidade 0.5]` → `<base>/kit/luts/<nome>_vNN.cube` | só operações por pixel; nunca sobrescreve |
| `previa.py` | `<pasta> --etapa cor --de --ate` | confirma a cor aplicada na hora junto com o resto |

## Passo a passo
1. Status. `cor` = `em_andamento`.
2. `cor_amostras.py` sem LUT: medir e olhar. Anotar o que corrigir e se algum trecho foge.
3. `cor_amostras.py` com fraca e média → mostrar a folha (antes / fraca / média) e a pele, com os números. A pessoa escolhe.
4. Gravar: `estado.py <pasta> --set cor '{"lut": "luts/eleva_fraca_v01.cube", "intensidade": "fraca", "vinheta_angulo": "PI/7",
   "base_cortes_versao": <versão do corte>}'`.
5. Prévia curta (~30 s) para ver a cor junto com componentes e câmera.

## Resumo no chat
Intensidade escolhida, LUT, correções por trecho, avisos (estouro, pele), a folha e a prévia. Etapa `aguardando_aprovacao`.

## Revisão
"Mais quente", "menos contraste", "pele mais clara": LUT nova (`_vNN`) e nova folha. Preferências gerais → caderno (e, com o "sim",
`estilo-cor.md`).

## Aprovação
Marque `concluido`. Diga quantos aprendizados ficaram anotados e: **"Pode dar `/clear` e digitar `/editar` para seguir."**

## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca trocar o fundo, recortar a pessoa ou aplicar filtro estilizado: só cor, sutil. Nunca gerar cópia do bruto com cor.
- Nunca mover, renomear ou apagar arquivos da pessoa. Falar em português, de forma curta.
