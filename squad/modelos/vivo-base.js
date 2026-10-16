/* vivo-base.js — utilitários de movimento para slides "vivos" (carrossel vivo e reel premium em HTML).
 * Tudo é função pura do tempo: nada de setTimeout, requestAnimationFrame ou Math.random.
 * Inclua com <script src="../../../../squad/modelos/vivo-base.js"></script> (caminho relativo ao slide).
 *
 * O slide define:
 *   window.VIVO = {bpm: 120, compassos: 2, sons: [{batida: 0, som: "impacto"}, ...]}
 *   window.seek = t => { ...desenha o estado no tempo t (s)... }
 * O motor chama seek(t) para cada quadro, em qualquer ordem.
 */
(function () {
  const V = {};
  V.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  V.lerp = (a, b, u) => a + (b - a) * u;
  // fração 0..1 de uma janela [t0, t0+dur]
  V.prog = (t, t0, dur) => V.clamp((t - t0) / dur);

  // easing: nada se move linear
  V.ease = {
    sai: u => 1 - Math.pow(1 - V.clamp(u), 3),          // desacelera (entradas)
    entra: u => Math.pow(V.clamp(u), 3),                 // acelera (saídas)
    entraSai: u => { u = V.clamp(u); return u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; },
    volta: u => { u = V.clamp(u); const c = 1.70158; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); },
  };
  // mola amortecida: passa um pouco do alvo e assenta
  V.mola = (u, rigidez = 2.2, amort = 6) => { u = V.clamp(u); return 1 - Math.cos(u * Math.PI * rigidez) * Math.exp(-u * amort); };

  // peso: estica na queda, achata no impacto, volume constante (sx * sy = 1)
  // v = velocidade vertical normalizada (-1 subindo .. 1 caindo); impacto = 0..1 logo após tocar o chão
  V.squash = (v, impacto = 0) => {
    const estica = 1 + 0.18 * V.clamp(Math.abs(v), 0, 1);
    const achata = 1 - 0.25 * Math.sin(Math.PI * V.clamp(impacto)) * Math.exp(-3 * impacto);
    const sy = estica * achata, sx = 1 / sy;
    return { sx, sy };
  };
  // queda com quique: retorna {y: 0 (chão) .. 1 (altura), v, impacto}
  V.queda = (u, quiques = 2) => {
    u = V.clamp(u);
    const fases = [0.55, 0.3, 0.15].slice(0, quiques + 1);
    let ini = 0;
    for (let i = 0; i < fases.length; i++) {
      const d = fases[i], h = i === 0 ? 1 : Math.pow(0.35, i);
      if (u < ini + d) {
        const k = (u - ini) / d;
        if (i === 0) return { y: 1 - k * k, v: k, impacto: 0 };
        const y = h * 4 * k * (1 - k);
        return { y, v: 2 * k - 1, impacto: k < 0.25 ? k / 0.25 : 0 };
      }
      ini += d;
    }
    return { y: 0, v: 0, impacto: 0 };
  };

  // ritmo: tempo de batida e de compasso
  V.batida = bpm => 60 / bpm;
  V.naBatida = (t, bpm) => t / (60 / bpm);            // posição em batidas
  V.pulso = (t, bpm, forca = 1) => {                    // 1 no tempo forte, decai até a próxima batida
    const f = V.naBatida(t, bpm) % 1;
    return forca * Math.exp(-f * 6);
  };

  // loop: garante que tudo volte ao repouso; janela de "silêncio" no fim (sem acertos nos últimos 0,8 s)
  V.repousoFinal = (t, dur, janela = 0.8) => V.clamp((dur - t) / janela);

  // ruído com semente (xorshift), determinístico por quadro
  V.ruido = semente => { let s = (semente * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return (s >>> 0) / 4294967296; }; };
  V.grao = (canvas, t, fps = 30, alfa = 255) => {
    const g = canvas.getContext('2d'), w = canvas.width, h = canvas.height, d = g.createImageData(w, h);
    const r = V.ruido(Math.round(t * fps) + 1);
    for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = alfa; }
    g.putImageData(d, 0, 0);
  };

  // texto que entra por palavra (movimento + opacidade; nunca só fade)
  V.palavras = (html, t, t0, passo = 0.06, dur = 0.35, desloc = 46) => {
    let i = 0;
    return html.replace(/(<em>.*?<\/em>|[^\s<]+)/g, m => {
      const k = V.ease.sai((t - t0 - i * passo) / dur); i++;
      return `<span style="display:inline-block;opacity:${k};transform:translateY(${(1 - k) * desloc}px)">${m}</span>`;
    });
  };

  window.V = V;
  window.pronto = () => document.fonts.status === 'loaded' &&
    Array.from(document.images).every(i => i.complete && i.naturalWidth > 0);
})();
