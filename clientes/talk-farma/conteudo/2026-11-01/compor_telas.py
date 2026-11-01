"""Monta o 'palco' de cada cena: tela real do Talk Farma recortada no recurso, com foco (marcador)
sobre o fundo da marca. Saida: telas/<v|h>-<nome>.png (v = 1080x1920 celular, h = 1920x1080 computador)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__))
CAP = os.path.join(AQUI, '..', '..', 'fontes', 'capturas', 'app')
OUT = os.path.join(AQUI, 'telas')
BOX = json.load(open(os.path.join(CAP, 'boxes.json')))
FUNDO, FUNDO2, VERDE, FOCO = (14, 26, 22), (16, 58, 44), (11, 122, 85), (52, 211, 153)
FMT = {  # canvas, regiao da tela (x0,y0,x1,y1), largura min/max do recorte em px da captura
    'v': ((1080, 1920), (60, 120, 1020, 1130), 0.80, 1.0),
    'h': ((1920, 1080), (80, 80, 1090, 1000), 0.42, 0.70)}

def fundo(W, H, lado):
    im = Image.new('RGB', (W, H), FUNDO)
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    cx, cy, r = (W * 0.2 if lado < 0 else W * 0.8), H * 0.3, max(W, H) * 0.55
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(max(W, H) * 0.18))
    im.paste(Image.new('RGB', (W, H), FUNDO2), (0, 0), g.point(lambda v: int(v * 0.9)))
    return im

def uniao(bs):
    bs = [b for b in bs if b]
    x0 = min(b[0] for b in bs); y0 = min(b[1] for b in bs)
    return [x0, y0, max(b[0] + b[2] for b in bs) - x0, max(b[1] + b[3] for b in bs) - y0]

def recorte(img, foco, asp, wmin, wmax, centro=None):
    W, H = img.size
    fx, fy, fw, fh = foco
    w = max(fw * 1.15, wmin * W, fh * 1.15 * asp); w = min(w, wmax * W, W)
    h = w / asp
    if h > H: h = H; w = h * asp
    cx, cy = centro or (fx + fw / 2, fy + fh / 2)
    x0 = min(max(0, cx - w / 2), W - w); y0 = min(max(0, cy - h / 2), H - h)
    return [int(x0), int(y0), int(x0 + w), int(y0 + h)]

def palco(fmt, shot, foco=None, nome=None, lado=1, borrar=(), cobrir=(), centro=None, sem_dim=False, crop=None, wmin=None, pre=None, coluna=False):
    (W, H), (rx0, ry0, rx1, ry1), wmn, wmx = FMT[fmt]
    pre = pre or ('m' if fmt == 'v' else 'd')
    img = Image.open(os.path.join(CAP, f'{pre}-{shot}.png')).convert('RGB')
    bx = BOX.get(f'{pre}-{shot}', {})
    fb = uniao([bx[k] if isinstance(k, str) else k for k in foco]) if foco else None
    if fb and coluna:  # lista: foco na coluna inteira (celular = tela toda; computador = coluna da esquerda)
        fb = [0, fb[1] - 6, img.width if pre == 'm' else 848, fb[3] + 12]
    for b in borrar:
        b = bx.get(b, b) if isinstance(b, str) else b
        reg = img.crop((b[0], b[1], b[0] + b[2], b[1] + b[3])).filter(ImageFilter.GaussianBlur(30))
        img.paste(reg, (b[0], b[1]))
    for b in cobrir:
        ImageDraw.Draw(img).rectangle((b[0], b[1], b[0] + b[2], b[1] + b[3]), fill=(255, 255, 255))
    asp = (rx1 - rx0) / (ry1 - ry0)
    if crop is None:
        crop = recorte(img, fb or [0, 0, img.width, img.height], asp, wmin or wmn, wmx, centro)
    tela = img.crop(crop)
    esc = min((rx1 - rx0) / tela.width, (ry1 - ry0) / tela.height)
    tela = tela.resize((int(tela.width * esc), int(tela.height * esc)), Image.LANCZOS).convert('RGBA')
    tw, th = tela.size
    if fb and not sem_dim:  # foco: escurece o resto e contorna o recurso
        p = 14
        f = [(fb[0] - crop[0]) * esc - p, (fb[1] - crop[1]) * esc - p, (fb[0] + fb[2] - crop[0]) * esc + p, (fb[1] + fb[3] - crop[1]) * esc + p]
        dim = Image.new('RGBA', (tw, th), (6, 16, 12, 120)); m = Image.new('L', (tw, th), 255)
        ImageDraw.Draw(m).rounded_rectangle(f, 22, fill=0)
        dim.putalpha(m.point(lambda v: int(v * 120 / 255)))
        tela.alpha_composite(dim)
        glow = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle(f, 22, outline=FOCO + (255,), width=16)
        tela.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
        ImageDraw.Draw(tela).rounded_rectangle(f, 22, outline=FOCO + (255,), width=7)
    raio = 34
    m = Image.new('L', (tw, th), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tw - 1, th - 1), raio, fill=255)
    tela.putalpha(m)
    cv = fundo(W, H, lado).convert('RGBA')
    x = rx0 + ((rx1 - rx0) - tw) // 2; y = ry0 + ((ry1 - ry0) - th) // 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x + 6, y + 22, x + tw + 6, y + th + 22), raio, fill=(0, 0, 0, 150))
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    ImageDraw.Draw(cv).rounded_rectangle((x - 3, y - 3, x + tw + 2, y + th + 2), raio + 3, fill=(255, 255, 255, 40))
    cv.alpha_composite(tela, (x, y))
    rodape(cv, fmt)
    os.makedirs(OUT, exist_ok=True)
    cv.convert('RGB').save(os.path.join(OUT, f'{fmt}-{nome or shot}.png'))

def rodape(cv, fmt):
    if fmt != 'v':
        return
    from PIL import ImageFont
    logo = Image.open(os.path.join(AQUI, '..', '..', 'marca', 'logo.png')).convert('RGBA').resize((76, 76), Image.LANCZOS)
    f = ImageFont.truetype(os.path.join(AQUI, '..', '..', '..', '..', 'squad', 'fontes', 'Poppins-Bold.ttf'), 44)
    d = ImageDraw.Draw(cv)
    tw = d.textlength('Talk Farma', font=f)
    x = int((cv.width - 76 - 22 - tw) / 2); y = 1640
    cv.alpha_composite(logo, (x, y)); d.text((x + 98, y + 10), 'Talk Farma', font=f, fill=(244, 247, 246, 235))

def dupla(fmt, nome, lado=1):
    """Celular e computador lado a lado."""
    (W, H), (rx0, ry0, rx1, ry1), _, _ = FMT[fmt]
    cv = fundo(W, H, lado).convert('RGBA')
    d = Image.open(os.path.join(CAP, 'd-inbox.png')).convert('RGBA')
    m = Image.open(os.path.join(CAP, 'm-ana.png')).convert('RGBA')
    def card(im, w, raio):
        im = im.resize((int(w), int(im.height * w / im.width)), Image.LANCZOS)
        mk = Image.new('L', im.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, im.width - 1, im.height - 1), raio, fill=255)
        im.putalpha(mk); return im
    def colar(im, x, y, raio):
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x + 6, y + 20, x + im.width + 6, y + im.height + 20), raio, fill=(0, 0, 0, 160))
        cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
        ImageDraw.Draw(cv).rounded_rectangle((x - 8, y - 8, x + im.width + 7, y + im.height + 7), raio + 8, fill=(8, 14, 12, 255))
        cv.alpha_composite(im, (int(x), int(y)))
    rw, rh = rx1 - rx0, ry1 - ry0
    if fmt == 'v':
        dc = card(d, rw * 0.98, 20); colar(dc, rx0 + rw * 0.01, ry0 + 10, 20)
        mc = card(m, rw * 0.40, 36); colar(mc, rx1 - mc.width - 10, ry1 - mc.height + 60, 36)
    else:
        dc = card(d, rw * 0.86, 18); colar(dc, rx0, ry0 + rh * 0.12, 18)
        mc = card(m, rh * 0.86 * 390 / 844, 30); colar(mc, rx1 - mc.width, ry0 + rh * 0.07, 30)
    rodape(cv, fmt)
    cv.convert('RGB').save(os.path.join(OUT, f'{fmt}-{nome}.png'))

def manual(fmt, shot, key):
    return BOX.get(f"{'m' if fmt == 'v' else 'd'}-{shot}", {}).get(key)

for f in ('v', 'h'):
    L = 1 if f == 'v' else -1
    # ---- telas usadas pelos videos
    palco(f, 'inbox', ['lista'], 'inbox-lista', coluna=True)
    palco(f, 'inbox', ['filas'], 'inbox-filas')
    palco(f, 'filtro', ['sel', 'lista'], 'filtro', coluna=True)
    palco(f, 'busca', ['busca', 'res'], 'busca')
    palco(f, 'ana', ['sug'], 'ana-sug')
    palco(f, 'ana', ['clip'], 'ana-anexo')
    cb = manual(f, 'barra', 'campo')
    pop = [cb[0], cb[1] - (cb[3] * 3.3 if f == 'v' else cb[3] * 4.6), cb[2], cb[3] * (3.3 if f == 'v' else 4.6)] if f == 'v' else [cb[0], cb[1] - 470, cb[2], 470]
    palco(f, 'barra', [pop, 'campo'], 'barra')
    ia = manual(f, 'lucas', 'ia')
    palco(f, 'lucas', [[ia[0], int(ia[1] + ia[3] * 0.66), ia[2], int(ia[3] * 0.34)]], 'lucas')
    palco(f, 'finalizados', ['lista', 'chip'], 'finalizados', coluna=True)
    palco(f, 'receita', ['alerta'], 'receita-alerta')
    palco(f, 'receita-meio', ['meds', 'dados'], 'receita-dados')
    palco(f, 'receita', ['conf'], 'receita-conf')
    palco(f, 'receita-ok', ['botoes'], 'receita-validar')
    palco(f, 'receita-ok', ['check'], 'receita-check')
    palco(f, 'receita-meio', ['meds'], 'receita-meds')
    palco(f, 'painel', ['tabs'], 'painel-tabs')
    k1 = manual(f, 'painel', 'kpi1')
    seg = [[0, k1[1] + k1[3] + 24, 1170, 700]] if f == 'v' else []  # 2a linha de cards borrada no celular ('tempo medio' quebra a linha)
    palco(f, 'painel', ['kpi1'], 'painel-kpi1', borrar=seg)
    if f == 'v':  # no celular o card quebra 'tempo medio' em duas linhas: usa a captura do computador
        palco(f, 'painel', [[1612, 365, 1092, 264]], 'painel-kpi2', pre='d', wmin=0.40)
    else:
        palco(f, 'painel', ['kpi2'], 'painel-kpi2')
    palco(f, 'painel', ['kpi1'] if f == 'v' else ['kpi1', 'kpi2'], 'painel-kpis', borrar=seg)
    palco(f, 'cred', ['cred'], 'painel-cred')
    palco(f, 'grafico', ['graf'], 'grafico')
    palco(f, 'equipe-painel', [[60, 1573, 1930, 688]], 'equipe-painel', pre='t', crop=[40, 1540, 2010, 2290] if f == 'v' else [40, 1300, 2010, 2500])
    palco(f, 'contatos', ['lista'], 'contatos')
    palco(f, 'equipe', ['lista', 'papeis'] if f == 'v' else ['lista'], 'equipe')
    palco(f, 'modos', ['modos'], 'modos')
    palco(f, 'horario', ['hor'], 'horario')
    palco(f, 'mensagens', ['boas'], 'boas-vindas')
    if f == 'v':
        palco(f, 'mensagens-m', ['msgs'], 'mensagens')
    elif False:
        mb = BOX['d-mensagens']['msgs']
        palco(f, 'mensagens', [[mb[0], mb[1], 1240, mb[3]]], 'mensagens', pre='d', crop=[mb[0] - 14, mb[1] - 40, mb[0] + 1306, mb[1] + mb[3] + 60])
    else:
        palco(f, 'mensagens', ['msgs'], 'mensagens')
    # receita chegando pela conversa
    if f == 'v':
        palco(f, 'jose', [[813, 461, 926, 90], [816, 715, 429, 589]], 'jose-foto', pre='d', crop=[770, 420, 1770, 1470])
    else:
        palco(f, 'jose', [[813, 461, 926, 90], [816, 715, 429, 589]], 'jose-foto')
    # transferir (dialogo capturado no computador)
    if f == 'v':
        t = BOX['d-transferir']['dlg']; cx, cy = t[0] + t[2] / 2, t[1] + t[3] / 2
        palco(f, 'transferir', ['dlg'], 'transferir', pre='d', crop=[int(cx - 560), int(cy - 600), int(cx + 560), int(cy + 600)])
    else:
        palco(f, 'transferir', ['dlg'], 'transferir', wmin=0.55)
    # QR: codigo de demonstracao borrado
    qr = [1344, 512, 512, 506]
    fora_qr = [[0, 0, 1150, 1800], [2050, 0, 1150, 1800], [1150, 0, 900, 360], [1150, 1442, 900, 358]]
    if f == 'v':
        palco(f, 'qr', None, 'qr', pre='d', borrar=[qr] + fora_qr, crop=[1100, 340, 2100, 1460])
    else:
        palco(f, 'qr', None, 'qr', borrar=[qr] + fora_qr, crop=[1000, 280, 2200, 1340])
    # adicionar numero: valores da demonstracao borrados (preco oficial ainda nao definido)
    pre = 'm' if f == 'v' else 'd'
    bxa = BOX[f'{pre}-add']; c = bxa['custo']
    rowh = 200 if f == 'v' else 130
    bl = [c[0], c[1] + int(c[3] * 0.42), c[2], int(c[3] * 0.58)]
    bt = [int(c[0] + c[2] * 0.28), c[1] + c[3] + 12, int(c[2] * 0.74), rowh]
    fora = [[0, 0, 1150, 1800], [2050, 0, 1150, 1800]] if f == 'h' else [[0, 0, 1170, max(0, c[1] - 420)]]
    palco(f, 'add', ['custo'], 'add-numero', borrar=[bl, bt] + fora, centro=(c[0] + c[2] / 2, c[1] + c[3] * 0.55))
    e = manual(f, 'numeros2', 'entregas')
    palco(f, 'numeros2', ['entregas'], 'numero-modo', borrar=[[e[0], int(e[1] + e[3] * 0.205), int(e[2] * 0.55), int(e[3] * 0.10)], [int(e[0] + e[2] * 0.55), int(e[1] + e[3] * 0.50), int(e[2] * 0.43), int(e[3] * 0.17)]] + ([[0, e[1] + e[3] + 8, 3200, 900], [0, 0, e[0] - 10, 1800]] if f == 'h' else []))
    if f == 'v':  # mensalidade de cada numero (valor da demonstracao) borrada
        bn = [[560, 1569 + 72, 520, 76], [48, 2052 + 122, 640, 96]]
    else:
        bn = [[1500, 668 + 48, 330, 50], [2350, 668 + 48, 360, 50], [1024, 985, 1700, 600], [1880, 485 + 80, 520, 64]]
    palco(f, 'numeros', ['add', 'cards'], 'numeros', borrar=bn)
    dupla(f, 'celular-computador', L)
    palco(f, 'escuro', None, 'escuro')
print('ok')
