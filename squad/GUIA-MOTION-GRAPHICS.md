# Guia genérico de motion graphics por código

Versão 1 — 12/10/2026

Guia para criar vídeos curtos (Reels, Stories, Status, anúncios) para **qualquer projeto ou cliente**, desenhados 100% por código. É a versão sem marca do método usado no vídeo de delivery da Lanches da Lê (ver `COMO-FIZEMOS-O-MOTION.md`).

Fluxo em uma linha: **ficha do projeto → briefing em batidas → script `draw(f)` → render → portões automáticos → revisão → entrega.**

---

## 1. Como pedir um vídeo ao Claude

Cole este pedido e preencha os colchetes:

```text
Crie um motion graphic para [projeto/cliente] seguindo o GUIA-MOTION-GRAPHICS.md.
Objetivo: [vender X / divulgar Y / lançar Z].
Formato: [1080x1920 | 1080x1080 | 1080x1350 | 1920x1080], [30|60] fps, [duração] s.
Assets do repositório: [caminho do logo], [caminho das fotos].
Cores e fontes: [hex] / [fonte] (ou "tirar do CSS do projeto").
Fatos reais: [preço, contato, horário, endereço] — fonte: [arquivo].
Regra de assets: [nada de fora | pode usar bibliotecas | pode usar 3D].
Entregue o MP4 e o script em [pasta].
```

Se faltar algo, o padrão é: 1080×1920, 30 fps, 20–25 s, cores e fontes do próprio projeto, nada baixado.

---

## 2. Ficha do projeto (antes de qualquer desenho)

Uma tabela com tudo que aparece na tela e de onde veio. Nada entra no vídeo sem estar aqui.

| Item | Valor | Fonte | Real ou fictício |
|---|---|---|---|
| Nome / marca | | | real |
| Logo | caminho | repositório | real |
| Paleta | hex... | CSS do projeto | real |
| Fontes | | | real |
| Produto em destaque | | | real |
| Preço | | arquivo de preços | real |
| Contato / site / CTA | | | real |
| Nº de pedido, endereço, nome de cliente | | — | **fictício** (marcar) |

Regra: dado que não existe na ficha é **fictício e marcado como tal**, ou não entra.

---

## 3. Briefing em batidas

O briefing é o que deixa o vídeo "dirigido". Preencher inteiro antes de codar.

```text
<conceito>
Uma frase: ...
Movimento-assinatura (o "jeito" do vídeo): ...
</conceito>

<estilo>
Paleta: ...   Fontes: título ..., texto ...
Proibido: crossfade, blur-in, câmera que volta, pausa > 1 s, [outros]
</estilo>

<tempo>
BPM: ...   (120 BPM = 1 batida por 0,5 s; facilita a conta)
Duração em batidas: ...   Drop na batida: ...   Respiro: batida anterior ao drop
</tempo>

<roteiro>
Batidas 0–x:  cena ... | transição para a próxima: [objeto A vira objeto B]
Batidas x–y:  ...
Drop:         o momento mais importante do vídeo
Final:        logo + CTA + contato
</roteiro>
```

### Conta rápida de duração

| BPM | 1 batida | 15 s | 20 s | 25 s | 30 s |
|---|---|---|---|---|---|
| 100 | 0,60 s | 25 | 33 | 42 | 50 batidas |
| 120 | 0,50 s | 30 | 40 | 50 | 60 batidas |
| 128 | 0,469 s | 32 | 43 | 53 | 64 batidas |

---

## 4. Receitas de roteiro

Estruturas prontas. Ajustar as batidas à duração.

### 4.1 Produto / delivery / pedido (20–25 s)
Gancho (pergunta ou dor) → app/pedido → **drop: confirmação** → preparo ou produto em destaque → entrega/uso → resultado feliz → CTA.

### 4.2 Lançamento de app ou SaaS (15–20 s)
Problema digitado num campo → botão vira processamento → **drop: resultado em cartões** → um cartão escolhido "voa" para o lugar → benefício em 2 frases palavra por palavra → logo.

### 4.3 Vitrine / catálogo / estoque (15–20 s)
Logo → grade de itens entra em cascata → câmera passeia → **drop: item destaque** com preço e selo → 2–3 itens rápidos → CTA com contato.

### 4.4 Números e prova social (10–15 s)
Contadores subindo (clientes, avaliações, anos) com mola → **drop: o maior número** → estrelas/depoimento curto → logo.

### 4.5 Intro de logo (4–6 s)
Peças entram de vários lados → se encaixam com mola → brilho passa por cima → nome letra por letra. Bom para abrir qualquer outro vídeo.

### 4.6 Explicativo / passo a passo (20–30 s)
Título → passo 1, 2, 3 (cada um nasce do anterior) → barra de progresso no topo → resumo → CTA.

---

## 5. Pipeline técnico

### 5.1 Ferramentas

| Nível | Ferramentas | Uso |
|---|---|---|
| Base (padrão) | Python 3, Pillow, numpy, ffmpeg | 2D e 2,5D, tudo por código |
| 3D leve | + HTML com Three.js, Playwright (Chromium headless) | logos 3D, produtos girando, materiais |
| 3D pesado | + Blender em Python (`bpy`) | peças hero com luz e reflexo reais |

Tudo roda no ambiente de nuvem do Claude; nada precisa ser instalado no computador do usuário. Usar 3D depende da regra de assets do pedido.

### 5.2 Estrutura do script

```
video.py
├── CONFIG        W, H, FPS, BPM, SEED, cores, fontes, caminhos
├── FICHA         textos, preços, contatos (seção 2)
├── utilidades    Canvas 2× (antialias), easings, spring(), prog(), b(n)
├── sprites       init_sprites(): tudo que não muda entre quadros
├── câmera        CAMERA = [(t, zoom, x, y), ...] → camera_at(t)
├── cenas         scene_xxx(img, t_local)  — uma função por cena
├── SCENES        [(nome, início, fim, usa_blur), ...]
├── draw(f)       monta o quadro f (determinístico)
├── áudio         synth_audio() → WAV, eventos por batida, -14 LUFS
├── render        Pool → bytes rgb24 → stdin do ffmpeg → MP4
└── checar        portões automáticos (seção 7)
```

### 5.3 Esqueleto

```python
import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw

W, H, FPS = 1080, 1920, 30
BPM = 120
BEAT = 60 / BPM
SEED = 42
SS = 2                                   # supersampling (antialias)

def b(n): return n * BEAT                # batida -> segundos

# --- easings e molas ---------------------------------------------------
def clamp(x, a=0.0, c=1.0): return max(a, min(c, x))
def prog(t, a, c): return clamp((t - a) / (c - a))
def e_out(p): return 1 - (1 - p) ** 3
def e_io(p): return 4*p**3 if p < .5 else 1 - (-2*p + 2)**3 / 2

def spring(t, freq=2.2, damping=0.45):
    if t <= 0: return 0.0
    w = 2 * math.pi * freq
    wd = w * math.sqrt(1 - damping**2)
    return 1 - math.exp(-damping*w*t) * (math.cos(wd*t) + damping*w/wd*math.sin(wd*t))

# --- câmera única (zoom em log) ---------------------------------------
CAMERA = [(b(0), 1.0, 0, 0), (b(8), 1.3, 0, -200), (b(16), 1.0, 0, 0)]

def camera_at(t):
    if t <= CAMERA[0][0]: return CAMERA[0][1:]
    for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(CAMERA, CAMERA[1:]):
        if t <= t1:
            p = e_io(prog(t, t0, t1))
            z = math.exp(math.log(z0) + (math.log(z1) - math.log(z0)) * p)
            return z, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    return CAMERA[-1][1:]

# --- cenas --------------------------------------------------------------
def scene_intro(img, t, rng): ...
def scene_main(img, t, rng): ...
def scene_outro(img, t, rng): ...

SCENES = [  # nome, início, fim, função, motion blur?
    ("intro", b(0),  b(6),  scene_intro, False),
    ("main",  b(6),  b(44), scene_main,  True),
    ("outro", b(44), b(50), scene_outro, False),
]
DUR = SCENES[-1][2]

# --- quadro determinístico -------------------------------------------
def draw_at(t):
    rng = random.Random(SEED * 100003 + round(t * FPS * 1000))
    img = Image.new("RGB", (W*SS, H*SS), (12, 10, 8))
    for name, a, c, fn, _ in SCENES:
        if a <= t < c:
            fn(img, t - a, rng)
    # aplicar camera_at(t) aqui (recorte + escala do "mundo")
    return img.resize((W, H), Image.LANCZOS)

def draw(f, n_blur=6, shutter=0.5):
    t = f / FPS
    blur = any(a <= t < c and bl for _, a, c, _, bl in SCENES)
    if not blur:
        return draw_at(t)
    acc = sum(np.asarray(draw_at((f + shutter*(i/n_blur - .5)) / FPS), np.float32)
              for i in range(n_blur))
    return Image.fromarray((acc / n_blur).astype(np.uint8))
```

Regras do `draw(f)`:

- proibido `time.time()`, `random` sem semente e qualquer estado guardado entre quadros;
- partículas por fórmula fechada a partir de `t` (posição = início + velocidade·t + gravidade·t²/2);
- sprites fixos desenhados uma vez só em `init_sprites()`.

### 5.4 Render e encode

```bash
# quadros soltos para conferir
ONLY=0,120,240,480 python3 video.py

# vídeo completo
python3 video.py saida.mp4
```

Dentro do script, o ffmpeg recebe os quadros por stdin:

```
ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i audio.wav \
  -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p \
  -c:a aac -b:a 160k -movflags +faststart -shortest saida.mp4
```

### 5.5 Áudio sintetizado

- Trilha no BPM do briefing: bumbo, caixa, chimbal, baixo, acordes, melodia curta.
- Batida antes do drop só com chimbal (respiro); drop com bumbo cheio.
- Efeitos com o **pico** alinhado à batida: whoosh (transição), pop (toque, entrada), ding (confirmação), riser (antes do drop).
- Normalizar: `ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1:LRA=11 audio.wav`

---

## 6. Biblioteca de movimentos

### 6.1 Transições (no lugar do crossfade)

| Nome | Como fazer |
|---|---|
| Elemento compartilhado | o objeto final da cena A vira o objeto inicial da cena B (logo → ícone, check → próxima tela) |
| Inundação de cor | círculo cresce a partir de um objeto até cobrir a tela, levando a cena B dentro dele; depois encolhe em outro objeto |
| Botão que vira página | pílula cresce mantendo os cantos arredondados até ocupar a tela |
| Empurrão | cena B entra empurrando a A para fora, mesma direção e velocidade |
| Máscara de linha | conteúdo novo revelado por uma linha que varre a tela |

### 6.2 Entradas

| Nome | Como fazer |
|---|---|
| Texto da máscara | palavra/letra sobe de dentro de uma janela de recorte, 0,04–0,06 s de atraso |
| Pop com mola | escala 0 → 1 com `spring(freq 3, damping 0.4)` |
| Cascata | itens entram em sequência, atraso fixo, mesma mola |
| Desenho de traço | linha/check desenhado progressivamente pelo comprimento |
| Contador | número sobe com `e_out`, assenta com mola curta |

### 6.3 Parâmetros de mola

| Sensação | `freq` | `damping` |
|---|---|---|
| Quique divertido (logo, selo) | 1,8–3,0 | 0,30–0,40 |
| Assenta firme (check, ícones) | 2,4 | 0,50 |
| Entrada seca (cartões, textos) | 2,2 | 0,70 |

### 6.4 Câmera

- Um movimento por cena, sempre com `e_io` e zoom em escala log.
- Empurrar devagar até o ponto de ação; puxar para revelar no drop.
- Não inverter direção logo em seguida; não fazer zoom-in e zoom-out colados.

---

## 7. Formatos e áreas seguras

| Formato | Tamanho | Uso |
|---|---|---|
| 9:16 | 1080×1920 | Reels, Stories, Status, TikTok, Shorts |
| 4:5 | 1080×1350 | feed do Instagram |
| 1:1 | 1080×1080 | feed, anúncios |
| 16:9 | 1920×1080 | YouTube, site |

- 30 fps é suficiente para a maioria; 60 fps para movimentos muito rápidos (dobra o tempo de render).
- No 9:16, a interface do app cobre o topo e principalmente a parte de baixo. Texto importante e CTA na faixa central. Conferir as medidas atuais da plataforma em cada projeto e desenhar uma camada de debug `SAFE=1`.

---

## 8. Conferência (portões automáticos)

Rodar antes de qualquer pessoa assistir. Todos precisam passar.

| # | Portão | Verificação |
|---|---|---|
| 1 | Sem erros | render completo sem exceção |
| 2 | Determinismo | 5 quadros aleatórios renderizados 2× com hash igual |
| 3 | Sem quadro vazio | nenhum quadro quase todo preto fora dos fades |
| 4 | Sem texto sobre texto | caixas de texto registradas por quadro, sem sobreposição |
| 5 | Área segura | textos importantes dentro das margens |
| 6 | Arquivo certo | `ffprobe`: resolução, fps, duração, codec, áudio, ≈ -14 LUFS |
| 7 | Loop (se houver) | primeiro e último quadro idênticos |

Depois: folha de contato e revisão quadro a quadro de cada transição e do drop.

```
ffmpeg -i saida.mp4 -vf "select='not(mod(n\,60))',scale=270:480,tile=6x2" -frames:v 1 contato.png
```

Correção: **remendar, não reescrever**. Corrigir só a função da cena e re-renderizar só os quadros afetados com `ONLY=`.

---

## 9. Bugs comuns (já vistos)

| Sintoma | Causa | Correção |
|---|---|---|
| Erro ao colar sprite | sprite inteiro fora da tela | pular sprites fora do quadro antes do `alpha_composite` |
| Peça "flutuando" | caixa do arco/forma calculada errada | recalcular a base para encostar na peça de baixo |
| Objeto some no lugar errado | escala em direção à origem errada | escalar em direção ao centro do destino |
| Foto com fundo quadrado | imagem sem transparência | usar PNG com alpha ou não usar a foto |
| Conteúdo vazando de uma tela/celular | desenhado direto no quadro | desenhar em camada separada e recortar com máscara |
| Movimento "tremido" | estado acumulado entre quadros | recalcular tudo a partir de `t` |
| Áudio estourado | soma de efeitos sem limite | normalizar e limitar pico a -1 dBFS |

---

## 10. Checklist de entrega

- [ ] Ficha do projeto preenchida, fictícios marcados
- [ ] Briefing em batidas com drop e transições definidas
- [ ] Nenhum crossfade (exceto fade final de poucos quadros)
- [ ] Portões 1–7 passando
- [ ] Revisão quadro a quadro das transições e do drop
- [ ] Áudio em -14 LUFS, pico ≤ -1 dBFS
- [ ] MP4 com `+faststart`, tamanho razoável para WhatsApp (idealmente < 16 MB)
- [ ] Script e MP4 salvos em `docs/marketing/` do projeto
- [ ] Arquivo "como fizemos" do vídeo, com roteiro e onde mexer

---

## 11. Adaptar para outro projeto

O que trocar, em ordem:

1. **Ficha:** logo, fotos, paleta, fontes, textos, preços, contato.
2. **Receita de roteiro** (seção 4) mais próxima do objetivo.
3. **Sprites** específicos do ramo (ex.: sacola → caixa, moto → carro, hambúrguer → produto).
4. **BPM e duração** conforme o canal.

A estrutura do script (seção 5.2), a câmera, as molas, as transições e os portões continuam iguais em todos os projetos.

---

## Referências

Técnicas inspiradas nos vídeos e prompts da coleção [awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) (todos pertencem aos seus criadores), principalmente: roteiro em batidas e transições por elemento compartilhado (@ultimaxbt), renderização determinística com portões automáticos (@0xKarmi), verificação quadro a quadro com correção por remendo (@fleyta88), intro de logo 3D (@juancarlos17626) e geradores em Blender Python com ficha de fatos (@alexalbert__).
