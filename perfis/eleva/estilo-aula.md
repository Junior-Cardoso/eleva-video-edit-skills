# Estilo dos componentes — formato aula (Eleva)

Origem: briefing de 11/11/2026 para o fluxo YouTube 16:9; demo aprovada de 09/11/2026 (`drebes-eleva-30s.mp4`). Tendência, não regra.

## Formato
- **Aula:** a pessoa (geralmente o Drebes) falando para a câmera, centralizada; os componentes aparecem **ao redor**
  (laterais e rodapé), sobre o vídeo. Vídeo final típico: **9 a 15 minutos**.
- Também vêm calls (Meet/Zoom, gravação única da tela) e podcasts (um arquivo só, já com as trocas de câmera).
  Nesses, os componentes são mais raros e a câmera é mais suave.

## Densidade
- **2 a 3 componentes por minuto**, por padrão, só nos momentos importantes. Cada um justificado no plano.
- Respiro limpo entre blocos: a fala que se sustenta sozinha fica sem componente.

## O que mais entra (por prioridade)
1. **Citação de notícia ou pesquisa:** o texto importante **transcrito**, com grifo varrendo as palavras-chave
   no tempo da fala e a **fonte embaixo, só o domínio** (ex.: `sebrae.com.br`). Sem print da matéria. Sem fonte no roteiro,
   o Claude pesquisa e mostra para aprovar antes.
2. **Gráficos importantes** (barras, linha, rosca, funil, ranking, medidor, KPIs): dado real, com fonte.
3. **Citações em geral** (frase-chave dita, ou de alguém citado).
4. **Imagens e vídeos de apoio** que a pessoa mandou (`Apoio/`): por padrão num **card de vidro na lateral**; tela cheia
   (B-roll) quando o plano pedir.
5. **Tema do bloco** na virada de capítulo: o **tema direto** ("Como sair do operacional"), sem "Neste bloco".
6. **Tema do vídeo** na abertura (depois do gancho e da vinheta): o tema direto, sem "Neste vídeo você vai ver".
7. **CTA** no fim (próximo passo, diagnóstico), quando a fala pedir; o "seguir" já está no encerramento.

## Estrutura do vídeo
- **Gancho → abertura → aula → encerramento.** O gancho é um trecho forte (15–40 s) que resume o vídeo, ou o recorte mais chamativo
  do meio. Vem do bruto, da decupagem (GANCHO) ou de 2–3 sugestões do Claude. Sem gancho, o vídeo começa pela abertura.
- **Abertura** (5 s: logo Grupo Eleva nascendo do desfoque, chip do site) e **encerramento** (6,2 s: card de seguir @eleva_grupo,
  "+ Seguir" → "Seguindo", site), com a trilha lo-fi e os efeitos deles: `kit/marca/eleva/vinheta/` e `fechamento/`.
  Sem música no resto do vídeo.
- O CTA falado do fim vem antes do encerramento; o encerramento já faz o "seguir", então não repetir um card de seguir.

## Movimento (do Radar)
- Curva padrão easeOutQuint; entrada com fade + 40 px vindo da borda mais próxima + blur 8→0 (500–700 ms); saída inversa (300–400 ms).
- O componente entra ~0,3 s **antes** da palavra-chave. Números contam; barras crescem da base; o grifo vem depois do texto.
- Sóbrio, de autoridade: nada pisca nem quica forte.
