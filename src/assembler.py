import sys
import os

OPCODES = {
    "LOAD_CONST": 16,
    "READ_MEM": 173,
    "WRITE_MEM": 120,
    "SHR": 208
}

MIN_ARGS_COUNT = 4
INSTRUCTION_SIZE = 5
A_FIELD_SHIFT = 8
TEST_MODE_ON = '1'
ERROR_EXIT_CODE = 1
DASH_OFFSET = 1
SPLIT_LIMIT = 1
LINE_START_INDEX = 1
ARG_INPUT_IDX = 1
ARG_OUTPUT_IDX = 2
ARG_MODE_IDX = 3


def parse_asm(filepath):
    commands = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, LINE_START_INDEX):
            line = line.strip()
            if not line or line.startswith('#') or line == 'program:':
                continue
            if line.startswith('-'):
                line = line[DASH_OFFSET:].strip()
            if ':' not in line:
                continue

            parts = line.split(':', SPLIT_LIMIT)
            mnemonic = parts[0].strip().upper()
            operand_str = parts[1].strip().replace('"', '')
            operand_str = operand_str.replace("'", "")

            if mnemonic not in OPCODES:
                msg = f"Строка {line_num}: Неизвестная команда "
                msg += f"'{mnemonic}'"
                raise ValueError(msg)

            try:
                operand = int(operand_str)
            except ValueError:
                msg = f"Строка {line_num}: Операнд "
                msg += "должен быть числом"
                raise ValueError(msg)

            commands.append((mnemonic, OPCODES[mnemonic], operand))
    return commands


def encode_instruction(mnemonic, field_a, field_b):
    encoded_val = field_a | (field_b << A_FIELD_SHIFT)
    return encoded_val.to_bytes(INSTRUCTION_SIZE, byteorder='little')


def main():
    if len(sys.argv) < MIN_ARGS_COUNT:
        msg = "Аргументы не переданы. Запуск в тестовом "
        msg += "режиме по умолчанию..."
        print(msg)

        base_dir = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
        input_file = os.path.join(base_dir, "tests", "test_program.yaml")
        output_file = os.path.join(base_dir, "output.bin")
        test_mode_str = TEST_MODE_ON
    else:
        input_file = sys.argv[ARG_INPUT_IDX]
        output_file = sys.argv[ARG_OUTPUT_IDX]
        test_mode_str = sys.argv[ARG_MODE_IDX]

        if not os.path.isabs(input_file):
            input_file = os.path.abspath(input_file)
        if not os.path.isabs(output_file):
            output_file = os.path.abspath(output_file)

    if not os.path.exists(input_file):
        print(f"Ошибка: Файл {input_file} не найден.")
        sys.exit(ERROR_EXIT_CODE)

    try:
        commands = parse_asm(input_file)

        binary_data = bytearray()
        for cmd in commands:
            mnemonic, a_val, b_val = cmd
            binary_data.extend(encode_instruction(mnemonic, a_val, b_val))

        with open(output_file, 'wb') as f:
            f.write(binary_data)

        size_bytes = os.path.getsize(output_file)
        print(f"Ассемблирование завершено успешно!")
        print(f"Размер двоичного файла: {size_bytes} байт.")

        if test_mode_str == TEST_MODE_ON:
            print("\n~~~ Тестирование (Байтовый формат) ~~~")
            for i, cmd in enumerate(commands):
                mnemonic, a_val, b_val = cmd
                start = i * INSTRUCTION_SIZE
                end = (i + 1) * INSTRUCTION_SIZE
                chunk = binary_data[start:end]

                hex_str = ", ".join([f"0x{b:02x}" for b in chunk])
                print(f"{mnemonic:<10} | A={a_val:3}, B={b_val:<4} | "
                      f"Байты: [{hex_str}]")

    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(ERROR_EXIT_CODE)


if __name__ == "__main__":
    main()