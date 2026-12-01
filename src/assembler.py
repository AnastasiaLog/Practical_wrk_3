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
            mnemonic = parts[0].strip().upper()
            operand_str = parts[1].strip().replace('"', '').replace("'", "")

            if mnemonic not in OPCODES:
                msg = f"Строка {line_num}: Неизвестная команда '{mnemonic}'"
                raise ValueError(msg)

            try:
                operand = int(operand_str)
            except ValueError:
                raise ValueError(f"Строка {line_num}: Операнд должен быть числом")

            commands.append((mnemonic, OPCODES[mnemonic], operand))
    return commands


def encode_instruction(mnemonic, A, B):
    encoded_val = A | (B << 8)
    return encoded_val.to_bytes(5, byteorder='little')


def main():
    if len(sys.argv) < 4:
        print("Аргументы не переданы. Запуск в тестовом режиме по умолчанию...")
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        input_file = os.path.join(base_dir, "tests", "test_program.yaml")
        output_file = os.path.join(base_dir, "output.bin")
        test_mode_str = '1'
    else:
        input_file, output_file, test_mode_str = sys.argv[1:4]
        if not os.path.isabs(input_file):
            input_file = os.path.abspath(input_file)
        if not os.path.isabs(output_file):
            output_file = os.path.abspath(output_file)

    if not os.path.exists(input_file):
        print(f"Ошибка: Файл {input_file} не найден.")
        sys.exit(1)

    try:
        commands = parse_asm(input_file)

        binary_data = bytearray()
        for cmd in commands:
            mnemonic, A, B = cmd
            binary_data.extend(encode_instruction(mnemonic, A, B))

        with open(output_file, 'wb') as f:
            f.write(binary_data)

        size_bytes = os.path.getsize(output_file)
        print(f"Ассемблирование завершено успешно!")
        print(f"Размер двоичного файла: {size_bytes} байт.")

        if test_mode_str == '1':
            print("\n~~~ Тестирование (Байтовый формат) ~~~")
            for i, cmd in enumerate(commands):
                mnemonic, A, B = cmd
                chunk = binary_data[i * 5: (i + 1) * 5]
                hex_str = ", ".join([f"0x{b:02x}" for b in chunk])
                print(f"{mnemonic:<10} | A={A:3}, B={B:<4} | Байты: [{hex_str}]")

    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()