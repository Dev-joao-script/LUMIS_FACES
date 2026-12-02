import os

path_golem = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Entities\GolemSystem.cs'
with open(path_golem, 'r', encoding='utf-8') as f:
    code = f.read()

target = """        public int CalculateEntryImpactDamage()
        {
            return (int)Math.Floor(MaxHP * 0.30f);
        }

        public abstract int ExecuteBasicAttack(CharacterData target);"""

replace = """        public int CalculateEntryImpactDamage()
        {
            return (int)Math.Floor(MaxHP * 0.30f);
        }

        /// <summary>
        /// Caminho real de recebimento de dano aplicando a mitigação percentual do Golem.
        /// Retorna o dano restante efetivamente descontado do CurrentHP.
        /// </summary>
        public int ReceiveDamage(int incomingDamage, out int mitigatedAmount)
        {
            if (incomingDamage <= 0)
            {
                mitigatedAmount = 0;
                return 0;
            }
            mitigatedAmount = (int)Math.Floor(incomingDamage * DamageMitigationPercent);
            int netDamage = incomingDamage - mitigatedAmount;
            CurrentHP = Math.Max(0, CurrentHP - netDamage);
            return netDamage;
        }

        public int ReceiveDamage(int incomingDamage)
        {
            int dummy;
            return ReceiveDamage(incomingDamage, out dummy);
        }

        public abstract int ExecuteBasicAttack(CharacterData target);"""

if target in code:
    code = code.replace(target, replace)
    print("Added ReceiveDamage to GolemSystem.cs")
else:
    print("WARNING: target not found in GolemSystem.cs")

with open(path_golem, 'w', encoding='utf-8') as f:
    f.write(code)

print("GolemSystem.cs updated.")
