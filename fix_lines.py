# -*- coding: utf-8 -*-
path_tests = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs'
with open(path_tests, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if i == 647: # line 648 (0-indexed 647)
        if 'uFast29_20.Speed' in l:
            lines[i] = l.replace('uFast29_20.Speed', 'uFast.Speed')
    elif i == 2479: # line 2480
        if 'var uPass29_17' in l:
            lines[i] = l.replace('var uPass29_17', 'var uPass')
    elif i >= 2930 and i <= 2980:
        if 'uPass29_17' in l:
            lines[i] = l.replace('uPass29_17', 'uPassCase17')

with open(path_tests, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Line fixes applied.")
