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
