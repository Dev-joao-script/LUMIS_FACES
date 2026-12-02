# -*- coding: utf-8 -*-
path_app = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path_app, 'r', encoding='utf-8') as f:
    code = f.read()

# Fix TraceCategory.REACTION -> TraceCategory.PASSIVE
code = code.replace('Category = TraceCategory.REACTION,', 'Category = TraceCategory.PASSIVE,')

# Fix TraceCategory.VITAL -> TraceCategory.HEAL
code = code.replace('Category = TraceCategory.VITAL,', 'Category = TraceCategory.HEAL,')

# Fix u.Character.IsKO = false;
code = code.replace('u.Character.IsKO = false;', '// IsKO is derived from CurrentHP > 0')

# Fix Procella sword and skin check
old_procella_check = '''                bool hasSword = caster.Character.EquippedRightHand != null &&
                    (caster.Character.EquippedRightHand.Name.IndexOf("Espada", StringComparison.OrdinalIgnoreCase) >= 0 ||
                     caster.Character.EquippedRightHand.Description.IndexOf("espada", StringComparison.OrdinalIgnoreCase) >= 0 ||
                     caster.Character.EquippedRightHand.Category == ItemCategory.Arma);
                bool isPassistaSkin = caster.Character.CurrentOficio == OficioId.PassistaDaMorte ||
                    (caster.Character.SkinId != null && caster.Character.SkinId.IndexOf("Passista", StringComparison.OrdinalIgnoreCase) >= 0);'''

new_procella_check = '''                bool hasSword = caster.Character.EquippedRightHand != null &&
                    (caster.Character.EquippedRightHand.Name.IndexOf("Espada", StringComparison.OrdinalIgnoreCase) >= 0 ||
                     caster.Character.EquippedRightHand.Category == ItemCategory.Arma);
                bool isPassistaSkin = caster.Character.CurrentOficio == OficioId.PassistaDaMorte ||
                    caster.Character.CurrentSkin == OficioId.PassistaDaMorte;'''

if old_procella_check in code:
    code = code.replace(old_procella_check, new_procella_check)
    print("Procella check replaced successfully.")
else:
    print("Procella check pattern not matched directly.")

with open(path_app, 'w', encoding='utf-8') as f:
    f.write(code)

print("Fixes applied.")
