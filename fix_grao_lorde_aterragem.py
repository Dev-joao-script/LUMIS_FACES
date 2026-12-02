import os

path_secret = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Jobs\SecretJobSkillsSystem.cs'
with open(path_secret, 'r', encoding='utf-8') as f:
    code = f.read()

target = """            graoLorde.Morale = new MoraleStats(
                graoLorde.Morale.Impeto + 2,
                graoLorde.Morale.Fe,
                graoLorde.Morale.Fervor
            );"""

replace = """            graoLorde.Morale = new MoraleStats(
                graoLorde.Morale.Fe,
                graoLorde.Morale.Fervor,
                graoLorde.Morale.Impeto + 2
            );"""

if target in code:
    code = code.replace(target, replace)
    print("Fixed MoraleStats constructor in SecretJobSkillsSystem.cs")
else:
    print("WARNING: target not found in SecretJobSkillsSystem.cs")

with open(path_secret, 'w', encoding='utf-8') as f:
    f.write(code)

print("SecretJobSkillsSystem.cs updated.")
