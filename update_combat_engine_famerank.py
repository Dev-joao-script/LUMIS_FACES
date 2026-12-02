import os

base_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts'

# 1. Update CombatEngine.cs
path_combat = os.path.join(base_path, 'Core', 'Rules', 'CombatEngine.cs')
with open(path_combat, 'r', encoding='utf-8') as f:
    combat_code = f.read()

# Update FameRank enum
old_famerank = """    public enum FameRank
    {
        Civil = 0,               // x1 Poder  (~10 soldados)
        Aventureiro = 1,         // x2 Poder  (~30 soldados)
        Heroi = 2,               // x4 Poder  (~300 soldados - Batalhão)
        Arauto = 3,              // x8 Poder  (~3.000 soldados)
        Campeao = 4,             // x16 Poder (~30.000 soldados)
        Comandante = 5,          // x32 Poder (~300.000 soldados)
        Lenda = 6,               // x64 Poder (~1.000.000 soldados)
        Soberano = 7,            // x128 Poder (~3.000.000 soldados)
        Semideus = 8             // x512 Poder (~10.000.000 soldados)
    }"""

new_famerank = """    public enum FameRank
    {
        Civil = 0,               // 0 FP, +0 Ímpeto
        Aventureiro = 1,         // 12 FP, +1 Ímpeto
        Heroi = 2,               // 30 FP, +2 Ímpeto
        Arauto = 3,              // 120 FP, +3 Ímpeto
        Beato = 4,               // 210 FP, +4 Ímpeto (Requisito estrito de Arauto da Luz)
        SantidadeLocal = 5,      // 330 FP, +5 Ímpeto
        SantidadeRegional = 6,   // 490 FP, +6 Ímpeto
        SantidadeContinental = 7,// 700 FP, +7 Ímpeto
        Tita = 8,                // 970 FP, +8 Ímpeto
        Divindade = 9            // 1320 FP, +9 Ímpeto
    }"""

if old_famerank in combat_code:
    combat_code = combat_code.replace(old_famerank, new_famerank)
    print("Replaced FameRank in CombatEngine.cs")

with open(path_combat, 'w', encoding='utf-8') as f:
    f.write(combat_code)

print("CombatEngine.cs written.")
