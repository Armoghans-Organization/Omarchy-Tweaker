#!/usr/bin/env bash

set -Eeuo pipefail

# ╭────────────────────────────────────────────╮
# │       CHROME / CHROMIUM POLICY MANAGER      │
# ╰────────────────────────────────────────────╯
# Applies selected Chromium/Chrome enterprise policies.
# Requires: gum, python3, sudo

POLICY_FILE="omarchy-browser-policies.json"

# Requested policies included only when currently available on Linux for
# Chromium/Chrome policy templates.
#
# Included (requested and available in Chromium policy templates; chrome.* / Linux):
# - ShowHomeButton, DefaultSearchProviderEnabled, DefaultSearchProviderName
# - PasswordManagerEnabled, AutofillAddressEnabled, AutofillCreditCardEnabled
# - PromptForDownloadLocation, DownloadRestrictions, SyncDisabled
# - UserFeedbackAllowed, PaymentMethodQueryEnabled, PromotionalTabsEnabled (deprecated upstream)
#
# Excluded from requested list (not available as Chrome/Chromium Linux policy):
# - ConfigureDoNotTrack (no current Chromium policy template by this name)
# - PersonalizationReportingEnabled (not in current Chromium policy templates)
# - DiagnosticData (Edge/Windows policy name, not a Chromium Linux policy)
# - WalletDonationEnabled (Edge policy name, not a Chromium Linux policy)
# - WebWidgetAllowed (Edge/Windows widget policy, not a Chromium Linux policy)
# - TrackingPrevention (Edge tracking prevention policy, not a Chromium Linux policy)
#
# Notes:
# - DefaultSearchProviderEnabled/Name are effective when a search provider is configured.
# - This script sets name + enabled; it does not guess a search URL/template.
POLICY_JSON=$(cat <<'JSON'
{
  "ShowHomeButton": true,
  "DefaultSearchProviderEnabled": true,
  "DefaultSearchProviderName": "DuckDuckGo",
  "PasswordManagerEnabled": false,
  "AutofillAddressEnabled": false,
  "AutofillCreditCardEnabled": false,
  "PromptForDownloadLocation": true,
  "DownloadRestrictions": 2,
  "SyncDisabled": true,
  "UserFeedbackAllowed": false,
  "PaymentMethodQueryEnabled": false,
  "PromotionalTabsEnabled": false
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
    "🌐 CHROME / CHROMIUM POLICY MANAGER" \
    "" \
    "Applies available Chromium policies" \
    "Only requested policies with current Linux support"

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
        "No supported Chrome/Chromium installation detected."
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
            POLICY_DIR="/etc/opt/chrome/policies/managed"
            ;;
        "Chromium")
            POLICY_DIR="/etc/chromium/policies/managed"
            ;;
        *)
            POLICY_DIR=""
            ;;
    esac
}

# ─────────────────────────────────────────────
# Running browser warning
# ─────────────────────────────────────────────

if pgrep -x chrome >/dev/null 2>&1 ||
   pgrep -x chromium >/dev/null 2>&1 ||
   pgrep -x google-chrome >/dev/null 2>&1; then
    gum style --foreground 214 \
        "⚠ Close Chrome / Chromium before continuing."
    gum confirm "Continue anyway?" || exit 0
fi

gum style --foreground 214 \
    "This writes/merges managed policy JSON and requires sudo."

gum confirm "Apply Chromium policies to selected browsers?" || exit 0

# ─────────────────────────────────────────────
# Temporary policy file
# ─────────────────────────────────────────────

TMP=$(mktemp)
trap 'rm -f "$TMP"' EXIT

printf '%s\n' "$POLICY_JSON" > "$TMP"

# ─────────────────────────────────────────────
# Install/merge policies
# ─────────────────────────────────────────────

for browser in "${SELECTED[@]}"; do
    get_paths "$browser"
    [[ -n "$POLICY_DIR" ]] || continue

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
    "CHROME / CHROMIUM POLICY CONFIGURATION COMPLETE" \
    "" \
    "Applied available requested Linux policies" \
    "Excluded unsupported/non-Chrome requested items:" \
    "  ConfigureDoNotTrack, PersonalizationReportingEnabled," \
    "  UserFeedbackAllowed, DiagnosticData, WalletDonationEnabled," \
    "  WebWidgetAllowed, TrackingPrevention, GeminiSettings" \
    "" \
    "Restart browser and check chrome://policy"

gum style --foreground 245 \
    "Managed policy file: $POLICY_FILE"
