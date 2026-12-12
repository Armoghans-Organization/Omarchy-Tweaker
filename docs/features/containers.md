---
description: Prepare Docker Compose projects and Caddy reverse proxies with Omarchy Tweaker.
icon: material/docker
subtitle: Docker container setup
mermaid: true
---

# Containers

The `containers` step sets up selected local Docker Compose services from the bundled catalog, prepares their runtime files under `~/Projects/Containers/`, wires Caddy local domains, and starts the services.

```bash
uv run omarchy-tweaker containers
```

---

## Why this exists

Running local services manually usually means repeating the same boring setup:

- copy compose files around
- create `.env` files and secrets
- remember ports and container names
- add reverse-proxy routes
- fix name conflicts from old containers

Omarchy Tweaker turns that into a guided, repeatable flow.

---

## Bundled container catalog

| Container | Purpose | Local domain(s) | Host port(s) | Data path(s) |
|---|---|---|---:|---|
| **Open WebUI** | Web UI for local LLM/chat workflows (Ollama + OpenAI-compatible backend) | `http://open-webui.localhost` | `6901` | `~/Projects/Containers/open-webui/data` |
| **Dockhand** | Docker management UI (containers/images/volumes) | `http://dockhand.localhost` | `6902` | `~/Projects/Containers/dockhand/data` |
| **OmniRoute** | Self-hosted AI proxy/gateway with dashboard + API + websocket | `http://omniroute.localhost`, `http://api.omniroute.localhost`, `http://ws.omniroute.localhost` | `6904` (dashboard), `6905` (API), `6906` (WS), `6379` (Redis localhost) | `~/Projects/Containers/omniroute/data`, `~/Projects/Containers/omniroute/redis` |
| **Atuin AI Server** | Atuin AI chat server (OpenAI-compatible style endpoints) | `http://atuin-ai.localhost`, `http://chat.atuin-ai.localhost`, `http://models.atuin-ai.localhost` | `6900` | config symlinks (see below) |
| **SnapOtter** | Self-hosted file processing suite (image/video/audio/PDF/docs, OCR/transcribe/AI jobs) | `http://snapotter.localhost` | `6907` (published to `127.0.0.1`) | `~/Projects/Containers/snapotter/data`, `pgdata`, `redisdata` |

!!! note "Local-only by design"
    The bundled Caddy routes use `*.localhost` domains and the services are configured for local/loopback access patterns (host networking or `127.0.0.1` port binds). This is meant for a personal local machine, not public internet exposure.

---

## Available custom domains (Caddy)

These are the local domains shipped by Omarchy Tweaker’s bundled Caddy configs.

### Container app domains

| Domain | Container | Proxies to | Caddy source |
|---|---|---|---|
| `http://open-webui.localhost` | Open WebUI | `127.0.0.1:6901` | `src/omarchy_tweaker/containers/open-webui/Caddyfile` |
| `http://dockhand.localhost` | Dockhand | `127.0.0.1:6902` | `src/omarchy_tweaker/containers/dockhand/Caddyfile` |
| `http://omniroute.localhost` | OmniRoute | `127.0.0.1:6904` (dashboard) | `src/omarchy_tweaker/containers/omniroute/Caddyfile` |
| `http://api.omniroute.localhost` | OmniRoute | `127.0.0.1:6905` (API) | `src/omarchy_tweaker/containers/omniroute/Caddyfile` |
| `http://ws.omniroute.localhost` | OmniRoute | `127.0.0.1:6906` (websocket) | `src/omarchy_tweaker/containers/omniroute/Caddyfile` |
| `http://atuin-ai.localhost` | Atuin AI Server | `127.0.0.1:6900` | `src/omarchy_tweaker/containers/atuin/Caddyfile` |
| `http://chat.atuin-ai.localhost` | Atuin AI Server | `127.0.0.1:6900` + rewrite `/api/cli/chat*` | `src/omarchy_tweaker/containers/atuin/Caddyfile` |
| `http://models.atuin-ai.localhost` | Atuin AI Server | `127.0.0.1:6900` + rewrite `/api/cli/models*` | `src/omarchy_tweaker/containers/atuin/Caddyfile` |
| `http://snapotter.localhost` | SnapOtter | `127.0.0.1:6907` | `src/omarchy_tweaker/containers/snapotter/Caddyfile` |

### Global/local utility domains (from global Caddyfile)

| Domain | Target | Status | Notes |
|---|---|---|---|
| `http://omarchy.localhost` | `127.0.0.1:80` | Enabled | Main Omarchy local route |
| `http://hugo.localhost` | `127.0.0.1:1313` | Enabled | Hugo dev server |
| `http://ollama.localhost` | `127.0.0.1:11434` | Enabled | Ollama API |
| `http://superbase-observer.localhost` | `127.0.0.1:6908` | Commented (example) | Uncomment in global Caddyfile if used |
| `http://claude-mem.localhost` | `127.0.0.1:37700` | Commented (example) | Uncomment in global Caddyfile if used |

!!! tip "Want a different domain?"
    Edit the corresponding `Caddyfile` in `src/omarchy_tweaker/containers/<container>/` (or the global one at `src/omarchy_tweaker/containers/Caddyfile`), then rerun `uv run omarchy-tweaker containers` to relink/update the managed Caddy snippets.

---

## What the `containers` step actually does

```mermaid
flowchart TD
    A[Load catalog from src/omarchy_tweaker/containers] --> B[Show container choices]
    B --> C{User selects containers?}
    C -- No --> Z[Skip]
    C -- Yes --> D[Prepare ~/Projects/Containers/<slug>]
    D --> E[Create missing directories from manifest]
    E --> F[Create .env from .env.example if missing]
    F --> G[Prompt for secrets / generate random values]
    G --> H[Create configured host symlinks]
    H --> I[Resolve Docker name conflicts]
    I --> J[Link Caddy routes + managed import block]
    J --> K[Enable/start Caddy if needed]
    K --> L[Docker compose up -d]
    L --> M[OmniRoute extras if selected]
    M --> N[Show summary]
```

### Safety and convenience behaviors

| Behavior | Details |
|---|---|
| **Catalog-driven** | Containers are discovered from bundled folders containing `docker-compose.yml` + optional `container.toml`, `.env.example`, `Caddyfile`. |
| **No blind overwrite of env** | If `.env` already exists, it is kept (and checked for unresolved placeholders/references). |
| **Secret generation** | Manifest-marked secrets can be generated randomly (e.g. tokens/passwords/keys) and written only to local `.env`. |
| **Symlink backup** | Existing destination files can be backed up before replacement. |
| **Container name conflict handling** | If a container name is already used by a different container, the step can stop and rename the old container (timestamped name) before starting the new one. |
| **Idempotent reruns** | Existing prepared files/symlinks can be reused; compose is re-applied with `up -d`. |

---

## Caddy integration (local custom domains)

This project uses **Caddy** as a local reverse proxy so you can open friendly domains like `http://open-webui.localhost` instead of remembering ports.

### How Caddy is wired

```mermaid
flowchart LR
    B[Browser] --> D1[open-webui.localhost]
    B --> D2[dockhand.localhost]
    B --> D3[omniroute.localhost / api / ws]
    B --> D4[atuin-ai.localhost / chat / models]
    B --> D5[snapotter.localhost]
    D1 --> C[Caddy]
    D2 --> C
    D3 --> C
    D4 --> C
    D5 --> C
    C --> P1[127.0.0.1:6901]
    C --> P2[127.0.0.1:6902]
    C --> P3[127.0.0.1:6904/6905/6906]
    C --> P4[127.0.0.1:6900]
    C --> P5[127.0.0.1:6907]
```

### What gets created/managed

| Item | Path | Purpose |
|---|---|---|
| Global Caddy routes file (bundled source) | `src/omarchy_tweaker/containers/Caddyfile` | Base local routes (Omarchy/Hugo/Ollama and optional commented routes) |
| Managed Caddy snippet dir | `~/.config/caddy/conf.d/omarchy-tweaker` | Stores global + per-container Caddy snippets as symlinks |
| Global snippet symlink | `~/.config/caddy/conf.d/omarchy-tweaker/00-global.caddy` | Linked from bundled global Caddyfile |
| Per-container snippet symlinks | `~/.config/caddy/conf.d/omarchy-tweaker/10-<slug>.caddy` | Linked from each container's `Caddyfile` |
| Host Caddyfile managed block | `~/.config/caddy/Caddyfile` | Imports `~/.config/caddy/conf.d/omarchy-tweaker/*.caddy` inside a marked Omarchy Tweaker block |

The managed block looks like this (conceptually):

```caddy
# >>> omarchy-tweaker containers >>>
import /home/<you>/.config/caddy/conf.d/omarchy-tweaker/*.caddy
# <<< omarchy-tweaker containers <<<
```

### Example container Caddyfile (OmniRoute)

```caddy
http://omniroute.localhost {
    encode zstd gzip
    reverse_proxy 127.0.0.1:6904
}

http://api.omniroute.localhost {
    encode zstd gzip
    reverse_proxy 127.0.0.1:6905
}

http://ws.omniroute.localhost {
    encode zstd gzip
    reverse_proxy 127.0.0.1:6906
}
```

### How to customize domains/ports safely

1. Edit the container `.env.example` / manifest defaults (or the prepared `.env` in `~/Projects/Containers/<slug>/` for local-only changes).
2. Edit the matching Caddyfile route target/domain.
3. If you change a container port, keep the Caddy reverse proxy target in sync.
4. Re-run `uv run omarchy-tweaker containers`.

!!! warning "Keep Caddy and service ports aligned"
    If `open-webui` listens on `6901` but Caddy still proxies to `6901` while your app moved to another port, the domain will return a bad gateway.

---

## Per-container details (what you get)

## Open WebUI

**What it is:** A local web interface for chatting with models.

**Image / runtime:**

* Image: `ghcr.io/open-webui/open-webui:slim`
* Container name: `OpenWebUi`
* Network mode: `host`
* Port: `6901`

**Local URL:** `http://open-webui.localhost`

**Environment variables (`.env.example`):**

| Variable | Default / example | Meaning |
|---|---|---|
| `PORT` | `6901` | WebUI listen port |
| `WEBUI_SECRET_KEY` | placeholder | Secret key (can be generated) |
| `ENABLE_EASTER_EGGS` | `true` | UI fun toggle |
| `FORWARDED_ALLOW_IPS` | `127.0.0.1` | Trusted proxy IPs |
| `OLLAMA_BASE_URL` | `http://ollama.localhost` | Ollama endpoint |
| `OMNIROUTE_URL` | `http://omniroute.localhost` | OpenAI-compatible backend endpoint |

**Persistent data:** `~/Projects/Containers/open-webui/data` -> mounted to `/app/backend/data`

**Good to know:** Open WebUI is prewired to use your local Ollama domain and OmniRoute domain.

---

## Dockhand

**What it is:** A web UI for managing Docker.

**Image / runtime:**

* Image: `fnsys/dockhand:latest`
* Container name: `dockhand`
* Network mode: `host`
* Port: `6902`

**Local URL:** `http://dockhand.localhost`

**Environment variables:**

| Variable | Default / example | Meaning |
|---|---|---|
| `PORT` | `6902` | Dockhand listen port |

**Volumes:**

* `~/Projects/Containers/dockhand/data:/app/data`
* `/var/run/docker.sock:/var/run/docker.sock` (lets Dockhand manage Docker)

!!! warning "Docker socket access"
    Mounting `/var/run/docker.sock` gives Dockhand control over Docker on your machine. This is convenient, but it is powerful. Only use it on a trusted local system.

---

## OmniRoute

**What it is:** A self-hosted AI proxy/gateway (dashboard + API + websocket) for routing model/provider requests.

**Services:** `omniroute` + `redis`

**Images / runtime:**

* OmniRoute: `diegosouzapw/omniroute:latest` (host network)
* Redis: `docker.io/library/redis:8.6.5-alpine` (bridge network, bound to `127.0.0.1:6379`)

**Local URLs / ports:**

| Domain | Port | Purpose |
|---|---:|---|
| `http://omniroute.localhost` | `6904` | Dashboard |
| `http://api.omniroute.localhost` | `6905` | API |
| `http://ws.omniroute.localhost` | `6906` | Live WebSocket |

**Important `.env` values:**

| Variable | Purpose |
|---|---|
| `HOST_NODE_BIN` | Host Node bin dir mounted for CLI discovery (auto-detected when possible) |
| `DASHBOARD_PORT` / `API_PORT` / `LIVE_WS_PORT` | Service ports |
| `API_HOST` / `LIVE_WS_HOST` | Bind addresses (defaults to loopback) |
| `OMNIROUTE_WS_BRIDGE_SECRET` | Secret for WS bridge (generated) |
| `REQUIRE_API_KEY` | Protect `/v1` API with key/auth |
| `NEXT_PUBLIC_BASE_URL` | Browser-facing dashboard origin (`http://omniroute.localhost`) |
| `NEXT_PUBLIC_LIVE_WS_PUBLIC_URL` | Browser-facing WS URL |
| `LIVE_WS_ALLOWED_ORIGINS` | Allowed dashboard origin for WS |

### OmniRoute special setup flow (extra automation)

When you select OmniRoute, the containers step can also do this:

```mermaid
flowchart TD
    A[OmniRoute selected] --> B[Detect host Node bin]
    B --> C[Ensure omniroute CLI installed/updated via npm]
    C --> D[Run discover.sh to generate compose.agents.yaml]
    D --> E[Prepare writable data dir permissions]
    E --> F[Start compose]
    F --> G[Wait/read bootstrap token from logs]
    G --> H[Offer to save CLI env exports to ~/.zshrc]
```

**What that means in practice:**

* It can install/update the global `omniroute` CLI (`npm install -g omniroute`) if needed.
* It runs `discover.sh` in the container folder to generate `compose.agents.yaml` (agent config mounts / CLI discovery helpers).
* It shows the **one-time onboarding bootstrap token** from container logs after startup (or tells you how to fetch it).
* It can add exports like `OMNIROUTE_BASE_URL` to your `~/.zshrc` (managed block), so the local CLI points at the container API.

!!! tip "Onboarding token"
    If the token is not visible yet, open the onboarding page (`http://omniroute.localhost/dashboard/onboarding`) and start the wizard. The token is printed in container logs after onboarding starts.

---

## Atuin AI Server

**What it is:** Atuin AI chat server setup.

**Image / runtime:**

* Image: `ghcr.io/atuinsh/atuin-ai-server:latest`
* Container name: `Atuin-Ai`
* Network mode: `host`
* Port: `6900`

**Local URLs:**

* `http://atuin-ai.localhost`
* `http://chat.atuin-ai.localhost` (rewrites to `/api/cli/chat`)
* `http://models.atuin-ai.localhost` (rewrites to `/api/cli/models`)

**Manifest extras:**

* Generates `AUTH_TOKEN`
* Creates symlinks:
    - `./config.toml` -> `~/.config/atuin-ai-server/config.toml`
    - `./atuin.toml` -> `~/.config/atuin/config.toml`

**`.env` variables:**

| Variable | Purpose |
|---|---|
| `AUTH_TOKEN` | Auth token for Atuin clients (can be generated) |
| `ATUIN_API_KEY` | API key for your host OmniRoute instance |

**Caddy behavior note:** the Atuin Caddyfile includes path rewrites so the `chat.*` and `models.*` domains map to the API endpoints.

---

## SnapOtter

**What it is:** A self-hosted file-processing suite (conversion, compression, OCR, transcription, local AI workflows).

**Services:** `snapotter` + `postgres` + `redis`

**Local URL:** `http://snapotter.localhost` (Caddy -> `127.0.0.1:6907`)

**Runtime notes:**

* SnapOtter container listens internally on `1349`, published as `127.0.0.1:6907:1349`
* Uses internal Docker network `snapotter-internal`
* PostgreSQL and Redis use healthchecks

**`.env` highlights:**

| Variable | Purpose |
|---|---|
| `PORT` | Host-side port (6907) |
| `SNAPOTTER_USERNAME` / `SNAPOTTER_PASSWORD` | First-login credentials (`SNAPOTTER_PASSWORD` can be generated) |
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | Postgres credentials/db |
| `FILE_MAX_AGE_HOURS` / `CLEANUP_INTERVAL_MINUTES` | Cleanup behavior |
| `MAX_UPLOAD_SIZE_MB`, `MAX_BATCH_SIZE`, `CONCURRENT_JOBS` | Processing limits |

**Persistent data:** `data/`, `pgdata/`, `redisdata/` under `~/Projects/Containers/snapotter/`

---

## Files and folders created by the containers step

```text
~/Projects/Containers/
├── open-webui/
│   ├── docker-compose.yml
│   ├── .env                 # created from .env.example (if missing)
│   └── data/
├── dockhand/
│   ├── docker-compose.yml
│   ├── .env
│   └── data/
├── omniroute/
│   ├── docker-compose.yml
│   ├── .env
│   ├── data/
│   ├── redis/
│   └── compose.agents.yaml  # generated when discover.sh runs
├── atuin/
│   ├── docker-compose.yml
│   ├── .env
│   └── config files / symlink targets
└── snapotter/
    ├── docker-compose.yml
    ├── .env
    ├── data/
    ├── pgdata/
    └── redisdata/

~/.config/caddy/
├── Caddyfile                                  # host caddyfile (managed block inserted)
└── conf.d/omarchy-tweaker/
    ├── 00-global.caddy                        # symlink to bundled global Caddyfile
    ├── 10-open-webui.caddy                    # per selected container
    └── ...
```

---

## Common commands (manual operations)

```bash
# Run the guided setup step
uv run omarchy-tweaker containers

# Check container status (example)
docker ps

# See logs for OmniRoute
docker logs omniroute --tail 100

# Get OmniRoute bootstrap token manually
docker logs omniroute | grep BOOTSTRAP

# Check Caddy
systemctl status caddy
sudo caddy validate --config /etc/caddy/Caddyfile  # if applicable on your setup
```

!!! note "Caddy service name/paths"
    Omarchy setups can vary slightly. Omarchy Tweaker attempts to start/enable Caddy using the system’s service setup when needed and reports errors clearly if it cannot.

---

## Troubleshooting

| Problem | Likely cause | What to do |
|---|---|---|
| `docker`/`docker compose` not found | Docker not installed | Install Docker + Compose plugin, then rerun |
| Caddy domain doesn’t open | Caddy not running or config not loaded | Check `systemctl status caddy`, rerun containers step, inspect Caddy logs |
| Port already in use | Another service/container bound to the port | Stop conflicting service or change port in `.env`/compose (advanced) |
| Name conflict | Existing container has same name | Let the step rename it, or clean old containers manually |
| OmniRoute token not shown | Onboarding not started yet / logs not ready | Open onboarding URL and start wizard, then run `docker logs omniroute \| grep BOOTSTRAP` |
| OmniRoute CLI not installed | npm/node missing or install declined | Install Node/npm, rerun step or run `npm install -g omniroute` |
| SnapOtter login fails | Wrong first-login password in `.env` | Check `~/Projects/Containers/snapotter/.env` and container logs |

---

## Security notes

- These services are intended for **local personal use**.
- Caddy routes are `http://*.localhost` in the bundled config.
- Secrets generated for `.env` files are written locally.
- Dockhand mounts the Docker socket (powerful access). Keep it local/trusted.
- Do not expose these services publicly without adding proper auth/TLS/firewalling.
