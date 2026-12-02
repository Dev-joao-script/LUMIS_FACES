# -*- coding: utf-8 -*-
path_tests = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs'
with open(path_tests, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Fix u29_3A.EquipSkill
code = code.replace('u29_3A.EquipSkill("Mors Negata!", "Reação");', 'u29_3A.EquippedReactionSkillId = "Mors Negata!";')

# 2. Fix uPass and EquipmentItem in 29.17
code = code.replace('var uPass = CharacterFactory.CreateCanonicalCharacter("U_PASS", "Passista", RaceType.Humano, OficioId.PassistaDaMorte, 10);',
                    'var uPass29_17 = CharacterFactory.CreateCanonicalCharacter("U_PASS", "Passista", RaceType.Humano, OficioId.PassistaDaMorte, 10);')
code = code.replace('uPass.EquipSkin(OficioId.PassistaDaMorte);', 'uPass29_17.EquipSkin(OficioId.PassistaDaMorte);')
code = code.replace('uPass.EquippedRightHand = new EquipmentItem("Espada Longa", ItemCategory.Arma, 10, 0, 0, 0, 0, ElementType.Fisico);',
                    'uPass29_17.EquippedRightHand = new EquipmentItem { Name = "Espada Longa", Category = ItemCategory.Arma, WeaponPower = 10, WeaponKind = WeaponType.Espada };')
code = code.replace('uPass.CurrentMP = 100; uPass.Speed = 10;', 'uPass29_17.CurrentMP = 100; uPass29_17.Speed = 10;')
code = code.replace('app29_17.AddUnit(uPass, 1, 1, 1, UnitFacing8.East, "P01");', 'app29_17.AddUnit(uPass29_17, 1, 1, 1, UnitFacing8.East, "P01");')
code = code.replace('int aions_after_use3 = uPass.CurrentMP;', 'int aions_after_use3 = uPass29_17.CurrentMP;')

# 3. Fix EquipmentItem in 29.18
code = code.replace('uPass18.EquippedRightHand = new EquipmentItem("Espada Longa", ItemCategory.Arma, 10, 0, 0, 0, 0, ElementType.Fisico);',
                    'uPass18.EquippedRightHand = new EquipmentItem { Name = "Espada Longa", Category = ItemCategory.Arma, WeaponPower = 10, WeaponKind = WeaponType.Espada };')

# 4. Fix uFast in 29.20
code = code.replace('var uFast = CharacterFactory.CreateCanonicalCharacter("U_FAST", "FastGuy", RaceType.Humano, OficioId.Soldado, 10);',
                    'var uFast29_20 = CharacterFactory.CreateCanonicalCharacter("U_FAST", "FastGuy", RaceType.Humano, OficioId.Soldado, 10);')
code = code.replace('uFast.Speed = 10;', 'uFast29_20.Speed = 10;')
code = code.replace('app29_20.AddUnit(uFast, 1, 1, 1, UnitFacing8.East, "F01");', 'app29_20.AddUnit(uFast29_20, 1, 1, 1, UnitFacing8.East, "F01");')

with open(path_tests, 'w', encoding='utf-8') as f:
    f.write(code)

print("EngineVerificationTest.cs fixed.")
