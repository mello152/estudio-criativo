/* vivo-foto.js — slide de FOTO REAL para carrossel vivo (1080x1350, 120 BPM, 3 compassos = 6 s).
 * Primeiro usado no carrossel vivo do Fastback (2026-10-16). Requer vivo-base.js e as fontes Poppins na pasta.
 * Uso: <script>window.FOTOS={...}</script><script src="vivo-base.js"></script><script src="vivo-foto.js"></script>
 *      <script>slide({foto, kf:[[t,cx,cy,zoom]...], soco:{t,volta,cx,cy}, mk:[{p:[x,y],l,dx,dy,lado,b}], texto, sons, extra:{html,seek}})</script>
 * Dá: câmera por quadros-chave, soco de câmera (antecipa/rajada/assenta), placas desfocadas que seguem a câmera,
 * marcadores que carimbam na batida e respeitam margem/contador, traço de luz de transição (fora da tela em t=0 e t=6),
 * carimbo(t, tBatida) com auge no quadro da batida, etiquetas presas acima de TETO_TEXTO (não cobrem o título),
 * rodapé "arrasta pro lado →" (rodape:false no último), grão em loop exato. */
const W = 1080, H = 1350, VH = 1000, B = 0.5, DUR = 6.0;
const AMARELO = '#F5C518';
const TETO_TEXTO = window.TETO_TEXTO || 810;   // topo do bloco de título mais alto (3 linhas de 100 px)
// window.FOTOS = {nome: {src, w, h, placas: [[x, y, w, h], ...]}} — defina ANTES de incluir este arquivo
const FOTOS = window.FOTOS || {};

// câmera por quadros-chave: [t, cx, cy, zoom]; easing entra-sai entre eles
function camera(t, kf) {
  if (t <= kf[0][0]) return kf[0].slice(1);
  for (let i = 0; i < kf.length - 1; i++) {
    const a = kf[i], b = kf[i + 1];
    if (t <= b[0]) { const u = V.ease.entraSai((t - a[0]) / (b[0] - a[0])); return [V.lerp(a[1], b[1], u), V.lerp(a[2], b[2], u), V.lerp(a[3], b[3], u)]; }
  }
  return kf[kf.length - 1].slice(1);
}

// soco de câmera: antecipa (recua 2%), rajada de 3 quadros com blur, assenta; volta ao repouso a partir de "volta"
function soco(t, p, volta) {
  // pico exatamente na batida p: antecipa (recua 3%) de p-0.4 a p-0.1, rajada de 3 quadros com blur até p, assenta
  if (p == null || t < p - 0.4) return [1, 0];
  if (t < p - 0.1) return [1 - 0.03 * V.ease.sai((t - p + 0.4) / 0.3), 0];
  if (t < p) return [V.lerp(0.97, 1.13, (t - p + 0.1) / 0.1), 3];
  if (t < volta) return [V.lerp(1.13, 1.09, V.ease.sai((t - p) / 0.5)), 0];
  return [V.lerp(1.09, 1, V.ease.entraSai((t - volta) / 0.8)), 0];
}

// carimbo com o auge exatamente no quadro da batida (começa 0,1 s antes)
function carimbo(t, tb, dur = 0.22) { const a = t - tb + 0.1; return a > 0 && a < dur ? Math.sin(Math.PI * a / dur) : 0; }

// desenha a foto com câmera e devolve a função que leva coordenadas da foto para a tela
function foto(el, nome, cx, cy, z, desfoque, extraFiltro) {
  const F = FOTOS[nome], s0 = Math.max(W / F.w, VH / F.h), s = s0 * z;
  let ox = W / 2 - cx * s, oy = VH / 2 - cy * s;
  ox = Math.min(0, Math.max(W - F.w * s, ox)); oy = Math.min(0, Math.max(VH - F.h * s, oy));
  const img = el.querySelector('img');
  img.style.width = F.w + 'px'; img.style.height = F.h + 'px';
  img.style.transform = `translate(${ox}px,${oy}px) scale(${s})`;
  img.style.filter = (desfoque ? `blur(${desfoque}px) ` : '') + (extraFiltro || '');
  const mapa = (x, y) => [ox + x * s, oy + y * s];
  el.querySelectorAll('.placa').forEach((pl, i) => {
    const p = F.placas[i]; if (!p) return; const [x, y] = mapa(p[0], p[1]);
    pl.style.left = x + 'px'; pl.style.top = y + 'px'; pl.style.width = p[2] * s + 'px'; pl.style.height = p[3] * s + 'px';
  });
  return mapa;
}

function montarFoto(nome) {
  const F = FOTOS[nome];
  return `<div class="foto"><img src="${F.src}">${F.placas.map(() => '<div class="placa"></div>').join('')}<div class="fade"></div></div>`;
}

// marcador: ponto que carimba na batida "b" e brilha quando a luz passa; etiqueta presa à área segura
function marcador(el, mapa, m, t, luzX) {
  const [x, y] = mapa(m.p[0], m.p[1]);
  const sq = carimbo(t, m.b * B, 0.2);
  const brilho = Math.max(0, 1 - Math.abs(luzX - x) / 220);
  const lab = el.querySelector('.lab'), largura = lab.offsetWidth;
  let lx = x + m.dx, ly = y + m.dy;
  let left = m.lado === 'e' ? lx - largura : lx;
  left = Math.min(W - 72 - largura, Math.max(72, left));
  let top = Math.max(72, Math.min(TETO_TEXTO - 70, ly - 32));   // etiqueta nunca desce até o título
  if (left + largura > W - 260 && top < 160) top = 160;          // longe do contador "1/5"
  const cxl = left + largura / 2, cyl = top + 32;
  const ang = Math.atan2(cyl - y, cxl - x), len = Math.hypot(cxl - x, cyl - y);
  el.querySelector('.lin').style.cssText = `left:${x}px;top:${y}px;width:${len}px;transform:rotate(${ang}rad)`;
  el.querySelector('.dot').style.cssText = `left:${x}px;top:${y}px;transform:scale(${1 + 0.4 * sq},${1 - 0.3 * sq});box-shadow:0 0 0 ${8 + 10 * brilho}px rgba(245,197,24,${0.28 + 0.4 * brilho})`;
  lab.style.left = left + 'px'; lab.style.top = top + 'px';
  lab.style.transform = `scale(${1 + 0.06 * sq},${1 - 0.06 * sq})`;
}

// traço de luz: cruza no começo (entra pela esquerda) e no fim (sai pela direita); fora da tela no quadro 0 e no fim
function luz(el, t) {
  let x = -600;
  if (t < 1.0) x = V.lerp(-500, 1500, V.ease.entraSai(t / 1.0));
  else if (t >= 4.6 && t < 5.2) x = V.lerp(-500, 1500, V.ease.entraSai((t - 4.6) / 0.6));
  el.style.left = x + 'px';
  return x;
}

const CSS_COMUM = `
@font-face{font-family:P;src:url(Poppins-Bold.ttf);font-weight:700}
@font-face{font-family:P;src:url(Poppins-Medium.ttf);font-weight:500}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;background:#0E0E10;overflow:hidden;font-family:P,sans-serif;color:#F4F4F2}
.foto{position:absolute;left:0;top:0;width:1080px;height:1000px;overflow:hidden}
.foto img{position:absolute;left:0;top:0;transform-origin:0 0}
.foto .placa{position:absolute;border-radius:10px;backdrop-filter:blur(16px);background:rgba(20,20,22,.35)}
.fade{position:absolute;left:0;right:0;top:600px;height:420px;background:linear-gradient(rgba(14,14,16,0),#0E0E10 85%)}
.texto{position:absolute;left:72px;right:72px;bottom:200px}
h1{font-weight:700;font-size:100px;line-height:1.04;letter-spacing:-1px}
h1 em{font-style:normal;color:${AMARELO}}
.sub{font-weight:700;font-size:44px;margin-top:20px;line-height:1.2}
.etq{display:inline-block;font-weight:700;font-size:30px;letter-spacing:4px;color:#111;background:${AMARELO};padding:10px 22px;border-radius:8px;margin-bottom:22px;transform-origin:0 100%}
.mk{position:absolute;left:0;top:0}
.mk .dot{position:absolute;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;background:${AMARELO}}
.mk .lin{position:absolute;height:3px;background:${AMARELO};transform-origin:0 50%}
.mk .lab{position:absolute;white-space:nowrap;font-weight:700;font-size:32px;padding:12px 22px;border-radius:10px;background:rgba(14,14,16,.9);border:2px solid ${AMARELO};transform-origin:50% 100%}
.luz{position:absolute;top:-500px;width:150px;height:2400px;background:linear-gradient(90deg,rgba(245,197,24,0),rgba(245,197,24,.85),rgba(255,255,255,.9),rgba(245,197,24,.85),rgba(245,197,24,0));transform:rotate(18deg);mix-blend-mode:screen}
#vinheta{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,rgba(0,0,0,0) 55%,rgba(0,0,0,.5) 100%);pointer-events:none}
#grao{position:absolute;inset:0;width:1080px;height:1350px;opacity:.06;mix-blend-mode:overlay;pointer-events:none}
`;
document.head.insertAdjacentHTML('beforeend', `<style>${CSS_COMUM}</style>`);

// ---------- montagem genérica de um slide ----------
// cfg: {foto, kf:[[t,cx,cy,z]...], soco:{t,volta,cx,cy}, mk:[{p,l,dx,dy,lado,b}], texto:html, filtro, extra:{html, seek(t,ctx)}, sons}
function slide(cfg) {
  window.VIVO = { bpm: 120, compassos: 3, sons: cfg.sons };
  const mks = (cfg.mk || []).map(() => '<div class="mk"><div class="lin"></div><div class="dot"></div><div class="lab"></div></div>').join('');
  document.body.innerHTML = montarFoto(cfg.foto) + `<div id="sobre"></div>${mks}<div class="texto" id="tx">${cfg.texto}</div>` +
    (cfg.extra && cfg.extra.html || '') + (cfg.rodape === false ? '' : '<div class="rodape">arrasta pro lado <i id="seta">→</i></div>') + '<div class="luz" id="luz"></div><div id="vinheta"></div><canvas id="grao" width="270" height="338"></canvas>';
  document.querySelectorAll('.mk .lab').forEach((el, i) => el.textContent = cfg.mk[i].l);
  const fotoEl = document.querySelector('.foto'), luzEl = document.getElementById('luz'), tx = document.getElementById('tx');
  const grao = document.getElementById('grao'), N = Math.round(DUR * 30);
  window.seek = t => {
    t = ((t % DUR) + DUR) % DUR;
    let [cx, cy, z] = camera(t, cfg.kf);
    let blur = 0;
    if (cfg.soco) {
      const [k, bl] = soco(t, cfg.soco.t, cfg.soco.volta); blur = bl;
      const w = k > 1 ? Math.min(1, (k - 1) / 0.07) : 0;            // o soco puxa o centro para o detalhe
      cx = V.lerp(cx, cfg.soco.cx, w); cy = V.lerp(cy, cfg.soco.cy, w); z *= k;
    }
    const mapa = foto(fotoEl, cfg.foto, cx, cy, z, (cfg.desfoque || 0) + blur, cfg.filtro);
    const lx = luz(luzEl, t) + 75;
    document.querySelectorAll('.mk').forEach((el, i) => marcador(el, mapa, cfg.mk[i], t, lx));
    // parallax leve do texto: acompanha a câmera um pouco mais que o fundo
    tx.style.transform = `translateY(${-(z - (cfg.kf[0][3])) * 60}px)`;
    if (cfg.extra && cfg.extra.seek) cfg.extra.seek(t, { mapa, z, lx });
    const seta = document.getElementById('seta');
    if (seta) seta.style.transform = `translateX(${14 * V.pulso(t, 60)}px)`;
    V.grao(grao, (Math.round(t * 30) % N) / 30);                     // grão em loop exato
  };
  window.seek(0);
}

document.head.insertAdjacentHTML('beforeend', `<style>
.rodape{position:absolute;left:72px;bottom:96px;font-weight:500;font-size:32px;letter-spacing:1px;color:rgba(244,244,242,.72);display:flex;align-items:center;gap:14px}
.rodape i{font-style:normal;display:inline-block;color:#F4F4F2}
</style>`);
