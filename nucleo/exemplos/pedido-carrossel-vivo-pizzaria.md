# Exemplo de pedido completo: carrossel vivo de pizzaria (régua de qualidade)

Pedido de referência trazido pelo usuário em 16/10/2026 (autor original: Felipe Borges). Resumo com as nossas palavras; serve de caso de teste do carrossel vivo e de régua do que é "anúncio animado de agência de primeira linha".

- **Marca fictícia**: pizzaria artesanal de forno a lenha, lançamento de uma pizza picante (massa de fermentação longa, tomate italiano, mozzarella de búfala, calabresa artesanal, pimenta biquinho, mel picante), preço informado. Clima ousado, quente, defumado; preto profundo, vermelho lava, laranja brasa, creme de farinha; tipografia grande e pesada.
- **Formato**: 6 slides 1080×1350, 8 s cada (4 compassos), loop sem emenda; tudo desenhado em código (a pizza e os ingredientes em canvas/SVG, sem foto). **Sem emenda entre slides**: no fim de cada slide um ingrediente sai pela direita e entra no próximo pela esquerda, como uma linha de montagem.
- **Arco**: 1 gancho (brasa acende, palavras queimam letra a letra, seta de swipe) → 2 massa (cai, quica com peso, abre em disco, farinha) → 3 camadas (ingredientes pousam com quique e rótulo curto) → 4 forno (desliza para dentro, a borda infla, mel escorre, fumaça atravessa a borda) → 5 revelação (pizza gira, nome bate com tremor de câmera e distorção de calor, fatia puxa queijo) → 6 CTA (preço sobe num contador ou carimba, "só este mês" pulsa, botão).
- **Movimento**: easing de verdade (quique, overshoot, achatar e esticar), parallax de 3 camadas, partículas com função (fagulha, farinha, vapor, fumaça), impactos com tremor e onda de choque, tipografia que se mexe (cai, queima, carimba), pelo menos 3 coisas se movendo ao mesmo tempo, todo acerto numa batida, sons sintetizados (estalo do fogo, baque da massa, chiado, "tchac" do carimbo).
- **Régua**: "isso faria alguém parar de rolar?"; slide chapado ou com uma coisa só se mexendo volta; nada de fade básico; a pessoa tem que querer ver o carrossel duas vezes.
- **Entrega**: 6 MP4, `preview.html`, folha de contato, teste de loop (inclusive a emenda do ingrediente que atravessa de um slide para o outro) e tabela de notas.

Diferenças em relação às regras do estúdio: aqui "partículas" são permitidas porque têm função (fogo, farinha); o proibido continua sendo partícula genérica decorativa. "Só este mês" só entra se a oferta for real (CDC).
