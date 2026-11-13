// Gera index.html (slides 1920x1080) da apresentação "eleva-video-edit-skills" — feita para quem nunca usou o projeto.
// Uso: node build.js   (precisa de react, react-dom e lucide-react; ex.: NODE_PATH=<base>/_ferramentas/remotion/node_modules)
// PDF: abrir index.html no Chrome e imprimir em PDF (o @page já é 1920x1080), ou chrome --headless --print-to-pdf (ver LEIAME).
// A apresentação antiga, só do fluxo YouTube, está em build-youtube-aula.js.
const fs = require("fs");
const path = require("path");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const L = require("lucide-react");
const ic = (n, s = 44, c = "#fff") => renderToStaticMarkup(React.createElement(L[n], { size: s, color: c, strokeWidth: 1.8 }));
const LAR = "#e77c20";

const LOGO = `<img class="logo" src="img/logo.png" alt="Grupo Eleva">`;
let n = 0;
const rodape = () => `<div class="rodape"><span>eleva-video-edit-skills</span><img src="img/logo.png" alt=""><span>${String(++n).padStart(2, "0")}</span></div>`;
const slide = (cls, corpo, comRodape = true) => `<section class="slide ${cls}">${corpo}${comRodape ? rodape() : (n++, "")}</section>`;
const tv = (src, cls = "") => `<div class="tv ${cls}"><img src="img/${src}" alt=""></div>`;
const tel = (src, cls = "") => `<div class="tel ${cls}"><img src="img/${src}" alt=""></div>`;
const etapa = (icone, nome, txt) => `<div class="etapa"><div class="bola">${ic(icone, 40)}</div><div class="enome">${nome}</div><div class="etxt">${txt}</div></div>`;
const nota = (icone, html) => `<div class="nota">${ic(icone, 30, LAR)}<span>${html}</span></div>`;
const card = (icone, titulo, txt) => `<div class="card"><h3>${ic(icone, 32, LAR)} ${titulo}</h3><p>${txt}</p></div>`;

const slides = [
  // capa
  slide("capa", `
    ${LOGO}
    <div class="capa-txt" style="width:940px">
      <div class="kicker">Skills do Claude Code · Grupo Eleva</div>
      <h1 class="mega">Edição de vídeo<br><span class="lar">com o Claude</span></h1>
      <p class="sub">Um projeto só para fazer os vídeos da Eleva:<br><b>YouTube</b>, <b>cortes</b> e <b>Reels animados</b>, conversando no chat.</p>
    </div>
    <div class="capa-tvs">${tv("citacao.jpg", "v1")}${tv("abertura.jpg", "v2")}</div>`, false),

  // em uma frase
  slide("", `
    <div class="kicker">Em uma frase</div>
    <h2>Você conversa, o Claude edita</h2>
    <div class="g3">
      ${card("MessageSquare", "Você pede", "Coloca o vídeo gravado numa pasta e diz, em português, o que quer. Não precisa saber editar.")}
      ${card("Wand2", "Ele faz", "Corta, anima, mexe na câmera, ajusta a cor e o som — uma etapa de cada vez, no estilo da Eleva.")}
      ${card("Eye", "Você aprova", "A cada etapa ele mostra uma prévia no chat. Você aprova ou pede ajuste (\"mais curto\", \"tira isso\").")}
    </div>
    ${nota("Sparkles", `No fim sai o vídeo pronto, já no volume certo para o YouTube e as redes. Sem Premiere, sem programa de edição.`)}`),

  // os 4 vídeos
  slide("", `
    <div class="kicker">O que dá para fazer</div>
    <h2>Quatro tipos de vídeo, quatro comandos</h2>
    <div class="quatro">
      <div class="card f4">${tv("citacao.jpg")}<div class="cmd">/editar</div><h3>Vídeo do YouTube</h3><p>O vídeo longo (9 a 15 min), deitado, com a pessoa no centro e informações aparecendo ao redor.</p></div>
      <div class="card f4">${tel("corte1.jpg", "mini")}<div class="cmd">/editcuts</div><h3>Cortes</h3><p>Trechos curtos (30 a 60 s), em pé, só com a pessoa e a legenda. Para Reels, Shorts e TikTok.</p></div>
      <div class="card f4">${tel("ref_dividido.jpg", "mini")}<div class="cmd">/videomotion</div><h3>Reels animado</h3><p>A pessoa embaixo e animações em cima, num Reels de 40 a 55 s.</p></div>
      <div class="card f4">${tel("motion_reels.jpg", "mini")}<div class="cmd">/motion</div><h3>Reels só animação</h3><p>Sem filmar: um texto vira narração e animação, num Reels de 40 a 55 s.</p></div>
    </div>`),

  // glossário
  slide("", `
    <div class="kicker">Palavras que vão aparecer</div>
    <h2>Um mini dicionário</h2>
    <div class="g3 dic">
      ${card("Bot", "Claude Code", "O programa onde você conversa com o Claude. É lá que você digita os comandos.")}
      ${card("SquareSlash", "Comando (skill)", "Uma palavra começando com barra, como <code>/editar</code>. Cada uma sabe fazer uma etapa.")}
      ${card("Github", "GitHub", "O site onde o projeto fica guardado. Você copia ele de lá para o seu computador.")}
      ${card("Film", "Bruto", "O vídeo do jeito que foi gravado, com erros, pausas e repetições.")}
      ${card("FileText", "Transcrição", "O texto de tudo o que foi falado, com o tempo de cada palavra. É por ela que o Claude decide os cortes.")}
      ${card("RefreshCw", "/clear", "Limpa a conversa entre uma etapa e outra. Nada se perde: o vídeo fica salvo na pasta.")}
    </div>`),

  // antes de começar
  slide("", `
    <div class="kicker">Antes de começar</div>
    <h2>O que você precisa ter</h2>
    <div class="g2">
      ${card("Monitor", "Um computador com Windows", "Windows 10 ou 11. Uma placa de vídeo NVIDIA deixa a transcrição bem mais rápida, mas não é obrigatória.")}
      ${card("KeyRound", "Claude Code com assinatura", "O Claude Code instalado e uma conta com assinatura (Pro ou superior).")}
      ${card("MailCheck", "Acesso ao projeto", "O projeto é privado: aceite o convite que chega no seu e-mail do GitHub.")}
      ${card("HardDrive", "Espaço no disco", "Uns 10 GB para as ferramentas, mais o espaço dos vídeos. Vídeo gravado ocupa bastante.")}
    </div>
    ${nota("Info", `Os outros programas (Python, FFmpeg, Node e Git) o próprio Claude ajuda a instalar no primeiro uso, um de cada vez, perguntando antes.`)}`),

  // passo 1
  slide("", `
    <div class="kicker">Instalação · passo 1 de 4</div>
    <h2>Escolher onde tudo vai morar</h2>
    <div class="lado inv">
      <div class="arvore"><b>D:\\EDICAO-ELEVA\\</b>   ← a sua "pasta base"
  <b>_sistema\\</b>       o projeto (vem do GitHub)
  <b>_ferramentas\\</b>   programas de apoio
  <b>kit\\</b>            peças aprovadas da marca
  <b>videos\\</b>         um vídeo por pasta</div>
      <div>
        <ul>
          <li>Crie <b>uma pasta</b> num disco com espaço, por exemplo <code>D:\\EDICAO-ELEVA</code></li>
          <li>Tudo da Eleva fica lá dentro: o projeto, as ferramentas e os vídeos</li>
          <li>As subpastas são criadas sozinhas no passo 3</li>
        </ul>
        <p class="pequeno">Outra marca ou cliente no futuro? Outra pasta base, com as coisas dela.</p>
      </div>
    </div>`),

  // passo 2
  slide("", `
    <div class="kicker">Instalação · passo 2 de 4</div>
    <h2>Baixar o projeto do GitHub</h2>
    <div class="passos">
      <div class="passo"><div class="num">a</div><div><h3>Instale o Git (uma vez só)</h3><p>No menu Iniciar, abra o <b>Terminal</b> e digite:</p><code class="blk">winget install Git.Git</code></div></div>
      <div class="passo"><div class="num">b</div><div><h3>Copie o projeto para a pasta base</h3><p>Ainda no Terminal (troque o caminho se a sua pasta for outra):</p><code class="blk">git clone https://github.com/Junior-Cardoso/eleva-video-edit-skills "D:\\EDICAO-ELEVA\\_sistema"</code></div></div>
    </div>
    ${nota("Lightbulb", `"Clonar" é só baixar uma cópia do projeto para o seu computador. Se pedir login, entre com a conta do GitHub que recebeu o convite.`)}`),

  // passo 3
  slide("", `
    <div class="kicker">Instalação · passo 3 de 4</div>
    <h2>Ligar o projeto ao Claude Code</h2>
    <div class="passos">
      <div class="passo"><div class="num">a</div><div><h3>Abra a pasta _sistema no Terminal</h3><p>No Explorador de Arquivos, entre em <code>D:\\EDICAO-ELEVA\\_sistema</code>, clique com o botão direito num espaço vazio e escolha <b>Abrir no Terminal</b>.</p></div></div>
      <div class="passo"><div class="num">b</div><div><h3>Rode o instalador</h3><code class="blk">powershell -ExecutionPolicy Bypass -File .\\instalar.ps1</code><p class="pequeno" style="margin-top:12px">Quando ele perguntar a pasta base, aperte Enter (ou digite o caminho).</p></div></div>
    </div>
    ${nota("ShieldCheck", `O instalador não apaga nada. Ele só avisa o Claude Code que esses comandos existem e cria as pastas.`)}`),

  // passo 4
  slide("", `
    <div class="kicker">Instalação · passo 4 de 4</div>
    <h2>Abrir o Claude Code e digitar <span class="lar">/editar</span></h2>
    <div class="lado">
      <div>
        <ul>
          <li>Feche e abra o Claude Code de novo, na pasta base</li>
          <li>Digite <code>/editar</code>: no primeiro uso ele confere o que falta no computador</li>
          <li>Para cada coisa que falta, ele explica o que é, o tamanho, e <b>só instala com o seu "sim"</b></li>
          <li>Depois disso, é só usar: ele não pergunta de novo</li>
        </ul>
      </div>
      <div class="lista-inst">
        <div><b>Ambiente Python</b><span>~300 MB</span></div>
        <div><b>Transcrição (WhisperX)</b><span>2–5 GB</span></div>
        <div><b>Animação deitada (Remotion)</b><span>~400 MB</span></div>
        <div><b>Animação em pé (Remotion)</b><span>~400 MB</span></div>
        <div><b>Efeitos sonoros</b><span>~15 MB</span></div>
      </div>
    </div>`),

  // começar um vídeo
  slide("", `
    <div class="kicker">Usando no dia a dia</div>
    <h2>Começar um vídeo novo</h2>
    <div class="trilha t4">
      ${etapa("Terminal", "1. Comando", "Digite o comando do tipo de vídeo, por exemplo <code>/edit-iniciar</code>")}
      ${etapa("FolderPlus", "2. Pasta", "Ele cria a pasta do vídeo dentro de <code>videos</code>")}
      ${etapa("Copy", "3. Vídeo", "Você copia o vídeo gravado para a subpasta <code>Brutos</code>")}
      ${etapa("Mic", "4. Conversa", "Conta sobre o que é o vídeo, do jeito que vier")}
    </div>
    ${nota("FolderOpen", `Material extra tem lugar certo: roteiro e pesquisas em <code>Docs</code>, vídeos e imagens de apoio em <code>Apoio</code>, exemplos de estilo em <code>Referencias</code>.`)}`),

  // ritmo
  slide("", `
    <div class="kicker">Como se trabalha</div>
    <h2>Uma etapa por vez, sem perder nada</h2>
    <div class="loop">
      ${etapa("Play", "Faz a etapa", "Ele trabalha e mostra a prévia no chat")}
      <div class="seta">${ic("ArrowRight", 40, LAR)}</div>
      ${etapa("ThumbsUp", "Você aprova", "Ou pede ajuste, quantas vezes quiser")}
      <div class="seta">${ic("ArrowRight", 40, LAR)}</div>
      ${etapa("RefreshCw", "/clear", "Limpa a conversa")}
      <div class="seta">${ic("ArrowRight", 40, LAR)}</div>
      ${etapa("Terminal", "/editar", "Ele lembra onde parou e segue")}
    </div>
    ${nota("Zap", `Limpar a conversa a cada etapa deixa tudo mais rápido e economiza o limite do plano. O vídeo fica salvo na pasta: dá para parar e voltar outro dia.`)}`),

  // /editar
  slide("", `
    <div class="kicker">Fluxo 1 · /editar</div>
    <h2>O vídeo do YouTube, em 10 etapas</h2>
    <div class="trilha t10">
      ${etapa("FolderPlus", "iniciar", "Pasta, perguntas e o resumo do vídeo")}
      ${etapa("AudioLines", "preparar", "Transcreve tudo o que foi falado")}
      ${etapa("Scissors", "cortes", "Tira erros, repetições e pausas")}
      ${etapa("Map", "mapa", "Decide onde entram as informações")}
      ${etapa("Search", "assets", "Busca logos e as notícias citadas")}
      ${etapa("Clapperboard", "animação", "Cria as animações, trecho por trecho")}
      ${etapa("Video", "câmera", "Aproximações e trocas de plano")}
      ${etapa("Palette", "cor", "A imagem com a cor da Eleva")}
      ${etapa("AudioWaveform", "som", "Efeitos sonoros discretos")}
      ${etapa("Flag", "final", "O vídeo pronto e a legenda")}
    </div>`),

  // /editar resultado
  slide("", `
    <div class="kicker">Fluxo 1 · o resultado</div>
    <h2>A pessoa no centro, as informações ao redor</h2>
    <div class="estrutura">
      <figure>${tv("ref03.webp")}<figcaption>gancho</figcaption><p>Começa com a parte mais forte, para prender quem assiste</p></figure>
      <figure>${tv("abertura.jpg")}<figcaption>abertura</figcaption><p>A vinheta da Eleva, com música</p></figure>
      <figure>${tv("citacao.jpg")}<figcaption>aula</figcaption><p>Notícias, pesquisas e gráficos aparecem só quando importam</p></figure>
      <figure>${tv("encerramento.jpg")}<figcaption>encerramento</figcaption><p>O convite para seguir a Eleva</p></figure>
    </div>
    ${nota("ListChecks", `Já tem a lista do que fica e do que sai do vídeo (a "decupagem")? Cole no chat no começo: ele só transcreve o que fica, e tudo anda mais rápido.`)}`),

  // /editcuts
  slide("", `
    <div class="kicker">Fluxo 2 · /editcuts</div>
    <h2>Cortes para Reels, Shorts e TikTok</h2>
    <div class="lado inv">
      <div class="tels3">${tel("corte1.jpg", "q")}${tel("corte2.jpg", "q")}${tel("corte_fim.jpg", "q")}</div>
      <div>
        <ul>
          <li>Ele lê a transcrição e <b>sugere de 3 a 6 trechos</b> de 30 a 60 s, cada um com começo forte e final que fecha a ideia</li>
          <li>Você escolhe quais viram vídeo</li>
          <li>A imagem fica em pé, <b>acompanhando o rosto</b>, com legenda palavra por palavra</li>
          <li>No fim de cada corte entra o card <b>"seguir @eleva_grupo"</b></li>
        </ul>
        <p class="pequeno">5 etapas: iniciar, preparar, seleção, montar e final.</p>
      </div>
    </div>`),

  // /videomotion
  slide("", `
    <div class="kicker">Fluxo 3 · /videomotion</div>
    <h2>Reels com a pessoa e animações</h2>
    <div class="lado inv">
      <div class="tels3">${tel("ref_dividido.jpg", "q")}${tel("ref_cheia.jpg", "q")}${tel("mg-pesquisa.png", "q")}</div>
      <div>
        <ul>
          <li>A tela se divide: <b>animação em cima</b>, a pessoa embaixo, legenda no meio</li>
          <li>Nos momentos fortes, a pessoa ocupa a tela inteira</li>
          <li>De um vídeo longo, ele <b>sugere o trecho</b> que vira o Reels</li>
          <li>Trilha lo-fi própria, efeitos e o volume certo para as redes</li>
        </ul>
        <p class="pequeno">8 etapas: iniciar, preparar, cortes, imagem, mapa, animação, câmera e som.</p>
      </div>
    </div>`),

  // /motion
  slide("", `
    <div class="kicker">Fluxo 4 · /motion</div>
    <h2>Reels só de animação, sem filmar</h2>
    <div class="lado inv">
      <div class="tels3">${tel("motion_reels.jpg", "q")}${tel("mg-orbita.png", "q")}${tel("mg-cta.png", "q")}</div>
      <div>
        <ul>
          <li>Parte de um <b>texto</b>: um documento, um PowerPoint, uma pesquisa</li>
          <li>Ele escreve o roteiro em frases curtas e você aprova</li>
          <li>A narração pode ser uma <b>voz gerada</b>, um áudio seu, ou um trecho de um vídeo gravado</li>
          <li>Cada ideia vira uma cena animada, com legenda e o card de seguir no fim</li>
        </ul>
        <p class="pequeno">7 etapas: iniciar, roteiro, voz, mapa, animação, câmera e som.</p>
      </div>
    </div>`),

  // um bruto quatro vídeos
  slide("", `
    <div class="kicker">O pulo do gato</div>
    <h2>Uma gravação, quatro vídeos</h2>
    <div class="rede">
      <div class="nucleo">${ic("Film", 56, "#fff")}<b>1 vídeo gravado</b><span>transcrito uma vez só</span></div>
      <div class="ramos">
        <div>${ic("Monitor", 34, LAR)}<b>/editar</b><span>o vídeo do YouTube</span></div>
        <div>${ic("Scissors", 34, LAR)}<b>/editcuts</b><span>3 a 6 cortes</span></div>
        <div>${ic("Layers", 34, LAR)}<b>/videomotion</b><span>um Reels animado</span></div>
        <div>${ic("Sparkles", 34, LAR)}<b>/motion</b><span>um Reels só de animação</span></div>
      </div>
    </div>
    ${nota("Recycle", `Terminou um? No fim de cada fluxo o Claude oferece os outros três, <b>reaproveitando</b> o vídeo, a transcrição, o roteiro e as referências. Nada é baixado nem copiado de novo.`)}`),

  // ajustes
  slide("", `
    <div class="kicker">Ajustes</div>
    <h2>Como pedir uma mudança</h2>
    <div class="lado ajuste">
      <div>
        <p style="margin-bottom:24px">Cada pedaço tem um apelido que aparece no canto da prévia. É só usar:</p>
        <div class="codigo"><span class="k">"tira o mo07"</span>              <span class="c">uma animação</span>
<span class="k">"cam05 mais suave"</span>         <span class="c">um movimento de câmera</span>
<span class="k">"sfx12 mais baixo"</span>         <span class="c">um efeito sonoro</span>
<span class="k">"c02 começa em 'Se você'"</span>  <span class="c">um corte</span>
<span class="k">"em 1:32 o som está alto"</span>  <span class="c">pela minutagem</span></div>
      </div>
      ${tv("previa.jpg")}
    </div>`),

  // cuidados
  slide("", `
    <div class="kicker">Pode ficar tranquilo</div>
    <h2>O que ele nunca faz sozinho</h2>
    <div class="g3">
      ${card("Trash2", "Apagar", "Nunca apaga o seu vídeo nem os seus arquivos. Limpeza de temporários só com o seu \"sim\".")}
      ${card("ShieldCheck", "Instalar", "Explica e pergunta antes de instalar qualquer programa.")}
      ${card("Send", "Publicar", "Não publica nada em rede social. O vídeo final fica na pasta, para você subir.")}
    </div>
    <div class="duas finas">
      ${nota("HardDrive", `Disco ficando cheio (menos de 20% livre)? Ele avisa uma vez e mostra o que dá para apagar.`)}
      ${nota("NotebookPen", `Ele anota suas preferências. <code>/editar aprendizados</code> leva isso para os próximos vídeos.`)}
    </div>`),

  // atualizar e dúvidas
  slide("", `
    <div class="kicker">Para depois</div>
    <h2>Atualizar e dúvidas comuns</h2>
    <div class="g2">
      ${card("Download", "Atualizar o projeto", "Quando houver novidade, no Terminal, dentro de <code>_sistema</code>: <code>git pull</code>. Seus vídeos não mudam.")}
      ${card("Search", "Esqueci o comando", "Digite <code>/</code> no Claude Code para ver a lista, ou pergunte \"em que pé está o vídeo?\".")}
      ${card("Clock", "Demora muito?", "A transcrição e o vídeo final levam alguns minutos. Ele avisa e roda em segundo plano.")}
      ${card("CircleHelp", "Travou em algo?", "Descreva no chat o que aconteceu, com suas palavras. Ele explica e propõe o caminho.")}
    </div>`),

  // fim
  slide("capa fim", `
    ${LOGO}
    <div class="capa-txt" style="width:960px">
      <div class="kicker">Para começar</div>
      <h1 class="mega">Um vídeo novo,<br><span class="lar">um comando</span></h1>
      <div class="pilulas"><span>/editar</span><span>/editcuts</span><span>/videomotion</span><span>/motion</span></div>
      <p class="sub">Depois de cada etapa: <b>/clear</b> e o mesmo comando de novo.</p>
    </div>
    <div class="capa-tvs">${tv("encerramento.jpg", "v1")}${tv("citacao.jpg", "v2")}</div>`, false),
];

const css = fs.readFileSync(path.join(__dirname, "estilo.css"), "utf8");
const html = `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>eleva-video-edit-skills — apresentação</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&family=Unbounded:wght@500;600;700&display=block" rel="stylesheet">
<style>${css}</style></head><body>${slides.join("\n")}</body></html>`;
fs.writeFileSync(path.join(__dirname, "index.html"), html);
console.log("slides:", slides.length);
