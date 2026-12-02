with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\last_user_prompt_full.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect sections 5, 6, 7, 8, 9, 10, 11, 16
import re
sections = re.split(r'\n(?=## )', text)
for s in sections:
    header = s.splitlines()[0]
    print("=== " + header + " (len: " + str(len(s)) + ") ===")
    if any(k in header for k in ['5.', '6.', '7.', '8.', '9.', '10.', '11.', '16.', '17.']):
        print(s[:1500] + "\n...\n")
