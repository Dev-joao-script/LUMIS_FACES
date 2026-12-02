import os

path_alc = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Rules\AlchemyPotionSystem.cs'
with open(path_alc, 'r', encoding='utf-8') as f:
    code = f.read()

target = """            return removed;
        }
    }
}"""

replace = """            return removed;
        }

        // =====================================================================
        // EXECUÇÃO FUNCIONAL DAS 5 HABILIDADES DO ALQUIMISTA (HAB-OF-001 a 005)
        // =====================================================================

        /// <summary>
        /// HAB-OF-001: Poção Curativa (Alquimista Grau 1)
        /// Consome poção do inventário, cura HP com base em Potência e Pureza + Fé.
        /// </summary>
        public static int ExecuteHealingPotion(CharacterData alchemist, CharacterData target, int potencyZ, int purityPercent)
        {
            if (alchemist == null || target == null || target.IsDead) return 0;
            int fe = alchemist.Morale.Fe;
            int calculatedHeal = CalculatePotionHealing(potencyZ, purityPercent, fe);
            int missing = target.MaxHP - target.CurrentHP;
            int actualHealed = Math.Min(missing, calculatedHeal);
            target.CurrentHP += actualHealed;
            return actualHealed;
        }

        /// <summary>
        /// HAB-OF-002: Éter Menor / Recuperação de Aions (Alquimista Grau 2)
        /// Consome éter, recupera Aions normais até o limite de A_ef (MaxMP).
        /// </summary>
        public static int ExecuteAionEther(CharacterData alchemist, CharacterData target, int etherAionAmount)
        {
            if (alchemist == null || target == null || target.IsDead) return 0;
            int space = target.MaxMP - target.CurrentMP;
            int actualRestored = Math.Min(space, etherAionAmount);
            target.CurrentMP += actualRestored;
            return actualRestored;
        }

        /// <summary>
        /// HAB-OF-003: Frasco de Veneno / Dano de Arremesso (Alquimista Grau 3)
        /// Arremessa frasco de veneno: calcula dano via Matriz 18x18 e aplica condição Veneno.
        /// </summary>
        public static int ExecutePoisonFlaskThrow(CharacterData alchemist, CharacterData target, int baseDamage)
        {
            if (alchemist == null || target == null || target.IsDead) return 0;

            // Matriz 18x18 Veneno vs Inato do Alvo
            float mult = ElementalMatrix.GetMultiplier(ElementType.Veneno, target.InnateElement);
            if (mult <= 0.001f) return 0; // Imunidade a Veneno

            int finalDamage = Math.Max(1, (int)(baseDamage * mult));
            target.CurrentHP = Math.Max(0, target.CurrentHP - finalDamage);
            if (target.CurrentHP == 0) target.EnterKOCondition();

            // Aplica condição Veneno se sobreviveu
            if (!target.IsDead && !target.ActiveStatuses.Contains(StatusCondition.Veneno))
            {
                target.ActiveStatuses.Add(StatusCondition.Veneno);
            }

            return finalDamage;
        }

        /// <summary>
        /// HAB-OF-004: Antídoto / Purificação de Veneno (Alquimista Grau 4)
        /// Consome antídoto e purifica a condição Veneno do alvo.
        /// </summary>
        public static bool ExecuteAntidote(CharacterData alchemist, CharacterData target)
        {
            if (alchemist == null || target == null || target.IsDead) return false;
            if (target.HasStatus(StatusCondition.Veneno))
            {
                target.ActiveStatuses.Remove(StatusCondition.Veneno);
                return true;
            }
            return false;
        }

        /// <summary>
        /// HAB-OF-005: Pó de Fênix / Ressurreição Alquímica (Alquimista Grau 5)
        /// Ressuscita aliado KO com 50% do HPmax do Alquimista. Falha contra Zumbi.
        /// </summary>
        public static int ExecutePhoenixResurrection(CharacterData alchemist, CharacterData fallenTarget)
        {
            return ApplyPhoenixDown(alchemist, fallenTarget);
        }
    }
}"""

if target in code:
    code = code.replace(target, replace)
    print("Added Alchemist skill execution methods to AlchemyPotionSystem.cs")
else:
    print("WARNING: target not found in AlchemyPotionSystem.cs")

with open(path_alc, 'w', encoding='utf-8') as f:
    f.write(code)

print("AlchemyPotionSystem.cs updated.")
