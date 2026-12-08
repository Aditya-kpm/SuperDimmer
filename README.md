# SuperDimmer

![Windows](https://img.shields.io/badge/Windows-0078D6?style=flat-square&logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)

Control your laptop's screen brightness **below the OS minimum** by writing directly to the Intel iGPU's backlight PWM register via physical memory access.

![SuperDimmer UI](assets/screenshot.png)

## Download

Download the standalone **`SuperDimmer.exe`** from [**GitHub Releases**](https://github.com/Aditya-kpm/SuperDimmer/releases) (prompts for Administrator privileges via UAC automatically; no separate Python install required when using the `.exe`).

> Note: Running on real hardware requires an Intel Skylake or compatible iGPU and Administrator privileges for physical memory access via CHIPSEC.

## Problem

Windows enforces a brightness floor that is still too bright in dark environments (night use, presentations in dark rooms, eye strain). There is no OS-level setting to go lower.

## How It Works

SuperDimmer bypasses the OS brightness stack entirely. It uses [CHIPSEC](https://github.com/chipsec/chipsec) to:

1. Read the Intel iGPU BAR0 address from PCI config space (`Bus 0, Dev 2, Func 0, Offset 0x10`).
2. Access the **Skylake PCH Backlight PWM Control register** at offset `0xC8254` from BAR0.
3. Write a new duty-cycle value directly to physical memory, overriding the OS floor.

The register layout:
```
Bits [31:16] = PWM Period (frequency, set by firmware — left untouched)
Bits [15:0]  = Duty Cycle (brightness level — this is what we control)
```

## Components

| File | Description |
|---|---|
| `SuperDimmer.pyw` | GUI with a real-time slider. Uses CHIPSEC's native Python API for instant, lag-free brightness changes. |
| `UltraDimToggle.pyw` | One-click toggle between ultra-dim (duty=150) and normal OS minimum (duty=1000). Runs silently — no console window. |
| `backlight_control.py` | CLI tool. Read current PWM state or set a specific duty-cycle value. |
| `create_superdimmer_shortcut.ps1` | Creates a desktop/taskbar shortcut for the toggle script. |

## Requirements

- **Windows 10/11** (uses Win32 APIs for admin elevation)
- **Python 3.8+** with `tkinter` (bundled with standard Python)
- **[CHIPSEC](https://github.com/chipsec/chipsec)** installed and on PATH
- **Administrator privileges** (required for physical memory access)
- **Intel Skylake or later iGPU** (tested on i5-6300U; register offset may differ on other generations)

## Usage

### GUI (recommended)
```powershell
# Launches with admin auto-elevation
pythonw SuperDimmer.pyw
```

### Toggle (bind to a hotkey)
```powershell
# Toggles between ultra-dim and normal — no window, no console
pythonw UltraDimToggle.pyw
```

### CLI
```powershell
# Read current brightness state
python backlight_control.py

# Set brightness to a specific duty cycle (lower = dimmer)
python backlight_control.py 200
```

## ⚠️ Disclaimer

This tool writes to hardware registers via physical memory. Incorrect values could cause display issues (recoverable by rebooting). Only tested on **Intel Skylake-U (i5-6300U)**. Use at your own risk on other hardware.

## License

MIT
