# -*- coding: utf-8 -*-
path_app = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path_app, 'r', encoding='utf-8') as f:
    app_code = f.read()

target_isalive = '''        public bool IsAlive { get { return Character != null && Character.CurrentHP > 0 && !Character.IsDead && !Character.IsKO; } }
        public bool IsKO { get { return Character != null && (Character.IsKO || Character.CurrentHP <= 0); } }'''

new_isalive = '''        public bool IsAlive
        {
            get
            {
                if (Character == null) return false;
                bool hasMorsNegata = Character.IsSkillLearned("Mors Negata!") || Character.EquippedReactionSkillId == "Mors Negata!";
                if (hasMorsNegata && Character.CurrentMP > 0 && !HasCondition(StatusCondition.Moribundo) && !Character.IsDead)
                {
                    return true;
                }
                return Character.CurrentHP > 0 && !Character.IsDead && !Character.IsKO && !HasCondition(StatusCondition.Moribundo);
            }
        }

        public bool IsKO
        {
            get
            {
                if (Character == null) return false;
                bool hasMorsNegata = Character.IsSkillLearned("Mors Negata!") || Character.EquippedReactionSkillId == "Mors Negata!";
                if (hasMorsNegata && Character.CurrentMP > 0 && !HasCondition(StatusCondition.Moribundo) && !Character.IsDead)
                {
                    return false;
                }
                return Character.IsKO || Character.CurrentHP <= 0 || HasCondition(StatusCondition.Moribundo);
            }
        }'''

if target_isalive in app_code:
    app_code = app_code.replace(target_isalive, new_isalive)
    print("IsAlive and IsKO replaced successfully.")
else:
    print("target_isalive not found!")

with open(path_app, 'w', encoding='utf-8') as f:
    f.write(app_code)

path_tests = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs'
with open(path_tests, 'r', encoding='utf-8') as f:
    test_code = f.read()

# Fix 29.13: give target 10000 HP so it survives the attack
target_t13 = '''            var u29_13B = CharacterFactory.CreateCanonicalCharacter("U29_13B", "Target", RaceType.Humano, OficioId.Soldado, 10);
            app29_13.AddUnit(u29_13A, 1, 1, 2, UnitFacing8.East, "W01");'''

new_t13 = '''            var u29_13B = CharacterFactory.CreateCanonicalCharacter("U29_13B", "Target", RaceType.Humano, OficioId.Soldado, 10);
            u29_13B.CurrentHP = 10000; u29_13B.MaxHP = 10000;
            app29_13.AddUnit(u29_13A, 1, 1, 2, UnitFacing8.East, "W01");'''

if target_t13 in test_code:
    test_code = test_code.replace(target_t13, new_t13)
    print("Test 29.13 HP updated.")

with open(path_tests, 'w', encoding='utf-8') as f:
    f.write(test_code)

print("Fixes written.")
