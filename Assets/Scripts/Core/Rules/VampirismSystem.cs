namespace SfNL.Core.Rules
{
    using System;

    /// <summary>
    /// Sistema Canônico de Vampiros (Manual V109, aba 'Vampiros').
    /// Regras oficiais:
    /// - Penalidade 0: Bônus de +2 de Speed durante a noite.
    /// - Penalidade 1: Exposição diurna no início do turno próprio causa dano: 50% HPmax * M18(Luz, inato).
    ///   Inatos Sombras ou Morte morrem instantaneamente de dia sob o sol!
    /// - Penalidade 2: Vampiros não podem usar habilidades de Luz ou Cósmico.
    /// - Penalidade 3: Vampiros tem +10% em todos os seus danos se for do tipo Sombras.
    /// - Coleira do Vampiro: Acessório que anula penalidades 1 e 2; irremovível após equipar.
    /// - Identidade Permanente: Raça exibida vira 'Vampiro', preservando bônus raciais originais.
    /// </summary>
    public static class VampirismSystem
    {
        public static bool IsVampire(CharacterData unit)
        {
            if (unit == null) return false;
            return unit.HasStatus(StatusCondition.Vampirismo);
        }

        public static int GetNightSpeedBonus(CharacterData unit, bool isNight)
        {
            if (!isVampire(unit)) return 0;
            return isNight ? 2 : 0;
        }

        public static bool CanCastSpell(CharacterData unit, ElementType spellElement)
        {
            if (!isVampire(unit)) return true;
            if (unit.HasVampireCollar) return true;
            // Penalidade 2: Proíbe Luz e Cósmico
            if (spellElement == ElementType.Luz || spellElement == ElementType.Cosmico)
                return false;
            return true;
        }

        public static float GetDamageMultiplier(CharacterData unit)
        {
            if (!isVampire(unit)) return 1.0f;
            // Penalidade 3: +10% em todos os danos se for Sombras
            if (unit.InnateElement == ElementType.Sombras)
                return 1.10f;
            return 1.0f;
        }

        public static int ProcessDaylightExposure(CharacterData unit, bool isDaylight)
        {
            if (!isVampire(unit) || !isDaylight) return 0;
            if (unit.HasStatus(StatusCondition.Petrificado)) return 0; // COND-03: Estátua de pedra é imune a dano e sol
            if (unit.HasVampireCollar) return 0; // Coleira anula exposição diurna

            // Penalidade 1: Inatos Sombras ou Morte morrem instantaneamente sob sol!
            if (unit.InnateElement == ElementType.Sombras || unit.InnateElement == ElementType.Morte)
            {
                unit.CurrentHP = 0;
                unit.EnterKOCondition();
                return unit.MaxHP;
            }

            float lightMult = ElementalMatrix.GetMultiplier(ElementType.Luz, unit.InnateElement);
            int damage = (int)(unit.MaxHP * 0.50f * lightMult);
            unit.CurrentHP = Math.Max(0, unit.CurrentHP - damage);
            if (unit.CurrentHP == 0)
                unit.EnterKOCondition();
            return damage;
        }

        private static bool isVampire(CharacterData unit)
        {
            return unit != null && unit.HasStatus(StatusCondition.Vampirismo);
        }
    }
}
