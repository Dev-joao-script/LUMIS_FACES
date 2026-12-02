namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;

    public enum PotionKind
    {
        PocaoCura,
        PocaoElemental,
        EterAions,
        Elixir,
        FrascoVeneno,
        ErvaPurificadora,
        PoDeFenix
    }

    /// <summary>
    /// Matriz Canônica de Poções Alquímicas e Poções Avulsas (Manual V109, aba 'Matriz de Poções' e Mecânicas Gerais 48–55).
    /// </summary>
    public static class AlchemyPotionSystem
    {
        /// <summary>
        /// Fórmula oficial de cura: Cura = Potência_Z * (Pureza + Fé) / 100.
        /// </summary>
        public static int CalculatePotionHealing(int potencyZ, int purityPercent, int fe)
        {
            int total = (potencyZ * (purityPercent + fe)) / 100;
            return Math.Max(1, total);
        }

        /// <summary>
        /// Pó de Fênix (Seção 9.2):
        /// HP_retorno = min(HPmax_alvo, max(1, floor(0.50 * HPmax_Alquimista))).
        /// Consome 1 item físico. Sem Matriz 18x18.
        /// Zombie não pode receber ressurreição comum (falha).
        /// </summary>
        public static int ApplyPhoenixDown(CharacterData alchemist, CharacterData target)
        {
            if (alchemist == null || target == null) return 0;
            if (target.HasStatus(StatusCondition.Zombie)) return 0; // Zombie não recebe ressurreição comum

            int halfAlchemistHp = (int)Math.Floor(alchemist.MaxHP * 0.50f);
            int revivedHp = Math.Max(1, Math.Min(target.MaxHP, halfAlchemistHp));

            target.CurrentHP = revivedHp;
            target.ActiveStatuses.Remove(StatusCondition.Moribundo);
            target.ActiveStatuses.Remove(StatusCondition.MortoDefinitivo);
            return revivedHp;
        }

        /// <summary>
        /// Raios de Poções Avulsas de Área (Mecânicas Gerais 48–55):
        /// - Cura: R = max(1, floor(Fervor / 25))
        /// - Elementais: R = max(1, floor(Fervor / 25))
        /// - Aions: R = min(5, max(1, floor(Fé / 20)))
        /// - Elixir: R = 3
        /// Distância Chebyshev. Consome 1 frasco por área.
        /// </summary>
        public static int CalculateAreaPotionRadius(PotionKind kind, int fervor, int fe)
        {
            switch (kind)
            {
                case PotionKind.PocaoCura:
                case PotionKind.PocaoElemental:
                case PotionKind.FrascoVeneno:
                    return Math.Max(1, (int)Math.Floor(fervor / 25.0f));

                case PotionKind.EterAions:
                    int rAions = (int)Math.Floor(fe / 20.0f);
                    return Math.Min(5, Math.Max(1, rAions));

                case PotionKind.Elixir:
                    return 3;

                default:
                    return 1;
            }
        }

        /// <summary>
        /// Resolução de Elixir em Área conforme multiplicador elemental da Matriz 18x18:
        /// - Multiplicador 0: falha total (0 condições removidas).
        /// - Multiplicador 0.5: chance de 50% por condição.
        /// - Multiplicador 1 ou 2: remove todas as condições negativas elegíveis.
        /// </summary>
        public static int ApplyElixir(CharacterData target, ElementType userInnate, ElementType targetInnate, Random rng)
        {
            if (target == null || target.IsDead) return 0;
            if (rng == null) rng = new Random();

            float mult = ElementalMatrix.GetMultiplier(userInnate, targetInnate);
            if (mult <= 0.001f) return 0; // Falha

            List<StatusCondition> negativeConditions = new List<StatusCondition>
            {
                StatusCondition.Veneno, StatusCondition.Silencio, StatusCondition.Cegueira,
                StatusCondition.Paralisia, StatusCondition.Sono, StatusCondition.Confusao,
                StatusCondition.Imobilizar, StatusCondition.Desabilitar, StatusCondition.Oleo,
                StatusCondition.Lentidao, StatusCondition.Hemorragia, StatusCondition.Atordoamento
            };

            int removed = 0;
            for (int i = target.ActiveStatuses.Count - 1; i >= 0; i--)
            {
                StatusCondition sc = target.ActiveStatuses[i];
                if (negativeConditions.Contains(sc))
                {
                    if (mult >= 0.999f || rng.Next(100) < 50)
                    {
                        target.ActiveStatuses.RemoveAt(i);
                        removed++;
                    }
                }
            }

            return removed;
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
}
