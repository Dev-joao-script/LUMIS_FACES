with open(r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'private [^\;]+seed[^\;]*\;', text, re.IGNORECASE)
print('Seed matches:', matches)
matches2 = re.findall(r'public [^\;]+Seed[^\;]*\;', text, re.IGNORECASE)
print('Public seed matches:', matches2)

# Also check constructor
idx = text.find('public BattleApplication(')
if idx != -1:
    print(text[idx:idx+400])
