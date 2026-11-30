import sys
import os

OPCODES = {
    "LOAD_CONST": 16,
    "READ_MEM": 173,
    "WRITE_MEM": 120,
    "SHR": 208
}


def parse_asm(filepath):
    commands = []

    with open(filepath, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()

            if not line or line.startswith('#') or line == 'program:':
                continue

            if line.startswith('-'):
                line = line[1:].strip()

            if ':' not in line:
                continue

            parts = line.split(':', 1)
            if len(parts) != 2:
                raise ValueError(f"Строка {line_num}: Ошибка формата YAML")

            mnemonic = parts[0].strip().upper()
            operand_str = parts[1].strip()

            operand_str = operand_str.replace('"', '').replace("'", "")

            if mnemonic not in OPCODES:
                raise ValueError(f"Строка {line_num}: Неизвестная команда '{mnemonic}'")

            try:
                operand = int(operand_str)
            except ValueError:
                raise ValueError(f"Строка {line_num}: Операнд должен быть числом")

            commands.append((mnemonic, OPCODES[mnemonic], operand))

    return commands


def print_test_mode(commands):
    print("~~~ Тестирование ~~~")
    for mnemonic, A, B in commands:
        encoded_val = A | (B << 8)

        byte_seq = encoded_val.to_bytes(5, byteorder='little')

        hex_str = ", ".join([f"0x{b:02x}" for b in byte_seq])
        print(f"{mnemonic:<10} | A={A:3}, B={B:<4} | Байты: [{hex_str}]")


def main():
    if len(sys.argv) < 4:
        print("Аргументы не переданы. Запуск в тестовом режиме по умолчанию...")
        input_file = "tests/test_program.yaml"
        output_file = "output.bin"
        test_mode_str = '1'
    else:
        input_file, output_file, test_mode_str = sys.argv[1:4]

    if not os.path.exists(input_file):
        print(f"Ошибка: Файл {input_file} не найден.")
        print("Убедитесь, что вы находитесь в корневой папке проекта (там, где лежит папка tests).")
        sys.exit(1)

    try:
        commands = parse_asm(input_file)

        if test_mode_str == '1':
            print_test_mode(commands)
        else:
            print(f"Успешно разобрано команд: {len(commands)}")
            with open(output_file, 'wb') as _:
                pass

    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()