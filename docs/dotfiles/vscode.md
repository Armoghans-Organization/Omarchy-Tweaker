---
description: Usage guide for the bundled VSCode dotfiles and recommended extensions.
icon: material/microsoft-visual-studio-code
subtitle: VSCode dotfile guide
mermaid: true
---

# VSCode Dotfiles

This page documents the VSCode configuration bundled with Omarchy Tweaker. The catalog links
editor settings and custom CSS/JS assets into the user VSCode profile, then leaves extension
installation as an explicit, optional step.

For an explanation of the dotfile catalog system itself, see **[Dotfiles](../features/dotfiles.md)**.

!!! note "Catalog scope"
    The `Vscode` catalog only links the bundled VSCode files. It does not install VSCode,
    extensions, fonts, `xdg-open`, or the local Omarchy theme referenced by the settings.
    The catalog directory is named `Vscode`, so that is the name shown in the dotfiles
    confirmation prompt.

---

## What this custom setup gives you

The bundled setup configures VSCode for a Catppuccin Mocha-oriented desktop workflow:

- Catppuccin Mocha theme, VSCode Icons, and Fluent product icons.
- Hack Nerd Font / JetBrains Mono editor and terminal typography with ligatures.
- Compact tabs, centered layout, smooth scrolling, bracket pair guides, sticky scroll, and
  minimap disabled for a cleaner editor.

- Format-on-save defaults, ESLint/Prettier-friendly settings, and language-specific formatter
  mappings for common web, config, and scripting files.

- Integrated terminal tuned for Zsh, Nerd Font icons, and quiet bell behavior.
- File nesting, watcher/search excludes, Git autofetch/smart commit, and diff whitespace
  tolerance.

- Custom CSS/JS imports for title bar, activity bar, command palette blur, and a status-bar
  clock.

- Task shortcuts for common Git, Node, UV/Python, Hugo, and browser-open workflows.
- OmniCopilot / Claude Code sidebar defaults pointing to the local OmniRoute endpoint.

```mermaid
flowchart LR
    A[omarchy-tweaker dotfiles] --> B[Accept Vscode catalog]
    B --> C[~/.config/Code/User/settings.json]
    B --> D[~/.config/Code/User/custom.css]
    B --> E[~/.config/Code/User/custom.js]
    B --> F[~/.config/Code/User/tasks.json]
    C --> G[Editor, terminal, Git, AI settings]
    D --> H[Custom UI styling]
    E --> I[Command palette blur + clock]
    F --> J[Reusable task commands]
```

---

## Requirements

| Tool | Used for |
|---|---|
| `code` (VSCode) | The target application and `code --install-extension` CLI. |
| Hack Nerd Font / JetBrains Mono | Fonts referenced by settings and custom CSS. |
| `be5invis.vscode-custom-css` | Loads `custom.css` and `custom.js` through `vscode_custom_css.imports`. |
| `wl-copy` / Wayland clipboard tools | Terminal copy behavior expects a Linux desktop environment. |
| `git`, `npm`, `uv`, `hugo`, `xdg-open` | Optional, for bundled tasks. |
| OmniRoute | Optional, for `omnicopilot.baseUrl` (`http://omniroute.localhost`). |

!!! warning "Custom CSS/JS needs an extra step"
    The bundled `settings.json` points to `~/.config/Code/User/custom.css` and
    `~/.config/Code/User/custom.js`. After linking and installing the Custom CSS/JS extension,
    run its enable command in VSCode and reload the window. VSCode may show an "unsupported"
    warning because this extension patches the installation.

---

## Install and verify

Run the dotfiles command and accept the `Vscode` catalog:

```bash
omarchy-tweaker dotfiles
```

Check the linked files:

```bash
ls -l ~/.config/Code/User/settings.json
ls -l ~/.config/Code/User/custom.css
ls -l ~/.config/Code/User/custom.js
ls -l ~/.config/Code/User/tasks.json
```

Open VSCode and verify the settings were picked up:

```bash
code --list-extensions | head
```

If you use the custom CSS/JS extension, enable it from the Command Palette after installing
extensions, then reload VSCode.

---

## Linked files

| Bundled source | Destination | Purpose |
|---|---|---|
| `src/omarchy_tweaker/dotfiles/Vscode/settings.json` | `~/.config/Code/User/settings.json` | Main VSCode user settings. |
| `src/omarchy_tweaker/dotfiles/Vscode/custom.css` | `~/.config/Code/User/custom.css` | UI style overrides for title/activity/command center. |
| `src/omarchy_tweaker/dotfiles/Vscode/custom.js` | `~/.config/Code/User/custom.js` | Command palette blur and status-bar clock script. |
| `src/omarchy_tweaker/dotfiles/Vscode/tasks.json` | `~/.config/Code/User/tasks.json` | Reusable shell tasks. |

The catalog manifest is:

```text
src/omarchy_tweaker/dotfiles/Vscode/config.toml
```

It contains four `[symlink]` entries:

```toml
[symlink]
"settings.json" = "~/.config/Code/User/settings.json"
"custom.css" = "~/.config/Code/User/custom.css"
"custom.js" = "~/.config/Code/User/custom.js"
"tasks.json" = "~/.config/Code/User/tasks.json"
```

!!! warning "The destinations are symlinks"
    Editing files under `~/.config/Code/User/` writes through to the bundled catalog when the
    symlinks are active. For permanent personal changes, copy the catalog into a separate
    source or edit the checkout and rerun `omarchy-tweaker dotfiles`.

---

## Notable settings

| Area | What the bundled config does |
|---|---|
| Theme/UI | Catppuccin Mocha, VSCode Icons, Fluent icons, compact tabs, centered layout, no minimap. |
| Editor | Font ligatures, format on save, bracket pair colorization/guides, sticky scroll, smooth scrolling. |
| Terminal | Zsh default profile, Hack Nerd Font, cursor blink, no audible bell. |
| Files/Search | Trim trailing whitespace, final newline, file nesting, common build/vendor excludes. |
| Git | Smart commit, autofetch, sync prompt disabled, no confirm before sync. |
| AI | OmniCopilot base URL `http://omniroute.localhost`; Claude Code preferred in sidebar. |
| Privacy/Security | Telemetry off, manual updates, workspace trust disabled, extension recommendations ignored. |

Review the privacy and security values before applying them on a shared or sensitive machine.
The bundled config intentionally favors a personal local workflow.

---

## Bundled tasks

`tasks.json` provides quick commands from VSCode's Run Task UI:

- **Git:** init, pull, fetch, push.
- **Node/JS:** npm install, npm run dev, npm build.
- **Python/UV:** run Python file, run module, uv run file/module, uv sync, uv venv, uv add, uv pip freeze.
- **Hugo:** new site/post, server, build, module init/tidy/get.
- **Browser:** open localhost port, current file, project `index.html`, or a custom URL with `xdg-open`.

Tasks that need input use VSCode prompt inputs such as module name, site name, post name,
Python module, UV package, port, or custom URL.

---

## Recommended extensions

Install extensions after linking the dotfiles. The table below uses the VSCode CLI command
format:

```bash
code --install-extension <extension-id>
```

!!! tip "Install only what you use"
    Some entries overlap (multiple themes, multiple AI assistants, animation/CSS customizers).
    Pick the ones that match your workflow to avoid slow startup or conflicting UI behavior.

| Extension | What it is | Purpose | Install command |
|---|---|---|---|
| `anthropic.claude-code` | Claude Code extension | AI coding assistant/chat inside VSCode. | `code --install-extension anthropic.claude-code` |
| `be5invis.toml` | TOML language support | TOML syntax highlighting and editing support. | `code --install-extension be5invis.toml` |
| `be5invis.vscode-custom-css` | Custom CSS/JS loader | Applies bundled `custom.css` and `custom.js` to VSCode UI. | `code --install-extension be5invis.vscode-custom-css` |
| `bierner.markdown-mermaid` | Mermaid Markdown support | Renders Mermaid diagrams in Markdown previews. | `code --install-extension bierner.markdown-mermaid` |
| `bradlc.vscode-tailwindcss` | Tailwind CSS IntelliSense | Autocomplete, lint hints, and hover info for Tailwind classes. | `code --install-extension bradlc.vscode-tailwindcss` |
| `brandonkirbyson.vscode-animations` | VSCode Animations | UI animation effects (used by bundled animation settings). | `code --install-extension brandonkirbyson.vscode-animations` |
| `budparr.language-hugo-vscode` | Hugo language support | Syntax/support for Hugo templates and content workflows. | `code --install-extension budparr.language-hugo-vscode` |
| `christian-kohler.path-intellisense` | Path IntelliSense | Autocompletes file paths in imports and strings. | `code --install-extension christian-kohler.path-intellisense` |
| `diegosouzapw.omnicopilot` | OmniCopilot extension | Local/compatible AI assistant client (matches bundled OmniCopilot settings). | `code --install-extension diegosouzapw.omnicopilot` |
| `dotjoshjohnson.xml` | XML tools | XML formatting and editing utilities. | `code --install-extension dotjoshjohnson.xml` |
| `ecmel.vscode-html-css` | HTML/CSS IntelliSense | CSS class/id completion in HTML. | `code --install-extension ecmel.vscode-html-css` |
| `esbenp.prettier-vscode` | Prettier formatter | Formats supported files with Prettier. | `code --install-extension esbenp.prettier-vscode` |
| `formulahendry.auto-rename-tag` | Auto Rename Tag | Renames paired HTML/XML tags together. | `code --install-extension formulahendry.auto-rename-tag` |
| `formulahendry.code-runner` | Code Runner | Runs code snippets/files quickly. | `code --install-extension formulahendry.code-runner` |
| `foxundermoon.shell-format` | Shell formatter | Formats shell scripts/Dockerfiles/ignore files (used by settings). | `code --install-extension foxundermoon.shell-format` |
| `grapecity.gc-excelviewer` | Excel/CSV viewer | Opens spreadsheets and CSV-like files in a grid view. | `code --install-extension grapecity.gc-excelviewer` |
| `gruntfuggly.todo-tree` | Todo Tree | Finds TODO/FIXME-style comments across the workspace. | `code --install-extension gruntfuggly.todo-tree` |
| `igorsbitnev.error-gutters` | Error Gutters | Shows errors/warnings in the editor gutter. | `code --install-extension igorsbitnev.error-gutters` |
| `kamikillerto.vscode-colorize` | Colorize | Highlights color literals with their actual color. | `code --install-extension kamikillerto.vscode-colorize` |
| `mechatroner.rainbow-csv` | Rainbow CSV | Colors CSV/TSV columns and provides CSV tools. | `code --install-extension mechatroner.rainbow-csv` |
| `miguelsolorio.fluent-icons` | Fluent Icons | Product icon theme used by bundled settings. | `code --install-extension miguelsolorio.fluent-icons` |
| `ms-vscode-remote.remote-containers` | Dev Containers | Open folders/projects inside containers. | `code --install-extension ms-vscode-remote.remote-containers` |
| `ms-vscode-remote.remote-ssh` | Remote SSH | Develop on remote machines over SSH. | `code --install-extension ms-vscode-remote.remote-ssh` |
| `ms-vscode-remote.remote-ssh-edit` | Remote SSH Editing | Edit SSH config and remote-related files. | `code --install-extension ms-vscode-remote.remote-ssh-edit` |
| `ms-vscode.remote-explorer` | Remote Explorer | Unified UI for remote targets. | `code --install-extension ms-vscode.remote-explorer` |
| `oderwat.indent-rainbow` | Indent Rainbow | Colors indentation levels for readability. | `code --install-extension oderwat.indent-rainbow` |
| `piotrpalarz.vscode-gitignore-generator` | Gitignore Generator | Generates `.gitignore` files from templates. | `code --install-extension piotrpalarz.vscode-gitignore-generator` |
| `pranaygp.vscode-css-peek` | CSS Peek | Jump/peek from HTML classes/IDs to CSS definitions. | `code --install-extension pranaygp.vscode-css-peek` |
| `redhat.vscode-yaml` | YAML language support | YAML validation, completion, and schema support. | `code --install-extension redhat.vscode-yaml` |
| `shahilkumar.docxreader` | DOCX Reader | View Word documents inside VSCode. | `code --install-extension shahilkumar.docxreader` |
| `tal7aouy.rainbow-bracket` | Rainbow Brackets | Colors matching brackets (bundled settings disable its notice). | `code --install-extension tal7aouy.rainbow-bracket` |
| `tomoki1207.pdf` | PDF viewer | Opens PDF files inside VSCode. | `code --install-extension tomoki1207.pdf` |
| `usernamehw.errorlens` | Error Lens | Shows diagnostics inline at the end of lines. | `code --install-extension usernamehw.errorlens` |
| `vkrsi.code-screenshot` | Code Screenshot | Captures styled screenshots of selected code. | `code --install-extension vkrsi.code-screenshot` |
| `vscode-icons-team.vscode-icons` | VSCode Icons | File/folder icon theme used by bundled settings. | `code --install-extension vscode-icons-team.vscode-icons` |
| `willibrandon.caddyfile` | Caddyfile support | Syntax/support for Caddy server config files. | `code --install-extension willibrandon.caddyfile` |
| `wix.vscode-import-cost` | Import Cost | Shows imported package size inline in editor. | `code --install-extension wix.vscode-import-cost` |
| `yzhang.markdown-all-in-one` | Markdown All in One | Markdown shortcuts, TOC, list editing, and preview helpers. | `code --install-extension yzhang.markdown-all-in-one` |
| `zainchen.json` | JSON tools | JSON editing/viewing helpers. | `code --install-extension zainchen.json` |

### Bulk install

You can install the Marketplace extensions in one shell command:

```bash
xargs -n1 code --install-extension <<'EXTENSIONS'
anthropic.claude-code
be5invis.toml
be5invis.vscode-custom-css
bierner.markdown-mermaid
bradlc.vscode-tailwindcss
brandonkirbyson.vscode-animations
budparr.language-hugo-vscode
christian-kohler.path-intellisense
diegosouzapw.omnicopilot
dotjoshjohnson.xml
ecmel.vscode-html-css
esbenp.prettier-vscode
formulahendry.auto-rename-tag
formulahendry.code-runner
foxundermoon.shell-format
grapecity.gc-excelviewer
gruntfuggly.todo-tree
igorsbitnev.error-gutters
kamikillerto.vscode-colorize
mechatroner.rainbow-csv
miguelsolorio.fluent-icons
ms-vscode-remote.remote-containers
ms-vscode-remote.remote-ssh
ms-vscode-remote.remote-ssh-edit
ms-vscode.remote-explorer
oderwat.indent-rainbow
piotrpalarz.vscode-gitignore-generator
pranaygp.vscode-css-peek
redhat.vscode-yaml
shahilkumar.docxreader
tal7aouy.rainbow-bracket
tomoki1207.pdf
usernamehw.errorlens
vkrsi.code-screenshot
vscode-icons-team.vscode-icons
willibrandon.caddyfile
wix.vscode-import-cost
yzhang.markdown-all-in-one
zainchen.json
EXTENSIONS
```

---

## Troubleshooting

| Symptom | Check |
|---|---|
| Settings did not change | Confirm `~/.config/Code/User/settings.json` is a symlink to the catalog file and restart VSCode. |
| Icons/fonts look wrong | Install Hack Nerd Font / JetBrains Mono and the Fluent/VSCode Icons extensions. |
| Custom CSS/JS not applied | Install `be5invis.vscode-custom-css`, run its enable command, and reload VSCode. |
| Tasks fail | Install the command used by the task (`git`, `npm`, `uv`, `hugo`, `xdg-open`) and run from the right workspace. |
| OmniCopilot cannot connect | Start OmniRoute or change `omnicopilot.baseUrl` in settings. |
| Workspace trust prompts are missing | The bundled settings set `security.workspace.trust.enabled` to `false`; re-enable it if you need trust prompts. |
