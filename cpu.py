import sys

class CPU:
    def __init__(self):
        self.memory = [0] * 11000  # data memory
        self.instruction_memory = [0] * 11000
        self.halted = False
        self.OS_is_present = False
    
    def is_halted(self):
        return self.halted
    
    def print_memory(self):
        print("\n--- Memory Dump ---")
        for addr, val in enumerate(self.memory):
            if val != 0:
                print(f"[{addr}] = {val}")
        print("--- End Memory Dump ---\n")
    
    def dump_thread_table(self):
        """Debug function to print thread table"""
        print("=== THREAD TABLE ===")
        print("ID | PC   | SP   | State | Start | Instr")
        print("---|------|------|-------|-------|------")
        
        for i in range(11):
            base = 24 + i * 6
            thread_id = self.memory[base]
            thread_pc = self.memory[base + 1]
            thread_sp = self.memory[base + 2]
            thread_state = self.memory[base + 3]
            thread_start = self.memory[base + 4]
            thread_instr = self.memory[base + 5]
            
            state_str = {0: "Inactive", 1: "Ready", 2: "Block", 3: "Run", 4: "None"}
            state = state_str.get(thread_state, "Unk")
            
            print(f"{thread_id:2} | {thread_pc:4} | {thread_sp:4} | {state:5} | {thread_start:5} | {thread_instr:5}")
        print("===================\n")

    def execute_next(self):
        # Check for print requests from OS
        if self.memory[998] == 1 :  # Print flag set by OS
            value_to_print = self.memory[999]
            current_thread = self.memory[997]
            print(f"THREAD {current_thread} PRINTS: {value_to_print}")
            self.memory[998] = 0  # Clear print flag
        
        pc = self.memory[0]  # PC is at address 0
        if self.instruction_memory[pc] == 0:
            print(f"[CPU] No instruction at PC={pc}. Halting.")
            self.halted = True
            return

        instr = self.instruction_memory[pc]
        opcode = instr[0]
        operands = instr[1:]

        self.memory[3] += 1  # instruction count
        self.memory[0] += 1  # increment PC (unless jump)
        self.dispatch(opcode, operands)
        self.memory[3] += 1  # instruction count after execution

    def dispatch(self, opcode, operands):
        if opcode == "SET":
            value, addr = operands
            if self.OS_is_present==True and self.memory[21] == 0 and addr < 1000 and addr > 20:
                print(f"[MEMORY VIOLATION] SET: Thread {self.memory[22]} attempted to write to kernel memory address {addr}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[1] = self.memory[27]
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[addr] = value
        elif opcode == "CPY":
            src, dst = operands
            if self.OS_is_present==True and self.memory[21] == 0 and ((src < 1000 and src > 20) or (dst < 1000 and dst > 20)):
                print(f"[MEMORY VIOLATION] CPY: Thread {self.memory[22]} attempted to access kernel memory. Source: {src}, Destination: {dst}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[dst] = self.memory[src]
        elif opcode == "CPYI":
            a1, a2 = operands
            if self.OS_is_present==True and self.memory[21] == 0 and ((a1 < 1000 and a1 > 20) or (a2 < 1000 and a2 > 20) or (self.memory[a1] < 1000 and self.memory[a1] > 20)):
                print(f"[MEMORY VIOLATION] CPYI: Thread {self.memory[22]} attempted to access kernel memory. a1: {a1}, a2: {a2}, mem[a1]: {self.memory[a1]}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[a2] = self.memory[self.memory[a1]]
        elif opcode == "CPYI2":
            a1, a2 = operands
            if self.OS_is_present==True and self.memory[21] == 0 and ((a1 < 1000 and a1 > 20) or (a2 < 1000 and a2 > 20) or (self.memory[a1] < 1000 and self.memory[a1] > 20) or (self.memory[a2] < 1000 and self.memory[a2] > 20)):
                print(f"[MEMORY VIOLATION] CPYI2: Thread {self.memory[22]} attempted to access kernel memory. a1: {a1}, a2: {a2}, mem[a1]: {self.memory[a1]}, mem[a2]: {self.memory[a2]}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[self.memory[a2]] = self.memory[self.memory[a1]]
        elif opcode == "ADD":
            addr, value = operands
            if self.OS_is_present==True and self.memory[21] == 0 and addr < 1000 and addr > 20:
                print(f"[MEMORY VIOLATION] ADD: Thread {self.memory[22]} attempted to modify kernel memory address {addr}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[addr] += value
        elif opcode == "ADDI":
            a1, a2 = operands
            if self.OS_is_present==True and self.memory[21] == 0 and ((a1 < 1000 and a1 > 20) or (a2 < 1000 and a2 > 20)):
                print(f"[MEMORY VIOLATION] ADDI: Thread {self.memory[22]} attempted to access kernel memory. a1: {a1}, a2: {a2}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[a1] += self.memory[a2]
        elif opcode == "SUBI":
            a1, a2 = operands
            if self.OS_is_present==True and self.memory[21] == 0 and ((a1 < 1000 and a1 > 20) or (a2 < 1000 and a2 > 20)):
                print(f"[MEMORY VIOLATION] SUBI: Thread {self.memory[22]} attempted to access kernel memory. a1: {a1}, a2: {a2}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[a2] = self.memory[a1] - self.memory[a2]
        elif opcode == "JIF":
            check, target = operands
            if self.OS_is_present==True and self.memory[21] == 0 and ((check < 1000 and check > 20) or (target < 1000 and target > 20)):
                print(f"[MEMORY VIOLATION] JIF: Thread {self.memory[22]} attempted to access kernel memory. check: {check}, target: {target}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            if self.memory[check] <= 0:
                self.memory[0] = target
        elif opcode == "PUSH":
            addr = operands[0]
            sp = self.memory[1]
            if self.OS_is_present==True and self.memory[21] == 0 and addr < 1000 and addr > 20:
                print(f"[MEMORY VIOLATION] PUSH: Thread {self.memory[22]} attempted to push from kernel memory address {addr}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[sp] = self.memory[addr]
            self.memory[1] -= 1
        elif opcode == "POP":
            addr = operands[0]
            self.memory[1] += 1
            if self.OS_is_present==True and self.memory[21] == 0 and addr < 1000 and addr > 20:
                print(f"[MEMORY VIOLATION] POP: Thread {self.memory[22]} attempted to pop to kernel memory address {addr}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            sp = self.memory[1]
            self.memory[addr] = self.memory[sp]
        elif opcode == "CALL":
            target = operands[0]
            if self.OS_is_present==True and self.memory[21] == 0 and target < 1000 and target > 20:
                print(f"[MEMORY VIOLATION] CALL: Thread {self.memory[22]} attempted to call kernel code at address {target}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            self.memory[self.memory[1]] = self.memory[0]
            self.memory[1] -= 1
            self.memory[0] = target
        elif opcode == "RET":
            self.memory[1] += 1
            self.memory[0] = self.memory[self.memory[1]]
        elif opcode == "USER":
            jump_to = self.memory[operands[0]]
            self.memory[21] = 0  # Reset kernel mode for user mode
            self.memory[25] = self.memory[0]
            self.memory[0] = jump_to
            self.memory[29] = self.memory[3]
            self.memory[996] = 1
            self.memory[27] = 2
            if(self.memory[self.memory[22] * 6 + 28] == 0):
                self.memory[self.memory[22] * 6 + 28] = self.memory[3]
        elif opcode == "HLT":
            print(f"[SYSTEM] CPU HALT: System halting at PC={self.memory[0]}")
            self.halted = True
        elif opcode == "SYSCALL":
            if self.OS_is_present == True:
                current_thread_id = self.memory[22]
                
                base = current_thread_id * 6 + 25
                
                self.memory[base] = self.memory[0] # Save the current PC
                self.memory[base + 1] = self.memory[1] # Save the current SP 
                self.memory[base + 4] = self.memory[3] # Save the instruction count
                self.handle_syscall(operands)
            else:
                print("[CPU ERROR] SYSCALL attempted but OS is not present.")
                self.halted = True
        else:
            print(f"[CPU ERROR] Unknown opcode: {opcode} with operands: {operands}")

    def handle_syscall(self, operands):
        syscall = operands[0]
        if syscall == "PRN":
            self.memory[2] = 1 
            addr = operands[1]
            if self.OS_is_present==True and self.memory[21] == 0 and addr < 1000 and addr > 20:
                print(f"[MEMORY VIOLATION] PRN SYSCALL: Thread {self.memory[22]} attempted to print from kernel memory address {addr}. Thread terminated.")
                self.memory[self.memory[22] * 6 + 27] = 0
                self.memory[21] = 1
                self.memory[0] = 0  # Set PC to 0 to halt the thread
                return
            if len(operands) > 1:
                self.memory[401] = addr # Store the address to print in a specific memory location
        elif syscall == "YIELD":
            self.memory[2] = 2 # Set the yield flag to indicate yielding to OS
            print(f"[SYSCALL YIELD] Thread {self.memory[22]} yielding control to OS")
        elif syscall == "HLT":
            self.memory[2] = 3
        self.memory[21] = 1
        self.memory[0] = 500  # Jump to syscall dispatcher in OS
        self.memory[1] = self.memory[26]