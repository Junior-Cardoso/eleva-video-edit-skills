# Estilo de som — Eleva (YouTube, formato aula)

Origem: entrevista de 05/11/2026, 1º vídeo de teste (06/11/2026) e briefing de 11/11/2026. Tendência, não regra.

## Música
- **Sem trilha de música.** Só a trilha lo-fi da abertura e do encerramento (com fade in/out, já nos arquivos deles).

## Efeitos (o Claude decide pelas animações)
- **Discretos.** Som nas entradas de componentes, nos crescimentos de gráfico, nos números contando, no tema de bloco
  e nos movimentos de câmera visíveis (punch, chegada rápida). Não em todo corte.
- Gancho: um pouco mais (cada componente com seu som). Corpo: só nos blocos.
- Whoosh curto e macio para entrada de painel; tick ou clique leve para números; riser curto para barra crescendo;
  impacto grave e baixo só em tema de bloco ou dado-chave. O maior impacto do vídeo fica no gancho.
- Evitar sons de desenho animado e glitch pesado (vídeo-aula, tom profissional).

## Níveis
- Mix final: **−14 LUFS** integrado (YouTube), pico ≤ −1 dBTP (render_final.py, loudnorm em 2 passadas).
- Efeitos: 12–18 dB abaixo da voz (recuo por categoria no `sfx.py`); o som nunca compete com a fala.
- "Mais volume" num efeito = subir só ele em relação à voz, nunca o volume geral.

## Biblioteca
- `<base>/_ferramentas/sons/`, por categoria; só sons de licença clara (Mixkit, Pixabay, Freesound CC0).
  A inicial (~30 sons do Mixkit) vem do `baixar_sons.py`. O que faltar vai para `sons/faltando.md`.

---
# Reels (/motion e /videomotion)

## Voz genérica (motion narrado, mg-voz)
- Voz: `pt-BR-FranciscaNeural` (Edge TTS), velocidade `+0%`. Escolhida em 10/11/2026 no vídeo piloto 2026-11-10_Atrair-e-reter-pessoas (primeiro Antonio, trocada por Francisca na revisão).
- Inflexão: no teste de 10/11, a Francisca natural, sem ajustes, ganhou da versão com tom, pausas e partes. Padrão: sem ajustes. Os ajustes do `mg_voz.py` (pitch, rate, pontuação, partes) ficam para corrigir uma frase pontual.
- Nível no vertical: −16 LUFS, pico −1 dBTP (redes sociais), diferente dos −14 do YouTube acima.

## Biblioteca
- `<base>\_ferramentas\sons\` por categoria; só sons de licença clara (Pixabay, Mixkit, Freesound CC0).

## Reels (motion e videomotion) — aprovado no piloto de 10/11/2026 (substitui os níveis acima para o Reels)
- **A narração vem primeiro:** trilha e efeitos nunca atrapalham a fala.
- **Volume final do vídeo: −16 LUFS**, pico −1 dBTP. (No piloto a pessoa ouviu em −19 e aprovou; o padrão escolhido é −16. Se achar alto, baixar só o `lufs_alvo`.)
- **Trilha:** lo-fi hip hop original (`musica_lofi_hiphop.py`), ~80–84 BPM, **caixa macia** (`--caixa 0.4`; a caixa marcada incomodou). ~15 dB abaixo da voz na fala, sobe 3 dB nas pausas. O trip hop ficou estranho; o lo-fi suave antigo ficou sem beat.
- **Efeitos:** ~9 dB abaixo da voz, 3 dB a menos quando caem sobre a fala. Discretos, um protagonista por momento.
- **"Mais volume" na trilha/efeitos = subir só eles em relação à voz**, nunca o volume geral (subir o geral deixou a narração alta demais).
- **Voz gerada:** Francisca natural, `+0%`, pausas de 0,25s entre frases (o ritmo ficou bom; a ideia de deixar mais lento foi descartada).
