---
description: Configure bundled AI tool configs, shared agent skills, and optional local Ollama models.
icon: material/robot-outline
subtitle: AI tools and local models
mermaid: true
---

# AI setup

The `ai` command links bundled AI configuration into your home directory, makes the shared
agent instructions and skills available globally, and can optionally pull selected local
Ollama models.

```bash
omarchy-tweaker ai
```

!!! info "At a glance"
    - **Also available as:** part of no default startup step (run the command directly)
    - **Requires:** interactive TTY
    - **Source:** `src/omarchy_tweaker/AI/` (override: `OMARCHY_TWEAKER_AI_DIR`)

---

## What it configures

### Shared agent files

| Source | Destination | Purpose |
|:--|:--|:--|
| `AI/AGENTS.md` | `~/.agent/AGENTS.md` | Global agent instructions |
| `AI/skills/` | `~/.agent/skills/` | Shared skill catalog (linked as a directory when possible) |

### Tool configs

| Tool | Source | Destination |
|:--|:--|:--|
| OpenCode | `AI/opencode/opencode.json` | `~/.config/opencode/opencode.json` |
| OpenCode | `AI/opencode/cli.json` | `~/.config/opencode/cli.json` |
| OpenCode | `AI/AGENTS.md` | `~/.config/opencode/AGENTS.md` |
| Claude Code | `AI/claude/settings.json` | `~/.claude/settings.json` |
| Claude Code | `AI/AGENTS.md` | `~/.claude/AGENTS.md` |

Existing conflicting destinations are replaced with symlinks so the bundled config remains the
source of truth.

---

## Ollama models

The command can pull selected local models with `ollama pull <model>`:

- `qwen3:1.7b`
- `qwen2.5-coder:1.5b`
- `qwen2.5-coder:0.5b`
- `qwen:0.5b`
- `tinyllama:latest`
- `tinyllama:1.1b`
- `dolphin-phi:2.7b-v2.6-q3_K_S`

Each model is selected individually. If `ollama` is not installed, model pulls are skipped with
a warning.

---

## Related tool installs

Some AI tooling is installed separately. The command prints these reference commands:

```bash
npm install -g @superbased/observer
npx claude-mem install --ide opencode
```

Run them manually when you want those tools installed.

---

## Custom local domains (Caddy)

The global Caddy config bundled for containers (`src/omarchy_tweaker/containers/Caddyfile`)
includes local routes such as `omarchy.localhost`, `hugo.localhost`, and `ollama.localhost`.
It also includes a `claude-mem.localhost` route for the claude-mem viewer on
`127.0.0.1:37700`.

If you want additional local domains for AI tools (for example, an Observer UI), add a site
block to the global Caddyfile and keep the upstream port in sync with the tool's actual listen
port, then validate/reload Caddy:

```bash
caddy fmt --overwrite /etc/caddy/Caddyfile
caddy validate --config /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

!!! warning "Only add known ports"
    Do not guess upstream ports. Add a custom domain only when you know the local service port
    and the service is bound to loopback.

---

## Safety notes

- Runs only in an interactive terminal.
- Replaces conflicting destination paths with symlinks (no backups).
- Model pulls can take a long time and use disk/network bandwidth.
- The command does not install Ollama itself; it only calls `ollama pull` when available.
