namespace SfNL.Core.Rules
{
    using System;
    using UnityEngine;

    public enum FacingDirection
    {
        Front,
        Side,
        Back
    }

    public struct DamageResult
    {
        public int Damage;
        public bool IsCritical;

        public DamageResult(int damage, bool isCritical)
        {
            Damage = damage;
            IsCritical = isCritical;
        }
    }

    /// <summary>
    /// Fórmulas Matemáticas Oficiais do Motor Tático SfNL (Manual V109 / Equações Vigentes 11–13, 36, 66, 92, 93, 95, 111).
    /// </summary>
    public static class CombatFormulas
    {
        private static readonly System.Random s_rng = new System.Random();

        /// <summary>
        /// Defesa Física (Eq. 111):
        /// DEF_base = floor(6 * (LVL - 1) / 119).
        /// DEF_ef = max(0, DEF_base + DEF_escudo_funcional + DEF_efeitos + bonusDraconiano).
        /// Bônus Draconiano = 2 pontos (em pontos inteiros de DEF).
        /// </summary>
        public static int CalculateEffectivePhysicalDefense(int level, int shieldDef, int effectsDef, bool isDraconian)
        {
            int defBase = (int)Math.Floor(6.0f * (level - 1) / 119.0f);
            int draconianBonus = isDraconian ? 2 : 0;
            return Math.Max(0, defBase + shieldDef + effectsDef + draconianBonus);
        }

        /// <summary>
        /// Resistência Mágica (Seção 14.3):
        /// R_M = clamp(Fervor_alvo_ef / 300, 0, 1/3).
        /// Máximo de 33.3% de mitigação por Fervor.
        /// </summary>
        public static float CalculateMagicResistance(int targetFervor)
        {
            float rm = Math.Max(0, targetFervor) / 300.0f;
            if (rm < 0f) rm = 0f;
            if (rm > 0.3333333f) rm = 0.3333333f;
            return rm;
        }

        /// <summary>
        /// Evasão Mágica (Eq. 66 / Seção 14.5):
        /// G_MEV = 0.40 + 0.60 * (1 - S_MEV/100) * (1 - A_MEV/100).
        /// P_final = clamp(P_entrada * G_MEV, 0, 100).
        /// Utiliza escudo funcional (S_MEV) e capa/acessório (A_MEV). Não usa C-EV nem armadura.
        /// </summary>
        public static float CalculateMagicEvasionFactor(float shieldMev, float accessoryMev)
        {
            float sFactor = 1.0f - (Mathf.Clamp(shieldMev, 0f, 100f) / 100.0f);
            float aFactor = 1.0f - (Mathf.Clamp(accessoryMev, 0f, 100f) / 100.0f);
            return 0.40f + (0.60f * sFactor * aFactor);
        }

        public static float CalculateFinalMagicHitChance(float incomingHitChance, float shieldMev, float accessoryMev)
        {
            float gMev = CalculateMagicEvasionFactor(shieldMev, accessoryMev);
            float finalChance = incomingHitChance * gMev;
            return Mathf.Clamp(finalChance, 0f, 100f);
        }

        /// <summary>
        /// Teste de Concentração ao Receber Dano (Seção 14.8):
        /// C = 0.60 * Fé_ef + 0.40 * Ímpeto_ef.
        /// S = 100 * D_HP / HPmax_ef.
        /// P_foco = clamp(C - S, 0, 100).
        /// Realizado por evento de dano positivo. Falha interrompe conjuração (Eq. 116).
        /// </summary>
        public static bool CheckConcentrationOnDamage(int fe, int impeto, int damageHP, int maxHP, System.Random rng)
        {
            if (damageHP <= 0 || maxHP <= 0) return true; // Sem teste se não houver perda positiva
            if (rng == null) rng = s_rng;

            float c = (0.60f * Math.Max(0, fe)) + (0.40f * Math.Max(0, impeto));
            float s = (100.0f * damageHP) / maxHP;
            float pFoco = Mathf.Clamp(c - s, 0f, 100f);

            int roll = rng.Next(100);
            return roll < pFoco;
        }

        /// <summary>
        /// Auto-Ressurreição (Seção 13.5):
        /// T = 4 - ceil(LVL_fonte / 30). (LVL 91-120 -> T = 0 retorno imediato!).
        /// HP_retorno = min(HPmax_alvo, floor(0.125 * HPmax_fonte)).
        /// </summary>
        public static int CalculateAutoReviveDelayTicks(int sourceLevel)
        {
            int ceilVal = (int)Math.Ceiling(sourceLevel / 30.0f);
            int t = 4 - ceilVal;
            return Math.Max(0, t);
        }

        public static int CalculateAutoReviveHP(int targetMaxHP, int sourceMaxHP)
        {
            int hp = (int)Math.Floor(0.125f * sourceMaxHP);
            if (hp < 1) hp = 1;
            return Math.Min(targetMaxHP, hp);
        }

        /// <summary>
        /// Cálculo de Dano Físico (Armas Brancas, Punhos, Arcos).
        /// </summary>
        public static DamageResult CalculatePhysicalDamage(
            int pa, int weaponPower, int fervor, int impeto, bool isHonorWeapon)
        {
            float statMultiplier = isHonorWeapon ? (impeto / 100.0f * 1.5f) : 1.0f;
            float fervorBonus = 1.0f + (fervor / 200.0f);
            int baseDamage = Mathf.Max(1, (int)(pa * weaponPower * statMultiplier * fervorBonus));

            int critChance = Mathf.Clamp(5 + (fervor / 10), 5, 15);
            bool isCritical = s_rng.Next(100) < critChance;

            if (isCritical)
            {
                baseDamage = (int)(baseDamage * 1.5f);
            }

            return new DamageResult(baseDamage, isCritical);
        }

        public static DamageResult CalculatePhysicalDamage(int pa, int weaponPower, int fervor, int impeto)
        {
            return CalculatePhysicalDamage(pa, weaponPower, fervor, impeto, false);
        }

        /// <summary>
        /// Cálculo de Dano Mágico (Encantamentos, Feitiços de Ofício).
        /// </summary>
        public static int CalculateMagicDamage(
            int ma, int spellPower, int fe, ElementType spellElem, ElementType targetElem, float liquidMitigation)
        {
            float feFactor = (fe / 100.0f);
            float baseMagic = ma * spellPower * feFactor;
            float elementMult = ElementalMatrix.GetMultiplier(spellElem, targetElem);

            if (elementMult < 0)
            {
                return -(int)(baseMagic * 1.0f);
            }

            int finalDamage = (int)(baseMagic * elementMult);

            if (liquidMitigation > 0)
            {
                finalDamage = Mathf.Max(1, (int)(finalDamage - liquidMitigation));
            }

            return Mathf.Max(0, finalDamage);
        }

        public static int CalculateMagicDamage(int ma, int spellPower, int fe, ElementType spellElem, ElementType targetElem)
        {
            return CalculateMagicDamage(ma, spellPower, fe, spellElem, targetElem, 0f);
        }

        /// <summary>
        /// Pipeline Oficial de Dano Líquido (Equação 53):
        /// D1 = max(0, D_bruto - DEF)
        /// D2 = D1 * (1 - R_nat)
        /// D3 = D2 * (1 - M_arm)
        /// D4 = D3 * (1 - M_hab)
        /// D_liq = floor(D4 * M_total)
        /// </summary>
        public static int CalculateLiquidDamageEq53(
            int grossDamage,
            int defensePoints,
            float naturalResistance,
            float armorMitigation,
            float abilityMitigation,
            float totalElementalMultiplier)
        {
            double d1 = Math.Max(0, grossDamage - defensePoints);
            double d2 = d1 * Math.Max(0.0, 1.0 - naturalResistance);
            double d3 = d2 * Math.Max(0.0, 1.0 - armorMitigation);
            double d4 = d3 * Math.Max(0.0, 1.0 - abilityMitigation);
            double dLiq = Math.Floor(Math.Round(d4 * Math.Max(0.0, (double)totalElementalMultiplier), 4));
            return (int)Math.Max(0, dLiq);
        }

        /// <summary>
        /// Evasão Sequencial Canônica (Equação 105):
        /// Executa na ordem estrita: 1º W-EV -> 2º C-EV -> 3º S-EV -> 4º A-EV.
        /// Regras direcionais:
        /// - Costas: W-EV = 0, S-EV = 0, C-EV = 0, A-EV ativo;
        /// - Flanco: W-EV = 0, S-EV reduzido à metade, C-EV ativo, A-EV ativo;
        /// - Frente: W-EV, C-EV, S-EV, A-EV todos ativos.
        /// Unidade incapacitada (Sono, Petrificação, Paralisia, Stop, KO): Todas as evasões = 0%.
        /// </summary>
        public static bool CheckSequentialEvasion(
            FacingDirection facing,
            int weaponEvade,
            int classEvade,
            int shieldEvade,
            int accessoryEvade,
            bool isTargetIncapacitated,
            System.Random rng,
            out string evadedBy)
        {
            evadedBy = null;
            if (isTargetIncapacitated) return false;
            if (rng == null) rng = s_rng;

            int effW = 0;
            int effC = 0;
            int effS = 0;
            int effA = Math.Max(0, accessoryEvade);

            if (facing == FacingDirection.Front)
            {
                effW = Math.Max(0, weaponEvade);
                effC = Math.Max(0, classEvade);
                effS = Math.Max(0, shieldEvade);
            }
            else if (facing == FacingDirection.Side)
            {
                effW = 0;
                effC = Math.Max(0, classEvade);
                effS = Math.Max(0, shieldEvade / 2);
            }
            else // Back
            {
                effW = 0;
                effC = 0;
                effS = 0;
            }

            // 1º W-EV (Arma)
            if (effW > 0 && rng.Next(100) < effW)
            {
                evadedBy = "W-EV";
                return true;
            }

            // 2º C-EV (Classe)
            if (effC > 0 && rng.Next(100) < effC)
            {
                evadedBy = "C-EV";
                return true;
            }

            // 3º S-EV (Escudo)
            if (effS > 0 && rng.Next(100) < effS)
            {
                evadedBy = "S-EV";
                return true;
            }

            // 4º A-EV (Acessório)
            if (effA > 0 && rng.Next(100) < effA)
            {
                evadedBy = "A-EV";
                return true;
            }

            return false;
        }

        public static bool CheckHitAccuracy(
            bool attackerBlind,
            int bonusHitChance,
            System.Random rng)
        {
            if (rng == null) rng = s_rng;
            int hitChance = 100 + bonusHitChance;
            if (attackerBlind)
            {
                hitChance -= 50; // Cegueira reduz 50%
            }
            hitChance = Math.Max(0, Math.Min(100, hitChance));
            return rng.Next(100) < hitChance;
        }

        /// <summary>
        /// Cálculo de Evasão Percentual baseada no Posicionamento Tático (Costas = 0%).
        /// </summary>
        public static bool CheckHitSuccess(FacingDirection facing, int classEvade, int shieldEvade, int accessoryEvade, int weaponEvade)
        {
            if (facing == FacingDirection.Back) return true;

            int totalEvade = classEvade;

            if (facing == FacingDirection.Side)
            {
                totalEvade += accessoryEvade;
            }
            else
            {
                totalEvade += shieldEvade + accessoryEvade + weaponEvade;
            }

            totalEvade = Mathf.Clamp(totalEvade, 0, 95);
            int roll = s_rng.Next(100);
            return roll >= totalEvade;
        }

        public static int AdvanceCT(int currentCT, int speed)
        {
            return currentCT + Mathf.Max(1, speed);
        }
    }
}
