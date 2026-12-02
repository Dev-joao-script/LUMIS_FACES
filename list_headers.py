with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\last_user_prompt_full.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()
headers = [line for line in lines if line.startswith('#')]
for h in headers:
    print(h)
