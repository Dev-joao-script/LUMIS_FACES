with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\last_user_prompt_full.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re
sections = re.split(r'\n(?=## )', text)
for s in sections:
    header = s.splitlines()[0]
    if any(k in header for k in ['8.', '9.', '10.', '11.', '12.', '13.', '14.', '16.']):
        print("--------------------------------------------------")
        print(s)
