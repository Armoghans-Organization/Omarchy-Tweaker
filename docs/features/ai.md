---
description: Link bundled AI tool configs, shared agent skills, and optionally pull local Ollama models.
icon: material/robot-outline
subtitle: AI tools and local models
mermaid: true
---

# AI Tools

The `ai` step links bundled AI configuration files/skills into your home directory and can optionally pull selected local Ollama models.

```bash
uv run omarchy-tweaker ai
```

---

## What it can configure

| Area | What gets linked | Destination |
|---|---|---|
| **Shared agent context** | Bundled `AGENTS.md` | `~/.agent/AGENTS.md` (and also copied/linked per tool config where defined) |
| **Shared skills** | Bundled `skills/` directory or per-skill links | `~/.agent/skills/` |
| **OpenCode** | `opencode.json`, `cli.json`, `AGENTS.md` | `~/.config/opencode/` |
| **Claude Code** | `settings.json`, `AGENTS.md` | `~/.claude/` |
| **Ollama models (optional)** | `ollama pull <model>` for selected models | Local Ollama model store |

> The exact tool catalog comes from `src/omarchy_tweaker/functions/ai.py`.

---

## Flow

```mermaid
flowchart TD
    A[Run ai step] --> B{Link shared agent files + skills?}
    B -- Yes --> C[Link ~/.agent/AGENTS.md and skills]
    B -- No --> D[Skip shared links]
    C --> E[Select AI tools to configure]
    D --> E
    E --> F[Link selected tool configs]
    F --> G{Configure Ollama models?}
    G -- No --> H[Done]
    G -- Yes --> I{ollama installed?}
    I -- No --> J[Warn and skip model pulls]
    I -- Yes --> K[Select models]
    K --> L[ollama pull each selected model]
    L --> H
    J --> H
```

---

## Bundled Ollama model options

These models are offered for selection (you choose which ones to pull):

| Model | Why you might pick it |
|---|---|
| `qwen3:1.7b` | Small general model |
| `qwen2.5-coder:1.5b` | Small coding model |
| `qwen2.5-coder:0.5b` | Very small coding model |
| `qwen:0.5b` | Very small general model |
| `tinyllama:latest` | Tiny local test model |
| `tinyllama:1.1b` | Tiny local test model |
| `dolphin-phi:2.7b-v2.6-q3_K_S` | Small quantized model option |

!!! warning "Model downloads can be large/slow"
    `ollama pull` downloads model data. Only pull models you actually want.

---

## Example session

```text
󰚩 AI Tool Setup
? Link shared AI agent files (~/.agent/AGENTS.md and skills)? (Y/n)
? Select AI tools to configure: OpenCode, Claude Code
? Configure Ollama local models? (y/N)
```

## Manual optional commands shown by the step

```bash
npm install -g @superbased/observer
npx claude-mem install --ide opencode
```

These are displayed as optional manual install commands (not auto-run by the step).

## Troubleshooting

| Issue | Cause | Fix |
|---|---|---|
| Symlink failed | Path permissions/conflict | Check destination path and permissions |
| `ollama` not found | Ollama not installed | Install Ollama, then rerun `ai` |
| Model pull fails | Network/disk/model name issue | Retry; check `ollama list` and disk space |
| Tool config not picked up | App reads different path | Verify the app’s expected config location |
