import sys
import os
import ctypes
import traceback
import tkinter as tk
from tkinter import messagebox

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

# Relaunch as admin if needed
if not is_admin():
    if getattr(sys, "frozen", False):
        params = " ".join(f'"{a}"' for a in sys.argv[1:])
    else:
        script = os.path.abspath(sys.argv[0])
        params = f'"{script}"'
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 0)
    sys.exit(0)

try:
    import chipsec.chipset
    from chipsec.hal.pci import PCI
    from chipsec.hal.physmem import Memory
except ImportError as e:
    messagebox.showerror("Import Error", f"Could not import chipsec natively. Make sure chipsec is installed.\n\n{e}")
    sys.exit(1)

# Global hardware objects
cs_obj = None
pci = None
mem = None

IGPU_BAR0 = 0
TARGET_ADDR = 0
PWM_PERIOD = 7500
CURRENT_DUTY = 1000
MIN_BRIGHTNESS = 5  # Lowered to 5 as requested

debounce_timer = None

def init_hardware():
    global cs_obj, pci, mem, IGPU_BAR0, TARGET_ADDR, PWM_PERIOD, CURRENT_DUTY
    
    # Initialize CHIPSEC natively (bypasses the slow command-line utility)
    cs_obj = chipsec.chipset.cs()
    # Suppress output to console
    cs_obj.init(None, True, True)
    
    pci = PCI(cs_obj)
    mem = Memory(cs_obj)
    
    # Read BAR0 (Bus 0, Dev 2, Func 0, Offset 0x10)
    # The read_reg method returns the integer value directly
    bar0_val = pci.read_reg(0, 2, 0, 0x10, 4)
    IGPU_BAR0 = bar0_val & 0xFFFFFFF0
    
    if IGPU_BAR0 == 0:
        raise Exception("Failed to read iGPU BAR0 (Returned 0)")
        
    TARGET_ADDR = IGPU_BAR0 + 0xC8254
    
    # Read current physical memory
    data = mem.read_physical_memory(TARGET_ADDR, 4)
    if not data or len(data) != 4:
        raise Exception("Failed to read physical memory at target address.")
        
    # Reconstruct 32-bit integer from little-endian bytes
    val = data[0] | (data[1] << 8) | (data[2] << 16) | (data[3] << 24)
    
    PWM_PERIOD = (val >> 16) & 0xFFFF
    CURRENT_DUTY = val & 0xFFFF

def apply_brightness(duty):
    global PWM_PERIOD, TARGET_ADDR, mem
    
    duty = max(MIN_BRIGHTNESS, min(duty, PWM_PERIOD))
    new_val = (PWM_PERIOD << 16) | (duty & 0xFFFF)
    
    # Convert to 4 bytes little-endian
    b0 = new_val & 0xFF
    b1 = (new_val >> 8) & 0xFF
    b2 = (new_val >> 16) & 0xFF
    b3 = (new_val >> 24) & 0xFF
    
    write_data = bytearray([b0, b1, b2, b3])
    
    # Write instantly with no subprocess lag
    mem.write_physical_memory(TARGET_ADDR, write_data)
    
    val_label.config(text=f"Current Brightness: {duty} / {PWM_PERIOD}")

def on_slider_change(val):
    # Because native chipsec is so fast, we don't even need to debounce heavily.
    # We can apply it almost instantly, creating a buttery smooth slider.
    duty = int(float(val))
    apply_brightness(duty)

def btn_increase():
    current = slider.get()
    new_val = min(current + 25, PWM_PERIOD)
    slider.set(new_val)
    apply_brightness(new_val)

def btn_decrease():
    current = slider.get()
    new_val = max(current - 25, MIN_BRIGHTNESS)
    slider.set(new_val)
    apply_brightness(new_val)

# --- GUI Setup ---
try:
    init_hardware()
except Exception as e:
    messagebox.showerror("Crash", f"An unexpected error occurred during hardware init:\n{traceback.format_exc()}")
    sys.exit(1)

root = tk.Tk()
root.title("SuperDimmer - Hardware PWM")
root.configure(padx=20, pady=16)
root.minsize(480, 190)
root.resizable(False, False)

title_label = tk.Label(root, text="Hardware Brightness Controller", font=("Helvetica", 12, "bold"))
title_label.pack(pady=(0, 6))

warn_label = tk.Label(root, text=f"Warning: Minimum limit set to {MIN_BRIGHTNESS}", fg="red", font=("Helvetica", 9))
warn_label.pack(pady=(0, 8))

# Slider
slider = tk.Scale(root, from_=MIN_BRIGHTNESS, to=PWM_PERIOD, orient=tk.HORIZONTAL, length=380,
                  showvalue=0, command=on_slider_change)
slider.set(CURRENT_DUTY)
slider.pack()

# Buttons Frame
btn_frame = tk.Frame(root)
btn_frame.pack(pady=(12, 0))

btn_down = tk.Button(btn_frame, text="  < Dimmer  ", command=btn_decrease)
btn_down.pack(side=tk.LEFT, padx=8)

val_label = tk.Label(btn_frame, text=f"Current Brightness: {CURRENT_DUTY} / {PWM_PERIOD}", font=("Helvetica", 10))
val_label.pack(side=tk.LEFT, padx=10)

btn_up = tk.Button(btn_frame, text="  Brighter >  ", command=btn_increase)
btn_up.pack(side=tk.LEFT, padx=8)

# Run
root.mainloop()
