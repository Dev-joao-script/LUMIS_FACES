namespace SfNL.Core.Jobs
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Rules;

    /// <summary>
    /// Sistema de Execução Comportamental das Habilidades dos 4 Ofícios Secretos (Manual V109 / Seção 12).
    /// </summary>
    public static class SecretJobSkillsSystem
    {
        // =====================================================================
        // 1. LITCH (Conjurador Arcano Grau 8)
        // =====================================================================

        /// <summary>
        /// Ignição: Durante 3 Clockticks, após captação normal, soma os créditos efetivamente
        /// recebidos pelos 3 primeiros elegíveis da fila e adiciona ao INL do Litch (respeitando INL_Max,
        /// sem retirar do banco e sem reduzir o crédito dos demais).
        /// </summary>
        public static int ProcessLitchIgnition(CharacterData litch, IList<int> top3CreditsReceived)
        {
            if (litch == null || litch.IsDead || top3CreditsReceived == null) return 0;
            int total = 0;
            int limit = Math.Min(3, top3CreditsReceived.Count);
            for (int i = 0; i < limit; i++)
            {
                total += Math.Max(0, top3CreditsReceived[i]);
            }

            int space = litch.INL_Max - litch.CurrentINL;
            int gain = Math.Min(space, total);
            litch.CurrentINL += gain;
            return gain;
        }

        /// <summary>
        /// Esfera de Fogo: Dano Fogo Q=3 em percurso reto + destino Área +2.
        /// Se atingir 4 ou mais alvos, recupera integralmente a mana/Aions gastos nas barras de origem!
        /// </summary>
        public static bool CheckLitchFireSphereManaRefund(int targetsHit, int spentMP, int spentINL, CharacterData litch)
        {
            if (targetsHit >= 4 && litch != null)
            {
                litch.CurrentMP = Math.Min(litch.MaxMP, litch.CurrentMP + spentMP);
                litch.CurrentINL = Math.Min(litch.INL_Max, litch.CurrentINL + spentINL);
                return true;
            }
            return false;
        }

        /// <summary>
        /// Disjunção do Arquimago: Área +12, duração 4 Clockticks.
        /// Bloqueia captação de Aions exclusivamente para INALADORES (inclui o próprio Litch se na área).
        /// NÃO bloqueia Desconexos nem Exaladores!
        /// </summary>
        public static bool IsDisjunctionBlockingAbsorption(CharacterData unit, int chebyshevDistance)
        {
            if (unit == null || chebyshevDistance > 12) return false;
            // Bloqueia apenas Inaladores
            return unit.Physiology == PhysiologyTag.Inalador;
        }

        // =====================================================================
        // 2. GRÃO LORDE (Combatente Grau 8)
        // =====================================================================

        /// <summary>
        /// Aterragem: A cada evento que aumenta o banco INL da arena, Grão Lorde recebe +2 Ímpeto e +2 Speed
        /// cumulativos até o fim do seu turno próprio.
        /// </summary>
        public static void ApplyGraoLordeAterragemBonus(CharacterData graoLorde)
        {
            if (graoLorde == null || graoLorde.IsDead) return;
            graoLorde.Morale = new MoraleStats(
                graoLorde.Morale.Fe,
                graoLorde.Morale.Fervor,
                graoLorde.Morale.Impeto + 2
            );
            graoLorde.Speed = Math.Min(60, graoLorde.Speed + 2);
        }

        public static void ResetGraoLordeAterragemBonus(CharacterData graoLorde, int appliedImpetoBonus, int appliedSpeedBonus)
        {
            if (graoLorde == null) return;
            graoLorde.Morale = new MoraleStats(
                graoLorde.Morale.Fe,
                graoLorde.Morale.Fervor,
                Math.Max(0, graoLorde.Morale.Impeto - appliedImpetoBonus)
            );
            graoLorde.Speed = Math.Max(1, graoLorde.Speed - appliedSpeedBonus);
        }

        /// <summary>
        /// Aniquilador do Grão Lorde: 2 ataques com arma principal + 1 com arma secundária,
        /// resolvidos e calculados separadamente. (Não confundir com COND-52).
        /// </summary>
        public static int[] ExecuteGraoLordeAnnihilatorAttacks(CharacterData attacker, CharacterData target)
        {
            if (attacker == null || target == null) return new int[0];
            int dmg1 = Math.Max(1, attacker.PA * Math.Max(1, attacker.WP_R));
            int dmg2 = Math.Max(1, attacker.PA * Math.Max(1, attacker.WP_R));
            int dmg3 = Math.Max(1, attacker.PA * Math.Max(1, attacker.WP_L));

            target.CurrentHP = Math.Max(0, target.CurrentHP - (dmg1 + dmg2 + dmg3));
            if (target.CurrentHP == 0) target.EnterKOCondition();

            return new int[] { dmg1, dmg2, dmg3 };
        }

        /// <summary>
        /// Imortal: Retorno no próximo Clocktick após a confirmação da morte.
        /// Exige: ao menos 3 aliados vivos no grupo e encontro ativo.
        /// </summary>
        public static bool CanGraoLordeRevive(int livingAlliesCount, bool isEncounterActive)
        {
            return isEncounterActive && livingAlliesCount >= 3;
        }

        // =====================================================================
        // 3. ARAUTO DA LUZ (Eclesiástico Grau 8)
        // =====================================================================

        /// <summary>
        /// Nutrição: Aliados na área recebem HP equivalente ao crédito efetivo de INL recebido.
        /// Não usa o crédito potencial que foi impedido por falta de espaço.
        /// </summary>
        public static int ApplyNutricaoHealing(CharacterData ally, int effectiveINLCreditReceived)
        {
            if (ally == null || ally.IsDead || effectiveINLCreditReceived <= 0) return 0;
            int missing = ally.MaxHP - ally.CurrentHP;
            int heal = Math.Min(missing, effectiveINLCreditReceived);
            ally.CurrentHP += heal;
            return heal;
        }

        /// <summary>
        /// Exaltar os Humilhados: Durante 4 Clockticks, inverte a ordem de prioridade da fila:
        /// Aliados primeiro, inimigos depois. Preserva os critérios internos de ordenação (S, LVL, A/Spd, ID).
        /// </summary>
        public static List<CharacterData> SortQueueExaltar(IList<CharacterData> units, Func<CharacterData, bool> isAllyPredicate)
        {
            List<CharacterData> allies = new List<CharacterData>();
            List<CharacterData> enemies = new List<CharacterData>();

            for (int i = 0; i < units.Count; i++)
            {
                CharacterData u = units[i];
                if (isAllyPredicate(u)) allies.Add(u);
                else enemies.Add(u);
            }

            // Preserva ordenação interna de cada grupo
            List<CharacterData> result = new List<CharacterData>();
            result.AddRange(allies);
            result.AddRange(enemies);
            return result;
        }

        // =====================================================================
        // 4. INFAME DO CAOS (Combatente Grau 8)
        // =====================================================================

        /// <summary>
        /// Aions Radioativos: Sempre que um inimigo receber crédito efetivo de INL ou recuperação de HP:
        /// Dano_HP = floor(ganho_efetivo / 2).
        /// Dano direto, sem redução por armadura ou Matriz, sem recursão!
        /// </summary>
        public static int ApplyRadioactiveAionsDamage(CharacterData enemy, int effectiveGain)
        {
            if (enemy == null || enemy.IsDead || effectiveGain <= 0) return 0;
            int dmg = (int)Math.Floor(effectiveGain / 2.0f);
            if (dmg > 0)
            {
                enemy.CurrentHP = Math.Max(0, enemy.CurrentHP - dmg);
                if (enemy.CurrentHP == 0) enemy.EnterKOCondition();
            }
            return dmg;
        }

        /// <summary>
        /// Aflição: Aliados com ao menos uma condição negativa recebem +20 PA enquanto houver debuff.
        /// Não multiplica +20 pela quantidade de condições.
        /// </summary>
        public static int GetAflicaoBonusPA(CharacterData ally)
        {
            if (ally == null || ally.IsDead) return 0;
            return (ally.ActiveStatuses.Count > 0) ? 20 : 0;
        }

        /// <summary>
        /// Contagioso: Quando inimigos com debuff tornam-se adjacentes entre si, propaga as condições
        /// e dobra a duração restante por novo contato.
        /// </summary>
        public static bool PropagateContagiousDebuffs(CharacterData unitA, CharacterData unitB, ref int durationA, ref int durationB)
        {
            if (unitA == null || unitB == null) return false;
            durationA *= 2;
            durationB *= 2;

            if (unitA.Conditions != null && unitB.Conditions != null)
            {
                List<ConditionInstance> aConds = new List<ConditionInstance>(unitA.Conditions);
                List<ConditionInstance> bConds = new List<ConditionInstance>(unitB.Conditions);

                for (int i = 0; i < aConds.Count; i++)
                {
                    ConditionInstance c = aConds[i];
                    if (!unitB.HasStatus(c.Status))
                    {
                        unitB.ApplyCondition(c.Status, c.RemainingDurationTicks * 2, c.CasterUnit, c.Intensity, c.Source);
                    }
                }

                for (int i = 0; i < bConds.Count; i++)
                {
                    ConditionInstance c = bConds[i];
                    if (!unitA.HasStatus(c.Status))
                    {
                        unitA.ApplyCondition(c.Status, c.RemainingDurationTicks * 2, c.CasterUnit, c.Intensity, c.Source);
                    }
                }
            }

            return true;
        }
    }
}

