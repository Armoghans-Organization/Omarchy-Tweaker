#!/usr/bin/env bash

set -Eeuo pipefail

# ╭────────────────────────────────────────────╮
# │       CHROME / CHROMIUM EXTENSION MANAGER   │
# ╰────────────────────────────────────────────╯

UPDATE_URL="https://clients2.google.com/service/update2/crx"
POLICY_FILE="gum-managed-extensions.json"

declare -A EXTENSIONS=(
    ["eimadpbcbfnmbkopoojfekhnkhdbieeh"]="Dark Reader"
    ["bnjjngeaknajbdcgpfkgnonkmififhfo"]="Fake Filler"
    ["lefcpjbffalgdcdgidjdnmabfenecjdf"]="GitHub Code Folding"
    ["adjiklnjodbiaioggfpbpkhbfcnhgkfe"]="GitHub Web IDE"
    ["diilnnhpcdjhhkjcbdljaonhmhapadap"]="GitHub Writer"
    ["ffabmkklhbepgcgfonabamgnfafbdlkn"]="GitZip for GitHub"
    ["eifflpmocdbdmepbjaopkkhbfmdgijcc"]="JSON Viewer Pro"
    ["gabfmnliflodkdafenbcpjdlppllnemd"]="Save Image as Type"
    ["lnjaiaapbakfhlbjenjkhffcdpoompki"]="Catppuccin Web File Icons"
    ["gppongmhjkpfnbhagpmjfkannfbllamg"]="Wappalyzer"
    ["jieoogmcigenidbkgnkaakagdnlnieap"]="SimRepo"
    ["clngdbkpkpeebahjckkjfobafhncgmne"]="Stylus"
    ["anlikcnbgdeidpacdbdljnabclhahhmd"]="Enhanced GitHub"
)

TOTAL=${#EXTENSIONS[@]}

# ─────────────────────────────────────────────
# Dependencies
# ─────────────────────────────────────────────

for cmd in gum python3 sudo; do
    command -v "$cmd" >/dev/null 2>&1 || {
        echo "Missing dependency: $cmd"
        exit 1
    }
done

gum style \
    --border rounded \
    --border-foreground 212 \
    --padding "1 3" \
    --bold \
    "🌐 CHROME EXTENSION MANAGER" \
    "" \
    "$TOTAL extensions to manage"

# ─────────────────────────────────────────────
# Browser detection
# ─────────────────────────────────────────────

declare -a AVAILABLE=()

if command -v google-chrome >/dev/null 2>&1 ||
   command -v google-chrome-stable >/dev/null 2>&1 ||
   command -v google-chrome-beta >/dev/null 2>&1; then
    AVAILABLE+=("Google Chrome")
fi

if command -v chromium >/dev/null 2>&1 ||
   command -v chromium-browser >/dev/null 2>&1; then
    AVAILABLE+=("Chromium")
fi

if ((${#AVAILABLE[@]} == 0)); then
    gum style --foreground 196 \
        "✗ Neither Google Chrome nor Chromium was detected."
    exit 1
fi

gum style --bold "Detected browsers:"

for browser in "${AVAILABLE[@]}"; do
    gum style --foreground 42 "  ✓ $browser"
done

# ─────────────────────────────────────────────
# Select browsers
# ─────────────────────────────────────────────

if ((${#AVAILABLE[@]} > 1)); then
    mapfile -t SELECTED < <(
        gum choose --no-limit \
            --header "Select browsers to configure:" \
            "${AVAILABLE[@]}"
    )

    ((${#SELECTED[@]} > 0)) || exit 0
else
    SELECTED=("${AVAILABLE[@]}")
fi

# ─────────────────────────────────────────────
# Browser paths
# ─────────────────────────────────────────────

get_paths() {
    case "$1" in
        "Google Chrome")
            PROFILE_ROOT="$HOME/.config/google-chrome"
            POLICY_DIR="/etc/opt/chrome/policies/managed"
            ;;
        "Chromium")
            PROFILE_ROOT="$HOME/.config/chromium"
            POLICY_DIR="/etc/chromium/policies/managed"
            ;;
    esac
}

# ─────────────────────────────────────────────
# Check browser process
# ─────────────────────────────────────────────

if pgrep -x chrome >/dev/null 2>&1 ||
   pgrep -x chromium >/dev/null 2>&1 ||
   pgrep -x google-chrome >/dev/null 2>&1; then

    gum style --foreground 214 \
        "⚠ Close Chrome / Chromium before continuing."

    gum confirm "Continue anyway?" || exit 0
fi

# ─────────────────────────────────────────────
# Temporary files
# ─────────────────────────────────────────────

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# ─────────────────────────────────────────────
# Process selected browsers
# ─────────────────────────────────────────────

for browser in "${SELECTED[@]}"; do

    get_paths "$browser"

    gum style \
        --foreground 212 \
        --bold \
        "" \
        "━━━ $browser ━━━"

    # Check installed extension IDs in all profiles.
    mapfile -t MISSING < <(
        python3 - "$PROFILE_ROOT" <<'PY'
import json
import os
import sys

root = sys.argv[1]

extensions = [
    "eimadpbcbfnmbkopoojfekhnkhdbieeh",
    "bnjjngeaknajbdcgpfkgnonkmififhfo",
    "lefcpjbffalgdcdgidjdnmabfenecjdf",
    "adjiklnjodbiaioggfpbpkhbfcnhgkfe",
    "diilnnhpcdjhhkjcbdljaonhmhapadap",
    "ffabmkklhbepgcgfonabamgnfafbdlkn",
    "eifflpmocdbdmepbjaopkkhbfmdgijcc",
    "gabfmnliflodkdafenbcpjdlppllnemd",
    "lnjaiaapbakfhlbjenjkhffcdpoompki",
    "gppongmhjkpfnbhagpmjfkannfbllamg",
    "jieoogmcigenidbkgnkaakagdnlnieap",
    "clngdbkpkpeebahjckkjfobafhncgmne",
    "anlikcnbgdeidpacdbdljnabclhahhmd",
]

profiles = []

if os.path.isdir(root):
    for name in os.listdir(root):
        path = os.path.join(root, name)

        if name == "Default" or name.startswith("Profile "):
            if os.path.isfile(os.path.join(path, "Preferences")):
                profiles.append(path)

# No existing profiles: configure all extensions.
if not profiles:
    for extension in extensions:
        print(extension)
    sys.exit(0)

installed = {profile: set() for profile in profiles}

for profile in profiles:
    prefs = os.path.join(profile, "Preferences")

    try:
        with open(prefs, encoding="utf-8") as f:
            data = json.load(f)

        settings = data.get("extensions", {}).get("settings", {})
        installed[profile] = set(settings.keys())

    except (OSError, ValueError):
        pass

for extension in extensions:
    # Skip only when installed in EVERY detected profile.
    if not all(
        extension in installed[profile]
        for profile in profiles
    ):
        print(extension)
PY
    )

    SKIPPED=$((TOTAL - ${#MISSING[@]}))

    gum style --foreground 42 \
        "✓ Already installed in all profiles: $SKIPPED"

    if ((${#MISSING[@]} == 0)); then
        gum style --foreground 42 \
            "✓ All extensions are already installed."
        continue
    fi

    gum style --foreground 214 \
        "Missing extensions: ${#MISSING[@]}"

    # Generate managed extension policy.
    python3 - "$TMP/policy.json" "$UPDATE_URL" \
        "${MISSING[@]}" <<'PY'
import json
import sys

output, update_url, *ids = sys.argv[1:]

policy = {
    "ExtensionSettings": {
        extension_id: {
            "installation_mode": "normal_installed",
            "update_url": update_url
        }
        for extension_id in ids
    }
}

with open(output, "w") as f:
    json.dump(policy, f, indent=2)
    f.write("\n")
PY

    gum style --bold "Extensions to install:"

    for id in "${MISSING[@]}"; do
        gum style --foreground 245 \
            "  + ${EXTENSIONS[$id]}"
    done

    echo

    gum confirm "Apply managed extension policy to $browser?" || continue

    # Install managed policy.
    sudo mkdir -p "$POLICY_DIR"

    sudo install -m 0644 \
        "$TMP/policy.json" \
        "$POLICY_DIR/$POLICY_FILE"

    gum style --foreground 42 \
        "✓ Policy applied successfully!"
done

# ─────────────────────────────────────────────
# Final summary
# ─────────────────────────────────────────────

echo

gum style \
    --border rounded \
    --border-foreground 42 \
    --padding "1 3" \
    --bold \
    "🎉 CONFIGURATION FINISHED" \
    "" \
    "Browsers processed: ${#SELECTED[@]}" \
    "Extensions configured: $TOTAL" \
    "" \
    "Restart your browser to apply changes."

gum style --foreground 245 \
    "Check chrome://policy and chrome://extensions"
