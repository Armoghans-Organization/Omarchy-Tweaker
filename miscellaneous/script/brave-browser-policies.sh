#!/usr/bin/env bash

set -Eeuo pipefail

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Brave / Brave Origin Policy Manager
# Applies selected Brave + Chromium enterprise policies.
# Requires: gum, python3, sudo
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

POLICY_FILE="omarchy-browser-policies.json"

# Requested policies included only when currently available on Linux.
# Sources:
# - Brave policy definitions: github.com/brave/brave-core .../policy_definitions/BraveSoftware
# - Chromium policy templates: chromeenterprise.google/policies/ and chromium policy_definitions
#
# Excluded from requested list:
# - GeminiSettings: Chromium policy exists but is not supported on Linux (supported on
#   Windows/macOS/iOS/ChromeOS/Android; Linux is future_on in source).
POLICY_JSON=$(cat <<'JSON'
{
  "BraveAIChatEnabled": false,
  "BuiltInAIAPIsEnabled": false,
  "DevToolsGenAiSettings": 2,
  "HelpMeWriteSettings": 2,
  "BraveTrackingQueryParametersFilteringEnabled": true,
  "DeletingUndecryptablePasswordsEnabled": false,
  "SyncDisabled": true,
  "BrowserSignin": 0,
  "BraveWalletDisabled": true,
  "BraveVPNDisabled": true,
  "BraveRewardsDisabled": true,
  "BraveNewsDisabled": true,
  "BraveTalkDisabled": true,
  "AutofillAddressEnabled": false,
  "AutofillCreditCardEnabled": false,
  "PasswordManagerEnabled": false,
  "BookmarkBarEnabled": true,
  "EditBookmarksEnabled": false,
  "ShowHomeButton": true,
  "NTPCardsVisible": false,
  "NTPCustomBackgroundEnabled": false
}
JSON
)

# ─────────────────────────────────────────────
# Dependencies
# ─────────────────────────────────────────────

for cmd in gum python3 sudo; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        printf 'Missing dependency: %s\n' "$cmd"
        exit 1
    fi
done

gum style \
    --border rounded \
    --border-foreground 212 \
    --padding "1 3" \
    --bold \
    "🦁 BRAVE BROWSER POLICY MANAGER" \
    "" \
    "Applies available Brave + Chromium policies" \
    "Only requested policies with current Linux support"

# ─────────────────────────────────────────────
# Detect browsers
# ─────────────────────────────────────────────

declare -A BROWSERS=()

if command -v brave-browser >/dev/null 2>&1 ||
   command -v brave >/dev/null 2>&1; then
    BROWSERS["Brave"]="standard"
fi

if command -v brave-origin >/dev/null 2>&1; then
    BROWSERS["Brave Origin"]="origin"
fi

if ((${#BROWSERS[@]} == 0)); then
    gum style --foreground 196 \
        "No supported Brave installation detected."
    exit 1
fi

gum style --bold "Detected browsers:"

for browser in "${!BROWSERS[@]}"; do
    gum style --foreground 42 "  ✓ $browser"
done

# ─────────────────────────────────────────────
# Choose target
# ─────────────────────────────────────────────

if ((${#BROWSERS[@]} > 1)); then
    mapfile -t TARGETS < <(
        gum choose --no-limit \
            --header "Which browsers should receive policies?" \
            "${!BROWSERS[@]}"
    )
    ((${#TARGETS[@]} > 0)) || exit 0
else
    TARGETS=("${!BROWSERS[@]}")
fi

# ─────────────────────────────────────────────
# Running browser warning
# ─────────────────────────────────────────────

if pgrep -fi 'brave-browser|brave-origin' >/dev/null 2>&1; then
    gum style --foreground 214 \
        "⚠ Close Brave before applying policies."
    gum confirm "Continue anyway?" || exit 0
fi

gum style --foreground 214 \
    "This writes/merges managed policy JSON and requires sudo."

gum confirm "Apply Brave policies to selected browsers?" || exit 0

# ─────────────────────────────────────────────
# Temporary policy file
# ─────────────────────────────────────────────

TMP=$(mktemp)
trap 'rm -f "$TMP"' EXIT

printf '%s\n' "$POLICY_JSON" > "$TMP"

# ─────────────────────────────────────────────
# Install/merge policies
# ─────────────────────────────────────────────

for browser in "${TARGETS[@]}"; do
    case "$browser" in
        Brave)
            POLICY_DIR="/etc/brave/policies/managed"
            ;;
        "Brave Origin")
            POLICY_DIR="/etc/brave-origin/policies/managed"
            ;;
        *)
            continue
            ;;
    esac

    gum style --bold "Configuring $browser..."
    gum style --foreground 245 "Policy directory: $POLICY_DIR"

    sudo mkdir -p "$POLICY_DIR"

    if sudo test -f "$POLICY_DIR/$POLICY_FILE"; then
        MERGED=$(mktemp)
        # Merge existing JSON policy object with requested keys.
        # Requested keys override existing values; unrelated keys are preserved.
        sudo python3 - "$POLICY_DIR/$POLICY_FILE" "$TMP" "$MERGED" <<'PY'
import json
import sys

existing_path, new_path, output_path = sys.argv[1:]

with open(existing_path, encoding="utf-8") as f:
    existing = json.load(f)

with open(new_path, encoding="utf-8") as f:
    new = json.load(f)

if not isinstance(existing, dict):
    existing = {}
if not isinstance(new, dict):
    new = {}

existing.update(new)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(existing, f, indent=2)
    f.write("\n")
PY
        sudo install -m 0644 "$MERGED" "$POLICY_DIR/$POLICY_FILE"
        rm -f "$MERGED"
        gum style --foreground 42 "  ✓ Merged $POLICY_FILE"
    else
        sudo install -m 0644 "$TMP" "$POLICY_DIR/$POLICY_FILE"
        gum style --foreground 42 "  ✓ Created $POLICY_FILE"
    fi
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
    "BRAVE POLICY CONFIGURATION COMPLETE" \
    "" \
    "Applied available requested policies" \
    "Excluded (not Linux-supported): GeminiSettings" \
    "" \
    "Restart Brave and check brave://policy"

gum style --foreground 245 \
    "Managed policy file: $POLICY_FILE"
