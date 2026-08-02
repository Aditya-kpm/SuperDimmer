# SuperDimmer

SuperDimmer is a utility designed for Windows that allows users to reduce their screen brightness below the hardware's minimum supported level. 

It accomplishes this by utilizing a custom Windows kernel driver (`SuperDimmerDrv.sys`) combined with a seamless Python-based UI for easy control.

## Features
- **Kernel-Level Control:** Bypasses standard OS limitations to enforce lower backlight levels directly.
- **Python UI:** Easy to use graphical interface and toggle scripts (`SuperDimmer.pyw`, `UltraDimToggle.pyw`).
- **Shortcut Support:** Includes PowerShell scripts to easily pin the utility to your taskbar or desktop.

## Components
- `SuperDimmer.exe`: The core executable for the dimmer.
- `SuperDimmerDrv.sys`: The Windows kernel driver.
- `SuperDimmer.pyw` / `UltraDimToggle.pyw`: Python scripts for controlling the dimming levels.
- `backlight_control.py`: Utilities for backlight interaction.
