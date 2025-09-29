class BIOS:
    def __init__(self, cpu):
        self.cpu = cpu

    def load_program(self, filename):
        with open(filename, 'r') as file:
            lines = file.readlines()
  
        in_data = False
        in_instructions = False

        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            if 'Begin Data Section' in line:
                in_data = True
                continue
            elif 'End Data Section' in line:
                in_data = False
                continue
            elif 'Begin Instruction Section' in line:
                in_instructions = True
                continue
            elif 'End Instruction Section' in line:
                in_instructions = False
                continue
            
            if in_data:
                parts = line.split('#')[0].split()
                if len(parts) >= 2:
                    addr = int(parts[0])
                    val = int(parts[1])
                    self.cpu.memory[addr] = val

            elif in_instructions:
                parts = line.split('#')[0].split()
                if len(parts) >= 2:
                    addr = int(parts[0])
                    if addr in range (1000, 10999) and self.cpu.OS_is_present == False:
                        self.cpu.OS_is_present = True
                    instr = [parts[1]] + [int(tok) if tok.lstrip('-').isdigit() else tok for tok in parts[2:]]
                    self.cpu.instruction_memory[addr] = instr
            
        print("[BIOS] Boot completed. Memory loaded.")

    def run(self, debug_mode=0):
        print("[BIOS] Jumping to CPU execution loop...")
        while not self.cpu.is_halted():
            if debug_mode in (1, 2):
                print(f"\n[Cycle] PC = {self.cpu.memory[0]}")
            self.cpu.execute_next()

            if debug_mode == 1:
                self.cpu.print_memory()
            elif debug_mode == 2:
                self.cpu.print_memory()
                input("Press Enter for next instruction...")

            if debug_mode == 3: 
                if self.cpu.memory[23] == 1:  # syscall flag
                    print("[Debug] System call detected. Dumping thread table...")
                    self.cpu.dump_thread_table()
                    self.cpu.memory[23] = 0  # reset flag
                elif self.cpu.memory[996] == 1:  # syscall flag
                    print("[Debug] Context Switch detected. Dumping thread table...")
                    self.cpu.dump_thread_table()
                    self.cpu.memory[996] = 0  # reset flag

        if debug_mode == 0:
            self.cpu.print_memory()