---
description: Apply the optional intel_iommu=off Limine boot workaround for laptops that fail to shut down or reboot cleanly.
icon: material/power-settings
subtitle: Advanced shutdown workaround
---

# Shutdown Patch

The `shutdown` command applies an optional `intel_iommu=off` kernel parameter through a
Limine entry-tool drop-in. It is intended for affected laptops (for example, some
ThinkPad T460 setups) where shutdown or reboot hangs.

```bash
omarchy-tweaker shutdown
```

!!! warning "Advanced system-level change"
    This command modifies boot configuration. It writes
    `/etc/limine-entry-tool.d/intel-iommu-off.conf` and can regenerate initramfs with
    `sudo limine-mkinitcpio`.

    Disabling Intel IOMMU (`intel_iommu=off`) may affect virtualization, PCI passthrough,
    and device isolation. Apply this only when you are experiencing shutdown/power-off
    issues. Do not use it as a general performance tweak.

!!! info "At a glance"
    - **Requires:** interactive TTY, `sudo`
    - **Writes:** `/etc/limine-entry-tool.d/intel-iommu-off.conf`
    - **Post-step:** runs `limine-mkinitcpio` when available
    - **Default sequence:** not included

---

## What it does

1. Shows a clear warning and the intended use case.
2. Refuses to run without an interactive terminal.
3. If the config file already exists, warns and asks before reapplying.
4. Asks for confirmation before applying the patch.
5. Creates `/etc/limine-entry-tool.d/` if needed and writes:

   ```text
   KERNEL_CMDLINE[default]+=" intel_iommu=off"
   ```

6. Regenerates initramfs with `sudo limine-mkinitcpio` when the command is available.
7. If `limine-mkinitcpio` is missing or fails, reports a warning so you can handle it manually.

## Requirements

| Requirement | Why |
|:--|:--|
| Interactive TTY | The command requires explicit confirmation. |
| `sudo` | Needed to write under `/etc/` and run initramfs regeneration. |
| Limine entry-tool layout | Writes to `/etc/limine-entry-tool.d/`. |
| `limine-mkinitcpio` (optional) | Used to regenerate initramfs automatically. |

## Safety notes

- No changes are made without confirmation.
- Existing config is not overwritten silently; reapply requires confirmation.
- The patch is narrow: it only adds `intel_iommu=off`.
- If the issue is not fixed, remove the config file and regenerate initramfs to restore the previous behavior:

```bash
sudo rm -f /etc/limine-entry-tool.d/intel-iommu-off.conf
sudo limine-mkinitcpio
```
