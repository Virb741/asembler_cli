with open('out.bin', 'rb') as f:
    data = f.read()

print(' '.join(f'{b:02X}' for b in data))