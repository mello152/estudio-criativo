# Entrega — Série "Como funciona o Talk Farma" (6 vídeos)

**Cliente:** Talk Farma · **Data:** 01/11/2026 · **Formato:** cada vídeo em 2 versões — celular 9:16 (1080×1920) e computador 16:9 (1920×1080), sem voz, texto na tela, trilha house sintetizada (sem direito autoral de terceiros).

## Ficha estratégica
| Objetivo | Métrica | Público e consciência | Ideia central | Ângulo | Formato | Funil |
|---|---|---|---|---|---|---|
| Pedido de demonstração | Mensagens/pedidos de demo por vídeo; retenção até o CTA | Dono, gerente e farmacêutico de farmácia independente ou pequena rede; conhece o problema (WhatsApp do balcão lotado), não conhece a solução | "O WhatsApp da farmácia inteiro numa tela, com IA que ajuda e farmacêutico que decide" | Dor do balcão + prova com a tela real do sistema | Série explicativa 49–56 s, um recurso por vídeo | Nutrir → converter (CTA de demo em todos) |

**Teste da troca de logo:** passa. Cada cena é o produto real por dentro (filas, Copiloto/Automático, receita com alerta da Portaria 344 e validação pelo farmacêutico).

## Ganchos (vídeo 1)
| # | Gancho | |
|---|---|---|
| A | Seu WhatsApp do balcão *não para* de tocar? | |
| B | Um celular para a farmácia inteira *não dá*. | **escolhido**: fala da dor que o público vive (celular passando de mão em mão) |
| C | Todos os WhatsApps da farmácia numa *tela só*. | vira a 1ª cena |

## Peças
| # | Vídeo | Gancho | Telas (≈7 s cada) | Duração |
|---|---|---|---|---|
| 1 | Visão geral | Um celular para a farmácia inteira *não dá*. | todos os números numa tela · IA responde ou sugere · receita lida pela IA · a IA não valida receita · painel do dia · celular e computador | 50,5 s |
| 2 | Atendimento | Receita, entrega e balcão no mesmo WhatsApp? *Cada um na sua fila*. | filas · filtro por número · busca · respostas rápidas com / · anexos · transferir · finalizar | 54,8 s |
| 3 | A IA | Você decide *quanto* a IA faz sozinha. | Copiloto x Automático · sugestão em 1 clique · IA responde e chama a equipe · modo por número · horário · boas-vindas e ausência | 48,9 s |
| 4 | Receitas | A IA lê a receita, mas *nunca valida*. | foto chega · dados lidos · confiança · alerta Portaria 344 · atendente não valida · retenção da via · passos "A IA nunca valida sozinha" | 53,8 s |
| 5 | Gestão | Quantos clientes ficaram *sem resposta* hoje? | períodos · aguardando/em atendimento · finalizados e tempo médio · mensagens por hora IA x equipe · desempenho por atendente · contatos · papéis da equipe | 55,7 s |
| 6 | Como começar | Para começar, basta *ler um QR Code*. | QR Code · mais números · custo antes de confirmar · créditos de IA · celular e computador · tema escuro · passos | 54,7 s |

CTA em todos: só o título final (ex.: "Veja o Talk Farma funcionando"), **sem botão e sem contato por enquanto** (pedido do cliente em 02/11/2026). Textos completos de cada cena: `gerar_specs.py`.

## Arquivos
- Vídeos: `video{1..6}-<assunto>-celular.mp4` e `video{1..6}-<assunto>-computador.mp4` (H.264, < 16 MB, ≈ -14 LUFS)
- Folhas de contato (1 quadro por segundo): `*-contato.png`
- Telas das cenas: `telas/` (v = celular, h = computador) · capturas originais: `../../fontes/capturas/app/`
- Para refazer: `python3 compor_telas.py` → `python3 gerar_specs.py` → `./renderizar.sh`
- Legendas: `legendas.md` · Ficha de produção: `briefing-producao.md`

**Onde usar:** versão celular → Instagram/Facebook Reels, TikTok, Shorts, Status do WhatsApp, envio no WhatsApp; versão computador → site, YouTube, LinkedIn, apresentação comercial.

## O que medir
- Pedidos de demonstração por vídeo (marque de qual vídeo veio cada contato) e retenção até o CTA (≥ 40 % dos que passam de 3 s).
- Avaliar em 7 dias. Próximo teste: o vídeo 4 (receitas) com gancho alternativo "E a receita controlada? A IA lê, *o farmacêutico valida*." e uma versão de 30 s do vídeo 1 para anúncio.

## Pendências e riscos
- Quando houver o WhatsApp comercial, dá para recolocar botão e contato no CTA (`gerar_specs.py`, variável `CTA`) e renderizar de novo.
- **Vídeo 6: publicar só depois do primeiro teste com WhatsApp real** (o QR e a conexão ainda não foram testados com um número de verdade).
- Valores em R$ aparecem **borrados** de propósito (preço oficial não definido). O QR e o telefone do número "Entregas" (gerado pelo simulador) também estão borrados.
- Dados da tela são da farmácia de demonstração "Farmácia Vida" (fictícios). Para as telas, a receita de demonstração foi ajustada no banco local para Sertralina (lista C1) em receituário de controle especial, a sugestão da IA não fala de estoque e os tempos de atendimento ficaram plausíveis. O código do Talk Farma não foi alterado.
- **Para os sócios (produto, não arte):** (1) o rótulo "A via original será retida na retirada **ou entrega**" pode ser lido como dispensação de controlado à distância — avaliar com o responsável técnico/jurídico; (2) hoje o administrador também valida receita — avaliar restringir controlado ao papel farmacêutico; (3) a sugestão da IA do seed de demonstração dizia "Temos dipirona" (sugere estoque, que não existe).
- Capa: ao subir, escolha o quadro de 1–2 s (gancho completo), não o quadro 0.
