#!/usr/bin/env python3
import sys
import csv
import os

OPCODES = {
    'LOAD': 117,
    'READ': 13,
    'WRITE': 35,
    'NOT': 68,
}

def parse_asm_file(filepath):
    program = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for line_num, row in enumerate(reader, start=1):
            if not row or not row[0].strip():
                continue
            if len(row) != 2:
                raise ValueError(f"Line {line_num}: expected 2 columns, got {len(row)}")
            op, operand_str = row[0].strip(), row[1].strip()
            if op not in OPCODES:
                raise ValueError(f"Line {line_num}: unknown opcode '{op}'")
            try:
                operand = int(operand_str)
                if operand < 0:
                    raise ValueError("Operand must be non-negative")
            except ValueError as e:
                raise ValueError(f"Line {line_num}: invalid operand '{operand_str}'") from e
            program.append({'opcode': op, 'operand': operand})
    return program

def encode_instruction(instr):
    op = instr['opcode']
    operand = instr['operand']
    a = OPCODES[op]

    if op == 'NOT':
        b0 = a | ((operand & 0x7F) << 7)
        b1 = (operand >> 7) & 0xFF
        b2 = (operand >> 15) & 0xFF  
        return bytes([b0 & 0xFF, b1, b2])
    else:
        b0 = a | ((operand & 0x7F) << 7)
        b1 = (operand >> 7) & 0xFF
        b2 = (operand >> 15) & 0xFF
        b3 = (operand >> 23) & 0xFF
        b4 = (operand >> 31) & 0xFF
        return bytes([b0 & 0xFF, b1, b2, b3, b4])

def bytes_to_hex_str(byte_data):
    return ', '.join(f'0x{b:02X}' for b in byte_data)

def main():
    if len(sys.argv) not in (3, 4):
        print("Usage: py a_cli.py <input.asm.csv> <output.bin> [--test]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    test_mode = (len(sys.argv) == 4 and sys.argv[3] == '--test')

    if not os.path.exists(input_path):
        print(f"Error: input file not found: {input_path}")
        sys.exit(1)

    try:
        program = parse_asm_file(input_path)
    except Exception as e:
        print(f"Parsing error: {e}")
        sys.exit(1)

    binary_data = bytearray()
    for instr in program:
        binary_data.extend(encode_instruction(instr))

    if test_mode:
        print("Machine code (as in specification):")
        offset = 0
        for i, instr in enumerate(program):
            instr_bytes = encode_instruction(instr)
            hex_str = bytes_to_hex_str(instr_bytes)
            print(f"Instruction {i}: {instr['opcode']} {instr['operand']} → [{hex_str}]")
            offset += len(instr_bytes)
    else:
        with open(output_path, 'wb') as f:
            f.write(binary_data)
        print(f"Binary file '{output_path}' written. Size: {len(binary_data)} bytes.")

if __name__ == '__main__':
    main()