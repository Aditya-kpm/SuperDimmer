import subprocess
import re
import sys
import os

def check_admin():
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_command(cmd):
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {' '.join(cmd)}")
        print("--- STDOUT ---")
        print(e.stdout)
        print("--- STDERR ---")
        print(e.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print(f"Could not find command '{cmd[0]}'. Make sure chipsec is installed and in your PATH.")
        sys.exit(1)

def get_igpu_bar0():
    # Read Bus 0, Device 2, Function 0, Offset 0x10 (BAR0)
    out = run_command(["chipsec_util", "pci", "read", "00:02.0", "0x10", "4"])
    
    # Parse output, looking for the register value
    match = re.search(r'=\s*(0x[0-9a-fA-F]+)', out)
    if match:
        val = int(match.group(1), 16)
        # Mask out lower 4 bits which are used for flags
        return val & 0xFFFFFFF0
    
    print("Could not find BAR0 in output.")
    sys.exit(1)

def read_physical_mem(addr):
    # Read 4 bytes from physical memory
    out = run_command(["chipsec_util", "mem", "read", hex(addr), "4"])
    
    lines = out.splitlines()
    for line in lines:
        if ":" in line and "CHIPSEC" not in line:
            parts = line.split(":")[1].strip().split()
            if len(parts) >= 4:
                # Values are output as individual bytes, reconstruct little-endian dword
                b0 = int(parts[0], 16)
                b1 = int(parts[1], 16)
                b2 = int(parts[2], 16)
                b3 = int(parts[3], 16)
                val = (b3 << 24) | (b2 << 16) | (b1 << 8) | b0
                return val
                
    print("Could not parse physical memory read output.")
    print("Raw output:", out)
    sys.exit(1)

def write_physical_mem(addr, value):
    # Write a dword to physical memory
    run_command(["chipsec_util", "mem", "writeval", hex(addr), "dword", hex(value)])

def main():
    if not check_admin():
        print("WARNING: This script requires Administrator privileges to access hardware.")
        print("Please restart your command prompt as Administrator.")
        sys.exit(1)
        
    print("Finding iGPU BAR0...")
    bar0 = get_igpu_bar0()
    if bar0 == 0:
        print("BAR0 is 0. iGPU might be disabled or asleep.")
        sys.exit(1)
        
    print(f"iGPU MMIO Base (BAR0): {hex(bar0)}")
    
    # Intel Skylake backlight PWM PCH control 2 register offset
    offset = 0xC8254
    target = bar0 + offset
    print(f"Target MMIO Address for PWM Control: {hex(target)}")
    
    val = read_physical_mem(target)
    
    # Bits [31:16] = PWM Period (Frequency)
    # Bits [15:0]  = Duty Cycle (Brightness Level)
    period = (val >> 16) & 0xFFFF
    duty = val & 0xFFFF
    
    print(f"Current PWM Period: {period} ({hex(period)})")
    print(f"Current Duty Cycle: {duty} ({hex(duty)})")
    
    if len(sys.argv) == 2:
        try:
            new_duty = int(sys.argv[1], 0)
        except ValueError:
            print("Invalid duty cycle value. Please provide an integer.")
            sys.exit(1)
            
        if new_duty < 0:
            print("Duty cycle cannot be negative.")
            sys.exit(1)
            
        if new_duty > period:
            print(f"Error: Duty cycle ({new_duty}) cannot be larger than PWM period ({period}).")
            sys.exit(1)
            
        new_val = (period << 16) | (new_duty & 0xFFFF)
        
        print(f"\nLowering brightness to {new_duty}...")
        print(f"Writing new register value {hex(new_val)}...")
        write_physical_mem(target, new_val)
        
        # Verify
        verify_val = read_physical_mem(target)
        verify_duty = verify_val & 0xFFFF
        if verify_duty == new_duty:
            print("Success! Screen brightness should have changed.")
        else:
            print(f"Warning: Verification failed. Read back {verify_duty} instead of {new_duty}.")
            
    else:
        print("\n--- HOW TO USE ---")
        print("To change brightness, run this script with a new duty cycle value.")
        print("Lower values = darker screen. You can use decimal or hex (e.g., 0x500).")
        print(f"Example: python {os.path.basename(sys.argv[0])} {max(0, duty - 100)}")

if __name__ == "__main__":
    main()
