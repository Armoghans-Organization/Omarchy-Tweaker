#!/usr/bin/env bash

set -Eeuo pipefail

# ─────────────────────────────────────────────
# Zen Browser Extension Installer
# Requires: bash, curl, python3, gum
# ─────────────────────────────────────────────

APP="Zen Browser"
AMO="https://addons.mozilla.org/firefox/downloads/latest"

# Extension ID -> AMO slug
declare -A EXTENSIONS=(
    ["uBlock0@raymondhill.net"]="ublock-origin"
    ["wappalyzer@crunchlabz.com"]="wappalyzer"
    ["addon@darkreader.org"]="darkreader"
    ["{7a7a4a92-a2a0-41d1-9fd7-1e92480d612d}"]="styl-us"
    ["{bbda042b-c350-4e85-8d81-bda0d6fbda81}"]="github-web-ide"
    ["{72bd91c9-3dc5-40a8-9b10-dec633c0873f}"]="enhanced-github"
    ["{c3c10168-4186-445c-9c5b-63f12b8e2c87}"]="cookie-editor"
    ["{a6c4a591-f1b2-4f03-b3ff-767e5bedf4e7}"]="user-agent-string-switcher"
    ["{bbb880ce-43c9-47ae-b746-c3e0096c5b76}"]="catppuccin-web-file-icons"
    ["similar-repositories-extension@mub.lol"]="simrepo"
    ["{7efbd09d-90ad-47fa-b91a-08c472bdf566}"]="fake-filler"
    ["foxyproxy@eric.h.jung"]="foxyproxy-standard"
    ["{b588f8ac-dbdf-4397-bcd7-3d29be2f17d7}"]="github-code-folding"
    ["jaswantk9177@gmail.com"]="json-viewer-pro"
    ["SaveImageAsType@d7om.dev"]="siat"
    ["{c668188a-f573-40af-a971-5f0e73a8d432}"]="gitzip-for-github"
    ["{41f9e51d-35e4-4b29-af66-422ff81c8b41}"]="disable-javascript"
    ["{12345678-1234-1234-1234-123456789012}"]="proton-pass"
)

TOTAL=${#EXTENSIONS[@]}

# ─────────────────────────────────────────────
# Dependencies
# ─────────────────────────────────────────────

for cmd in curl python3 gum; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        printf 'Missing dependency: %s\n' "$cmd"
        exit 1
    fi
done

# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

gum style \
    --border rounded \
    --border-foreground 212 \
    --padding "1 3" \
    --margin "1 0" \
    --bold \
    "🦊 ZEN BROWSER EXTENSION MANAGER" \
    "" \
    "Installing $TOTAL Firefox extensions" \
    "Checking existing installations first"

# ─────────────────────────────────────────────
# Detect profiles
# ─────────────────────────────────────────────

mapfile -t PROFILES < <(
python3 - <<'PY'
import configparser
import os

home = os.path.expanduser("~")

roots = [
    os.path.join(home, ".zen"),
    os.path.join(home, ".config", "zen"),
    os.path.join(
        home,
        ".var/app/app.zen_browser.zen/config/zen"
    ),
]

seen = set()

for root in roots:
    ini = os.path.join(root, "profiles.ini")

    if not os.path.isfile(ini):
        continue

    config = configparser.ConfigParser()
    config.read(ini)

    for section in config.sections():
        if not section.startswith("Profile"):
            continue

        path = config.get(section, "Path", fallback=None)

        if not path:
            continue

        if config.getint(section, "IsRelative", fallback=1):
            path = os.path.join(root, path)
        else:
            path = os.path.expanduser(path)

        path = os.path.realpath(path)

        if os.path.isdir(path) and path not in seen:
            seen.add(path)
            print(path)

PY
)

if ((${#PROFILES[@]} == 0)); then
    gum style --foreground 196 \
        "✗ No Zen profiles found."
    exit 1
fi

gum style --foreground 42 \
    "✓ Found ${#PROFILES[@]} Zen profile(s)"

for profile in "${PROFILES[@]}"; do
    gum style --foreground 245 "  → $profile"
done

# ─────────────────────────────────────────────
# Check if Zen is running
# ─────────────────────────────────────────────

if pgrep -fi 'zen-bin|zen-browser|/zen' >/dev/null 2>&1; then
    gum style --foreground 214 \
        "⚠ Zen might be running. Close it before continuing."

    gum confirm "Continue anyway?" || exit 0
fi

# ─────────────────────────────────────────────
# Temporary workspace
# ─────────────────────────────────────────────

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

declare -a MISSING=()
declare -a FAILED=()

INSTALLED=0
SKIPPED=0

# ─────────────────────────────────────────────
# Check extension IDs
# ─────────────────────────────────────────────

gum style --bold "Checking installed extensions..."

for id in "${!EXTENSIONS[@]}"; do
    found_in_all=true

    for profile in "${PROFILES[@]}"; do
        if ! python3 - "$profile" "$id" <<'PY'
import json
import os
import sys

profile, extension_id = sys.argv[1:]
extensions_dir = os.path.join(profile, "extensions")

# Check installed extension metadata.
metadata = os.path.join(profile, "extensions.json")

if os.path.isfile(metadata):
    try:
        with open(metadata, encoding="utf-8") as f:
            data = json.load(f)

        for addon in data.get("addons", []):
            if addon.get("id") == extension_id:
                sys.exit(0)
    except (ValueError, OSError):
        pass

# Check extension files/directories.
if os.path.isdir(extensions_dir):
    if os.path.exists(os.path.join(extensions_dir, extension_id)):
        sys.exit(0)

    if os.path.isfile(
        os.path.join(extensions_dir, extension_id + ".xpi")
    ):
        sys.exit(0)

sys.exit(1)
PY
        then
            found_in_all=false
            break
        fi
    done

    if "$found_in_all"; then
        ((SKIPPED+=1))
        gum style --foreground 42 "  ✓ Already installed: ${EXTENSIONS[$id]}"
    else
        MISSING+=("$id")
        gum style --foreground 214 "  + Missing: ${EXTENSIONS[$id]}"
    fi
done

# ─────────────────────────────────────────────
# Download missing extensions in parallel
# ─────────────────────────────────────────────

if ((${#MISSING[@]} == 0)); then
    gum style --foreground 42 \
        "✓ All extensions are already installed!"
    exit 0
fi

gum style --bold \
    "Downloading ${#MISSING[@]} missing extensions..."

declare -a PIDS=()
declare -a DOWNLOAD_IDS=()

for id in "${MISSING[@]}"; do
    slug="${EXTENSIONS[$id]}"
    file="$TMP/$id.xpi"

    curl -fLsS \
        --retry 2 \
        --connect-timeout 15 \
        --max-time 120 \
        "$AMO/$slug/latest.xpi" \
        -o "$file" \
        >"$TMP/$id.log" 2>&1 &

    PIDS+=("$!")
    DOWNLOAD_IDS+=("$id")
done

# Wait for all downloads.
for i in "${!PIDS[@]}"; do
    id="${DOWNLOAD_IDS[$i]}"

    if wait "${PIDS[$i]}" && [[ -s "$TMP/$id.xpi" ]]; then
        gum style --foreground 42 \
            "  ✓ Downloaded: ${EXTENSIONS[$id]}"
    else
        FAILED+=("$id")
        gum style --foreground 196 \
            "  ✗ Download failed: ${EXTENSIONS[$id]}"
    fi
done

# ─────────────────────────────────────────────
# Install into profiles
# ─────────────────────────────────────────────

gum style --bold "Installing extensions into Zen..."

for profile in "${PROFILES[@]}"; do
    mkdir -p "$profile/extensions"

    for id in "${MISSING[@]}"; do
        file="$TMP/$id.xpi"

        [[ -s "$file" ]] || continue

        # Only copy successfully downloaded files.
        if cp -f "$file" "$profile/extensions/$id.xpi"; then
            ((INSTALLED+=1))
        else
            gum style --foreground 196 \
                "  ✗ Failed to install $id"
        fi
    done

    # Configure Zen's profile extension startup scanning.
    USER_JS="$profile/user.js"
    MARKER="// zen-extension-installer"

    if ! grep -Fq "$MARKER" "$USER_JS" 2>/dev/null; then
        cat >> "$USER_JS" <<'EOF'

// zen-extension-installer
// Scan profile extension directory at startup.
user_pref("extensions.startupScanScopes", 1);
user_pref("extensions.autoDisableScopes", 14);
EOF
    fi

    gum style --foreground 42 \
        "  ✓ Configured: $(basename "$profile")"
done

# ─────────────────────────────────────────────
# Summary
# ─────────────────────────────────────────────

echo

gum style \
    --border rounded \
    --border-foreground 42 \
    --padding "1 3" \
    --bold \
    "INSTALLATION SUMMARY" \
    "" \
    "Total extensions: $TOTAL" \
    "Already installed: $SKIPPED" \
    "Installed copies: $INSTALLED" \
    "Download failures: ${#FAILED[@]}"

if ((${#FAILED[@]} > 0)); then
    gum style --foreground 196 "Failed downloads:"
    for id in "${FAILED[@]}"; do
        echo "  - ${EXTENSIONS[$id]}"
    done
fi

echo

gum style --foreground 42 --bold \
    "✓ Done! Restart Zen Browser to load the extensions."

gum style --foreground 245 \
    "Open about:addons to verify the installations."
