#!/usr/bin/env bash

set -Eeuo pipefail

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Brave / Brave Origin Extension Manager
# Requires: gum, python3, sudo
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

AMO_UPDATE="https://clients2.google.com/service/update2/crx"
POLICY_FILE="custom-extensions.json"

declare -A EXTENSIONS=(
    ["hlkenndednhfkekhgcdicdfddnkalmdm"]="Cookie Editor"
    ["eimadpbcbfnmbkopoojfekhnkhdbieeh"]="Dark Reader"
    ["bnjjngeaknajbdcgpfkgnonkmififhfo"]="Fake Filler"
    ["gcknhkkoolaabfmlnjonogaaifnjlfnp"]="FoxyProxy"
    ["lefcpjbffalgdcdgidjdnmabfenecjdf"]="GitHub Code Folding"
    ["adjiklnjodbiaioggfpbpkhbfcnhgkfe"]="GitHub Web IDE"
    ["diilnnhpcdjhhkjcbdljaonhmhapadap"]="GitHub Writer"
    ["ffabmkklhbepgcgfonabamgnfafbdlkn"]="GitZip for GitHub"
    ["cmbndhnoonmghfofefkcccljbkdpamhi"]="Hack Tools"
    ["fabjnpecogealbfoebkcjfbmdhnnfhbj"]="HTTP Headers"
    ["eifflpmocdbdmepbjaopkkhbfmdgijcc"]="JSON Viewer Pro"
    ["ciilcijdmepbaiocfaacfcmcnkdhjnag"]="Retire JS"
    ["gabfmnliflodkdafenbcpjdlppllnemd"]="Save Image as Type"
    ["lnjaiaapbakfhlbjenjkhffcdpoompki"]="Catppuccin Web File Icons"
    ["chphlpgkkbolifaimnlloiipkdnihall"]="OneTab"
    ["cidlcjdalomndpeagkjpnefhljffbnlo"]="Toggle JavaScript"
    ["bhchdcejhohfmigjafbampogmaanbfkg"]="User-Agent Switcher"
    ["efbjojhplkelaegfbieplglfidafgoka"]="VT4Browsers"
    ["gppongmhjkpfnbhagpmjfkannfbllamg"]="Wappalyzer"
    ["pbkloffickinnlnmefmjmjbacohecpbd"]="Web Cache Viewer"
    ["fgcokeipnkbcjndbhcmdcjpigplhfkbk"]="Webpage Sherlock"
    ["emffkefkbkpkgpdeeooapgaicgmcbolj"]="Wikiwand"
    ["ckddhlieecghofpfojemicbieacljgji"]="WordPress Detector"
    ["ehafadccdcdedbhcbddihehiodgcddpl"]="Yet Another REST Client"
    ["jieoogmcigenidbkgnkaakagdnlnieap"]="SimRepo"
    ["fpnmgdkabkmnadcjpehmlllkndpkmiak"]="Wayback Machine"
    ["clngdbkpkpeebahjckkjfobafhncgmne"]="Stylus"
    ["anlikcnbgdeidpacdbdljnabclhahhmd"]="Enhanced GitHub"
    ["bfbameneiokkgbdmiekhjnmfkcnldhhm"]="Web Developer"
    ["ccjfggejcoobknjolglgmfhoeneafhhm"]="ChatGPT to PDF"
    ["lpfemeioodjbpieminkklglpmhlngfcn"]="WebChatGPT"
    ["amhmeenmapldpjdedekalnfifgnpfnkc"]="Superpower ChatGPT"
    ["bcfcapocaillaifbiefjabaikkchghko"]="Prompt Stash"
    ["ginpbkfigcoaokgflihfhhmglmbchinc"]="HackBar"
    ["hgmhmanijnjhaffoampdlllchpolkdnj"]="Hunter.io"
    ["jjalcfnidlmpjhdfepjhjbhnhkbgleap"]="Shodan"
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
    "🦁 BRAVE EXTENSION MANAGER" \
    "" \
    "$TOTAL extensions to configure"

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
    TARGET=$(gum choose --no-limit \
        --header "Which browsers should receive extensions?" \
        "${!BROWSERS[@]}") || exit 0
else
    TARGET="${!BROWSERS[@]}"
fi

# ─────────────────────────────────────────────
# Check running browsers
# ─────────────────────────────────────────────

if pgrep -fi 'brave-browser|brave-origin' >/dev/null 2>&1; then
    gum style --foreground 214 \
        "⚠ Close Brave before applying policies."

    gum confirm "Continue anyway?" || exit 0
fi

# ─────────────────────────────────────────────
# Build extension policy
# ─────────────────────────────────────────────

TMP=$(mktemp)
trap 'rm -f "$TMP"' EXIT

python3 - "$TMP" "$AMO_UPDATE" <<'PY'
import json
import sys

output, update_url = sys.argv[1:]

extensions = {
    "hlkenndednhfkekhgcdicdfddnkalmdm": "Cookie Editor",
    "eimadpbcbfnmbkopoojfekhnkhdbieeh": "Dark Reader",
    "bnjjngeaknajbdcgpfkgnonkmififhfo": "Fake Filler",
    "gcknhkkoolaabfmlnjonogaaifnjlfnp": "FoxyProxy",
    "lefcpjbffalgdcdgidjdnmabfenecjdf": "GitHub Code Folding",
    "adjiklnjodbiaioggfpbpkhbfcnhgkfe": "GitHub Web IDE",
    "diilnnhpcdjhhkjcbdljaonhmhapadap": "GitHub Writer",
    "ffabmkklhbepgcgfonabamgnfafbdlkn": "GitZip for GitHub",
    "cmbndhnoonmghfofefkcccljbkdpamhi": "Hack Tools",
    "fabjnpecogealbfoebkcjfbmdhnnfhbj": "HTTP Headers",
    "eifflpmocdbdmepbjaopkkhbfmdgijcc": "JSON Viewer Pro",
    "ciilcijdmepbaiocfaacfcmcnkdhjnag": "Retire JS",
    "gabfmnliflodkdafenbcpjdlppllnemd": "Save Image as Type",
    "lnjaiaapbakfhlbjenjkhffcdpoompki": "Catppuccin Web File Icons",
    "chphlpgkkbolifaimnlloiipkdnihall": "OneTab",
    "cidlcjdalomndpeagkjpnefhljffbnlo": "Toggle JavaScript",
    "bhchdcejhohfmigjafbampogmaanbfkg": "User-Agent Switcher",
    "efbjojhplkelaegfbieplglfidafgoka": "VT4Browsers",
    "gppongmhjkpfnbhagpmjfkannfbllamg": "Wappalyzer",
    "pbkloffickinnlnmefmjmjbacohecpbd": "Web Cache Viewer",
    "fgcokeipnkbcjndbhcmdcjpigplhfkbk": "Webpage Sherlock",
    "emffkefkbkpkgpdeeooapgaicgmcbolj": "Wikiwand",
    "ckddhlieecghofpfojemicbieacljgji": "WordPress Detector",
    "ehafadccdcdedbhcbddihehiodgcddpl": "Yet Another REST Client",
    "jieoogmcigenidbkgnkaakagdnlnieap": "SimRepo",
    "fpnmgdkabkmnadcjpehmlllkndpkmiak": "Wayback Machine",
    "clngdbkpkpeebahjckkjfobafhncgmne": "Stylus",
    "anlikcnbgdeidpacdbdljnabclhahhmd": "Enhanced GitHub",
    "bfbameneiokkgbdmiekhjnmfkcnldhhm": "Web Developer",
    "ccjfggejcoobknjolglgmfhoeneafhhm": "ChatGPT to PDF",
    "lpfemeioodjbpieminkklglpmhlngfcn": "WebChatGPT",
    "amhmeenmapldpjdedekalnfifgnpfnkc": "Superpower ChatGPT",
    "bcfcapocaillaifbiefjabaikkchghko": "Prompt Stash",
    "ginpbkfigcoaokgflihfhhmglmbchinc": "HackBar",
    "hgmhmanijnjhaffoampdlllchpolkdnj": "Hunter.io",
    "jjalcfnidlmpjhdfepjhjbhnhkbgleap": "Shodan",
}

policy = {
    "ExtensionSettings": {
        extension_id: {
            "installation_mode": "normal_installed",
            "update_url": update_url
        }
        for extension_id in extensions
    }
}

with open(output, "w") as f:
    json.dump(policy, f, indent=2)
    f.write("\n")
PY

# ─────────────────────────────────────────────
# Install policies
# ─────────────────────────────────────────────

for browser in $TARGET; do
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

    gum style --foreground 245 \
        "Policy directory: $POLICY_DIR"

    sudo mkdir -p "$POLICY_DIR"

    sudo install -m 0644 "$TMP" \
        "$POLICY_DIR/$POLICY_FILE"

    gum style --foreground 42 \
        "✓ Policy configured for $browser"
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
    "CONFIGURATION COMPLETE" \
    "" \
    "Extensions configured: $TOTAL" \
    "Installation: Chrome Web Store" \
    "Mode: User-enabled, auto-updating"

echo

gum style --foreground 214 \
    "Restart your browser and visit brave://policy"

gum style --foreground 245 \
    "Then visit brave://extensions to verify."
