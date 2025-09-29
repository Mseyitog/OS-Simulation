import sys
from bios import BIOS
from cpu import CPU

def main():
    if len(sys.argv) < 2:
        print("Usage: simulate.py <program_file> [-D <0|1|2|3>]")
        return

    program_file = sys.argv[1]
    debug_mode = 0
    if "-D" in sys.argv:
        try:
            debug_mode = int(sys.argv[sys.argv.index("-D") + 1])
        except:
            print("Invalid debug mode.")
            return
    cpu = CPU()
    bios = BIOS(cpu)
    bios.load_program(program_file)
    
    if bios.cpu.OS_is_present == 0:
        bios.run(debug_mode)
    else:
        while not cpu.is_halted():
            if debug_mode in (1, 2):
                print(f"\n[Cycle] PC = {cpu.memory[0]}")
            cpu.execute_next()

            if debug_mode == 1:
                cpu.print_memory()
            elif debug_mode == 2:
                cpu.print_memory()
                input("Press Enter for next instruction...")

            if debug_mode == 3: 
                if cpu.memory[23] == 1:  # syscall flag
                    print("[Debug] System call detected. Dumping thread table...")
                    cpu.dump_thread_table()
                    cpu.memory[23] = 0  # reset flag
                elif cpu.memory[996] == 1:  # syscall flag
                    print("[Debug] Context Switch detected. Dumping thread table...")
                    cpu.dump_thread_table()
                    cpu.memory[996] = 0  # reset flag

        if debug_mode == 0:
            cpu.print_memory()

if __name__ == "__main__":
    main()