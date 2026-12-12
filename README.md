<p align="center">
  <img src="docs/banner.jpg" alt="Estúdio Criativo — Multi-Agent Creative Studio for Claude Code" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-D97757?style=for-the-badge" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Claude_Code-Plugin_&_Subagents-18181B?style=for-the-badge&logo=anthropic&logoColor=D97757" alt="Claude Code Plugin" />
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
  <a href="LEIA-ME.md"><img src="https://img.shields.io/badge/Docs-Português_(BR)-009c3b?style=for-the-badge" alt="Leia em Português" /></a>
</p>

# Estúdio Criativo

**An open-source multi-agent creative studio and deterministic Python media engine built natively for Claude Code.**

Turn raw inputs — product photos, reference screenshots, website URLs, GitHub repositories, or a one-line brief — into publish-ready social media campaigns: static carousels, seamless-loop animated carousels (*Carrossel Vivo*), 9:16 Reels/TikToks with beat-synced motion graphics & synthesized soundtracks, Stories, WhatsApp Statuses, LinkedIn PDFs, and platform-tailored copy.

> 🇧🇷 **Prefere ler em Português?** Veja o [LEIA-ME.md](LEIA-ME.md).

---

## Real Output — Rendered by `squad/squad.py`

Every slide below was rendered deterministically in ~2 seconds by Estúdio Criativo's own Python engine (`python3 squad/squad.py arte --spec ...`) — zero Photoshop, zero external design APIs, with automatic contact-sheet generation for Claude's visual critique:

<p align="center">
  <img src="docs/demo-carrossel.png" alt="4-slide carousel contact sheet rendered by Estúdio Criativo's Python engine" width="100%" />
</p>

---

## Why Estúdio Criativo?

Most AI content tools stop at generating generic text or uneditable raster images. **Estúdio Criativo** treats content production as a disciplined engineering pipeline inside **Claude Code**:

- **Native Claude Code Multi-Agent Squad**: A lead Strategist (`CLAUDE.md`) orchestrates 5 specialized subagents (`.claude/agents/`) — Researcher, Copywriter, Art Director, Producer, and Critic — with strict separation of concerns.
- **Deterministic Python Media Engine (`squad/`)**: 20 CLI subcommands powered by Pillow, NumPy, FFmpeg, and Playwright render crisp typography, brand-consistent layouts, LUT color grading, synthesized audio tracks, and multi-aspect-ratio exports from declarative JSON specs.
- **Automated Quality Gates + Visual Critique Loop**: Nothing ships without passing automated linters (`copy`, `miniatura`, `ritmo`) and visual inspection of rendered contact sheets by an independent Critic subagent (including an optional 3-critic blind side-by-side Quality Loop).
- **Installable Claude Code Plugin**: Drop the entire studio into *any* repository via `claude plugin marketplace add` to showcase your own apps, sites, or products straight from their codebase.
- **Single Source of Truth (`nucleo/`)**: One canonical definition of agents and commands compiles cleanly to **Claude Code**, **Claude Skills (Chat/Cowork)**, **Gemini CLI**, and **Gemini App**.

---

## Architecture

```mermaid
flowchart TD
    U[User Input: Photos, Links, Repo, or Short Brief] --> S[Strategist Orchestrator<br/>CLAUDE.md]
    S --> B[Production Briefing<br/>Package · Formats · Channels · Goal]
    B --> R[@pesquisador<br/>Trends, Competitors & References]
    R --> W[@redator<br/>Hooks, Scripts & Platform Copy]
    W --> AD[@diretor-de-arte<br/>Visual Direction, Style Sheet & JSON Specs]
    AD --> C1[@critico<br/>Copy & Strategy Review]
    C1 -->|Revisions| W
    C1 -->|Approved| P[@produtor<br/>Python Media Engine - squad.py]
    P --> Q[Automated Quality Gates<br/>copy · miniatura · ritmo · contato]
    Q --> C2[@critico<br/>Final Visual Inspection on Contact Sheets]
    C2 -->|Approved| Out[Deliverables<br/>PNG · PDF · MP4 · legendas.md · entrega.md]
```

---

## The Multi-Agent Squad

| Agent | Role |
|---|---|
| **Strategist** *(Main Session)* | Diagnoses brand context, runs the Production Briefing, defines strategy & funnel stage, coordinates the squad, and delivers the final package. |
| **`pesquisador`** | Researches current niche trends, analyzes competitor/reference links, and extracts actionable creative angles. |
| **`redator`** | Writes 3 hook variations, carousel copy, Reel/TikTok scripts, Story/Status sequences, and platform-adapted captions. |
| **`diretor-de-arte`** | Translates brand identity and visual references into layout systems, color/typography rules, LUTs, and motion recipes. |
| **`produtor`** | Executes `squad/squad.py` to analyze photos, capture websites, render PNG/PDF/MP4 assets, and run quality gates. |
| **`critico`** | Scores every piece on clarity, originality, brand compliance, and visual legibility using rendered contact sheets — never trusting code or intent alone. |

### Optional 3-Critic Quality Loop
For flagship launches and high-stakes pieces (`squad/LOOP-DE-QUALIDADE.md`), the studio runs an adversarial loop with three isolated Critic subagents (**Briefing**, **Brand/System**, and **Blind Visual Side-by-Side**) issuing binary `APPROVED / REJECTED` verdicts and fixing one gap per round until the reference bar is met.

---

## Media Engine Capabilities (`squad/squad.py`)

All rendering is driven by declarative JSON specs (`--spec`) and outputs structured JSON for seamless agent consumption:

| Category | Subcommands | What It Does |
|---|---|---|
| **Static & Multi-Format** | `arte`, `pacote` | Renders 4:5 feeds, 9:16 stories/status, 3:4 portraits, and LinkedIn PDFs from a single spec. |
| **Video & Motion** | `reel`, `vivo`, `trilha`, `cinema` | Renders 9:16 Reels with motion graphics, seamless-loop *Carrossel Vivo* MP4s, 8-style synthesized soundtracks, LUT grading, and AI cinema storyboards. |
| **Asset Intelligence** | `fotos`, `capturar`, `repo` | Scores & crops client photos, captures mobile/desktop website screenshots + palettes via Playwright, and extracts showcases from GitHub repos. |
| **Quality Gates** | `copy`, `miniatura`, `ritmo`, `contato` | Anti-AI-cliché copy linter, 128px/390px readability tests, beat-sync & pacing analyzer, and visual contact sheet generator. |
| **Studio State** | `estado`, `clientes`, `novo_cliente`, `historico`, `diagnostico` | Multi-client workspace management, publication history (to prevent repeating formats), and environment diagnostics. |
| **Optional AI Media** | `imagem`, `gemini` | Optional Gemini/OpenAI-compatible image generation, Lyria music, TTS voiceover, Veo video, and multimodal video analysis. |

---

## Quick Start

### Option 1: Install as a Claude Code Plugin *(Recommended)*

Use Estúdio Criativo inside **any** existing Claude Code project (e.g., to generate launch Reels, carousels, or changelogs directly from your app's repo):

```bash
claude plugin marketplace add mello152/estudio-criativo
claude plugin install estudio-criativo@estudio-criativo
```

Then, inside any project, run `/estudio-criativo:reel`, `/estudio-criativo:carrossel`, `/estudio-criativo:vitrine`, `/estudio-criativo:diario`, etc.

### Option 2: Standalone Studio (Claude Code or Gemini CLI)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/mello152/estudio-criativo.git
   cd estudio-criativo
   ```

2. **Run the one-time installer** (sets up `.venv`, Pillow, NumPy, Playwright/Chromium, FFmpeg, `squad/config.json`, and compiles agents/commands):
   - **macOS / Linux:**
     ```bash
     bash instalar.sh
     ```
   - **Windows (PowerShell):**
     ```powershell
     powershell -ExecutionPolicy Bypass -File .\instalar-windows.ps1
     ```

3. **(Optional) Enable AI image/audio/video generation:**
   Add your free Gemini API key (or an OpenAI-compatible endpoint) to `.env`:
   ```env
   GEMINI_API_KEY=your-key-here
   ```
   *Without an API key, the entire studio still works 100% locally using your own photos, website captures, and deterministic layouts.*

4. **Launch Claude Code and start creating:**
   ```bash
   claude
   ```
   Type `/estudio` and drop in photos, links, or a short request.

### Option 3: Package as a Claude Skill (Claude Chat / Cowork)

```bash
python empacotar_skill.py
```
Upload the generated `dist/estudio-criativo.zip` in **Claude → Settings → Capabilities → Skills**.

---

## Slash Commands

| Command | Description |
|---|---|
| `/estudio` | Entry point: inspects incoming assets/links and runs the Production Briefing. |
| `/diario` | Generates today's multi-platform package, varying formats from recent history. |
| `/semana` | Builds a 7-day content calendar + produces the scheduled pieces. |
| `/carrossel` · `/vivo` | Static carousel (4:5 + PDF) or *Carrossel Vivo* (seamless-loop animated MP4 slides). |
| `/reel` · `/tiktok` | 9:16 vertical video with motion graphics, pacing checks, and synthesized soundtrack. |
| `/story` · `/status` · `/post` | Direct-response Stories, WhatsApp Status sequences, or single static posts. |
| `/fotos` | Turns a raw folder of photos into scored drafts, carousels, stories, and reels. |
| `/vitrine <url>` | Captures a live website, app, or GitHub repo and turns features into benefit-driven content. |
| `/cinema` | Cinematic AI video direction, storyboard, and LUT pipeline. |
| `/pesquisar` | Deep-dive trend & competitor research for original angles. |
| `/cliente <name>` | Scaffolds a new client workspace with `BRIEFING.md` and brand tokens. |

---

## Project Structure

```text
estudio-criativo/
├── nucleo/                 # Single source of truth for agents, commands & orchestrator
│   ├── ORQUESTRADOR.md
│   ├── papeis/             # 5 subagent definitions
│   └── comandos/           # 16 slash command definitions
├── squad/                  # Python media engine (squad.py + 19 specialized modules)
│   ├── squad.py            # CLI entrypoint (20 subcommands)
│   ├── sq_arte.py          # Static & multi-format carousel/post renderer
│   ├── sq_reel.py          # 9:16 motion graphics & video renderer
│   ├── sq_vivo.py          # Seamless-loop animated carousel renderer
│   ├── sq_audio.py         # 8-style procedural soundtrack synthesizer
│   ├── sq_cinema.py        # Cinematic direction & LUT pipeline
│   ├── sq_copy.py          # Anti-AI-slop copy linter
│   ├── sq_miniatura.py     # Thumbnail & feed readability checker
│   ├── sq_ritmo.py         # Video pacing & beat-sync analyzer
│   └── REFERENCIA.md       # Full JSON spec reference
├── .claude/                # Compiled Claude Code agents, commands & settings
├── .claude-plugin/         # Claude Code plugin marketplace manifest
├── plugin/                 # Packaged Claude Code plugin
├── .gemini/                # Compiled Gemini CLI agents & commands
├── clientes/               # Per-client briefings, brand kits, inputs & outputs
├── construir.py            # Compiles nucleo/ → Claude Code, Gemini CLI & prompts
├── empacotar_plugin.py     # Packages the Claude Code plugin
└── empacotar_skill.py      # Packages the Claude Chat/Cowork Skill
```

### Contributing to the Studio

Edit prompts or commands in `nucleo/`, never directly in `.claude/` or `.gemini/`. Then rebuild all targets:

```bash
python construir.py
python empacotar_skill.py
python empacotar_plugin.py
```

Contributions, new motion recipes, LUTs, layout templates, and bug reports are very welcome! Feel free to open an Issue or Pull Request.

---

## Author & License

Created by **André Mello** ([@mello152](https://github.com/mello152)).

Released under the [MIT License](LICENSE).
