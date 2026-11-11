# Primeiro uso (lido pelo /editar quando falta configurar ou instalar algo)

Objetivo: deixar a máquina pronta, **uma coisa de cada vez**, explicando cada passo em uma frase e esperando o "sim".
Sem `config.json`, os scripts usam o `py` do sistema: `py <sistema>/scripts/primeiro_uso.py …` (`<sistema>` = a pasta deste repositório).

## 1. Conferir (não instala nada)
`py <sistema>/scripts/primeiro_uso.py verificar` → JSON com o que existe e a lista `falta`. Mostre em poucas linhas:
sistema operacional, placa de vídeo (NVIDIA ou não), Python 3.12, FFmpeg, Node, Git, e o que falta.
- Faltam **FFmpeg, Node 20+, Git ou Python 3.12**: explique o que é cada um e sugira o instalador oficial (no Windows: `winget install`
  Gyan.FFmpeg / OpenJS.NodeJS.LTS / Git.Git / Python.Python.3.12). Instale só com o "sim"; depois abra um terminal novo e confira de novo.

## 2. Pasta base (uma por marca)
Explique: "Todos os vídeos e as ferramentas ficam numa pasta só, que você escolhe agora. Os projetos novos reaproveitam as
ferramentas e o kit dela e ganham uma pasta própria em `videos/`. Para editar outra marca, você escolhe outra pasta base."
- Sugira um lugar com espaço (vídeo bruto ocupa muito): ex. `D:\EDICAO-ELEVA` ou `Desktop\EDICAO-ELEVA`. Mostre o espaço livre do disco.
- Com o "sim": `py <sistema>/scripts/primeiro_uso.py configurar "<pasta base>"` → cria `_ferramentas/`, `kit/` (a partir do kit-base)
  e `videos/`, e grava `config.json`.
- O padrão é o repositório estar em `<base>/_sistema` (o `instalar.ps1` já clona assim). Se ele estiver em outro lugar, funciona igual
  (os caminhos vêm do `config.json`).

## 3. Instalar (cada item com o "sim", dizendo o tamanho)
`py <sistema>/scripts/primeiro_uso.py instalar <item>`:
| item | o que é | tamanho aprox. |
|---|---|---|
| `venv` + `pacotes` (ou `tudo-basico`) | ambiente Python do fluxo (numpy, scipy, OpenCV…) | ~300 MB |
| `remotion` | projeto de animação (Node): monta `<base>/_ferramentas/remotion` e roda `npm install` | ~400 MB |
| `whisperx --gpu cu128` | transcrição local com tempo por palavra, na placa NVIDIA | ~4–5 GB |
| `whisperx` | o mesmo, só no processador (sem NVIDIA; bem mais lento) | ~2 GB |
| `sons` | ~30 efeitos sonoros do Mixkit (licença livre para uso comercial) | ~15 MB |
- **WhisperX:** pergunte antes se a pessoa já costuma ter transcrição pronta (raro). Mesmo assim ele é necessário para alinhar o tempo
  de cada palavra (é com isso que o mapa de edição é feito). Com NVIDIA, a versão do CUDA (`cu128`, `cu124`…) depende do PyTorch atual:
  **pesquise na hora** a combinação recomendada pelo WhisperX e ajuste o `--gpu`. Depois confira `dispositivo: cuda` na saída.
- **Identificação de quem fala** (opcional, para podcasts e calls): precisa de um token gratuito do Hugging Face com os termos dos
  modelos `pyannote` aceitos. A própria pessoa grava o token na variável `HF_TOKEN` (`setx HF_TOKEN …` num terminal dela); o Claude
  nunca pede, digita nem guarda o token. Só se a pessoa quiser; explicar na etapa preparar.
- **Remotion:** lembre uma vez da licença (gratuita para pessoa física e empresas pequenas; acima de 3 pessoas, licença de empresa).
- No fim, rode `verificar` de novo e mostre que está tudo ok.

## 4. Atualizar o sistema depois
`git pull` dentro de `<base>/_sistema` e `py <sistema>/scripts/primeiro_uso.py remotion` (atualiza o projeto de render sem tocar
nos vídeos). Os vídeos, o kit e os sons ficam fora do repositório e não mudam.
