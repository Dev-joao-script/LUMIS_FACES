// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Gerenciador das Habilidades Prioritárias V109 (Seção 17)
// ============================================================================

namespace SfNL.Core.Skills
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using SfNL.Core.Application;
    using SfNL.Core.Atmosphere;
    using SfNL.Core.Board;
    using SfNL.Core.Items;
    using SfNL.Core.Jobs;
    using SfNL.Core.Rules;
    using SfNL.Core.Spells;
    using SfNL.Core.Telemetry;

    public class SkillExecutionResult
    {
        public bool Success { get; set; }
        public bool IsImplemented { get; set; }
        public string SkillName { get; set; }
        public string Message { get; set; }
        public int PrimaryDamage { get; set; }
        public int PrimaryHeal { get; set; }
        public List<string> AppliedConditions { get; set; }

        public SkillExecutionResult()
        {
            AppliedConditions = new List<string>();
            IsImplemented = true;
        }

        public static SkillExecutionResult NotImplemented(string skillName)
        {
            return new SkillExecutionResult
            {
                Success = false,
                IsImplemented = false,
                SkillName = skillName,
                Message = "NÃO IMPLEMENTADA"
            };
        }
    }

    public static class PrioritySkillsManager
    {
        public static bool IsPrioritySkill(string skillIdOrName)
        {
            if (string.IsNullOrEmpty(skillIdOrName)) return false;
            string s = skillIdOrName.ToLowerInvariant();
            return s.Contains("ignis orbis") ||
                   s.Contains("ventus orbis") ||
                   s.Contains("glacie orbis") ||
                   s.Contains("tria dono") ||
                   s.Contains("passus celerior") ||
                   s.Contains("pocao") || s.Contains("poção") ||
                   s.Contains("fenix") || s.Contains("fênix");
        }

        public static SkillExecutionResult ExecuteSkill(
            string skillName,
            BattleUnitState caster,
            BattleUnitState target,
            BattleApplication app)
        {
            if (string.IsNullOrEmpty(skillName))
            {
                return SkillExecutionResult.NotImplemented("Desconhecida");
            }

            string s = skillName.ToLowerInvariant();

            // 1. Ignis Orbis! (Mago - Dano Arcano de Fogo + Inato)
            if (s.Contains("ignis orbis"))
            {
                return ExecuteIgnisOrbis(caster, target, app);
            }

            // 2. Ventus Orbis! (Mago - Dano Arcano de Vento + Silêncio)
            if (s.Contains("ventus orbis"))
            {
                return ExecuteVentusOrbis(caster, target, app);
            }

            // 3. Glacie Orbis! (Mago - Dano de Gelo + Frio Periódico)
            if (s.Contains("glacie orbis"))
            {
                return ExecuteGlacieOrbis(caster, target, app);
            }

            // 4. Tria Dono (Escudeiro - Buffs Vis, Celeritas, Aiones)
            if (s.Contains("tria dono"))
            {
                return ExecuteTriaDono(caster, app);
            }

            // 5. Passus Celerior! (Soldado - Deslocamento +1)
            if (s.Contains("passus celerior"))
            {
                return ExecutePassusCelerior(caster, app);
            }

            // 6. Poção de Cura (Alquimista)
            if (s.Contains("pocao") || s.Contains("poção"))
            {
                return ExecutePotionHealing(caster, target ?? caster, app);
            }

            // 7. Pó de Fênix (Alquimista)
            if (s.Contains("fenix") || s.Contains("fênix"))
            {
                return ExecutePhoenixDown(caster, target, app);
            }

            // Todas as demais habilidades cadastradas ainda não homologadas nesta etapa
            return SkillExecutionResult.NotImplemented(skillName);
        }

        private static SkillExecutionResult ExecuteIgnisOrbis(BattleUnitState caster, BattleUnitState target, BattleApplication app)
        {
            if (target == null)
            {
                return new SkillExecutionResult { Success = false, Message = "Alvo obrigatório para Ignis Orbis!." };
            }

            // Captura de snapshot pré-pagamento (Eq. 24 / 106)
            double r = caster.Character.MaxMP > 0 ? ((caster.Character.CurrentMP + caster.Character.CurrentINL) / (double)caster.Character.MaxMP) : 0.0;
            double gA = 0.5 + 0.5 * r;
            double gF = Math.Max(0.0, caster.Character.Morale.Fervor) / 100.0;
            int q = 2; // Potência média
            int grossDamage = (int)Math.Floor(caster.Character.MA * q * 6.0 * gA * gF);
            if (grossDamage <= 0) grossDamage = caster.Character.MA * 15;

            // Dupla composição elemental: Inato do Conjurador + Fogo (Eq. 3 / DEC-61)
            double mult = ElementalMatrix.CalculateDualElementalMultiplier(
                caster.Character.InnateElement,
                ElementType.Fogo,
                target.Character.InnateElement);

            int liquidDamage = CombatFormulas.CalculateLiquidDamageEq53(
                grossDamage,
                target.Character.PhysicalDefensePoints,
                target.Character.NaturalDamageMitigation,
                0.0f,
                0.0f,
                (float)mult);

            target.Character.CurrentHP = Math.Max(0, target.Character.CurrentHP - liquidDamage);
            if (target.Character.CurrentHP <= 0)
            {
                target.Character.EnterKOCondition();
                target.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, target.Character, caster.Character, 999, 1f, "Ignis Orbis", app.Clocktick));
            }

            var res = new SkillExecutionResult
            {
                Success = true,
                SkillName = "Ignis Orbis!",
                PrimaryDamage = liquidDamage,
                Message = string.Format(CultureInfo.InvariantCulture, "Ignis Orbis causou {0} de dano a {1} (Mult={2:F2}x).", liquidDamage, target.Character.Name, mult)
            };
            return res;
        }

        private static SkillExecutionResult ExecuteVentusOrbis(BattleUnitState caster, BattleUnitState target, BattleApplication app)
        {
            if (target == null)
            {
                return new SkillExecutionResult { Success = false, Message = "Alvo obrigatório para Ventus Orbis!." };
            }

            int grossDamage = (int)Math.Floor(caster.Character.MA * 12.0);
            double mult = ElementalMatrix.CalculateDualElementalMultiplier(
                caster.Character.InnateElement,
                ElementType.Vento,
                target.Character.InnateElement);

            int liquidDamage = CombatFormulas.CalculateLiquidDamageEq53(
                grossDamage,
                target.Character.PhysicalDefensePoints,
                target.Character.NaturalDamageMitigation,
                0f, 0f, (float)mult);

            target.Character.CurrentHP = Math.Max(0, target.Character.CurrentHP - liquidDamage);

            // Aplicação de Silêncio (COND-10) por 12 Clockticks
            target.AddCondition(new ConditionInstance("COND-10", StatusCondition.Silencio, target.Character, caster.Character, 12, 1f, "Ventus Orbis", app.Clocktick));

            var res = new SkillExecutionResult
            {
                Success = true,
                SkillName = "Ventus Orbis!",
                PrimaryDamage = liquidDamage,
                Message = string.Format(CultureInfo.InvariantCulture, "Ventus Orbis causou {0} de dano e aplicou Silêncio (COND-10) a {1}.", liquidDamage, target.Character.Name)
            };
            res.AppliedConditions.Add("COND-10: Silêncio");
            return res;
        }

        private static SkillExecutionResult ExecuteGlacieOrbis(BattleUnitState caster, BattleUnitState target, BattleApplication app)
        {
            if (target == null)
            {
                return new SkillExecutionResult { Success = false, Message = "Alvo obrigatório para Glacie Orbis!." };
            }

            int grossDamage = (int)Math.Floor(caster.Character.MA * 10.0);
            double mult = ElementalMatrix.CalculateDualElementalMultiplier(
                caster.Character.InnateElement,
                ElementType.Gelo,
                target.Character.InnateElement);

            int liquidDamage = CombatFormulas.CalculateLiquidDamageEq53(
                grossDamage,
                target.Character.PhysicalDefensePoints,
                target.Character.NaturalDamageMitigation,
                0f, 0f, (float)mult);

            target.Character.CurrentHP = Math.Max(0, target.Character.CurrentHP - liquidDamage);

            // Aplicação de Frio Periódico (COND-39) repartido em 3 pulsos subsequentes
            int pulseDamage = Math.Max(1, caster.Character.MA * 2);
            target.AddCondition(new ConditionInstance("COND-39", StatusCondition.FrioPeriodico, target.Character, caster.Character, 3, pulseDamage, "Glacie Orbis", app.Clocktick));

            var res = new SkillExecutionResult
            {
                Success = true,
                SkillName = "Glacie Orbis!",
                PrimaryDamage = liquidDamage,
                Message = string.Format(CultureInfo.InvariantCulture, "Glacie Orbis causou {0} de dano e aplicou Frio Periódico (COND-39) por 3 ticks.", liquidDamage)
            };
            res.AppliedConditions.Add("COND-39: Frio Periódico");
            return res;
        }

        private static SkillExecutionResult ExecuteTriaDono(BattleUnitState caster, BattleApplication app)
        {
            // Tria Dono concede bônus temporários de Vis (+4 PA), Celeritas (+2 Speed) e Aiones
            caster.Character.PA += 4;
            caster.Character.Speed += 2;
            caster.Character.CurrentMP = Math.Min(caster.Character.MaxMP + 20, caster.Character.CurrentMP + 20);

            var res = new SkillExecutionResult
            {
                Success = true,
                SkillName = "Tria Dono",
                Message = "Tria Dono ativado: Vis (+4 PA), Celeritas (+2 Speed), Aiones (+20)."
            };
            return res;
        }

        private static SkillExecutionResult ExecutePassusCelerior(BattleUnitState caster, BattleApplication app)
        {
            caster.Character.Move += 1;
            var res = new SkillExecutionResult
            {
                Success = true,
                SkillName = "Passus Celerior!",
                Message = "Passus Celerior ativado: Deslocamento aumentado em +1."
            };
            return res;
        }

        private static SkillExecutionResult ExecutePotionHealing(BattleUnitState caster, BattleUnitState target, BattleApplication app)
        {
            int healAmount = 150;
            int hpBefore = target.Character.CurrentHP;
            target.Character.CurrentHP = Math.Min(target.Character.MaxHP, target.Character.CurrentHP + healAmount);
            int effectiveHeal = target.Character.CurrentHP - hpBefore;

            var res = new SkillExecutionResult
            {
                Success = true,
                SkillName = "Poção de Cura",
                PrimaryHeal = effectiveHeal,
                Message = string.Format(CultureInfo.InvariantCulture, "Poção de Cura restaurou {0} de vida a {1} ({2}->{3}).", effectiveHeal, target.Character.Name, hpBefore, target.Character.CurrentHP)
            };
            return res;
        }

        private static SkillExecutionResult ExecutePhoenixDown(BattleUnitState caster, BattleUnitState target, BattleApplication app)
        {
            if (target == null || !target.IsKO)
            {
                return new SkillExecutionResult
                {
                    Success = false,
                    Message = "Pó de Fênix requer um alvo no estado Moribundo (KO)."
                };
            }

            // Se for Zombie (COND-14), Phoenix Down falha ou causa dano/aniquilação per regras
            if (target.HasCondition(StatusCondition.Zombie))
            {
                return new SkillExecutionResult
                {
                    Success = false,
                    Message = "Pó de Fênix falhou: o alvo é um morto-vivo (Zombie)."
                };
            }

            // Reviver até 20% do MaxHP
            int reviveHp = Math.Max(1, (int)Math.Floor(target.Character.MaxHP * 0.20));
            target.Character.CurrentHP = reviveHp;
            target.Character.KOCountdown = 3;
            target.RemoveCondition(StatusCondition.Moribundo);

            var res = new SkillExecutionResult
            {
                Success = true,
                SkillName = "Pó de Fênix",
                PrimaryHeal = reviveHp,
                Message = string.Format(CultureInfo.InvariantCulture, "Pó de Fênix reviveu {0} com {1} de vida!", target.Character.Name, reviveHp)
            };
            return res;
        }
    }
}
