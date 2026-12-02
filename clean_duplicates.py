import os
import re

scripts_dir = r"c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts"

# 1. Remove legacy conflicting files
for rel in ['Core/Items/ItemData.cs', 'Core/Items/MuleInventory.cs', 'Core/Rules/AionEnvironmentManager.cs']:
    p = os.path.join(scripts_dir, rel)
    if os.path.exists(p):
        os.remove(p)
        print(f"Removed legacy file: {rel}")

# 2. Update AbilityData.cs to match DEC-19/DEC-36 (4 passive slots)
ability_cs = """namespace FFT.Tactics.Core.Jobs
{
    using FFT.Tactics.Core.Rules;

    /// <summary>
    /// Os 4 Slots Passivos Canônicos (DEC-19, DEC-36):
    /// 1. Aura (Trocável em batalha)
    /// 2. Reação (Trocável em batalha)
    /// 3. Suporte (Trocável em batalha)
    /// 4. Movimento (Fixo / não trocável em combate)
    /// </summary>
    public enum PassiveSlotType
    {
        Aura = 0,
        Reacao = 1,
        Suporte = 2,
        Movimento = 3
    }

    [System.Serializable]
    public class PassiveAbility
    {
        public string Id { get; set; } = "";
        public string Name { get; set; } = "Habilidade Passiva";
        public PassiveSlotType Slot { get; set; } = PassiveSlotType.Suporte;
        public ElementType Element { get; set; } = ElementType.None;
        public int OpCost { get; set; } = 100;
        public bool IsEquipped { get; set; } = false;
        public string Description { get; set; } = "";
    }
}
"""
with open(os.path.join(scripts_dir, 'Core/Jobs/AbilityData.cs'), 'w', encoding='utf-8') as f:
    f.write(ability_cs.strip() + "\n")
print("Updated AbilityData.cs")

# 3. Clean duplicate MoraleStats in CharacterData.cs
cd_path = os.path.join(scripts_dir, 'Core/Rules/CharacterData.cs')
with open(cd_path, 'r', encoding='utf-8') as f:
    cd_text = f.read()

# Remove MoraleStats class definition if present
pattern = r'\[Serializable\]\s+public class MoraleStats\s*\{[\s\S]*?public static MoraleStats NaomiShield => new MoraleStats\(70, 50, 30\);\s*\}'
cd_text = re.sub(pattern, '', cd_text)

with open(cd_path, 'w', encoding='utf-8') as f:
    f.write(cd_text.strip() + "\n")
print("Cleaned duplicate MoraleStats from CharacterData.cs")
