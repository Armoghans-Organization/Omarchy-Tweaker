#!/usr/bin/env bash

set -Eeuo pipefail

REPO_URL="https://github.com/Get-Winfig/winfig-wallpaper"
WALLPAPER_DIR="$HOME/Pictures/Wallpapers"

# ─────────────────────────────────────────────
# Dependencies
# ─────────────────────────────────────────────

for cmd in git gum; do
    command -v "$cmd" >/dev/null 2>&1 || {
        echo "Missing dependency: $cmd"
        exit 1
    }
done

# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────

gum style \
    --border rounded \
    --border-foreground 212 \
    --padding "1 3" \
    --bold \
    "🖼️ WALLPAPER REPOSITORY MANAGER" \
    "" \
    "Get-Winfig Wallpapers"

mkdir -p "$HOME/Pictures"

# ─────────────────────────────────────────────
# Clone or update
# ─────────────────────────────────────────────

if [[ ! -d "$WALLPAPER_DIR/.git" ]]; then

    if [[ -e "$WALLPAPER_DIR" ]]; then
        gum style --foreground 196 \
            "✗ Directory exists but is not a Git repository:"
        gum style "$WALLPAPER_DIR"
        exit 1
    fi

    gum style --foreground 214 \
        "↓ Wallpapers repository not found. Cloning..."

    if git clone --depth=1 "$REPO_URL" "$WALLPAPER_DIR"; then
        gum style --foreground 42 \
            "✓ Wallpapers cloned successfully!"
    else
        gum style --foreground 196 \
            "✗ Clone failed."
        exit 1
    fi

else

    gum style --foreground 214 \
        "↻ Existing repository detected. Checking for updates..."

    cd "$WALLPAPER_DIR"

    # Verify expected repository.
    ORIGIN=$(git remote get-url origin)

    if [[ "${ORIGIN%.git}" != "${REPO_URL%.git}" ]]; then
        gum style --foreground 196 \
            "✗ This directory belongs to another repository."
        exit 1
    fi

    # Fetch latest changes.
    git fetch --depth=1 origin

    BRANCH=$(git symbolic-ref --short HEAD 2>/dev/null || true)

    if [[ -z "$BRANCH" ]]; then
        gum style --foreground 196 \
            "✗ Detached HEAD detected. Cannot safely update."
        exit 1
    fi

    REMOTE_BRANCH="origin/$BRANCH"

    if ! git show-ref --verify --quiet "refs/remotes/$REMOTE_BRANCH"; then
        gum style --foreground 196 \
            "✗ Remote branch not found: $REMOTE_BRANCH"
        exit 1
    fi

    LOCAL_COMMIT=$(git rev-parse HEAD)
    REMOTE_COMMIT=$(git rev-parse "$REMOTE_BRANCH")

    if [[ "$LOCAL_COMMIT" == "$REMOTE_COMMIT" ]]; then
        gum style --foreground 42 \
            "✓ Wallpapers are already up to date!"
    else
        gum style --foreground 214 \
            "↓ Updates available. Updating wallpapers..."

        # Avoid overwriting local modifications.
        if [[ -n "$(git status --porcelain)" ]]; then
            gum style --foreground 196 \
                "✗ Local changes detected. Skipping update."
            exit 1
        fi

        git merge --ff-only "$REMOTE_BRANCH"

        gum style --foreground 42 \
            "✓ Wallpapers updated successfully!"
    fi

fi

# ─────────────────────────────────────────────
# Summary
# ─────────────────────────────────────────────

echo

gum style \
    --border rounded \
    --border-foreground 42 \
    --padding "1 3" \
    --bold \
    "WALLPAPERS READY" \
    "" \
    "Location: $WALLPAPER_DIR"

gum style --foreground 245 \
    "Repository: Get-Winfig/winfig-wallpapers"
