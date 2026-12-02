// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Inspeção Detalhada da Composição de Atributos e Fábrica Canônica / Debug
// ============================================================================

namespace SfNL.Core.Data
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using SfNL.Core.Rules;
    using SfNL.Core.Jobs;
    using SfNL.Core.Items;
    using SfNL.Core.Telemetry;

    public class AttributeComponent
    {
        public string Source { get; set; }
        public string Operation { get; set; } // "+", "*", "-", "Piso"
        public double Value { get; set; }
        public string Description { get; set; }
    }

    public class AttributeBreakdown
    {
        public string UnitId { get; set; }
        public string AttributeName { get; set; }
        public double RawBaseValue { get; set; }
        public List<AttributeComponent> Components { get; set; }
        public double EffectiveValue { get; set; }
        public string NormativeFormula { get; set; }

        public AttributeBreakdown()
        {
            Components = new List<AttributeComponent>();
        }

        public string FormatInspectorText()
        {
            var sb = new System.Text.StringBuilder();
            sb.AppendLine("=== COMPOSIÇÃO DE " + AttributeName.ToUpperInvariant() + " ===");
            sb.AppendLine("Unidade: " + UnitId);
            sb.AppendLine("Valor Base (RAW): " + RawBaseValue.ToString("F2", CultureInfo.InvariantCulture));
            sb.AppendLine("--- Modificadores ---");
            foreach (var c in Components)
            {
                sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "[{0}] {1}: {2} ({3})",
                    c.Operation, c.Source, c.Value.ToString("F2", CultureInfo.InvariantCulture), c.Description));
            }
            sb.AppendLine("---------------------");
            sb.AppendLine("Valor Efetivo Final: " + EffectiveValue.ToString("F2", CultureInfo.InvariantCulture));
            if (!string.IsNullOrEmpty(NormativeFormula))
            {
                sb.AppendLine("Fórmula Normativa: " + NormativeFormula);
            }
            return sb.ToString();
        }
    }

    public static class AttributeInspector
    {
        public static AttributeBreakdown Inspect(CharacterData character, string attributeName)
        {
            if (character == null) return null;
            string attr = attributeName.ToLowerInvariant();

            var breakdown = new AttributeBreakdown
            {
                UnitId = character.Id ?? character.Name,
                AttributeName = attributeName
            };

            var raceInfo = RaceInfo.Get(character.OriginalRace);

            if (attr == "hp" || attr == "maxhp" || attr == "hpmax")
            {
                breakdown.NormativeFormula = "HP_ef = floor(RawHP * RacialHpMult) + EquipHP";
                breakdown.RawBaseValue = character.RawHP;
                breakdown.Components.Add(new AttributeComponent
                {
                    Source = "Racial (" + character.OriginalRace + ")",
                    Operation = "*",
                    Value = raceInfo.HpMultiplier,
                    Description = string.Format(CultureInfo.InvariantCulture, "Multiplicador racial de {0:P0}", raceInfo.HpMultiplier - 1.0)
                });
                breakdown.EffectiveValue = character.MaxHP;
            }
            else if (attr == "speed" || attr == "spd")
            {
                breakdown.NormativeFormula = "Speed_ef = RawSpeed + RacialSpeedBonus + EquipSpeed";
                breakdown.RawBaseValue = character.RawSpeed;
                if (raceInfo.BonusSpeed != 0)
                {
                    breakdown.Components.Add(new AttributeComponent
                    {
                        Source = "Racial (" + character.OriginalRace + ")",
                        Operation = "+",
                        Value = raceInfo.BonusSpeed,
                        Description = "Bônus de velocidade racial"
                    });
                }
                breakdown.EffectiveValue = character.Speed;
            }
            else if (attr == "def" || attr == "defesa")
            {
                breakdown.NormativeFormula = "DEF = floor(6 * (L - 1) / 119) + (2 se Draconiano) + EquipPoints (Eq. 111)";
                int naturalDef = (int)Math.Floor((6.0 * (character.Level - 1)) / 119.0);
                if (character.OriginalRace == RaceType.Draconiano) naturalDef += 2;

                breakdown.RawBaseValue = naturalDef;
                breakdown.Components.Add(new AttributeComponent
                {
                    Source = "Defesa Física Natural",
                    Operation = "+",
                    Value = naturalDef,
                    Description = "Equação 111 por Nível " + character.Level
                });
                breakdown.EffectiveValue = character.PhysicalDefensePoints;
            }
            else if (attr == "aions" || attr == "a_ef")
            {
                breakdown.NormativeFormula = "A_ef = A_nat - PenalidadesPassivas (Eq. 12)";
                breakdown.RawBaseValue = character.RawAions;
                breakdown.Components.Add(new AttributeComponent
                {
                    Source = "Racial (" + character.OriginalRace + ")",
                    Operation = "*",
                    Value = raceInfo.AionsMultiplier,
                    Description = "Multiplicador racial de Aions"
                });
                breakdown.EffectiveValue = character.MaxMP;
            }
            else
            {
                breakdown.RawBaseValue = 0;
                breakdown.EffectiveValue = 0;
                breakdown.Components.Add(new AttributeComponent
                {
                    Source = "Atributo Geral",
                    Operation = "=",
                    Value = 0,
                    Description = "Consulta genérica"
                });
            }

            return breakdown;
        }
    }

    public static class CharacterFactory
    {
        public static CharacterData CreateCanonicalCharacter(string id, string name, RaceType race, OficioId job, int level, PhysiologyTag physiology = PhysiologyTag.Inalador, IBattleTraceSink traceSink = null)
        {
            int seed = (id != null) ? Math.Abs(id.GetHashCode()) : 12345;
            var c = CharacterData.CreateProgressionUnit(name, race, physiology, job, seed);
            c.Id = id;
            if (level > 1)
            {
                c.LevelUpTo(level, job);
            }

            // Equipamentos canônicos por Ofício / Raça
            if (race == RaceType.Oni && job == OficioId.Soldado)
            {
                c.EquippedRightHand = new EquipmentItem { Id = "WP_AXE_WAR", Name = "Machado de Guerra", Category = ItemCategory.Arma, WeaponKind = WeaponType.Machado, WeaponPower = 9, WeaponEvade = 5 };
            }
            else
            {
                switch (job)
                {
                    case OficioId.Soldado:
                        c.EquippedRightHand = new EquipmentItem { Id = "WP_SWORD_IRON", Name = "Espada de Ferro", Category = ItemCategory.Arma, WeaponKind = WeaponType.Espada, WeaponPower = 8, WeaponEvade = 5 };
                        c.EquippedLeftHand = new EquipmentItem { Id = "SH_WOOD", Name = "Brocquel de Madeira", Category = ItemCategory.Escudo, ShieldPhysicalEvade = 12 };
                        break;
                    case OficioId.Escudeiro:
                        c.EquippedRightHand = new EquipmentItem { Id = "WP_SWORD_SHORT", Name = "Espada Curta", Category = ItemCategory.Arma, WeaponKind = WeaponType.Espada, WeaponPower = 6, WeaponEvade = 5 };
                        c.EquippedLeftHand = new EquipmentItem { Id = "SH_WOOD", Name = "Brocquel de Madeira", Category = ItemCategory.Escudo, ShieldPhysicalEvade = 12 };
                        break;
                    case OficioId.Arqueiro:
                        c.EquippedRightHand = new EquipmentItem { Id = "WP_BOW_MAPLE", Name = "Arco de Bordo", Category = ItemCategory.Arma, WeaponKind = WeaponType.Arco, WeaponPower = 6, WeaponEvade = 0, IsTwoHanded = true };
                        break;
                    case OficioId.Mago:
                        c.EquippedRightHand = new EquipmentItem { Id = "WP_ROD_OAK", Name = "Cajado de Carvalho", Category = ItemCategory.Arma, WeaponKind = WeaponType.Cajado, WeaponPower = 4, WeaponEvade = 10 };
                        break;
                    case OficioId.Alquimista:
                        c.EquippedRightHand = new EquipmentItem { Id = "WP_DAGGER_STEEL", Name = "Adaga de Aço", Category = ItemCategory.Arma, WeaponKind = WeaponType.Adaga, WeaponPower = 5, WeaponEvade = 8 };
                        break;
                    default:
                        c.EquippedRightHand = new EquipmentItem { Id = "WP_DEFAULT", Name = "Arma Padrão", Category = ItemCategory.Arma, WeaponKind = WeaponType.Espada, WeaponPower = 6, WeaponEvade = 5 };
                        break;
                }
            }

            // Repertório normativo de Encantamentos de Ofício (ativos) e Passivas equipadas (Movimento/Aura/Reação/Suporte)
            // Respeita a progressão de Graus: quem possui habilidade de Grau 4 já aprendeu as de Grau 1..3!
            switch (job)
            {
                case OficioId.Soldado:
                    // G1 (Ofício), G2 (Suporte), G3 (Aura), G4 (Movimento), G5 (Ofício)
                    c.LearnedSkillIds.Add("Ferrum Custodiat!");
                    c.FavoriteSkillIds.Add("Ferrum Custodiat!");
                    if (level >= 10)
                    {
                        c.LearnedSkillIds.Add("Vulnus Differatur!");
                        c.FavoriteSkillIds.Add("Vulnus Differatur!");
                    }
                    c.LearnedSkillIds.Add("Tela Repellantur!");
                    c.LearnedSkillIds.Add("Vis Exhauriatur!");
                    c.LearnedSkillIds.Add("Passus Celerior!");
                    c.EquippedSupportSkillId = "Tela Repellantur!";
                    c.EquippedAuraSkillId = "Vis Exhauriatur!";
                    c.EquippedMovementSkillId = "Passus Celerior!";
                    c.EquippedReactionSkillId = "Defensa Parantis";
                    break;

                case OficioId.Escudeiro:
                    // G1 (Ofício), G2 (Suporte), G3 (Ofício)
                    c.LearnedSkillIds.Add("Rima Ostende");
                    c.LearnedSkillIds.Add("Tria Dono");
                    c.FavoriteSkillIds.Add("Rima Ostende");
                    c.FavoriteSkillIds.Add("Tria Dono");
                    c.LearnedSkillIds.Add("Orbis Sarcinae");
                    c.EquippedSupportSkillId = "Orbis Sarcinae";
                    c.EquippedReactionSkillId = "Defensa Parantis";
                    break;

                case OficioId.Arqueiro:
                    // G1 (Ofício), G2 (Ofício), G3 (Suporte)
                    c.LearnedSkillIds.Add("Aether Ventus!");
                    c.LearnedSkillIds.Add("Ictus Triplex!");
                    c.FavoriteSkillIds.Add("Aether Ventus!");
                    c.FavoriteSkillIds.Add("Ictus Triplex!");
                    c.LearnedSkillIds.Add("Ultio Remota!");
                    c.EquippedSupportSkillId = "Ultio Remota!";
                    break;

                case OficioId.Mago:
                    // G1..G3 (Ofício)
                    c.LearnedSkillIds.Add("Ignis Orbis!");
                    c.LearnedSkillIds.Add("Glacie Orbis!");
                    c.LearnedSkillIds.Add("Ventus Orbis!");
                    c.FavoriteSkillIds.Add("Ignis Orbis!");
                    c.FavoriteSkillIds.Add("Glacie Orbis!");
                    c.FavoriteSkillIds.Add("Ventus Orbis!");
                    c.LearnedSkillIds.Add("Orbis Sarcinae");
                    c.EquippedSupportSkillId = "Orbis Sarcinae";
                    break;

                case OficioId.Alquimista:
                    // G1..G5 do Alquimista são permissões passivas de Suporte (poções usadas via Itens [I])
                    c.LearnedSkillIds.Add("Maleficia Tollantur!");
                    c.EquippedSupportSkillId = "Maleficia Tollantur!";
                    break;

                case OficioId.Religioso:
                    // G1..G3 (Ofício)
                    c.LearnedSkillIds.Add("Fides Crescat!");
                    c.LearnedSkillIds.Add("Ardor Crescat!");
                    c.LearnedSkillIds.Add("Impetus Crescat!");
                    c.FavoriteSkillIds.Add("Fides Crescat!");
                    c.FavoriteSkillIds.Add("Ardor Crescat!");
                    c.FavoriteSkillIds.Add("Impetus Crescat!");
                    c.LearnedSkillIds.Add("Aura Sanandi");
                    c.EquippedAuraSkillId = "Aura Sanandi";
                    break;
            }

            if (!c.LearnedSkillIds.Contains("Ataque Físico")) c.LearnedSkillIds.Add("Ataque Físico");
            c.RefreshStats();
            c.CurrentHP = c.MaxHP;
            c.CurrentMP = c.MaxMP;

            if (traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.PROGRESSION,
                    EventType = "CHARACTER_CREATED_CANONICAL",
                    ActorUnitId = id,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Personagem canônico criado: Raça={0}, Ofício={1}, LVL={2}", race, job, level)
                };
                traceSink.Emit(ev);
            }

            return c;
        }

        public static CharacterData CreateDebugFixtureCharacter(string id, string name, int maxHp, int pa, int ma, int speed, int faith, int fervor, int impetus, IBattleTraceSink traceSink = null)
        {
            var c = new CharacterData();
            c.Id = id;
            c.Name = name ?? "Fixture";
            c.OriginalRace = RaceType.Humano;
            c.DisplayedRace = RaceType.Humano;
            c.CurrentOficio = OficioId.Soldado;
            c.Physiology = PhysiologyTag.Inalador;
            c.InnateElement = ElementType.Fisico;
            c.SetDebugStats(maxHp, pa, ma, speed, faith, fervor, impetus);

            if (traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.DEBUG,
                    EventType = "CHARACTER_CREATED_DEBUG_FIXTURE",
                    ActorUnitId = id,
                    Outcome = TraceOutcome.ACCEPTED,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Fixture DEBUG criada: HP={0}, PA={1}, MA={2}, Speed={3}", maxHp, pa, ma, speed)
                };
                traceSink.Emit(ev);
            }

            return c;
        }
    }
}
