import os

path_eq = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Items\EquipmentSystem.cs'
with open(path_eq, 'r', encoding='utf-8') as f:
    eq_code = f.read()

target_eq = """        // Escudos (DEC-13: Retirou Evasão e substituiu por Mitigação Direta)
        public int PhysicalMitigationPercent { get; set; }
        public int MagicalMitigationPercent { get; set; }"""

replace_eq = """        // Escudos (V109: Mantêm evasão física S-EV e mágica S-MEV; Brocquel de Madeira = 12% S-EV)
        public int ShieldPhysicalEvade { get; set; } // S-EV
        public int ShieldMagicalEvade { get; set; }  // S-MEV
        public int PhysicalMitigationPercent { get; set; }
        public int MagicalMitigationPercent { get; set; }
        public int DefensePoints { get; set; } // Defesa Física em pontos inteiros"""

if target_eq in eq_code:
    eq_code = eq_code.replace(target_eq, replace_eq)
    print("Replaced shield properties in EquipmentSystem.cs")
else:
    print("WARNING: target_eq not found in EquipmentSystem.cs")

target_ctor = """            WeaponPower = 10;
            WeaponEvade = 5;
            PhysicalMitigationPercent = 0;
            MagicalMitigationPercent = 0;"""

replace_ctor = """            WeaponPower = 10;
            WeaponEvade = 5;
            ShieldPhysicalEvade = 0;
            ShieldMagicalEvade = 0;
            PhysicalMitigationPercent = 0;
            MagicalMitigationPercent = 0;
            DefensePoints = 0;"""

if target_ctor in eq_code:
    eq_code = eq_code.replace(target_ctor, replace_ctor)
    print("Replaced constructor in EquipmentSystem.cs")

# Add Brocquel factory before CanUnequip
target_canunequip = """        public bool CanUnequip()
        {
            return !IsVampireCollar;
        }"""

replace_canunequip = """        public static EquipmentItem CreateBrocquelDeMadeira()
        {
            return new EquipmentItem
            {
                Id = "EQP_BROCQUEL_MADEIRA",
                Name = "Brocquel de Madeira",
                Category = ItemCategory.Escudo,
                Material = ItemMaterialType.Madeira,
                ShieldPhysicalEvade = 12, // 12% S-EV per V109
                ShieldMagicalEvade = 0,
                PhysicalMitigationPercent = 0,
                DefensePoints = 0,
                WeightKg = 1.8f
            };
        }

        public bool CanUnequip()
        {
            return !IsVampireCollar;
        }"""

if target_canunequip in eq_code:
    eq_code = eq_code.replace(target_canunequip, replace_canunequip)
    print("Added Brocquel factory in EquipmentSystem.cs")

with open(path_eq, 'w', encoding='utf-8') as f:
    f.write(eq_code)


# 2. Update CharacterData.cs
path_char = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Rules\CharacterData.cs'
with open(path_char, 'r', encoding='utf-8') as f:
    char_code = f.read()

target_char_evade = """        // Evasões e Mitigação
        public int ClassEvade { get; set; }
        public int ArmorEvade { get; set; }
        public int AccessoryEvade { get; set; }
        public int WeaponEvade { get; set; }
        public int ShieldPhysicalMitigation { get; set; } // DEC-13"""

replace_char_evade = """        // Evasões e Mitigação (V109: Escudos mantêm S-EV e S-MEV)
        public int ClassEvade { get; set; }
        public int ArmorEvade { get; set; }
        public int AccessoryEvade { get; set; }
        public int WeaponEvade { get; set; }
        public int ShieldPhysicalEvade { get; set; } // S-EV
        public int ShieldMagicalEvade { get; set; }  // S-MEV
        public int ShieldPhysicalMitigation { get; set; }"""

if target_char_evade in char_code:
    char_code = char_code.replace(target_char_evade, replace_char_evade)
    print("Replaced evade properties in CharacterData.cs")

target_refresh = """            if (CurrentHP > MaxHP) CurrentHP = MaxHP;
            if (CurrentMP > MaxMP) CurrentMP = MaxMP;
        }"""

replace_refresh = """            // Atualiza escudos equipados preservando S-EV e mitigação separadamente
            if (EquippedLeftHand != null && EquippedLeftHand.Category == ItemCategory.Escudo)
            {
                ShieldPhysicalEvade = EquippedLeftHand.ShieldPhysicalEvade;
                ShieldMagicalEvade = EquippedLeftHand.ShieldMagicalEvade;
                ShieldPhysicalMitigation = EquippedLeftHand.PhysicalMitigationPercent;
            }

            if (CurrentHP > MaxHP) CurrentHP = MaxHP;
            if (CurrentMP > MaxMP) CurrentMP = MaxMP;
        }"""

if target_refresh in char_code:
    char_code = char_code.replace(target_refresh, replace_refresh)
    print("Replaced refresh in CharacterData.cs")

with open(path_char, 'w', encoding='utf-8') as f:
    f.write(char_code)

print("CharacterData.cs and EquipmentSystem.cs updated successfully.")
