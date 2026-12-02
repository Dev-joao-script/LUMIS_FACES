namespace SfNL.Core.Jobs
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Spells;
    using SfNL.Core.Rules;

    public enum DominioRank
    {
        Nenhum = 0,
        Iniciado = 1,     // ▲
        Adepto = 2,       // ▲▲
        Mestre = 3,       // ▲▲▲
        Virtuoso = 4,     // ▲▲▲▲
        Ascendente = 5,   // ★
        Transcendente = 6,// ★★
        Soberano = 7,     // ★★★
        Primordial = 8,   // ★★★★
        Absoluto = 9      // ★★★★★
    }

    /// <summary>
    /// Sistema Canônico de Progressão e Compra de Habilidades (Manual V109 / DÚVIDA 02 / Seções 5 e 6).
    /// - Escala de Domínio: Iniciado (1) a Absoluto (9).
    /// - 51 convencionais: 5 habilidades (atingem Ascendente ★).
    /// - 4 Secretos: 6 habilidades (atingem Transcendente ★★).
    /// - Astro-Maga: 9 habilidades (atinge Absoluto ★★★★★).
    /// - Graus 6 a 9 da Astro-Maga com ordem livre após os 5 primeiros.
    /// - Durante combate: Proibido comprar habilidades, aumentar domínio, trocar skin/ofício ou movimento.
    /// - Custo da 6ª habilidade secreta: round(0,30 * 4000 * [1 + 0,15 * (Peso_6 - 1)]).
    /// - Slots equipáveis: estritamente 5 (Ofício, Aura, Reação, Suporte, Movimento).
    /// </summary>
    public class JobAbilityProgression
    {
        public string JobName { get; private set; }
        public int TotalAvailableSkills { get; private set; }
        public bool IsCombatEncounterActive { get; set; }
        private readonly HashSet<int> m_learnedSkillTiers = new HashSet<int>();

        public JobAbilityProgression(string jobName)
        {
            JobName = jobName ?? "";
            IsCombatEncounterActive = false;

            if (JobName.Equals("Astro-Maga", StringComparison.OrdinalIgnoreCase))
                TotalAvailableSkills = 9;
            else if (IsSecretJob(JobName))
                TotalAvailableSkills = 6;
            else
                TotalAvailableSkills = 5;
        }

        public static bool IsSecretJob(string name)
        {
            return name.Equals("Litch", StringComparison.OrdinalIgnoreCase) ||
                   name.Equals("Grão Lorde", StringComparison.OrdinalIgnoreCase) ||
                   name.Equals("Arauto da Luz", StringComparison.OrdinalIgnoreCase) ||
                   name.Equals("Infame do Caos", StringComparison.OrdinalIgnoreCase);
        }

        public bool IsSkillLearned(int tier)
        {
            return m_learnedSkillTiers.Contains(tier);
        }

        public int LearnedCount
        {
            get { return m_learnedSkillTiers.Count; }
        }

        public DominioRank CurrentDomain
        {
            get
            {
                int count = LearnedCount;
                if (count >= 9) return DominioRank.Absoluto;
                if (count == 8) return DominioRank.Primordial;
                if (count == 7) return DominioRank.Soberano;
                if (count == 6) return DominioRank.Transcendente;
                if (count == 5) return DominioRank.Ascendente;
                if (count == 4) return DominioRank.Virtuoso;
                if (count == 3) return DominioRank.Mestre;
                if (count == 2) return DominioRank.Adepto;
                if (count == 1) return DominioRank.Iniciado;
                return DominioRank.Nenhum;
            }
        }

        public static int CalculateSecretJobSkill6POCost(int peso6)
        {
            float cost = 0.30f * 4000.0f * (1.0f + 0.15f * (peso6 - 1));
            return (int)Math.Round(cost);
        }

        public bool CanPurchaseSkill(int targetTier, out string reason)
        {
            reason = string.Empty;

            // Restrição durante combate (Seção 6.2)
            if (IsCombatEncounterActive)
            {
                reason = "Comprar habilidades e aumentar domínio é expressamente proibido durante o encontro de combate.";
                return false;
            }

            if (targetTier < 1 || targetTier > TotalAvailableSkills)
            {
                reason = string.Format("Grau {0} inválido para {1} (máximo {2}).", targetTier, JobName, TotalAvailableSkills);
                return false;
            }

            if (m_learnedSkillTiers.Contains(targetTier))
            {
                reason = "Habilidade já adquirida.";
                return false;
            }

            // Regra especial da Astro-Maga
            if (JobName.Equals("Astro-Maga", StringComparison.OrdinalIgnoreCase))
            {
                // As 5 primeiras devem ser sequenciais (1 -> 2 -> 3 -> 4 -> 5)
                if (targetTier <= 5)
                {
                    if (targetTier > 1 && !m_learnedSkillTiers.Contains(targetTier - 1))
                    {
                        reason = string.Format("Habilidades 1 a 5 exigem ordem sequencial; aprenda o Grau {0} antes.", targetTier - 1);
                        return false;
                    }
                    return true;
                }
                else // Graus 6 a 9: podem ser comprados em qualquer ordem, DESDE QUE as 5 primeiras estejam concluídas
                {
                    for (int i = 1; i <= 5; i++)
                    {
                        if (!m_learnedSkillTiers.Contains(i))
                        {
                            reason = "As 4 habilidades adicionais da Astro-Maga só são liberadas após a conclusão dos 5 primeiros Graus.";
                            return false;
                        }
                    }
                    return true;
                }
            }

            // Ofícios Secretos e Padrão: Compra estritamente sequencial
            if (targetTier > 1 && !m_learnedSkillTiers.Contains(targetTier - 1))
            {
                reason = string.Format("Compra estritamente sequencial; aprenda o Grau {0} antes.", targetTier - 1);
                return false;
            }

            return true;
        }

        /// <summary>
        /// Aprendizado de Habilidade com dedução atômica de Pontos de Ofício (PO).
        /// Rejeita se em combate, saldo insuficiente, requisitos de grau violados ou já aprendida.
        /// </summary>
        public bool LearnSkill(CharacterData character, int tier, int poCost, out string failureReason)
        {
            failureReason = string.Empty;
            if (character == null)
            {
                failureReason = "Unidade nula.";
                return false;
            }

            if (!CanPurchaseSkill(tier, out failureReason))
            {
                return false;
            }

            if (character.CurrentPO < poCost)
            {
                failureReason = string.Format("Saldo insuficiente de Pontos de Ofício ({0} PO disponíveis, custo: {1} PO).", character.CurrentPO, poCost);
                return false;
            }

            character.CurrentPO -= poCost;
            m_learnedSkillTiers.Add(tier);

            if (character.UnlockedJobs != null && character.UnlockedJobs.ContainsKey(character.CurrentOficio))
            {
                var prog = character.UnlockedJobs[character.CurrentOficio];
                prog.LearnedSkillTiers.Add(tier);
                prog.Rank = CurrentDomain;
            }

            return true;
        }

        public bool LearnSkill(CharacterData character, int tier, out string failureReason)
        {
            int defaultCost = tier * 100;
            if (tier == 6 && IsSecretJob(JobName))
            {
                defaultCost = CalculateSecretJobSkill6POCost(1);
            }
            return LearnSkill(character, tier, defaultCost, out failureReason);
        }

        public bool LearnSkill(int tier)
        {
            string reason;
            if (!CanPurchaseSkill(tier, out reason)) return false;
            m_learnedSkillTiers.Add(tier);
            return true;
        }
    }
}
