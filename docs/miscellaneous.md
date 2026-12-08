---
description: Manual browser configs, bookmarks, wallpaper bootstrap, and browser extension policy scripts shipped in the miscellaneous directory.
icon: material/folder-open-outline
subtitle: Manual assets and helper scripts
---

# Miscellaneous Assets

The `miscellaneous/` directory contains manual assets and helper scripts that are
**not** wired into the `omarchy-tweaker` CLI. They are useful for setting up a
personal browser and wallpaper environment, but you run or import them yourself.

!!! note "Manual by design"
    Nothing in `miscellaneous/` is executed by the default startup sequence or by
    a Typer command. Review each file before using it, especially scripts that use
    `sudo` or clone remote repositories.

## Directory layout

| Path | Kind | Purpose |
|:--|:--|:--|
| `miscellaneous/assets/Darkreader/import.json` | JSON config | Dark Reader settings export for manual import. |
| `miscellaneous/assets/Stylus/import.json` | JSON config | Stylus user-style export for manual import. |
| `miscellaneous/bookmarks/bookmarks.html` | Netscape bookmark export | Browser bookmark import file. |
| `miscellaneous/bookmarks/bookmarks.json` | Chromium/Firefox JSON export | Bookmark data export for browsers/tools that accept JSON. |
| `miscellaneous/script/brave-browser-extensions.sh` | Bash script | Applies managed extension policy for Brave. |
| `miscellaneous/script/brave-browser-policies.sh` | Bash script | Applies selected Brave/Chromium browser policies for Brave. |
| `miscellaneous/script/chrome-browser-extensions.sh` | Bash script | Applies managed extension policy for Google Chrome/Chromium. |
| `miscellaneous/script/chrome-browser-policies.sh` | Bash script | Applies selected Chromium browser policies for Chrome/Chromium. |
| `miscellaneous/script/zen-browser-extensions.sh` | Bash script | Installs missing Firefox-style extensions into Zen Browser profiles. |
| `miscellaneous/script/zen-browser-policies.sh` | Bash script | Applies selected Mozilla/Zen browser policies. |
| `miscellaneous/script/wallpapers.sh` | Bash script | Clones or updates the Winfig wallpaper repository. |

## Browser extension scripts

These scripts are interactive terminal helpers. They use `gum` for prompts and
style, and they check for existing installations before making changes.

### Requirements

| Script | Requires | Notes |
|:--|:--|:--|
| `brave-browser-extensions.sh` | `bash`, `gum`, `python3`, `sudo` | Writes a managed extension policy JSON under `/etc/brave/policies/managed/`. |
| `brave-browser-policies.sh` | `bash`, `gum`, `python3`, `sudo` | Merges selected Brave/Chromium browser policies into `/etc/brave/policies/managed/` (or `/etc/brave-origin/policies/managed/`). |
| `chrome-browser-extensions.sh` | `bash`, `gum`, `python3`, `sudo` | Detects Google Chrome/Chromium and writes a managed extension policy JSON under `/etc/opt/chrome/policies/managed/` or `/etc/chromium/policies/managed/`. |
| `chrome-browser-policies.sh` | `bash`, `gum`, `python3`, `sudo` | Merges selected Chromium browser policies into `/etc/opt/chrome/policies/managed/` or `/etc/chromium/policies/managed/`. |
| `zen-browser-extensions.sh` | `bash`, `curl`, `python3`, `gum` | Reads Zen profile `profiles.ini`, skips extensions already present in all detected profiles, downloads missing `.xpi` files, and copies them into each profile's `extensions/` directory. |
| `zen-browser-policies.sh` | `bash`, `gum`, `python3`, `sudo` | Merges selected Mozilla `policies.json` keys into detected Zen/Firefox policy locations. |

### Brave and Chrome/Chromium

The Brave and Chrome-family extension scripts configure extensions through browser
managed policies:

1. Detect installed browsers/profiles.
2. Ask which browser targets to configure when more than one is available.
3. Inspect existing profile `Preferences` files and select extensions missing from
   every detected profile.
4. Generate a temporary extension policy (`normal_installed` + update URL).
5. Ask for confirmation before installing the policy with `sudo`.
6. Tell you to restart the browser and inspect `chrome://policy` and
   `chrome://extensions` (or `brave://policy` / `brave://extensions`).

Run them from the repository root:

```bash
bash miscellaneous/script/brave-browser-extensions.sh
bash miscellaneous/script/chrome-browser-extensions.sh
```

## Browser policy scripts

The policy scripts are separate from the extension scripts. They only apply
requested policies that are currently available for the target browser/platform.
When a policy file already exists, they merge the selected keys and preserve
unrelated existing keys.

!!! warning "Review policy changes before confirming"
    These scripts write managed policy files with `sudo`. Managed browser policies
    can lock settings, disable features, or change sign-in/sync/password behavior.
    Read the script and confirm the target browser/policy path before accepting the
    prompt.

### Zen Browser (`zen-browser-policies.sh`)

```bash
bash miscellaneous/script/zen-browser-policies.sh
```

The Zen script writes Mozilla-style `policies.json` files (merged when present) to
selected detected targets such as `/opt/zen-browser/distribution`,
`/etc/zen-browser/policies`, or `/etc/firefox/policies`.

Applied requested policies (Mozilla policy templates):

| Policy | Value |
|:--|:--|
| `NewTabPage` | `true` |
| `DisplayBookmarksToolbar` | `"always"` |
| `AppAutoUpdate` | `false` |
| `BackgroundAppUpdate` | `false` |
| `DisableFirefoxAccounts` | `true` |
| `DisableFirefoxScreenshots` | `true` |
| `DisableTelemetry` | `true` |
| `ExtensionUpdate` | `true` |
| `ShowHomeButton` | `true` |
| `PasswordManagerEnabled` | `false` |

### Brave (`brave-browser-policies.sh`)

```bash
bash miscellaneous/script/brave-browser-policies.sh
```

The Brave script writes a managed JSON policy file to `/etc/brave/policies/managed/`
or `/etc/brave-origin/policies/managed/`.

Applied requested policies (Brave/Chromium, Linux-supported where applicable):

| Policy | Value |
|:--|:--|
| `BraveAIChatEnabled` | `false` |
| `BuiltInAIAPIsEnabled` | `false` |
| `DevToolsGenAiSettings` | `2` |
| `HelpMeWriteSettings` | `2` |
| `BraveTrackingQueryParametersFilteringEnabled` | `true` |
| `DeletingUndecryptablePasswordsEnabled` | `false` |
| `SyncDisabled` | `true` |
| `BrowserSignin` | `0` |
| `BraveWalletDisabled` | `true` |
| `BraveVPNDisabled` | `true` |
| `BraveRewardsDisabled` | `true` |
| `BraveNewsDisabled` | `true` |
| `BraveTalkDisabled` | `true` |
| `AutofillAddressEnabled` | `false` |
| `AutofillCreditCardEnabled` | `false` |
| `PasswordManagerEnabled` | `false` |
| `BookmarkBarEnabled` | `true` |
| `EditBookmarksEnabled` | `false` |
| `ShowHomeButton` | `true` |
| `NTPCardsVisible` | `false` |
| `NTPCustomBackgroundEnabled` | `false` |

Not applied from the Brave request:

- `GeminiSettings` — Chromium policy exists, but current Chromium policy metadata does
  not list Linux support (supported on Windows/macOS/iOS/ChromeOS/Android).

### Chrome / Chromium (`chrome-browser-policies.sh`)

```bash
bash miscellaneous/script/chrome-browser-policies.sh
```

The Chrome/Chromium script writes a managed JSON policy file to
`/etc/opt/chrome/policies/managed/` or `/etc/chromium/policies/managed/`.

Applied requested policies (Chromium policy templates, Linux-supported):

| Policy | Value |
|:--|:--|
| `ShowHomeButton` | `true` |
| `DefaultSearchProviderEnabled` | `true` |
| `DefaultSearchProviderName` | `"DuckDuckGo"` |
| `PasswordManagerEnabled` | `false` |
| `AutofillAddressEnabled` | `false` |
| `AutofillCreditCardEnabled` | `false` |
| `PromptForDownloadLocation` | `true` |
| `DownloadRestrictions` | `2` |
| `SyncDisabled` | `true` |
| `UserFeedbackAllowed` | `false` |
| `PaymentMethodQueryEnabled` | `false` |
| `PromotionalTabsEnabled` | `false` |

Not applied from the Chrome/Chromium request:

- `ConfigureDoNotTrack` — no current Chromium policy template by this name.
- `PersonalizationReportingEnabled` — not found in current Chromium policy templates.
- `DiagnosticData` — Edge/Windows diagnostic policy name, not a Chromium Linux policy.
- `WalletDonationEnabled` — Edge policy name, not a Chromium Linux policy.
- `WebWidgetAllowed` — Edge/Windows widget policy, not a Chromium Linux policy.
- `TrackingPrevention` — Edge tracking prevention policy, not a Chromium Linux policy.
- `GeminiSettings` — Chromium policy exists, but current policy metadata does not list
  Linux support.

!!! note "Default search policy"
    `DefaultSearchProviderEnabled`/`DefaultSearchProviderName` are applied as requested,
    but a default search provider also needs a search URL/template policy to be fully
    effective. The script does not guess a provider URL.

The Chrome/Chromium script currently manages these extensions:

| Extension | Chrome Web Store ID |
|:--|:--|
| Dark Reader | `eimadpbcbfnmbkopoojfekhnkhdbieeh` |
| Fake Filler | `bnjjngeaknajbdcgpfkgnonkmififhfo` |
| GitHub Code Folding | `lefcpjbffalgdcdgidjdnmabfenecjdf` |
| GitHub Web IDE | `adjiklnjodbiaioggfpbpkhbfcnhgkfe` |
| GitHub Writer | `diilnnhpcdjhhkjcbdljaonhmhapadap` |
| GitZip for GitHub | `ffabmkklhbepgcgfonabamgnfafbdlkn` |
| JSON Viewer Pro | `eifflpmocdbdmepbjaopkkhbfmdgijcc` |
| Save Image as Type | `gabfmnliflodkdafenbcpjdlppllnemd` |
| Catppuccin Web File Icons | `lnjaiaapbakfhlbjenjkhffcdpoompki` |
| Wappalyzer | `gppongmhjkpfnbhagpmjfkannfbllamg` |
| SimRepo | `jieoogmcigenidbkgnkaakagdnlnieap` |
| Stylus | `clngdbkpkpeebahjckkjfobafhncgmne` |
| Enhanced GitHub | `anlikcnbgdeidpacdbdljnabclhahhmd` |

The Brave script manages the same core set and also includes:

| Extension | Chrome Web Store ID |
|:--|:--|
| Cookie Editor | `hlkenndednhfkekhgcdicdfddnkalmdm` |
| FoxyProxy | `gcknhkkoolaabfmlnjonogaaifnjlfnp` |
| Hack Tools | `cmbndhnoonmghfofefkcccljbkdpamhi` |
| HTTP Headers | `fabjnpecogealbfoebkcjfbmdhnnfhbj` |
| Retire JS | `ciilcijdmepbaiocfaacfcmcnkdhjnag` |
| OneTab | `chphlpgkkbolifaimnlloiipkdnihall` |
| Toggle JavaScript | `cidlcjdalomndpeagkjpnefhljffbnlo` |
| Wappalyzer | `gppongmhjkpfnbhagpmjfkannfbllamg` |

!!! warning "Review policy changes before confirming"
    Both scripts install files into system policy directories with `sudo`. Managed
    browser policies can affect extension installation behavior for the selected
    browser. Read the script and confirm the target browser/policy path before
    accepting the prompt.

### Zen Browser

The Zen script targets Firefox-compatible extension IDs and AMO slugs:

```bash
bash miscellaneous/script/zen-browser-extensions.sh
```

It looks for profiles under common Zen locations (`~/.zen`,
`~/.config/zen`, and the Flatpak config path), checks `extensions.json` and the
`extensions/` directory, downloads missing XPI files from addons.mozilla.org, then
installs them into each detected profile.

If Zen is running, the script warns and asks whether to continue.

## Wallpaper script

`miscellaneous/script/wallpapers.sh` bootstraps the Winfig wallpaper collection:

- Requires `git` and `gum`.
- Uses the repository `https://github.com/Get-Winfig/winfig-wallpaper`.
- Clones into `~/Pictures/Wallpapers` when that path does not exist.
- If the directory already exists and is a Git repository, it runs
  `git -C ~/Pictures/Wallpapers pull --ff-only`.
- Exits with an error if `~/Pictures/Wallpapers` exists but is not a Git repository.

Run it manually:

```bash
bash miscellaneous/script/wallpapers.sh
```

## Bookmarks

The `miscellaneous/bookmarks/` files are exported bookmark data:

- `bookmarks.html` is a Netscape bookmark file (`Bookmarks` toolbar export).
- `bookmarks.json` is a Chromium-style JSON bookmark export containing the same
  bookmark structure in machine-readable form.

Use the format your browser's import feature expects. Most browsers accept the
HTML bookmark export directly.

## Browser config imports

### Dark Reader

`miscellaneous/assets/Darkreader/import.json` is a Dark Reader settings export.
It includes scheme/theme settings, enabled/disabled site lists, and sync-related
preferences.

Import path (typical Dark Reader UI):

1. Open Dark Reader.
2. Open **Settings** / **Manage settings**.
3. Choose **Import Settings**.
4. Select `miscellaneous/assets/Darkreader/import.json`.

### Stylus

`miscellaneous/assets/Stylus/import.json` is a Stylus export containing user
styles (including Catppuccin-themed styles for several sites).

Import path (typical Stylus UI):

1. Open Stylus.
2. Open the management page.
3. Use **Import**.
4. Select `miscellaneous/assets/Stylus/import.json`.

!!! tip "Treat imports as personal config"
    These exports may contain personal preferences such as enabled sites, theme
    choices, and style selections. Review them before importing into a shared or
    work browser profile.

## Related pages

- [Bundled Scripts](scripts.md)
- [Getting Started](getting-started.md)
- [Security](security.md)
- [Troubleshooting](troubleshooting.md)
