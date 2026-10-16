# Estúdio de conteúdo — squad para Claude Code e Gemini

Uma squad de marketing e social media que transforma **fotos, prints de referência, links ou um pedido curto** em conteúdo pronto: **imagens/posts, carrosséis, reels/TikTok, stories e status do WhatsApp**, com legendas por plataforma. Antes de produzir, ela sempre pergunta se você quer um **pacote diário, semanal ou só uma peça**, e quais peças entram.

Funciona em três lugares:

| Onde | O que faz | Como |
|---|---|---|
| **Claude Code** | tudo: squad com 5 subagentes + motor que renderiza PNG, PDF e MP4 | abra esta pasta e digite `/estudio` |
| **Gemini CLI** | tudo, igual ao Claude Code | abra esta pasta e digite `/estudio` |
| **Claude chat / Cowork** | tudo, com o motor rodando no ambiente do Claude (Skill) | envie `dist/estudio-criativo.zip` em Skills (gere com `python empacotar_skill.py`) |
| **App do Gemini** (navegador/celular) | estratégia, textos, crítica e imagens geradas pelo próprio Gemini (sem o motor) | crie um Gem com `gemini-app/GEM-instrucoes.md` |

## Claude chat e Cowork (Skill)

1. Gere a skill: `python empacotar_skill.py` → `dist/estudio-criativo.zip` e `dist/estudio-criativo-contexto.md`.
2. No Claude: **Configurações → Capacidades → Skills → Enviar skill** e escolha o zip (precisa de "Execução de código e criação de arquivos" ligada). No Cowork, a mesma skill fica disponível nas conversas.
3. Numa conversa nova, mande as fotos/links/pedido. A skill é carregada sozinha; o `-contexto.md` traz o histórico e as lições do projeto (já vai dentro da skill, mas pode ser colado na conversa).

## 1. Instalar (uma vez)

Extraia o zip numa pasta (ex.: `Documentos/estudio`). Dentro dela:

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy Bypass -File .\instalar-windows.ps1
```
**Mac ou Linux:**
```bash
bash instalar.sh
```
O instalador coloca o que faltar (Python, ffmpeg, Pillow, Playwright/Chromium), grava `squad/config.json`, cria o `.env` e gera os agentes e comandos do Claude Code e do Gemini CLI.

**Imagens por IA (opcional):** crie uma chave grátis em [aistudio.google.com/apikey](https://aistudio.google.com/apikey) e coloque no arquivo `.env`:
```
GEMINI_API_KEY=sua-chave
```
Sem a chave, tudo funciona com as suas fotos e os layouts do motor; só a geração de fundos/ilustrações por IA fica desligada.

**Ferramentas:** [Claude Code](https://code.claude.com/docs) (`claude`) e/ou [Gemini CLI](https://github.com/google-gemini/gemini-cli) (`gemini`).

## 2. Usar

1. Abra o terminal **nesta pasta** e rode `claude` ou `gemini`.
2. Digite `/estudio` e mande o que tiver:
   - **fotos da marca** → coloque em `clientes/<marca>/entrada/fotos/` (ou cole na conversa; a squad pede para salvar se precisar usar o arquivo);
   - **referências** (prints de posts que você gostou) → `clientes/<marca>/entrada/referencias/`;
   - **links** (site, perfis, posts, GitHub) → na mensagem ou em `entrada/links.txt`;
   - ou só um pedido: "status da promoção de sábado".
3. A squad pergunta: **pacote diário, semanal ou uma peça?** e **quais peças** (imagem/post, carrossel, reels/TikTok, story, status). Responda e ela produz.
4. Tudo sai em `clientes/<marca>/conteudo/AAAA-MM-DD/` com as folhas de contato, os arquivos por plataforma, `legendas.md` e `entrega.md`.

Primeira vez? A squad pergunta o nome da marca e cria a pasta do cliente. Ou use `/cliente Nome da Marca site.com.br @perfil`.

### Comandos

| Comando | Para quê |
|---|---|
| `/estudio` | ponto de partida: lê o que chegou e pergunta o pacote |
| `/diario` | pacote de hoje (varia em relação aos dias anteriores) |
| `/semana` | calendário de 7 dias + produção |
| `/criar <poucas palavras>` | qualquer peça a partir de um pedido curto |
| `/fotos [pasta]` | conteúdo só com as fotos (nota, capa, carrossel, stories/status, reel) |
| `/carrossel`, `/reel`, `/story`, `/status`, `/tiktok`, `/post` | uma peça de cada tipo |
| `/vitrine <url>` | mostrar um site, sistema ou repositório |
| `/pesquisar` | o que está funcionando agora no nicho + ideias originais |
| `/cliente <nome>` | cadastrar uma marca nova |

No Gemini CLI você também pode chamar um agente direto: `@pesquisador`, `@redator`, `@diretor-de-arte`, `@produtor`, `@critico`.

## 3. A squad

| Agente | Papel |
|---|---|
| **Estrategista** (sessão principal) | diagnostica, pergunta o pacote, define a estratégia, coordena e entrega |
| **pesquisador** | busca referências e tendências atuais na internet, analisa seus prints e links |
| **redator** | ganchos, textos de carrossel, roteiros, stories, status e legendas |
| **diretor-de-arte** | direção visual, ficha de estilo das referências, escolha de layout e receita de reel |
| **produtor** | roda o motor: analisa fotos, captura sites, gera imagens, renderiza tudo e confere |
| **critico** | notas, riscos, originalidade e revisão visual dos arquivos antes da entrega |

## 4. O que tem na pasta

| Pasta/arquivo | O que é |
|---|---|
| `clientes/<marca>/` | briefing, marca (cores, logo), `entrada/` (fotos, referências, links) e `conteudo/` gerado |
| `squad/` | motor em Python + `REFERENCIA.md` (comandos e specs), `REPERTORIO-CRIATIVO.md` (o que funciona hoje) e `GUIA-MOTION-GRAPHICS.md` |
| `nucleo/` | **fonte única** dos agentes e comandos. Editou? Rode `python construir.py` |
| `CLAUDE.md`, `.claude/` | gerados para o Claude Code |
| `GEMINI.md`, `.gemini/` | gerados para o Gemini CLI |
| `gemini-app/` | instruções do Gem para o app do Gemini |
| `prompt-mestre.md` | versão tudo-em-um para colar em qualquer chat |

## 5. Problemas comuns

- **"python não encontrado" / comando falhou:** peça "rode o diagnostico". Ele diz o que falta (ffmpeg só é preciso para reels; Chromium só para capturar sites).
- **O Claude Code pede permissão a cada comando:** `.claude/settings.json` já libera o motor e a pesquisa; aceite "sempre permitir" para o resto.
- **No Gemini CLI os subagentes não aparecem:** atualize o Gemini CLI. Sem subagentes, o Gemini faz cada papel em sequência, lendo `.gemini/agents/`.
- **Captura de site falha com "Executable doesn't exist":** aponte para um Chrome/Chromium já instalado em `squad/config.json`: `"chromium": "C:/Program Files/Google/Chrome/Application/chrome.exe"`.
- **Foto colada na conversa não entrou na peça:** o motor só usa arquivos em disco. Salve em `entrada/fotos/`.

## Usar o estúdio dentro de qualquer projeto do Claude Code (plugin)

O estúdio também é um plugin do Claude Code. Instale uma vez por máquina (o repositório é privado, então o `git` da máquina precisa ter acesso a ele):

```bash
claude plugin marketplace add mello152/estudio-criativo
claude plugin install estudio-criativo@estudio-criativo
```

Depois, em qualquer projeto (o cardápio, o sistema do pátio, o app da farmácia...):

- peça normalmente ("faz um reel mostrando o cardápio novo") ou use os comandos `/estudio-criativo:reel`, `:carrossel`, `:vivo`, `:status`, `:story`, `:post`, `:vitrine`, `:diario`, `:semana`...;
- o cliente é o próprio projeto; tudo fica em `<projeto>/estudio/` (o estúdio pergunta se entra no `.gitignore`);
- o briefing de produção vem primeiro, como sempre.

Para atualizar depois de mudanças no estúdio: `claude plugin marketplace update estudio-criativo` e reinicie a sessão (ou `/reload-plugins`).

Quem mexe no estúdio: depois de mudar `nucleo/` ou `squad/`, rode `python construir.py`, `python empacotar_skill.py` e `python empacotar_plugin.py` (o plugin fica em `plugin/estudio-criativo/` e vai para o git).
