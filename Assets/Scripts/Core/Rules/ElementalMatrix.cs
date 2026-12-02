namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;

    /// <summary>
    /// Os 18 Tipos Elementais e Cósmicos Canônicos (Substitutos definitivos do Zodíaco do FFT).
    /// Mapeamento exato de v1_elements.h e da planilha oficial v12.
    /// </summary>
    public enum ElementType
    {
        Agua = 0,
        Fogo = 1,
        Terra = 2,
        Relampago = 3,
        Gelo = 4,
        Natureza = 5,
        Vento = 6,
        Metal = 7,
        Fisico = 8,
        Sangue = 9,
        Morte = 10,
        Veneno = 11,
        Sombras = 12,
        Luz = 13,
        Tempo = 14,
        Ilusao = 15,
        Divino = 16,
        Cosmico = 17,
        None = -1
    }

    /// <summary>
    /// Matriz 18x18 Exata de Tipos Elementais (324 Pares Canônicos).
    /// Multiplicadores:
    ///  200% = 2.0x (Fraqueza / Vantagem Crítica)
    ///  100% = 1.0x (Neutro)
    ///   50% = 0.5x (Resistência / Meio-Dano)
    ///    0% = 0.0x (Imunidade / Nulo)
    /// -100% = -1.0x (Absorção / Cura de HP)
    /// </summary>
    public static class ElementalMatrix
    {
        public const int ELEMENT_COUNT = 18;

        public const float MULT_WEAKNESS = 2.0f;
        public const float MULT_NEUTRAL = 1.0f;
        public const float MULT_RESIST = 0.5f;
        public const float MULT_IMMUNE = 0.0f;
        public const float MULT_ABSORB = -1.0f;
        public const float MULT_RESONANCE_PIERCE = 0.5f;
        public const float MULT_RESONANCE_BONUS = 3.0f; // Bate com o dobro do bônus (+200% = 3.0x) conforme DEC-61

        // Matriz 18x18: Linha = Ataque, Coluna = Defesa (s_v1_element_matrix de v1_elements.c)
        private static readonly int[,] s_matrix = new int[18, 18]
        {
            /* AGUA      */ { 100, 200, 200,  50, 200,  50, 100, 100, 100,   0, 100,  50, 100, 100, 100, 100, 100, 100 },
            /* FOGO      */ {  50,  50,  50, 100, 200, 200, 100, 200, 100, 100, 100,   0, 100, 100, 100, 100, 100, 100 },
            /* TERRA     */ {  50, 200,  50, 200, 100,  50,  50,   0, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100 },
            /* RELAMPAGO */ { 200, 100,  50,  50, 100, 100, 200,  50, 100, 100, 100, 100, 100,   0, 100, 100, 100, 100 },
            /* GELO      */ {  50,  50, 100, 100,  50, 200,  50,  50, 100, 200, 100, 100, 100, 100, 100, 100, 100, 100 },
            /* NATUREZA  */ { 200,  50, 200, 100,  50,  50,   0, 100, 100, 100, 100, 200, 100, 100, 100, 100, 100, 100 },
            /* VENTO     */ { 100, 100,   0,  50,  50, 200,  50, 100, 100, 100, 100, 100, 200, 100, 100, 100, 100, 100 },
            /* METAL     */ { 100,  50,  50, 200, 200, 100, 100,  50, 200,   0, 100, 100, 100, 100, 100, 100, 100, 100 },
            /* FISICO    */ { 100, 100, 100, 100, 100, 100, 100, 200,  50, 100,   0, 100, 100, 100, 200,  50, 100, 100 },
            /* SANGUE    */ {   0, 100, 100, 100,  50, 100, 100,   0, 100,  50, 200,  50, 100, 200, 100, 100, 100, 100 },
            /* MORTE     */ { 100, 100, 100, 100, 100, 200, 100, 100,   0, 200,  50,   0, 100,  50, 100, 100,  50, 100 },
            /* VENENO    */ { 200,   0, 100, 100, 100, 200, 100, 100, 100, 200,   0,  50, 100, 100, 100, 100,  50, 100 },
            /* SOMBRAS   */ { 100, 100, 100, 100, 100, 100,  50, 100, 100, 100, 100, 100,  50, 200,   0, 200,  50, 100 },
            /* LUZ       */ { 100, 100, 100,   0, 100, 100, 100, 100, 100,  50, 200, 100, 200,  50, 100,   0,  50,  50 },
            /* TEMPO     */ { 100, 100, 100, 100,   0, 100, 100, 100,  50, 100, 100, 100, 200, 100,  50, 200, 100, 200 },
            /* ILUSAO    */ { 100, 100, 100, 100, 100, 100, 100, 100, 200, 100, 100, 100,  50,   0,  50,  50, 100,   0 },
            /* DIVINO    */ { 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 200, 200, 200,   0, 100, 100,  50,  50 },
            /* COSMICO   */ { 100, 100, 100, 100, 100, 100, 100, 100,   0, 100, 100, 100, 100, 200,  50, 200, 200,  50 }
        };

        public static int GetMultiplierPercent(ElementType attack, ElementType defense)
        {
            if (attack == ElementType.None || defense == ElementType.None) return 100;
            int a = (int)attack;
            int d = (int)defense;
            if (a < 0 || a >= ELEMENT_COUNT || d < 0 || d >= ELEMENT_COUNT) return 100;
            return s_matrix[a, d];
        }

        public static float GetMultiplier(ElementType attack, ElementType defense)
        {
            return GetMultiplierPercent(attack, defense) / 100.0f;
        }

        /// <summary>
        /// Cálculo Canônico Completo de Combate (Ressonância DEC-61 + Penetrações + Multi-defensor).
        /// </summary>
        public static float CalculateCombatMultiplier(
            ElementType actionElement,
            ElementType attackerPrimaryInnate,
            ElementType weaponInnateElement,
            IList<ElementType> defenderInnateTypes,
            int targetImmuneMask,
            int targetResistMask,
            int attackerDamageBoostPercent)
        {
            ElementType effectiveElement = actionElement;

            if (effectiveElement == ElementType.None)
            {
                if (weaponInnateElement != ElementType.None)
                    effectiveElement = weaponInnateElement;
                else if (attackerPrimaryInnate != ElementType.None)
                    effectiveElement = attackerPrimaryInnate;
                else
                    return 1.0f;
            }

            int elemIndex = (int)effectiveElement;
            if (elemIndex < 0 || elemIndex >= ELEMENT_COUNT) return 1.0f;

            // Imunidade absoluta racial/status (targetImmuneMask) NUNCA é perfurada por ressonância!
            if ((targetImmuneMask & (1 << elemIndex)) != 0)
            {
                return MULT_IMMUNE;
            }

            int combinedPercent = 100;
            bool hitImmunity = false;

            if (defenderInnateTypes != null && defenderInnateTypes.Count > 0)
            {
                for (int i = 0; i < defenderInnateTypes.Count; i++)
                {
                    ElementType defType = defenderInnateTypes[i];
                    if (defType == ElementType.None) continue;

                    int matVal = GetMultiplierPercent(effectiveElement, defType);
                    if (matVal == 0)
                    {
                        hitImmunity = true;
                        break;
                    }
                    combinedPercent = (combinedPercent * matVal) / 100;
                }
            }

            bool isResonance = (weaponInnateElement != ElementType.None && weaponInnateElement == attackerPrimaryInnate);
            if (isResonance)
            {
                if (hitImmunity)
                {
                    combinedPercent = 50;
                    hitImmunity = false;
                }
                else if (combinedPercent > 100)
                {
                    int bonus = combinedPercent - 100;
                    combinedPercent = 100 + (bonus * 2);
                }
            }
            else if (hitImmunity)
            {
                return MULT_IMMUNE;
            }

            if ((targetResistMask & (1 << elemIndex)) != 0)
            {
                combinedPercent = (combinedPercent * 50) / 100;
            }

            if (attackerDamageBoostPercent > 0)
            {
                combinedPercent = (combinedPercent * (100 + attackerDamageBoostPercent)) / 100;
            }

            return combinedPercent / 100.0f;
        }

        public static float CalculateCombatMultiplier(
            ElementType actionElement,
            ElementType attackerPrimaryInnate,
            ElementType weaponInnateElement,
            IList<ElementType> defenderInnateTypes)
        {
            return CalculateCombatMultiplier(actionElement, attackerPrimaryInnate, weaponInnateElement, defenderInnateTypes, 0, 0, 0);
        }

        /// <summary>
        /// Composição Ofensiva de Duplo Elemento (Equação 3 / DEC-61):
        /// M_total = M_18(elem1, alvo) * M_18(elem2, alvo) quando distintos.
        /// Exemplo canônico: Água + Fogo contra Gelo = 2.0 * 2.0 = 4.0x.
        /// Se elem2 for None ou igual a elem1, aplica o multiplicador individual.
        /// </summary>
        public static float CalculateDualElementalMultiplier(ElementType elem1, ElementType elem2, ElementType targetElem)
        {
            float m1 = GetMultiplier(elem1, targetElem);
            if (elem2 == ElementType.None || elem2 == elem1) return m1;
            float m2 = GetMultiplier(elem2, targetElem);
            return m1 * m2;
        }

        public static float CalculateDualCombatMultiplier(
            ElementType primaryElement,
            ElementType secondaryElement,
            ElementType attackerPrimaryInnate,
            ElementType weaponInnateElement,
            IList<ElementType> defenderInnateTypes,
            int targetImmuneMask,
            int targetResistMask,
            int attackerDamageBoostPercent)
        {
            if (secondaryElement == ElementType.None || secondaryElement == primaryElement)
            {
                return CalculateCombatMultiplier(primaryElement, attackerPrimaryInnate, weaponInnateElement, defenderInnateTypes, targetImmuneMask, targetResistMask, attackerDamageBoostPercent);
            }

            float m1 = CalculateCombatMultiplier(primaryElement, attackerPrimaryInnate, weaponInnateElement, defenderInnateTypes, targetImmuneMask, targetResistMask, 0);
            float m2 = CalculateCombatMultiplier(secondaryElement, attackerPrimaryInnate, weaponInnateElement, defenderInnateTypes, targetImmuneMask, targetResistMask, 0);

            float combined = m1 * m2;

            if (attackerDamageBoostPercent > 0)
            {
                combined = combined * (1.0f + (attackerDamageBoostPercent / 100.0f));
            }

            return combined;
        }
    }
}
