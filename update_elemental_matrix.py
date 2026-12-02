import os

path_elem = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Rules\ElementalMatrix.cs'
with open(path_elem, 'r', encoding='utf-8') as f:
    code = f.read()

target = """            if ((targetImmuneMask & (1 << elemIndex)) != 0)
            {
                if (weaponInnateElement != ElementType.None && weaponInnateElement == attackerPrimaryInnate)
                    return MULT_RESONANCE_PIERCE;
                return MULT_IMMUNE;
            }"""

replace = """            // Imunidade absoluta racial/status (targetImmuneMask) NUNCA é perfurada por ressonância!
            if ((targetImmuneMask & (1 << elemIndex)) != 0)
            {
                return MULT_IMMUNE;
            }"""

if target in code:
    code = code.replace(target, replace)
    print("Replaced absolute immunity check in ElementalMatrix.cs")
else:
    print("WARNING: target not found in ElementalMatrix.cs")

with open(path_elem, 'w', encoding='utf-8') as f:
    f.write(code)

print("ElementalMatrix.cs updated.")
