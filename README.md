# SuperDimmer

Control laptop screen brightness below the Windows minimum by writing directly to the Intel iGPU backlight PWM register via physical memory access.

![SuperDimmer UI](assets/screenshot.png)

## Download

Standalone `SuperDimmer.exe` binaries are published on [GitHub Releases](https://github.com/Aditya-kpm/SuperDimmer/releases) (prompts for Administrator privileges via UAC; does not require a separate Python installation).

Running on hardware requires an Intel Skylake or compatible iGPU and Administrator privileges for physical memory access via CHIPSEC.

## Overview

Windows enforces a software brightness floor that remains bright in dark environments. SuperDimmer bypasses the OS display brightness stack using [CHIPSEC](https://github.com/chipsec/chipsec):

1. Reads Intel iGPU `BAR0` from PCI configuration space (`Bus 0, Dev 2, Func 0, Offset 0x10`).
2. Locates the Skylake PCH Backlight PWM Control register at offset `0xC8254` from `BAR0`.
3. Writes the target duty-cycle value while preserving the firmware-configured PWM period.

Register layout:

```text
Bits [31:16] = PWM Period (frequency, set by firmware; preserved)
Bits [15:0]  = Duty Cycle (brightness level; controlled by SuperDimmer)
```

## Components

| File | Description |
|---|---|
| `SuperDimmer.pyw` | GUI with a slider using CHIPSEC's Python API. |
| `UltraDimToggle.pyw` | Toggle between low duty (`150`) and OS minimum (`1000`) without a console window. |
| `backlight_control.py` | CLI tool to inspect or set the PWM duty cycle. |
| `create_superdimmer_shortcut.ps1` | Creates a desktop/taskbar shortcut for the toggle script. |

## Requirements

- Windows 10/11 (Win32 APIs for UAC elevation)
- Python 3.8+ with `tkinter`
- [CHIPSEC](https://github.com/chipsec/chipsec) installed and on `PATH`
- Administrator privileges
- Intel Skylake or compatible iGPU (tested on i5-6300U; register offset may vary on other generations)

## Usage

### GUI

```powershell
pythonw SuperDimmer.pyw
```

### Toggle

```powershell
pythonw UltraDimToggle.pyw
```

### CLI

```powershell
# Read current brightness state
python backlight_control.py

# Set duty cycle (lower = dimmer)
python backlight_control.py 200
```

## Disclaimer

This tool writes directly to hardware registers via physical memory. Incorrect values can affect display output (recoverable by rebooting). Tested on Intel Skylake-U (i5-6300U); verify register offsets before running on other hardware.

## License

MIT License. See `LICENSE`.
