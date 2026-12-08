import sys
import os
import json

INSTRUCTION_SIZE = 5
MIN_ARGS_COUNT = 5
MEMORY_SIZE = 1000

DECODE_MAP = {
    16: "LOAD_CONST",
    173: "READ_MEM",
    120: "WRITE_MEM",
    208: "SHR"
}


def decode_instruction(chunk):
    if len(chunk) < INSTRUCTION_SIZE:
        return None
    encoded_val = int.from_bytes(chunk, byteorder='little')
    a_field = encoded_val & 0xFF
    b_field = encoded_val >> 8
    return a_field, b_field


def save_dump(memory, start_addr, end_addr, filepath):
    result = {}
    for addr in range(start_addr, end_addr + 1):
        if 0 <= addr < len(memory):
            result[str(addr)] = memory[addr]

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=4)
    print(f"\nДамп памяти [{start_addr}:{end_addr}] "
          f"сохранен в {filepath}")


def main():
    if len(sys.argv) < MIN_ARGS_COUNT:
        print("Использование: python interpreter.py "
              "<input.bin> <dump.json> <start_addr> "
              "<end_addr>")
        sys.exit(1)

    bin_file = sys.argv[1]
    dump_file = sys.argv[2]
    start_addr = int(sys.argv[3])
    end_addr = int(sys.argv[4])

    if not os.path.exists(bin_file):
        print(f"Ошибка: Файл {bin_file} не найден.")
        sys.exit(1)

    memory = [0] * MEMORY_SIZE
    accumulator = 0

    memory[10] = 100
    memory[11] = 200
    memory[12] = 300
    memory[13] = 400
    memory[14] = 500
    memory[15] = 600
    memory[16] = 700
    memory[17] = 800

    with open(bin_file, 'rb') as f:
        program = f.read()

    pc = 0

    print("~~ Запуск интерпретатора ~~~")
    while pc < len(program):
        chunk = program[pc: pc + INSTRUCTION_SIZE]
        if not chunk:
            break

        decoded = decode_instruction(chunk)
        if not decoded:
            break

        a_field, b_field = decoded
        mnemonic = DECODE_MAP.get(a_field)

        if mnemonic == "LOAD_CONST":
            accumulator = b_field
            print(f"[{pc:04X}] LOAD_CONST {b_field} -> ACC")

        elif mnemonic == "READ_MEM":
            accumulator = memory[b_field]
            print(f"[{pc:04X}] READ_MEM  [{b_field}] -> "
                  f"ACC ({accumulator})")

        elif mnemonic == "WRITE_MEM":
            memory[b_field] = accumulator
            print(f"[{pc:04X}] WRITE_MEM ACC -> [{b_field}]")

        elif mnemonic == "SHR":
            val = memory[b_field]
            accumulator = val >> 1
            print(f"[{pc:04X}] SHR       "
                  f"[{b_field}] ({val}) -> "
                  f"ACC ({accumulator})")

        else:
            print(f"[{pc:04X}] Неизвестная команда "
                  f"(A={a_field})")
            break

        pc += INSTRUCTION_SIZE

    save_dump(memory, start_addr, end_addr, dump_file)


if __name__ == "__main__":
    main()