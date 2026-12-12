---
description: Apply the optional intel_iommu=off Limine boot workaround for laptops that fail to shut down or reboot cleanly.
icon: material/power-settings
subtitle: Advanced shutdown workaround
mermaid: true
---

# Shutdown Patch

The `shutdown` step applies an optional Limine boot workaround for specific laptops that fail to shut down or reboot cleanly (Intel IOMMU-related cases).

```bash
uv run omarchy-tweaker shutdown
```

!!! warning "Advanced / hardware-specific"
    This changes boot configuration. Apply it only if you have the specific issue and understand the tradeoff.

---

## What it changes

| Change | Details |
|---|---|
| Config file | Writes `/etc/limine-entry-tool.d/intel-iommu-off.conf` |
| Kernel cmdline addition | `KERNEL_CMDLINE[default]+=" intel_iommu=off"` |
| Initramfs | Runs `sudo limine-mkinitcpio` when available |

If `limine-mkinitcpio` is not found, the step warns and tells you to run it manually.

---

## Flow

```mermaid
flowchart TD
    A[Run shutdown step] --> B[Show warnings and explanation]
    B --> C{Interactive terminal?}
    C -- No --> D[Skip]
    C -- Yes --> E{Config already exists?}
    E -- Yes --> F{Reapply anyway?}
    F -- No --> G[Skip]
    E -- No --> H{Confirm apply?}
    F -- Yes --> H
    H -- No --> G
    H -- Yes --> I[Write config with sudo]
    I --> J[Regenerate initramfs]
    J --> K[Done / warnings]
```

---

## When to use

- You observed a laptop-specific shutdown/reboot hang that matches this workaround.
- You are on an Omarchy/Limine setup that uses this config layout.

## When not to use

- Your system already shuts down/reboots normally.
- You need Intel IOMMU features (virtualization/passthrough scenarios may be affected).

## Rollback (manual)

Remove the config file and regenerate initramfs:

```bash
sudo rm -f /etc/limine-entry-tool.d/intel-iommu-off.conf
sudo limine-mkinitcpio
```

Then reboot.
