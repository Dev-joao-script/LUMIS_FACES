import os

path_pal = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Rules\PaladinEvocareSystem.cs'
with open(path_pal, 'r', encoding='utf-8') as f:
    code = f.read()

target = """        public bool ExecuteEvocareSanctus(CharacterData paladin, CharacterData target, PaladinEntityModel model, out int effectValue)
        {
            effectValue = 0;
            if (paladin == null || target == null) return false;
            if (!CanManifest()) return false;

            int stage = GetStageForLevel(paladin.Level);
            ChosenModel = model;"""

replace = """        public bool ExecuteEvocareSanctus(CharacterData paladin, CharacterData target, PaladinEntityModel model, out int effectValue)
        {
            effectValue = 0;
            if (paladin == null || target == null) return false;
            if (HasManifestedInEncounter) return false;
            if (ChosenModel == PaladinEntityModel.None)
            {
                ChosenModel = model;
            }

            int stage = GetStageForLevel(paladin.Level);"""

if target in code:
    code = code.replace(target, replace)
    print("Fixed ExecuteEvocareSanctus in PaladinEvocareSystem.cs")
else:
    print("WARNING: target not found in PaladinEvocareSystem.cs")

with open(path_pal, 'w', encoding='utf-8') as f:
    f.write(code)

print("PaladinEvocareSystem.cs updated.")
