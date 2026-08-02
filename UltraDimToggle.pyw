import subprocess
import re
import sys
import os
import ctypes
import traceback

# Configuration
ULTRA_DIM_VALUE = 150   # The custom super-low brightness duty cycle
NORMAL_DIM_VALUE = 1000 # The default Windows 0% brightness duty cycle (approx)

def msgbox(title, text):
    ctypes.windll.user32.MessageBoxW(0, text, title, 0)

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_command(cmd):
    try:
        # CREATE_NO_WINDOW flag (0x08000000) prevents command prompt flashing
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True, creationflags=0x08000000)
        return result.stdout
    except FileNotFoundError:
        msgbox("Error", "chipsec_util not found. Ensure chipsec is installed and in your PATH.")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        msgbox("Command Failed", f"Command: {' '.join(cmd)}\n\nOutput:\n{e.stdout}\n\nError:\n{e.stderr}")
        sys.exit(1)

def get_igpu_bar0():
    # Corrected arguments for pci read: bus, device, function, offset, size
    out = run_command(["chipsec_util", "pci", "read", "0", "2", "0", "0x10", "4"])
    
    # chipsec_util output format looks like: "[CHIPSEC] PCI 00:02.00 + 0x10: 0xE0000004"
    match = re.search(r'0x10[:=]\s*(0x[0-9a-fA-F]+)', out, re.IGNORECASE)
    if match:
        val = int(match.group(1), 16)
        # Mask out the lower 4 bits (memory flags)
        return val & 0xFFFFFFF0
        
    msgbox("Error", f"Could not find BAR0 in output.\n\nOutput:\n{out}")
    return 0

def read_physical_mem(addr):
    # Using readval is much cleaner than parsing a hex dump
    out = run_command(["chipsec_util", "mem", "readval", hex(addr), "dword"])
    
    # chipsec_util output format looks like: "[CHIPSEC] Value = 0x1D4C0160"
    match = re.search(r'Value\s*=\s*(0x[0-9a-fA-F]+)', out, re.IGNORECASE)
    if match:
        return int(match.group(1), 16)
                
    msgbox("Error", f"Could not parse physical memory read output.\n\nOutput:\n{out}")
    return None

def write_physical_mem(addr, value):
    run_command(["chipsec_util", "mem", "writeval", hex(addr), "dword", hex(value)])

def main():
    try:
        if not is_admin():
            # Re-run elevated
            script = os.path.abspath(sys.argv[0])
            ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{script}"', None, 0)
            sys.exit(0)

        bar0 = get_igpu_bar0()
        if bar0 == 0:
            sys.exit(1)
            
        offset = 0xC8254 # Skylake backlight PWM PCH control 2
        target = bar0 + offset
        
        val = read_physical_mem(target)
        if val is None:
            sys.exit(1)
            
        period = (val >> 16) & 0xFFFF
        duty = val & 0xFFFF
        
        # Toggle Logic
        if duty <= ULTRA_DIM_VALUE + 50:
            # If it's already ultra-dim, toggle back to normal OS minimum
            new_duty = NORMAL_DIM_VALUE
        else:
            # Otherwise, toggle to ultra-dim
            new_duty = ULTRA_DIM_VALUE
            
        if new_duty > period:
            new_duty = period
            
        new_val = (period << 16) | (new_duty & 0xFFFF)
        write_physical_mem(target, new_val)
        
    except Exception as e:
        msgbox("Crash", f"An unexpected error occurred:\n{traceback.format_exc()}")

if __name__ == "__main__":
    main()
