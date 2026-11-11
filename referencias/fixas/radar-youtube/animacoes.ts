/**
 * MANIFESTO DE ANIMAÇÃO — assets de vídeo YouTube (Grupo Eleva)
 *
 * Fonte da verdade para Claude Code animar os componentes deste diretório.
 * Cada chave é o `id` do elemento raiz do componente. Leia também ./README.md.
 *
 * Campos:
 * - componente / arquivo: onde está o código.
 * - cena: cena de referência na página /assets-video/youtube.
 * - tipo: "fixo" (persiste o vídeo todo) | "conteudo" (entra e sai com a fala) | "transicao".
 * - contexto: o que o Drebes está dizendo quando o asset aparece.
 * - quandoUsar: gatilho editorial.
 * - entrada / saida: animação recomendada.
 * - duracaoTela: tempo típico em tela (segundos).
 * - internos: animações dos elementos filhos, em ordem.
 */

export type TipoAsset = "fixo" | "conteudo" | "transicao";

export interface AssetAnimacao {
  componente: string;
  arquivo: string;
  cena: string;
  tipo: TipoAsset;
  contexto: string;
  quandoUsar: string;
  entrada: string;
  saida: string;
  duracaoTela: string;
  internos?: string[];
}

export const EASE_ENTRADA = "cubic-bezier(0.22, 1, 0.36, 1)";
export const EASE_SAIDA = "cubic-bezier(0.64, 0, 0.78, 0)";
export const PALCO = { largura: 1920, altura: 1080, margem: 56, zonaRosto: { x: [620, 1300], y: [0, 700] } } as const;

const C1 = "componentes.tsx", C2 = "componentes-2.tsx", G = "graficos.tsx";

export const ANIMACOES: Record<string, AssetAnimacao> = {
  // ───────── Fixos de "call" (abrem nos 2 primeiros segundos e ficam) ─────────
  "selo-ao-vivo": { componente: "SeloAoVivo", arquivo: C1, cena: "01", tipo: "fixo", contexto: "Moldura de transmissão ao vivo.", quandoUsar: "Vídeo inteiro.", entrada: "Fade + slide de cima 20px, 500ms.", saida: "Só no fim do vídeo.", duracaoTela: "vídeo todo", internos: ["Ponto pulsa (opacity 1→.4, 1.6s loop).", "Cronômetro avança em tempo real (mm:ss)."] },
  "contador-participantes": { componente: "ContadorParticipantes", arquivo: C1, cena: "01", tipo: "fixo", contexto: "Sensação de sala cheia.", quandoUsar: "Vídeo inteiro.", entrada: "Fade + slide de cima, 100ms após o selo.", saida: "Fim do vídeo.", duracaoTela: "vídeo todo", internos: ["Avatares entram em stagger 80ms da esquerda.", "Número sobe +1 ocasionalmente (a cada 8–15s)."] },
  "logo-canto": { componente: "LogoCanto", arquivo: C1, cena: "01/03", tipo: "fixo", contexto: "Assinatura da marca.", quandoUsar: "Vídeo inteiro.", entrada: "Fade 600ms.", saida: "Fim do vídeo.", duracaoTela: "vídeo todo" },
  "rodape-nome": { componente: "RodapeNome", arquivo: C1, cena: "01", tipo: "fixo", contexto: "Identifica quem fala, como o nome na call.", quandoUsar: "Primeiros 5–8s e ao voltar de um corte longo.", entrada: "Slide da esquerda 40px + blur 8→0, 600ms.", saida: "Pode recolher para só o avatar após 8s.", duracaoTela: "8s ou vídeo todo", internos: ["Barras 'falando agora' oscilam em altura (loop 0.9s, defasadas) apenas enquanto há voz."] },
  "barra-controles-call": { componente: "BarraControlesCall", arquivo: C1, cena: "01", tipo: "fixo", contexto: "Referência visual de Meet/Zoom.", quandoUsar: "Abertura; esconder em blocos densos de conteúdo.", entrada: "Slide de baixo 30px, 600ms; botões em stagger 50ms.", saida: "Slide para baixo 300ms.", duracaoTela: "abertura (5–10s) ou vídeo todo", internos: ["Botão 'mão' (laranja) pode dar um pulso de escala 1→1.08 quando houver pergunta."] },
  "botao-inscrevase": { componente: "BotaoInscrevase", arquivo: C1, cena: "01", tipo: "conteudo", contexto: "Pedido de inscrição.", quandoUsar: "Quando o Drebes pedir inscrição (≈30s e no fim).", entrada: "Slide da direita + escala .9→1, 600ms.", saida: "Fade 300ms após clique simulado.", duracaoTela: "4–6s", internos: ["Simular clique: botão escurece levemente, texto vira 'Inscrito ✓'.", "Sininho balança (rotate ±15°, 3 vezes)."] },

  // ───────── Conteúdo de pesquisa ─────────
  "citacao-pesquisa": { componente: "CitacaoPesquisa + Grifo", arquivo: C1, cena: "01", tipo: "conteudo", contexto: "Drebes cita uma pesquisa/notícia real como prova.", quandoUsar: "Sempre que mencionar dado ou fonte.", entrada: "Faixa lateral cresce de cima para baixo (scaleY 0→1, 300ms); card slide da esquerda + blur, 600ms.", saida: "Slide para a esquerda + fade, 400ms.", duracaoTela: "6–10s (tempo de leitura)", internos: ["Data aparece primeiro.", "Texto revela por linha (stagger 90ms).", "Cada <Grifo> varre da esquerda para a direita (background-size 0→100%, 500ms) quando a palavra é falada.", "Site da fonte entra por último (fade)."] },
  "cartao-imagem-apoio": { componente: "CartaoImagemApoio", arquivo: C1, cena: "01", tipo: "conteudo", contexto: "Ilustra a situação descrita.", quandoUsar: "Junto ou logo após a citação.", entrada: "Escala .94→1 + fade, 600ms; imagem interna faz Ken Burns leve (scale 1→1.06 durante a permanência).", saida: "Fade + escala .96, 350ms.", duracaoTela: "5–8s" },
  "miniatura-participante": { componente: "MiniaturaParticipante", arquivo: C1, cena: "01", tipo: "conteudo", contexto: "Participante da call (ICP) que reage ou pergunta.", quandoUsar: "Antes de uma pergunta do público.", entrada: "Pop de baixo (translateY 30 → 0) + fade.", saida: "Fade.", duracaoTela: "4–6s" },
  "cartao-dado": { componente: "CartaoDado", arquivo: C1, cena: "02", tipo: "conteudo", contexto: "Um número de impacto ('8 de 10').", quandoUsar: "Ao dizer um dado proporcional.", entrada: "Slide da esquerda, 600ms.", saida: "Slide à esquerda, 400ms.", duracaoTela: "5–7s", internos: ["Número conta 0→valor em 1s.", "Segmentos da barra acendem em stagger 70ms até o valor."] },
  "painel-chat": { componente: "PainelChat", arquivo: C1, cena: "02", tipo: "conteudo", contexto: "Perguntas do público que o Drebes responde.", quandoUsar: "Blocos de objeção/pergunta.", entrada: "Painel slide da direita; mensagens entram uma a uma (stagger 900ms) com digitação '...' antes.", saida: "Slide à direita.", duracaoTela: "8–12s", internos: ["A resposta 'Eleva Mentoria' entra por último, sincronizada com a resposta falada."] },
  "tarja-titulo": { componente: "TarjaTitulo", arquivo: C1, cena: "02", tipo: "transicao", contexto: "Abre um novo bloco do roteiro (lower third).", quandoUsar: "Início de cada BLOCO.", entrada: "Faixa colorida cresce (scaleX), depois card desliza para fora dela, 700ms.", saida: "Inverso, 400ms.", duracaoTela: "3–4s" },
  "chip-capitulo": { componente: "ChipCapitulo", arquivo: C1, cena: "02", tipo: "transicao", contexto: "Marca o capítulo/tempo.", quandoUsar: "Junto da tarja-titulo.", entrada: "Fade + slide de cima.", saida: "Fade.", duracaoTela: "bloco todo" },
  "rodape-redes": { componente: "RodapeRedes", arquivo: C1, cena: "02", tipo: "conteudo", contexto: "Onde seguir o Drebes.", quandoUsar: "Meio e fim do vídeo.", entrada: "Slide de baixo; ícones em stagger.", saida: "Slide para baixo.", duracaoTela: "4–5s" },

  // ───────── Abertura ─────────
  "selo-novo": { componente: "SeloNovo", arquivo: C2, cena: "03", tipo: "transicao", contexto: "Abertura do episódio.", quandoUsar: "0–3s.", entrada: "Fade + brilho do ícone (rotate 0→90°).", saida: "Fade.", duracaoTela: "3–5s" },
  "titulo-episodio": { componente: "TituloEpisodio", arquivo: C2, cena: "03", tipo: "transicao", contexto: "Gancho/título do vídeo.", quandoUsar: "Abertura, enquanto o Drebes fala o gancho.", entrada: "Selo 'EP.' pop; título revela por palavra (translateY 100%→0 com máscara, stagger 70ms); palavra em degradê entra por último.", saida: "Palavras sobem e somem, 400ms.", duracaoTela: "3–5s" },
  "lista-topicos": { componente: "ListaTopicos", arquivo: C2, cena: "03", tipo: "conteudo", contexto: "'Neste vídeo você vai ver'.", quandoUsar: "Logo após o gancho.", entrada: "Card slide da direita; itens em stagger 150ms; item 1 acende em laranja.", saida: "Fade.", duracaoTela: "6–8s" },
  "barra-progresso-video": { componente: "BarraProgressoVideo", arquivo: C2, cena: "03", tipo: "fixo", contexto: "Progresso e capítulos do vídeo.", quandoUsar: "Abertura ou em todo o vídeo.", entrada: "Slide de baixo; marcas de capítulo aparecem em stagger.", saida: "Fim do vídeo.", duracaoTela: "vídeo todo", internos: ["Preenchimento acompanha o tempo real do vídeo (pct = tempo/duração)."] },

  // ───────── Comparação e método ─────────
  "comparativo": { componente: "Comparativo", arquivo: C2, cena: "04", tipo: "conteudo", contexto: "Antes × depois / sem × com Eleva.", quandoUsar: "Estrutura 'duas opções > escolha'.", entrada: "Coluna 'Sem processo' entra primeiro; depois 'Com a Eleva' com brilho laranja.", saida: "Fade.", duracaoTela: "8–10s", internos: ["Cada ✕ aparece com a fala; o ✓ correspondente entra em seguida (pares)."] },
  "etapas-metodo": { componente: "EtapasMetodo", arquivo: C2, cena: "04", tipo: "conteudo", contexto: "Linha do tempo Semana 1 → 90 dias.", quandoUsar: "Estrutura 'primeiro passo > evolução > resultado'.", entrada: "Etapas em stagger 200ms da esquerda; setas desenham depois.", saida: "Fade.", duracaoTela: "8–12s", internos: ["Prop `atual` avança conforme a fala; o destaque desliza entre etapas (300ms)."] },
  "notificacao-call": { componente: "NotificacaoCall", arquivo: C2, cena: "04", tipo: "conteudo", contexto: "Alguém da call tem uma pergunta.", quandoUsar: "Antes de responder uma objeção.", entrada: "Slide de cima + leve bounce (overshoot 4px).", saida: "Slide para cima, 300ms.", duracaoTela: "3–4s" },
  "enquete-ao-vivo": { componente: "EnqueteAoVivo", arquivo: C2, cena: "04", tipo: "conteudo", contexto: "Pergunta retórica ao público.", quandoUsar: "Quando o Drebes perguntar algo ao público.", entrada: "Card slide da direita; barras crescem 0→p% em 900ms com contadores.", saida: "Fade.", duracaoTela: "6–8s", internos: ["Opção vencedora ganha o degradê ao final da contagem."] },

  // ───────── Fechamento ─────────
  "cartao-cta": { componente: "CartaoCTA", arquivo: C2, cena: "05", tipo: "conteudo", contexto: "Chamada para diagnóstico.", quandoUsar: "Fechamento e meio do vídeo.", entrada: "Slide da esquerda; botão pulsa 1 vez; QR desenha célula a célula (stagger 4ms).", saida: "Fade.", duracaoTela: "8–15s" },
  "cartao-proximo-video": { componente: "CartaoProximoVideo", arquivo: C2, cena: "05", tipo: "conteudo", contexto: "Tela final do YouTube.", quandoUsar: "Últimos 15–20s.", entrada: "Escala .9→1 + fade; play pulsa.", saida: "Fim do vídeo.", duracaoTela: "15–20s" },
  "cartao-depoimento": { componente: "CartaoDepoimento", arquivo: C2, cena: "05", tipo: "conteudo", contexto: "Prova social de cliente.", quandoUsar: "Antes do CTA.", entrada: "Estrelas em stagger 80ms; texto fade por linha; autor por último.", saida: "Fade.", duracaoTela: "6–8s" },
  "tarja-contato": { componente: "TarjaContato", arquivo: C2, cena: "05", tipo: "conteudo", contexto: "Contatos finais.", quandoUsar: "Fechamento.", entrada: "Slide de baixo; itens em stagger.", saida: "Fim do vídeo.", duracaoTela: "10s+" },
  "reacoes-flutuantes": { componente: "ReacoesFlutuantes", arquivo: C2, cena: "05", tipo: "conteudo", contexto: "Reação do público na call.", quandoUsar: "Após frase de impacto.", entrada: "Cada emoji sobe 200px com leve oscilação lateral e some (1.8s, stagger 250ms).", saida: "Auto (some no topo).", duracaoTela: "2–3s" },

  // ───────── Gráficos ─────────
  "grafico-barras": { componente: "GraficoBarras", arquivo: G, cena: "06", tipo: "conteudo", contexto: "Evolução mensal (leads, vendas).", quandoUsar: "Ao falar de crescimento no tempo.", entrada: "Card fade; barras crescem da base (scaleY 0→1, stagger 90ms); valores contam.", saida: "Barras descem, card some.", duracaoTela: "6–8s", internos: ["Última barra (degradê) cresce por último com leve brilho."] },
  "grafico-linha": { componente: "GraficoLinha", arquivo: G, cena: "06", tipo: "conteudo", contexto: "Tendência (faturamento, receita).", quandoUsar: "Ao falar de tendência/curva.", entrada: "Traço desenha com stroke-dashoffset (1.2s); área faz fade depois; ponto final pop; selo +% entra por último.", saida: "Fade.", duracaoTela: "6–8s" },
  "cards-kpi": { componente: "CardsKPI", arquivo: G, cena: "06", tipo: "conteudo", contexto: "Resumo de indicadores.", quandoUsar: "Resultado/resumo de case.", entrada: "Cards sobem em stagger 120ms; números contam.", saida: "Descem em stagger.", duracaoTela: "6–8s" },
  "funil-vendas": { componente: "FunilVendas", arquivo: G, cena: "07", tipo: "conteudo", contexto: "Etapas do lead ao contrato.", quandoUsar: "Explicar perda de leads/processo comercial.", entrada: "Faixas descem de cima para baixo (scaleX 0→1 a partir do centro, stagger 150ms).", saida: "Fade.", duracaoTela: "8–10s" },
  "grafico-rosca": { componente: "GraficoRosca", arquivo: G, cena: "07", tipo: "conteudo", contexto: "Uma porcentagem única.", quandoUsar: "Taxa de conversão, adesão.", entrada: "Arco desenha 0→pct (stroke-dasharray, 1s); número conta.", saida: "Fade.", duracaoTela: "4–6s" },
  "grafico-pizza": { componente: "GraficoPizzaLegenda", arquivo: G, cena: "07", tipo: "conteudo", contexto: "Composição/origem.", quandoUsar: "Distribuição de canais/fontes.", entrada: "Rotação 90°→0 + conic revela por varredura (máscara); legendas em stagger.", saida: "Fade.", duracaoTela: "5–7s" },
  "ranking-barras": { componente: "RankingBarras", arquivo: G, cena: "08", tipo: "conteudo", contexto: "Onde o dono perde tempo (ordem).", quandoUsar: "Diagnóstico/prioridades.", entrada: "Linhas em stagger 120ms; barras crescem da esquerda.", saida: "Fade.", duracaoTela: "6–8s" },
  "mapa-calor": { componente: "MapaCalor", arquivo: G, cena: "08", tipo: "conteudo", contexto: "Concentração de horas/agenda.", quandoUsar: "Mostrar sobrecarga do dono.", entrada: "Células acendem em diagonal (stagger 30ms por r+c).", saida: "Fade.", duracaoTela: "5–7s" },
  "medidor-meta": { componente: "MedidorMeta", arquivo: G, cena: "08", tipo: "conteudo", contexto: "Progresso de meta.", quandoUsar: "Metas, plano de 90 dias.", entrada: "Arco preenche 0→pct (1.1s, easeOutQuint); número conta.", saida: "Fade.", duracaoTela: "4–6s" },
};

/** Composições prontas por momento do vídeo (ordem de entrada). */
export const CENAS = {
  "01-pesquisa": ["selo-ao-vivo", "contador-participantes", "logo-canto", "rodape-nome", "barra-controles-call", "citacao-pesquisa", "cartao-imagem-apoio", "miniatura-participante", "botao-inscrevase"],
  "02-dados-chat": ["chip-capitulo", "tarja-titulo", "cartao-dado", "painel-chat", "rodape-redes"],
  "03-abertura": ["selo-novo", "logo-canto", "titulo-episodio", "lista-topicos", "barra-progresso-video"],
  "04-metodo": ["notificacao-call", "comparativo", "enquete-ao-vivo", "etapas-metodo"],
  "05-fechamento": ["cartao-depoimento", "cartao-cta", "cartao-proximo-video", "reacoes-flutuantes", "tarja-contato"],
  "06-crescimento": ["grafico-barras", "grafico-linha", "cards-kpi"],
  "07-funil": ["funil-vendas", "grafico-rosca", "grafico-pizza"],
  "08-diagnostico": ["ranking-barras", "medidor-meta", "mapa-calor"],
} as const;
