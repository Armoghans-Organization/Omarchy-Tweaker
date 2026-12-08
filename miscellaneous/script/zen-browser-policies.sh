#!/usr/bin/env bash

set -Eeuo pipefail

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Zen Browser Policy Manager
# Applies selected Mozilla enterprise policies.
# Requires: gum, python3, sudo
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

POLICY_FILE="policies.json"

# Policies requested and available in Mozilla policy templates.
# https://github.com/mozilla/policy-templates (policies.json on Linux)
POLICY_JSON=$(cat <<'JSON'
{
  "policies": {
    "NewTabPage": true,
    "DisplayBookmarksToolbar": "always",
    "AppAutoUpdate": false,
    "BackgroundAppUpdate": false,
    "DisableFirefoxAccounts": true,
    "DisableFirefoxScreenshots": true,
    "DisableTelemetry": true,
    "ExtensionUpdate": true,
    "ShowHomeButton": true,
    "PasswordManagerEnabled": false
  }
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
    "🦊 ZEN BROWSER POLICY MANAGER" \
    "" \
    "Applies available Mozilla policies for Zen Browser" \
    "Only requested policies with current Mozilla support"

# ─────────────────────────────────────────────
# Detect policy targets
# ─────────────────────────────────────────────

declare -a TARGETS=()

add_target() {
    local path="$1"
    [[ -d "$path" ]] || return 0

    local existing
    for existing in "${TARGETS[@]:-}"; do
        [[ "$existing" == "$path" ]] && return 0
    done

    TARGETS+=("$path")
}

# Common Zen/Firefox-style distribution and policy locations.
add_target "/opt/zen-browser/distribution"
add_target "/opt/zen-browser-bin/distribution"
add_target "/usr/lib/zen-browser/distribution"
add_target "/usr/lib/zen/distribution"
add_target "/etc/zen-browser/policies"
add_target "/etc/zen/policies"

# User can still choose the standard system Firefox policy path when needed.
add_target "/etc/firefox/policies"

if ((${#TARGETS[@]} == 0)); then
    gum style --foreground 196 \
        "No Zen/Firefox policy directory was detected."
    gum style --foreground 245 \
        "Create one of these paths, then rerun:" \
        "  /opt/zen-browser/distribution" \
        "  /etc/zen-browser/policies" \
        "  /etc/firefox/policies"
    exit 1
fi

gum style --bold "Detected policy targets:"
for target in "${TARGETS[@]}"; do
    gum style --foreground 245 "  - $target"
done

# ─────────────────────────────────────────────
# Select targets
# ─────────────────────────────────────────────

if ((${#TARGETS[@]} > 1)); then
    mapfile -t SELECTED < <(
        gum choose --no-limit \
            --header "Select policy directories to configure:" \
            "${TARGETS[@]}"
    )
    ((${#SELECTED[@]} > 0)) || exit 0
else
    SELECTED=("${TARGETS[@]}")
fi

gum style --foreground 214 \
    "This writes/merges policies.json and may require sudo."

gum confirm "Apply Zen/Mozilla policies to selected targets?" || exit 0

# ─────────────────────────────────────────────
# Temporary policy file
# ─────────────────────────────────────────────

TMP=$(mktemp)
trap 'rm -f "$TMP"' EXIT

printf '%s\n' "$POLICY_JSON" > "$TMP"

# ─────────────────────────────────────────────
# Apply policies (merge with existing file)
# ─────────────────────────────────────────────

for target in "${SELECTED[@]}"; do
    gum style --bold "Configuring: $target"

    sudo mkdir -p "$target"

    if sudo test -f "$target/$POLICY_FILE"; then
        MERGED=$(mktemp)
        # Merge existing policies.json with requested policies.
        # Requested keys are set/overridden; unrelated existing keys are preserved.
        sudo python3 - "$target/$POLICY_FILE" "$TMP" "$MERGED" <<'PY'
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

existing_policies = existing.get("policies")
new_policies = new.get("policies")

if not isinstance(existing_policies, dict):
    existing_policies = {}
if not isinstance(new_policies, dict):
    new_policies = {}

existing_policies.update(new_policies)
existing["policies"] = existing_policies

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(existing, f, indent=2)
    f.write("\n")
PY
        sudo install -m 0644 "$MERGED" "$target/$POLICY_FILE"
        rm -f "$MERGED"
        gum style --foreground 42 "  ✓ Merged $POLICY_FILE"
    else
        sudo install -m 0644 "$TMP" "$target/$POLICY_FILE"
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
    "ZEN POLICY CONFIGURATION COMPLETE" \
    "" \
    "Policies applied:" \
    "  NewTabPage=true" \
    "  DisplayBookmarksToolbar=always" \
    "  AppAutoUpdate=false" \
    "  BackgroundAppUpdate=false" \
    "  DisableFirefoxAccounts=true" \
    "  DisableFirefoxScreenshots=true" \
    "  DisableTelemetry=true" \
    "  ExtensionUpdate=true" \
    "  ShowHomeButton=true" \
    "  PasswordManagerEnabled=false" \
    "" \
    "Restart Zen Browser and check about:policies"
