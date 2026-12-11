# Referência do motor da squad

O motor roda pelo terminal, a partir da pasta do estúdio (a que você abre no Claude Code ou no Gemini CLI):

```
python squad/squad.py <comando> --dir clientes/<cliente> --spec clientes/<cliente>/conteudo/AAAA-MM-DD/peca.json
```

- Use o Python indicado em `squad/config.json` (campo `python`), gravado pelo instalador. Sem ele: `py` (Windows) ou `python3` (Mac/Linux).
- Prefira `--spec` com arquivo JSON. `--params '{...}'` só para comandos curtos no Mac/Linux.
- Dentro do spec, os caminhos são **relativos à pasta do cliente**.
- Cada comando imprime um JSON com `ok`, os arquivos gerados, `avisos` e `dicas` (ou `erro`).

Comandos: `estado`, `clientes`, `novo_cliente`, `fotos`, `capturar`, `repo`, `imagem`, `arte`, `pacote`, `reel`, `contato`, `historico`, `diagnostico`.

## Organização do estúdio

```
estudio/
├── CLAUDE.md, GEMINI.md        instruções da sessão principal (geradas por construir.py)
├── .claude/ .gemini/           subagentes e comandos /estudio, /diario, /semana... (gerados)
├── nucleo/                     fonte única dos agentes e comandos (edite aqui)
├── squad/                      motor
├── .env                        chaves (GEMINI_API_KEY) - nunca compartilhe
└── clientes/<cliente>/
    ├── BRIEFING.md             quem é a marca
    ├── marca/marca.json        cores, fontes, logo, contato
    ├── marca/logo.png          logo com fundo transparente
    ├── entrada/fotos/          fotos da marca (podem entrar nas peças)
    ├── entrada/referencias/    prints e artes que inspiram (nunca publicadas)
    ├── entrada/links.txt       sites, perfis, posts, repositórios
    ├── fontes/                 gerado: capturas de site, fotos tratadas
    └── conteudo/
        ├── AAAA-MM-DD/         pacote do dia: specs, PNGs, MP4, legendas.md, entrega.md
        ├── calendario-AAAA-Www.md
        ├── imagens/            imagens geradas por IA
        └── historico.jsonl     o que já foi publicado
```

## estado, clientes, novo_cliente

- `clientes` (sem `--dir`): lista os clientes.
- `novo_cliente` `{"nome": "Pátio Auto", "site": "patio-auto.tech", "handle": "@patioauto"}`: copia `clientes/_modelo`.
- `estado` (`--dir clientes/<cliente>`): fotos, fotos novas (ainda não usadas), vídeos, referências e links em `entrada/`, campos vazios do briefing, histórico recente e pendências. **Rode no começo de todo trabalho.**

## marca/marca.json

```json
{
  "nome": "Pátio Auto", "handle": "@patioauto", "site": "patio-auto.tech",
  "contato": "WhatsApp (11) 9xxxx-xxxx", "logo": "marca/logo.png",
  "cores": {"fundo": "#101318", "superficie": "#1B2029", "texto": "#F4F4F1", "texto_suave": "#A7ADBA",
            "destaque": "#FF6B35", "destaque_texto": "#FFFFFF", "claro": "#F5F2EC", "claro_texto": "#15171C"},
  "fonte_titulo": "Poppins-Bold", "fonte_media": "Poppins-Medium", "fonte_texto": "Poppins-Regular"
}
```

- Cores: tire do site do cliente (`capturar` devolve `sugestao_cores_marca`) ou do manual da marca.
- Fontes: nome de uma fonte instalada, ou caminho de um `.ttf` dentro do projeto (ex.: `marca/fontes/Marca-Bold.ttf`). Sem fonte da marca, a Poppins (inclusa) é usada.
- Estilos de fundo usados pelo motor: `escuro` (fundo/texto), `claro` (claro/claro_texto) e `marca` (fundo na cor de destaque).

## Formatos por plataforma

| Peça | Formato do motor | Tamanho | Onde publicar |
|---|---|---|---|
| Reels / vídeo vertical | `reels` (padrão do reel) | 1080×1920 | Instagram Reels, TikTok, YouTube Shorts, Facebook Reels, Status do WhatsApp, Kwai |
| Carrossel | `feed` | 1080×1350 | Instagram, Facebook; com `"pdf": true` também vira documento para o LinkedIn |
| Carrossel 3:4 / modo foto | `retrato` | 1080×1440 | grade do perfil do Instagram, modo foto do TikTok |
| Post único | `feed` ou `quadrado` | 1080×1350 / 1080×1080 | Instagram, Facebook, LinkedIn |
| Story / Status | `story` ou `status` | 1080×1920 | Stories do Instagram/Facebook, Status do WhatsApp |
| Capa de vídeo / site | `paisagem` | 1920×1080 | YouTube, site, LinkedIn |

Regras práticas:
- Vídeos de 15 a 30 s funcionam em todas as plataformas acima, inclusive no Status do WhatsApp. O motor mantém o arquivo abaixo de 16 MB.
- No 9:16, a interface dos apps cobre o topo, a base e a lateral direita. O motor já mantém o texto na área segura e confere isso no portão 5.
- Carrossel: de 5 a 10 slides costuma bastar. Capa = gancho, último = CTA.

## arte — carrossel, post, story, status

```json
{
  "formato": "feed",
  "estilo": "escuro",
  "seed": 7,
  "saida": "conteudo/2026-10-14/carrossel",
  "pdf": false,
  "slides": [
    {"tipo": "capa", "titulo": "Como escolher um *seminovo* sem cair em golpe",
     "subtitulo": "5 checagens rápidas", "etiqueta": "GUIA", "imagem": "entrada/fotos/capa.jpg"},
    {"tipo": "texto", "titulo": "Comece pelo *laudo*", "texto": "Explicação curta.", "etiqueta": "PASSO 1"},
    {"tipo": "lista", "titulo": "Confira *na hora*", "itens": ["Item 1", "Item 2", "Item 3"]},
    {"tipo": "imagem", "imagem": "entrada/fotos/carro.jpg", "titulo": "Foto *real*", "texto": "Legenda", "cheia": false},
    {"tipo": "celular", "imagem": "fontes/capturas/site/celular.png", "titulo": "Tudo no *celular*", "texto": "..."},
    {"tipo": "navegador", "imagem": "fontes/capturas/site/desktop.png", "url": "site.com", "titulo": "..."},
    {"tipo": "numero", "numero": "+120", "rotulo": "carros vendidos", "texto": "...", "fonte_dado": "relatório 2026"},
    {"tipo": "citacao", "texto": "Depoimento REAL e autorizado", "autor": "Nome, cidade"},
    {"tipo": "cta", "titulo": "Achou o seu? *Chama no WhatsApp*", "texto": "...", "botao": "Ver estoque",
     "contato": "(11) 9xxxx-xxxx"}
  ]
}
```

- `*palavra*` destaca a palavra na cor de destaque (aceita pontuação depois: `*loja*?`).
- `marca` é opcional: o padrão é `marca/marca.json` do projeto.
- `estilo` de cada slide pode ser forçado com `"estilo": "claro"`. Por padrão, capa e CTA usam o fundo na cor da marca.
- Um post único, story ou status é só um spec com **um** slide e o formato certo.
- `seed` muda a decoração do fundo. Troque o seed para variar o visual mantendo o texto.
- Saída: `slide-01.png`, `slide-02.png`… e `contato.png` (folha de contato para revisar).

### Tipos de slide novos

```json
{"tipo": "tweet", "texto": "Comprei sem laudo.\n\nTrês meses depois: longarina *soldada*.", "nome": "opcional (padrão: marca)",
 "handle": "opcional", "verificado": false, "imagem": "opcional"}
{"tipo": "manchete", "numero": "01", "chamada": "Pintura", "titulo": "Diferença de *tom* entre as portas", "texto": "..."}
{"tipo": "comparativo", "titulo": "Mito x *verdade*",
 "esquerda": {"rotulo": "Mito", "itens": ["...", "..."]}, "direita": {"rotulo": "Verdade", "itens": ["...", "..."]}}
{"tipo": "checklist", "titulo": "Salva pra levar na *visita*", "itens": ["...", "..."], "marcados": true}
{"tipo": "grade", "titulo": "Fotos *reais*", "imagens": ["entrada/fotos/1.jpg", "entrada/fotos/2.jpg", "entrada/fotos/3.jpg"]}
{"tipo": "foto_texto", "imagem": "entrada/fotos/1.jpg", "titulo": "Chegou hoje no *pátio*", "texto": "opcional",
 "estilo_texto": "caixa", "posicao": "topo", "foco_y": 0.5}
{"tipo": "pergunta", "etiqueta": "ENQUETE", "titulo": "Qual você *levaria*?", "texto": "Vota aqui", "sticker": "enquete"}
```

- `tweet`: "print de post" (X/Threads). Avatar = logo da marca. Linha em branco separa parágrafos. Nunca coloque curtidas ou números inventados.
- `manchete`: editorial de revista, título enorme. Combine com `"decoracao": "editorial"`.
- `comparativo`: a coluna `direita` é sempre a recomendada (destaque). Em 9:16 as colunas ficam empilhadas.
- `checklist`: lista com caixas marcadas (`"marcados": false` para caixas vazias, estilo "confira você").
- `grade`: colagem de 2 a 4 fotos reais.
- `foto_texto`: foto cheia com texto nativo de app. `estilo_texto`: `caixa` (caixa branca por linha), `contorno` (texto branco com contorno) ou `sombra`. `posicao`: `topo`, `centro` ou `base` (use o `texto_cabe_em` do `fotos`).
- `foto_texto` com foto horizontal em 9:16: por padrão a foto vai **inteira** (recortada no máximo em 5:4) sobre um fundo desfocado dela mesma, para não cortar o produto. Force com `"encaixe": "inteira"` ou `"cheia"`; ajuste o recorte com `foco_x`/`foco_y` (0 a 1) e `proporcao`.
- `pergunta`: story/status de interação com espaço reservado para o sticker do app. O retorno traz em `dicas` a área onde colocar o sticker.

### Opções do carrossel

- `"decoracao"`: `auto` (formas sorteadas pelo seed), `nenhuma`, `editorial` (fio fino, nome da marca e Nº da página), `caderno` (fundo quadriculado) ou `continua` (formas atravessam a divisa entre os slides; o carrossel parece uma página só e convida a arrastar).
- `"progresso": true`: barra de progresso no rodapé no lugar do "1/7".
- O retorno traz `avisos` (texto de tela longo demais, `[PRECISA DE DADO]`) e `dicas`.

## pacote — uma ideia, vários formatos

Mesmo spec do `arte` com `formatos` no lugar de `formato`. Cada formato sai numa subpasta.

```json
{"formatos": ["feed", "story", "status", "quadrado"], "seed": 7, "saida": "conteudo/2026-10-14/pacote",
 "por_formato": {"story": {"decoracao": "nenhuma"}},
 "slides": [ ... ]}
```

## fotos — só mandando as fotos

`{"pasta": "entrada/fotos", "tratar": true}` (sem `pasta`, usa `entrada/fotos`) (ou `"arquivos": [...]`). Lê JPG, PNG, WEBP e HEIC (se `pillow-heif` estiver instalado) e corrige a rotação do celular.

Devolve, para cada foto: `nota` de 0 a 10 (nitidez, exposição, contraste, resolução), `problemas` (tremida, escura, estourada, lavada, baixa resolução, parecida com outra), `orientacao`, `texto_cabe_em` (topo/centro/base: a faixa com menos detalhe) e `cores`. Também: `capa_sugerida`, `descartar`, `fotos-contato.png` com as notas e `rascunhos.json` com specs prontos de carrossel, story/status e reel (`[ESCREVER]` onde vai o texto).

`tratar: true` salva cópias em `fontes/fotos-tratadas/` com ajuste leve de níveis, exposição e nitidez. Não muda cor nem forma do produto.

A nota é técnica: **olhe a folha de contato** para julgar conteúdo, emoção e história.
- Slides com `[PRECISA DE DADO` geram aviso: não publique assim.

## reel — vídeo com motion graphics

Implementa o `GUIA-MOTION-GRAPHICS.md`: roteiro em batidas, molas, transições por elemento (sem crossfade), câmera única por cena, trilha sintetizada no BPM em -14 LUFS, render determinístico e portões automáticos.

### Por receita (recomendado)

```json
{
  "receita": "vitrine_site",
  "seed": 3,
  "duracao": 20,
  "saida": "conteudo/2026-10-14/reel.mp4",
  "conteudo": {
    "gancho": "Seu estoque inteiro *no bolso* do cliente",
    "capturas": {"celular": "fontes/capturas/site/celular-completo.png",
                 "desktop": "fontes/capturas/site/desktop-completo.png"},
    "url": "patio-auto.tech",
    "titulo_celular": "Fotos, preço e *laudo*",
    "titulo_desktop": "Painel do *lojista*",
    "titulo_destaques": "",
    "destaques": [{"titulo": "Tempo no funileiro", "texto": "Quanto cada carro ficou parado"},
                  {"titulo": "Custo por carro", "texto": "Peças e serviços somados"}],
    "cta": {"titulo": "Quer isso na sua *loja*?", "botao": "Fale comigo", "contato": "oliveirasys.tech"}
  }
}
```

| Receita | Precisa em `conteudo` | Roteiro |
|---|---|---|
| `vitrine_site` | `capturas.celular` e/ou `capturas.desktop`, `gancho` | gancho → celular rolando → navegador rolando → cartões (drop) → CTA |
| `lancamento_app` | `problema`, `destaques` (+ `botao`, `rotulo`, `frases`) | pergunta digitada → botão → resultado em cartões (drop) → frases → CTA |
| `catalogo` | `imagens` (3+), opcional `destaque` {imagem, titulo, preco, selo} | logo → grade em cascata → destaque com preço (drop) → CTA |
| `numeros` | `numeros` [{valor, prefixo, sufixo, rotulo}] (+ `gancho`, `frases`) | gancho → contadores (drop) → frases → CTA |
| `passo_a_passo` | `passos` (2 a 5), `gancho` | gancho → passos com barra de progresso (drop) → CTA |
| `produto` | `destaque` {imagem, preco, titulo, selo} (+ `imagens`, `gancho`) | gancho → imagem com Ken Burns → destaque (drop) → CTA |
| `fotos` | `fotos` (lista de caminhos ou {imagem, titulo, texto}), opcional `gancho`, `drop_foto` | gancho → fotos com Ken Burns e legenda (drop) → CTA |
| `frase_impacto` | `gancho`, `frases` (até 3), opcional `etiqueta` | gancho → frases (drop) → CTA. Só texto: opinião, mito x verdade, status |
| `intro_logo` | só a marca | logo com mola + brilho + nome (≈5 s) |
| `auto` | o que tiver | escolhe a receita possível usada há mais tempo (lê `conteudo/historico.jsonl`) |

Números do `numeros` precisam ser **reais**. Se não houver dado, use outra receita.

### Por cenas (controle total)

```json
{"seed": 5, "bpm": 120, "cenas": [
  {"tipo": "gancho", "texto": "...", "etiqueta": "NOVO", "batidas": 6},
  {"tipo": "celular", "imagem": "...completo.png", "titulo": "...", "transicao": "inundacao"},
  {"tipo": "cartoes", "itens": [{"titulo": "...", "texto": "..."}], "drop": true},
  {"tipo": "cta", "titulo": "...", "botao": "...", "contato": "..."}
]}
```

Cenas e campos:
- `gancho`: texto, etiqueta
- `digitando`: texto (digitado), botao, rotulo
- `celular`: imagem (captura de celular; a página completa rola dentro do aparelho), titulo
- `navegador`: imagem (captura de computador; rola), url, titulo, texto
- `cartoes`: itens [{titulo, texto}] (até 4), titulo
- `contador`: numeros [{valor, prefixo, sufixo, rotulo}] (até 3), titulo
- `passos`: passos [texto] (até 5), titulo
- `imagem`: imagem (foto ou imagem gerada, com Ken Burns), titulo, texto
- `grade`: imagens (até 6), titulo
- `destaque`: imagem, titulo, preco, selo
- `frases`: frases (até 3)
- `logo`: mostrar_nome
- `cta`: titulo, botao, contato

Campos comuns de qualquer cena: `batidas`, `drop` (o momento mais importante: riser + ding na trilha), `estilo` (escuro/claro/marca), `transicao` (inundacao/empurrao/linha), `decor` (bolha/pontos/anel/faixas), `camera` [zoom_inicial, zoom_final].

### Outros campos do spec

- `formato`: `reels` (padrão), `feed`, `quadrado`, `paisagem`
- `duracao`: segundos aproximados (as batidas são ajustadas). Sem isso, usa a soma das batidas padrão.
- `bpm`: se faltar, vem do estilo da trilha (cada estilo tem seu andamento; ex.: house 120–126, phonk 130–150)
- `seed`: muda BPM, transições, fundos, decoração, câmera e a trilha (estilo em rodízio, tom, progressão, groove e melodia). **Para variar o reel do dia, mude o seed.**
- `musica`: de onde vem a trilha (ver "Trilha do reel" abaixo). Sem o campo, o motor sintetiza e escolhe o estilo em rodízio pelo seed.
- `locucao`: `{"arquivo": "conteudo/.../locucao.wav", "inicio_s": 0.4, "volume": 1.0}` soma uma voz (gravada pelo cliente ou gerada com `gemini` `voz`) e abaixa a música só enquanto a voz fala.
- `audio`: `false` para vídeo mudo (use quando o som for escolhido dentro do Instagram/TikTok na hora de postar)
- `acabamento`: `"cinema"`, `"filme"` ou `"noturno"` (cor, vinheta, grão e barras de cinema na abertura); veja `CINEMA.md`
- `quadros`: lista de números de quadro para uma **prévia rápida em PNG** (sem vídeo). Ex.: `[0, 45, 90, 150, 240, 330, 420]`
- `workers`: processos em paralelo (padrão do `config.json`)

### Trilha do reel (`musica`)

Por que mudou: a trilha antiga repetia a mesma progressão, o mesmo groove e os mesmos timbres em todo reel. Agora são 8 estilos com arranjo em seções (intro, subida, drop, segunda metade do drop com outro groove e melodia uma oitava acima, respiro e saída), melodia gerada com motivo e resposta, reverb, sidechain e efeitos que variam a cada corte.

| `musica.fonte` | O que faz | Precisa de |
|---|---|---|
| `sintetizada` (padrão) | o motor compõe no BPM do roteiro | nada |
| `lyria` | o Gemini (Lyria) compõe instrumental com prompt por timestamps das cenas; guarda em `marca/musicas/` e reaproveita | `GEMINI_API_KEY` + `pip install google-genai` (sem isso, cai na sintetizada e avisa em `trilha.aviso`) |
| `arquivo` | usa uma música pronta (licenciada ou do cliente) e alinha ao grid de batidas | `musica.arquivo` (mp3/wav); `inicio_s` opcional |

Estilos (`musica.estilo`): `house`, `funk` (célula 3-3-2), `trap`, `phonk` (bom para carro), `pop`, `acustico` (violão, bom para comida, serviço, loja), `lofi` (calmo; só quando pedido), `cinematico` (drone, cordas, tambores, braam no drop; bom para produto premium) ou `auto`.
Outros campos: `evitar` (lista dos estilos usados nos últimos reels; o `auto` pula), `tom` (ex.: `"la_menor"`, `"re_dorico"`), e para o Lyria `humor`, `extra`, `imagens` (até 10 fotos para inspirar a música), `modelo`, `variacao` (gera outra versão do mesmo prompt).

O JSON do reel devolve `trilha` (estilo, tom, progressão, groove, seções). Registre no `historico` e passe os 2 últimos estilos em `evitar` no próximo reel.

```json
{"receita": "fotos", "seed": 12, "musica": {"estilo": "cinematico", "evitar": ["phonk"]}}
{"receita": "produto", "seed": 4, "musica": {"fonte": "lyria", "estilo": "phonk", "humor": "confiante, noturno", "imagens": ["entrada/fotos/frente.jpg"]}}
```

Para ouvir antes de montar o vídeo: `trilha` gera só o áudio (`{"estilo": "funk", "seed": 3, "duracao": 15, "drop_s": 6}`).

### Portões automáticos (seção 8 do guia)

O retorno traz `portoes`:
1. sem erros; 2. determinismo (mesmo quadro, mesmo hash); 3. sem quadro vazio; 4. sem texto sobre texto;
5. texto na área segura; 6. arquivo certo (resolução, H.264, áudio, ≈ -14 LUFS, < 16 MB); 7. loop (se `"loop": true`).

Se algum falhar: **remende, não reescreva**. Ajuste só a cena citada (texto mais curto, menos itens, outra transição) e renderize de novo. Depois, sempre abra a folha de contato (`*-contato.png`) para conferir o resultado com os próprios olhos.

## capturar

`{"url": "https://site.com"}` → `fontes/capturas/<dominio>/` com `celular.png`, `celular-completo.png`, `desktop.png`, `desktop-completo.png` e `site.json` (título, descrição, cores, títulos da página, links de WhatsApp/Instagram).

## repo

`{"url": "https://github.com/usuario/repo"}` ou `{"pasta": "caminho"}` → nome, descrição, recursos do README, stack, linguagens e imagens do repositório. Repositório privado precisa de acesso configurado no git da máquina.

## imagem

`{"prompt": "...", "formato": "story", "referencias": ["entrada/referencias/estilo.jpg"]}` → PNG no tamanho exato. Para fundos, texturas, ilustrações e conceitos. Nunca para "fotografar" o produto real do cliente.

- Provedores: `gemini` (`GEMINI_API_KEY`, fallback automático para Cloudflare se sem billing), `cloudflare` (`CLOUDFLARE_ACCOUNT_ID` + `CLOUDFLARE_API_TOKEN`, `@cf/black-forest-labs/flux-1-schnell`) ou endpoint compatível com OpenAI (`IMAGEM_BASE_URL` + `IMAGEM_API_KEY`).
- `lote`: lista de prompts ou dicts (`pasta_saida` opcional) para gerar painéis em paralelo mantendo `referencias` fixas.
- `lut` / `lut_forca`: aplica color grading 3D `.cube` diretamente no resultado (`cinema_quente`, `filme_35mm`, `noturno_neon`, `editorial_luxo`, `fresh_natural`, `varejo_vibrante`, `golden_hour`, `pb_cinema`) — também aceito nos comandos `arte` e `reel`.
- `referencias`: imagens que guiam estilo, paleta ou composição. `base`: imagem a editar (ex.: trocar o fundo de uma foto **sem alterar o produto**).
- Sem chave configurada o comando avisa; o resto do motor funciona normalmente.

Bom prompt (em inglês): assunto + estilo + luz + enquadramento + paleta da marca + "no text, no logos, no people". Exemplo: `"Abstract background for a social media post, soft orange (#FF6B35) and dark navy gradient, subtle geometric shapes, clean empty space in the center for text, no text, no logos"`.

## cinema — direção cinematográfica, 8 blocos e storyboards

Consulte `squad/DIRECAO-CINEMA-IA.md`. Gera JSON + Markdown prontos em `conteudo/AAAA-MM-DD/`:
- `{"ideia": "...", "modo": "cinema_shot|storyboard_10|seedance_json|kling_sequencia", "camera": "ARRI ALEXA 35", "lente": "35mm Cinema", "iluminacao": "Golden Hour", "movimento": "Dolly In"}` (use `{"opcoes": true}` para listar todas as opções e `"somente_local": true` para estruturar offline sem chamar LLM).

## vivo — carrossel vivo (cada slide um MP4 em loop)

Regras completas, contrato do HTML e fluxo em `CARROSSEL-VIVO.md`. Resumo: cada slide é um HTML com `window.VIVO = {bpm: 120, compassos: 2, sons: [{batida: 1, som: "impacto"}]}` e `window.seek(t)` (função pura do tempo; use `squad/modelos/vivo-base.js`). O motor compõe uma trilha só para o carrossel, corta um trecho por slide, renderiza 1080×1350 a 30 fps e roda os portões (textos, loop de imagem, sem acerto nos últimos 0,8 s, determinismo, som, arquivo).

```json
{"formato": "feed", "bpm": 120, "seed": 4, "cor_destaque": "#F5C518", "musica": {"estilo": "house"},
 "slides": [{"html": "conteudo/AAAA-MM-DD/vivo/slide1.html"}, {"html": "conteudo/AAAA-MM-DD/vivo/slide2.html"}],
 "saida": "conteudo/AAAA-MM-DD/vivo", "somente_previa": false}
```
Com `"somente_previa": true` gera só capas, folhas por batida e portões (rápido, para revisar antes do vídeo).

## copy — linter de texto de IA (PT-BR)

`{"arquivos": ["conteudo/.../carrossel.json", "conteudo/.../legendas.md"], "texto": "linha avulsa"}` → nota 0–5 por arquivo (5 = limpo) e cada achado: vocabulário de IA ("incrível", "jornada", "imperdível"), construções ("não é só X, é Y"), travessões em série, regra de três de qualidades e prova suspeita ("mais de 500 clientes", "nota 4,9"). Catálogo do `super-copy` (pipeline-de-sites, Felipe Borges, MIT) em `ferramentas/`. Em HTML que desenha o texto por JavaScript (reel premium, carrossel vivo), rode no storyboard e na legenda.

## ritmo — movimento medido

`{"video": "conteudo/.../reel.mp4", "bpm": 100}` → cortes a até 2 quadros da batida (meta ≥ 70%), quase-parada (25–60%), amplitude rajada × calma (≥ 3), picos e maior trecho sem nada novo (≤ 4 s). Metas são hipóteses de qualidade (perícia de showreel), não regra de algoritmo.

## miniatura — teste de leitura

`{"slides": ["...slide-01.png", "...slide-02.png"], "vizinhos": ["capas antigas do perfil"]}` → folha com a capa a 128 px no meio da grade do perfil e cada slide a 390 px como no feed.

## gemini — música, voz, vídeo de fundo e 2ª opinião

Usa o SDK `google-genai` e a `GEMINI_API_KEY` do `.env`. Campo `acao`:

| `acao` | Para quê | Campos | Modelo padrão |
|---|---|---|---|
| `musica` | trilha instrumental (Lyria), salva em `marca/musicas/` | `estilo`, `bpm`, `duracao`, `drop_s`, `cenas`, `humor`, `imagens`, `prompt` | `lyria-3-clip-preview` (30 s); `lyria-3.5` para música longa |
| `biblioteca` | lista as músicas já geradas, das menos usadas para as mais usadas | `pasta` | — |
| `voz` | locução em PT-BR para o reel ou status | `texto`, `estilo`, `voz` (Kore, Puck…), `saida` | `gemini-3.8-flash-tts` |
| `video` | **fundo/ambiente** 9:16 para reel (nunca o produto; aceita `start_frame` opcional para animar a partir de uma imagem) | `prompt`, `start_frame`, `negativo`, `resolucao`, `saida` | `veo-3.1-lite-generate-preview` (pago) |
| `analisar` | 2ª opinião com nota por tela (`modo: "critica"`) ou decupagem de reel de referência (`modo: "decupar"`) | `arquivos` (PNG/MP4), `texto`, `saida` | `gemini-3.5-flash-lite` |

Troque o modelo no spec (`modelo`) ou no `.env` (`GEMINI_MODELO_MUSICA`, `GEMINI_MODELO_VOZ`, `GEMINI_MODELO_VIDEO`, `GEMINI_MODELO_TEXTO`). Tudo do Gemini é rascunho ou 2ª opinião: a nota final e a aprovação continuam com o crítico do Claude. Áudio e vídeo gerados levam marca d'água SynthID.

## historico

- Listar: `{}` ou `{"ultimos": 14}`
- Registrar: `{"registrar": {"formato": "reel", "receita": "vitrine_site", "pilar": "prova", "tema": "...", "plataformas": ["instagram", "tiktok", "whatsapp"], "arquivos": ["..."], "arquivos_usados": ["entrada/fotos/1.jpg"]}}` (`arquivos_usados` faz o `estado` saber quais fotos ainda são novas)

## Legendas por plataforma (o motor não escreve legendas; isso é do redator)

| Plataforma | Legenda |
|---|---|
| Instagram | gancho na 1ª linha, desenvolvimento curto, 1 CTA, de 3 a 5 hashtags relevantes no fim |
| Facebook | pode ser um pouco mais longa e com link direto; hashtags opcionais |
| TikTok | curta (1 ou 2 linhas), tom mais falado, de 3 a 5 hashtags |
| YouTube Shorts | título curto com a palavra-chave + 1 linha de descrição |
| Status do WhatsApp | 1 frase + link ou "me chama aqui" |
| LinkedIn | tom profissional, foco em resultado e aprendizado, link nos comentários ou no texto |
