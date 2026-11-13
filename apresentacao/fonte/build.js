// Gera index.html (slides 1920x1080) da apresentação "Eleva YouTube Aula".
// Uso: node build.js   (precisa de react, react-dom e lucide-react; ex.: NODE_PATH=<base>/_ferramentas/remotion/node_modules)
// PDF: abrir index.html no Chrome/Edge e imprimir em PDF (o @page já é 1920x1080), ou: node build.js --pdf
const fs = require("fs");
const path = require("path");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const L = require("lucide-react");
const ic = (n, s = 44, c = "#fff") => renderToStaticMarkup(React.createElement(L[n], { size: s, color: c, strokeWidth: 1.8 }));
const LAR = "#e77c20";

const LOGO = `<img class="logo" src="img/logo.png" alt="Grupo Eleva">`;
let n = 0;
const rodape = () => `<div class="rodape"><span>Edição YouTube · formato aula</span><img src="img/logo.png" alt=""><span>${String(++n).padStart(2, "0")}</span></div>`;
const slide = (cls, corpo, comRodape = true) => `<section class="slide ${cls}">${corpo}${comRodape ? rodape() : (n++, "")}</section>`;
const tv = (src, cls = "") => `<div class="tv ${cls}"><img src="img/${src}" alt=""></div>`;
const etapa = (icone, nome, txt) => `<div class="etapa"><div class="bola">${ic(icone, 40)}</div><div class="enome">${nome}</div><div class="etxt">${txt}</div></div>`;
const nota = (icone, html) => `<div class="nota">${ic(icone, 30, LAR)}<span>${html}</span></div>`;

const slides = [
  // capa
  slide("capa", `
    ${LOGO}
    <div class="capa-txt" style="width:900px">
      <div class="kicker">Skills do Claude Code · Grupo Eleva</div>
      <h1 class="mega">Edição YouTube<br><span class="lar">formato aula</span></h1>
      <p class="sub">Vídeos longos em 16:9, etapa por etapa, com <b>/editar</b>:<br>da decupagem ao vídeo final, tudo no Claude.</p>
    </div>
    <div class="capa-tvs">${tv("ref01.webp", "v1")}${tv("abertura.jpg", "v2")}</div>`, false),

  // o que é
  slide("", `
    <div class="kicker">Visão geral</div>
    <h2>A pessoa no centro, os componentes ao redor</h2>
    <div class="lado">
      <div>
        <ul>
          <li><b>Formato aula:</b> o Drebes falando para a câmera, centralizado</li>
          <li>Componentes só nos momentos importantes: <b>2 a 3 por minuto</b></li>
          <li>Vídeo final de <b>9 a 15 minutos</b>, em 1920×1080</li>
          <li>Também <b>calls</b> (Meet/Zoom) e <b>podcasts</b></li>
          <li>Revisão por <b>prévia e quadros no chat</b>; o final sai pronto do fluxo, <b>sem Premiere</b></li>
        </ul>
      </div>
      ${tv("ref01.webp")}
    </div>
    ${nota("Github", `Metodologia do <b>fluxo-de-edicao</b> (LeiteZ) + a base do <b>eleva-reels-motion</b> + a identidade do <b>Radar Eleva</b>. Repositório privado: <code>Junior-Cardoso/eleva-video-edit-skills</code>.`)}`),

  // ritmo
  slide("", `
    <div class="kicker">Como se trabalha</div>
    <h2>Uma etapa por vez, sem perder nada</h2>
    <div class="loop">
      ${etapa("Save", "Ponto salvo", "A etapa termina e grava tudo no estado do vídeo")}
      <div class="seta">${ic("ArrowRight", 40, LAR)}</div>
      ${etapa("RefreshCw", "/clear", "Você limpa a conversa")}
      <div class="seta">${ic("ArrowRight", 40, LAR)}</div>
      ${etapa("Terminal", "/editar", "Ele mostra onde o vídeo parou")}
      <div class="seta">${ic("ArrowRight", 40, LAR)}</div>
      ${etapa("Play", "Próxima etapa", "Você diz \"sim\" e ele segue")}
    </div>
    ${nota("Zap", `<b>Por quê?</b> Cada etapa começa com a conversa limpa: gasta bem menos limite. A memória fica em <code>_CLAUDE\\projeto.json</code>. Você aprova cada etapa e pede ajustes por id: <code>s012</code>, <code>mo04</code>, <code>cam07</code>, <code>sfx12</code>.`)}`),

  // instalar
  slide("", `
    <div class="kicker">Tutorial · 1</div>
    <h2>Instalar em outro computador</h2>
    <div class="passos">
      <div class="passo"><div class="num">1</div><div><h3>Escolher a pasta base e clonar dentro dela</h3><code class="blk">git clone https://github.com/Junior-Cardoso/eleva-video-edit-skills "D:\\EDICAO-ELEVA\\_sistema"</code></div></div>
      <div class="passo"><div class="num">2</div><div><h3>Rodar o instalador (dentro de _sistema)</h3><code class="blk">powershell -ExecutionPolicy Bypass -File .\\instalar.ps1</code></div></div>
      <div class="passo"><div class="num">3</div><div><h3>Abrir o Claude Code e digitar</h3><code class="blk">/editar</code></div></div>
    </div>
    ${nota("Lock", `Repositório privado: a pessoa aceita o convite no GitHub. Precisa de Windows, Claude Code, Python 3.12, FFmpeg, Node 20+ e Git (o <code>/editar</code> confere e explica o que falta).`)}`),

  // primeiro uso
  slide("", `
    <div class="kicker">Tutorial · 2</div>
    <h2>O primeiro <span class="lar">/editar</span> prepara a máquina</h2>
    <div class="g3">
      <div class="card"><h3>${ic("SearchCheck", 32, LAR)} Confere</h3><p>Sistema, placa de vídeo, Python, FFmpeg, Node, Git e o espaço livre. Não instala nada sem perguntar.</p></div>
      <div class="card"><h3>${ic("FolderTree", 32, LAR)} Pasta base</h3><p>Uma pasta por marca. Ferramentas e kit são reaproveitados; cada vídeo ganha a sua pasta.</p></div>
      <div class="card"><h3>${ic("Download", 32, LAR)} Instala com o seu "sim"</h3><p>Ambiente Python, Remotion, WhisperX (placa NVIDIA ou só processador) e ~30 efeitos do Mixkit, um de cada vez.</p></div>
    </div>
    ${nota("Info", `Outra marca ou cliente no futuro? Outra pasta base, com o próprio kit. O sistema é o mesmo.`)}`),

  // pasta base
  slide("", `
    <div class="kicker">Tutorial · 3</div>
    <h2>Tudo numa pasta só</h2>
    <div class="lado inv">
      <div class="arvore"><b>D:\\EDICAO-ELEVA\\</b>
  <b>_sistema\\</b>       o repositório
  <b>_ferramentas\\</b>   Python, Remotion, sons
  <b>kit\\</b>            assets aprovados, marca
  <b>videos\\</b>
    <b>2026-11-11_Nome\\</b>
      Brutos\\  Docs\\  Apoio\\
      Referencias\\  Renders\\  _CLAUDE\\</div>
      <div>
        <ul>
          <li><b>Brutos:</b> o vídeo gravado (você copia para cá)</li>
          <li><b>Docs:</b> roteiro, orientações, pesquisas</li>
          <li><b>Apoio:</b> vídeos e imagens para inserir</li>
          <li><b>Referencias:</b> estilo só deste vídeo</li>
          <li><b>Renders e _CLAUDE:</b> o que o Claude gera</li>
        </ul>
        <p class="pequeno">Atualizar o sistema: <code>git pull</code> em _sistema. Vídeos, kit e sons não mudam.</p>
      </div>
    </div>`),

  // 10 etapas
  slide("", `
    <div class="kicker">O fluxo</div>
    <h2>10 etapas, do bruto ao vídeo final</h2>
    <div class="trilha t10">
      ${etapa("FolderPlus", "iniciar", "Pasta, estado e as perguntas do vídeo")}
      ${etapa("AudioLines", "preparar", "Decupagem e transcrição palavra por palavra")}
      ${etapa("Scissors", "cortes", "Takes, erros, pausas; gancho e vinhetas")}
      ${etapa("Map", "motion-mapa", "Onde entra cada componente, com que dado")}
      ${etapa("Search", "assets", "Logos, notícias reais, apoio")}
      ${etapa("Clapperboard", "motion-render", "Componentes no Remotion, por trecho")}
      ${etapa("Video", "câmera", "Troca de plano, punch, transição")}
      ${etapa("Palette", "cor", "LUT leve, aplicada na hora")}
      ${etapa("AudioWaveform", "sfx", "Efeitos alinhados às animações")}
      ${etapa("Flag", "final", "Render 16:9, legenda, kit, limpeza")}
    </div>`),

  // iniciar
  slide("", `
    <div class="kicker">Etapa 1 · iniciar</div>
    <h2>Começa perguntando o que importa</h2>
    <div class="g2">
      <div class="card"><h3>${ic("Users", 32, LAR)} Formato e quem fala</h3><p>Aula, call ou podcast. Nome de cada pessoa. Rodapé com o nome só quando há uma pessoa falando.</p></div>
      <div class="card"><h3>${ic("ListChecks", 32, LAR)} Decupagem e transcrição</h3><p>Já tem a lista do que fica e do que sai? Tem transcrição pronta? Economiza tempo e limite.</p></div>
      <div class="card"><h3>${ic("Images", 32, LAR)} Apoio e referências</h3><p>Vídeos e imagens para inserir (<code>Apoio</code>) e referências só deste vídeo.</p></div>
      <div class="card"><h3>${ic("FileText", 32, LAR)} Briefing</h3><p>O roteiro vem como orientação: ele organiza pontos-chave, pesquisas citadas e inserções, sem inventar.</p></div>
    </div>`),

  // decupagem
  slide("", `
    <div class="kicker">Etapa 2 · preparar</div>
    <h2>Decupagem antes da transcrição</h2>
    <div class="lado">
      <div class="codigo"><span class="k">MANTER</span> 00:02:10 - 00:14:35 <span class="c">| abertura e bloco 1</span>
<span class="k">CORTAR</span> 00:05:02 - 00:05:40 <span class="c">| erro, regravou</span>
<span class="k">MANTER</span> 00:16:00 - 00:31:20
<span class="k">GANCHO</span> 00:41:12 - 00:41:38 <span class="c">| frase que resume</span></div>
      <div>
        <ul>
          <li>Tudo fora de <b>MANTER/GANCHO</b> sai e <b>nem é transcrito</b></li>
          <li><b>CORTAR</b> tira um pedaço de dentro de um MANTER</li>
          <li>Pode escrever solto ("de 2:10 até 14:35 fica"): ele converte e mostra a tabela</li>
          <li>Depois, o <b>WhisperX</b> dá o tempo de cada palavra; quem fala é opcional (podcasts)</li>
        </ul>
      </div>
    </div>`),

  // estrutura
  slide("", `
    <div class="kicker">Etapa 3 · cortes</div>
    <h2>Gancho → abertura → aula → encerramento</h2>
    <div class="estrutura">
      <figure>${tv("ref03.webp")}<figcaption>gancho</figcaption><p>15–40 s que resumem o vídeo: do bruto, da decupagem ou de 2–3 sugestões</p></figure>
      <figure>${tv("abertura.jpg")}<figcaption>abertura</figcaption><p>5 s, logo Eleva com trilha e efeitos</p></figure>
      <figure>${tv("aula.jpg")}<figcaption>aula</figcaption><p>Takes escolhidos, erros e pausas fora, troca de plano nos cortes</p></figure>
      <figure>${tv("encerramento.jpg")}<figcaption>encerramento</figcaption><p>6,2 s, card de seguir @eleva_grupo</p></figure>
    </div>
    ${nota("Music", `Sem trilha de música no resto do vídeo: só a da abertura e a do encerramento.`)}`),

  // componentes
  slide("", `
    <div class="kicker">Etapas 4 a 6 · componentes</div>
    <h2>Só nos momentos importantes</h2>
    <div class="refs">
      ${tv("ref02.webp")}${tv("ref07.webp")}${tv("ref05.webp")}
      ${tv("ref08.webp")}${tv("ref09.webp")}${tv("ref06.webp")}
    </div>
    ${nota("ListOrdered", `Prioridade: <b>citação de notícia/pesquisa</b> · <b>gráficos</b> · <b>citações</b> · <b>apoio</b> (card ou tela cheia) · <b>tema do bloco</b> e do vídeo (direto, sem "Neste bloco") · CTA. Fixos: só o <b>logo</b> e o <b>rodapé</b>.`)}`),

  // citação
  slide("", `
    <div class="kicker">O mais usado</div>
    <h2>Citação com grifo e fonte</h2>
    <div class="lado inv">
      ${tv("citacao.jpg")}
      <div>
        <ul>
          <li>O <b>texto importante transcrito</b> da notícia ou pesquisa</li>
          <li>O grifo varre a palavra-chave <b>na hora em que ela é dita</b></li>
          <li>Fonte embaixo, <b>só o domínio</b> (<code>sebrae.com.br</code>)</li>
          <li>Sem fonte no roteiro? O Claude <b>pesquisa</b> a matéria real e mostra para você aprovar</li>
          <li>Nunca dado, número ou citação inventados</li>
        </ul>
      </div>
    </div>`),

  // kit e referências
  slide("", `
    <div class="kicker">Assets</div>
    <h2>Kit e referências: inspirar, criar, promover</h2>
    <div class="tres">
      <div class="card"><div class="num">01</div><h3>Procurar</h3><p>Primeiro no <b>kit</b> (aprovados), depois nas <b>referências fixas</b> (as 9 imagens + o Radar), depois nas do vídeo.</p></div>
      <div class="card"><div class="num">02</div><h3>Criar do zero</h3><p>Referência é inspiração: o Claude reaproveita a ideia e cria o componente nativo no Remotion. Nada de colar o Radar.</p></div>
      <div class="card"><div class="num">03</div><h3>Promover</h3><p>No fim, o que entrou no final aprovado vira asset, com amostra e ficha. Com o seu "sim".</p></div>
    </div>
    ${nota("Package", `Peça a qualquer hora: "o que tem no kit?", "quanto pesa?", "tira o kit-xyz". A <b>base</b> (peças, marca, vinhetas, LUTs) nunca é apagada.`)}`),

  // render e cor
  slide("", `
    <div class="kicker">Etapas 6 a 8 · render, câmera e cor</div>
    <h2>Por trecho, com prévia no chat</h2>
    <div class="estrutura" style="grid-template-columns: 1fr 1fr 1fr">
      <figure>${tv("previa.jpg")}<figcaption>prévia com ids</figcaption><p>Baixa qualidade, rápida; os ids no canto para pedir ajustes</p></figure>
      <figure>${tv("vidro.jpg")}<figcaption>vidro de verdade</figcaption><p>O fundo atrás do componente é desfocado na montagem</p></figure>
      <figure>${tv("cor_antes_depois.jpg")}<figcaption>cor na hora</figcaption><p>Uma LUT de kilobytes, sem cópia do bruto: 0 GB a mais</p></figure>
    </div>
    ${nota("Video", `Câmera: troca de plano a cada corte, punch na frase forte, abre antes de um componente lateral, mais suave em calls e podcasts.`)}`),

  // som e final
  slide("", `
    <div class="kicker">Etapas 9 e 10 · som e final</div>
    <h2>Pronto para o YouTube</h2>
    <div class="stats">
      <div class="stat"><div class="big">−14<small>LUFS</small></div><p>Volume final do vídeo (padrão do YouTube)</p></div>
      <div class="stat"><div class="big medio">12–18<small>dB</small></div><p>Efeitos abaixo da voz, discretos</p></div>
      <div class="stat"><div class="big">.srt</div><p>Legenda sempre gerada e guardada</p></div>
    </div>
    <div class="duas finas">
      ${nota("Clapperboard", `Render final só com <b>FFmpeg</b>: corte, cor, câmera, componentes, logo, vinhetas e som. Teste curto antes.`)}
      ${nota("Wrench", `Ajuste depois do final? Peça pelo id ou pela minutagem: ele volta só à etapa certa e gera o <code>_v02</code>.`)}
    </div>`),

  // limpeza
  slide("", `
    <div class="kicker">Espaço em disco</div>
    <h2>Leve por padrão, limpo quando precisar</h2>
    <div class="g3">
      <div class="card"><h3>${ic("HardDrive", 32, LAR)} Avisa uma vez</h3><p>Com menos de 20% do disco livre, o <code>/editar</code> sugere a limpeza e mostra o tamanho de cada temporário.</p></div>
      <div class="card"><h3>${ic("Trash2", 32, LAR)} Só com o seu "sim"</h3><p>Prévias antigas, testes, renders substituídos. Nunca o bruto, o apoio, o final aprovado ou o kit.</p></div>
      <div class="card"><h3>${ic("MessageSquare", 32, LAR)} A qualquer hora</h3><p>"Limpa os temporários" no chat. Depois do final, o áudio extraído e os renders viram opcionais.</p></div>
    </div>`),

  // repositório
  slide("", `
    <div class="kicker">Por dentro</div>
    <h2>O que tem no repositório</h2>
    <div class="pastas">
      <div class="pasta">${ic("Cpu", 36, LAR)}<div><h3>skills</h3><p>/editar, as regras comuns, o primeiro uso e as 10 etapas</p></div></div>
      <div class="pasta">${ic("Code", 36, LAR)}<div><h3>scripts</h3><p>Decupagem, transcrição, cortes, câmera, cor, som, montagem, final</p></div></div>
      <div class="pasta">${ic("Film", 36, LAR)}<div><h3>remotion-base</h3><p>Peças do formato (palco, vidro, grifo, animação, fixos) e as vinhetas</p></div></div>
      <div class="pasta">${ic("Package", 36, LAR)}<div><h3>kit-base</h3><p>Marca Eleva, abertura, encerramento e LUTs: o kit inicial</p></div></div>
      <div class="pasta">${ic("Images", 36, LAR)}<div><h3>referencias/fixas</h3><p>As 9 imagens de repertório e os componentes 16:9 do Radar</p></div></div>
      <div class="pasta">${ic("Feather", 36, LAR)}<div><h3>perfis/eleva</h3><p>Identidade, estilo da aula, cortes, câmera, cor e som</p></div></div>
    </div>`),

  // fim
  slide("capa fim", `
    ${LOGO}
    <div class="capa-txt" style="width:900px">
      <div class="kicker">Para começar</div>
      <h1 class="mega">Um vídeo novo,<br><span class="lar">um comando</span></h1>
      <div class="pilulas"><span>/editar</span></div>
      <p class="sub">Depois de cada etapa: <b>/clear</b> e <b>/editar</b> de novo.<br>No fim: <b>/editar aprendizados</b> leva o que você corrigiu para os próximos vídeos.</p>
    </div>
    <div class="capa-tvs">${tv("encerramento.jpg", "v1")}${tv("citacao.jpg", "v2")}</div>`, false),
];

const css = fs.readFileSync(path.join(__dirname, "estilo.css"), "utf8");
const html = `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Edição YouTube formato aula — Eleva</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&family=Unbounded:wght@500;600;700&display=block" rel="stylesheet">
<style>${css}</style></head><body>${slides.join("\n")}</body></html>`;
fs.writeFileSync(path.join(__dirname, "index.html"), html);
console.log("slides:", slides.length);
