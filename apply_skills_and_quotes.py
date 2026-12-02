# Python script to insert updated InitializeSkillsCatalog, QuoteSkill, and EvaluatePassivesQueue
import os, re

path = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Replace from `private void InitializeSkillsCatalog()` up to `public SkillDefinition GetSkillDefinition(string skillName)`
cat_pattern = re.compile(r'private void InitializeSkillsCatalog\(\)\s*\{.*?public SkillDefinition GetSkillDefinition\(string skillName\)', re.DOTALL)

new_catalog_and_helpers = '''private void InitializeSkillsCatalog()
        {
            m_skillsCatalog["Ataque Físico"] = new SkillDefinition
            {
                Name = "Ataque Físico",
                LatinName = "Ictus",
                JobOrigin = OficioId.Soldado,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                AoEVerticalTolerance = 1,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = false,
                CanTargetEnemies = true,
                RequiresLineOfSight = true,
                CostAions = 0,
                ChargeTicks = 0,
                Element = ElementType.Fisico,
                Power = 15,
                IsImplemented = true
            };

            m_skillsCatalog["Ignis Orbis!"] = new SkillDefinition
            {
                Name = "Ignis Orbis!",
                LatinName = "Ignis Orbis!",
                JobOrigin = OficioId.Mago,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 24,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 24,
                ChargeTicks = 2,
                Element = ElementType.Fogo,
                ConditionApplied = null,
                ConditionDuration = 0,
                Power = 18,
                IsImplemented = true
            };

            m_skillsCatalog["Ventus Orbis!"] = new SkillDefinition
            {
                Name = "Ventus Orbis!",
                LatinName = "Ventus Orbis!",
                JobOrigin = OficioId.Mago,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 22,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 22,
                ChargeTicks = 2,
                Element = ElementType.Vento,
                ConditionApplied = StatusCondition.Silencio,
                ConditionDuration = 8,
                Power = 15,
                IsImplemented = true
            };

            m_skillsCatalog["Glacie Orbis!"] = new SkillDefinition
            {
                Name = "Glacie Orbis!",
                LatinName = "Glacie Orbis!",
                JobOrigin = OficioId.Mago,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 26,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 26,
                ChargeTicks = 2,
                Element = ElementType.Gelo,
                ConditionApplied = StatusCondition.FrioPeriodico,
                ConditionDuration = 3,
                Power = 15,
                IsImplemented = true
            };

            m_skillsCatalog["Tria Dono"] = new SkillDefinition
            {
                Name = "Tria Dono",
                LatinName = "Tria Dono",
                JobOrigin = OficioId.Escudeiro,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 15,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 3,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Cross,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 15,
                ChargeTicks = 1,
                Element = ElementType.Agua,
                IsHeal = true,
                Power = 20,
                IsImplemented = true
            };

            m_skillsCatalog["Passus Celerior!"] = new SkillDefinition
            {
                Name = "Passus Celerior!",
                LatinName = "Passus Celerior!",
                JobOrigin = OficioId.Soldado,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Movimento",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                TriggerCondition = "MOVEMENT_EXECUTED",
                TriggerChance = 100.0,
                IsImplemented = true
            };
            m_skillsCatalog["Passus Celerior"] = m_skillsCatalog["Passus Celerior!"];

            m_skillsCatalog["Orbis Sarcinae"] = new SkillDefinition
            {
                Name = "Orbis Sarcinae",
                LatinName = "Orbis Sarcinae",
                JobOrigin = OficioId.Mago,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Suporte",
                TriggerCondition = "AION_TRANSACTION",
                TriggerChance = 100.0,
                IsImplemented = true
            };

            m_skillsCatalog["Defensa Parantis"] = new SkillDefinition
            {
                Name = "Defensa Parantis",
                LatinName = "Defensa Parantis",
                JobOrigin = OficioId.Escudeiro,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Reação",
                TriggerCondition = "PHYSICAL_ATTACK_EXECUTED",
                TriggerChance = 35.0,
                IsImplemented = true
            };

            m_skillsCatalog["Aura Sanandi"] = new SkillDefinition
            {
                Name = "Aura Sanandi",
                LatinName = "Aura Sanandi",
                JobOrigin = OficioId.Religioso,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Aura",
                TriggerCondition = "UNIT_TURN_STARTED",
                TriggerChance = 100.0,
                IsImplemented = true
            };

            m_skillsCatalog["Linha de Fogo"] = new SkillDefinition
            {
                Name = "Linha de Fogo",
                LatinName = "Linea Ignis",
                JobOrigin = OficioId.Bruxo,
                JobGrade = 2,
                Weight = 4,
                BaseCost = 30,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 5,
                VerticalTolerance = 2,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.Line,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 30,
                ChargeTicks = 2,
                Element = ElementType.Fogo,
                Power = 20,
                IsImplemented = true
            };

            m_skillsCatalog["Baforada Draconiana"] = new SkillDefinition
            {
                Name = "Baforada Draconiana",
                LatinName = "Halitus Draconis",
                JobOrigin = OficioId.Soldado,
                JobGrade = 2,
                Weight = 4,
                BaseCost = 35,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 3,
                VerticalTolerance = 2,
                AoERadius = 2,
                Geometry = SkillAoEGeometry.Cone,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 35,
                ChargeTicks = 1,
                Element = ElementType.Fogo,
                Power = 25,
                IsImplemented = true
            };

            m_skillsCatalog["Bênção dos Santos"] = new SkillDefinition
            {
                Name = "Bênção dos Santos",
                LatinName = "Benedictio Sanctorum",
                JobOrigin = OficioId.Religioso,
                JobGrade = 3,
                Weight = 6,
                BaseCost = 50,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 99,
                AoERadius = 99,
                Geometry = SkillAoEGeometry.AllField,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 50,
                ChargeTicks = 3,
                ConditionApplied = StatusCondition.BarreiraMagica,
                ConditionDuration = 8,
                Power = 0,
                IsImplemented = true
            };

            m_skillsCatalog["Poção de Cura"] = new SkillDefinition
            {
                Name = "Poção de Cura",
                LatinName = "Potio Sanationis",
                JobOrigin = OficioId.Alquimista,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 0,
                ChargeTicks = 0,
                IsHeal = true,
                Power = 30,
                IsImplemented = true
            };
            m_skillsCatalog["Poção Cura"] = m_skillsCatalog["Poção de Cura"];

            m_skillsCatalog["Pó de Fênix"] = new SkillDefinition
            {
                Name = "Pó de Fênix",
                LatinName = "Pulvis Phoenicis",
                JobOrigin = OficioId.Alquimista,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 0,
                ChargeTicks = 0,
                IsHeal = true,
                Power = 20,
                IsImplemented = true
            };
        }

        public SkillQuoteResult QuoteSkill(string unitId, string skillName)
        {
            BattleUnitState u = GetUnit(unitId);
            if (u == null || !m_skillsCatalog.ContainsKey(skillName)) return null;

            SkillDefinition def = m_skillsCatalog[skillName];
            var res = new SkillQuoteResult
            {
                SkillName = def.Name,
                LatinName = def.LatinName,
                JobOrigin = def.JobOrigin,
                JobGrade = def.JobGrade,
                Weight = def.Weight,
                BaseCost = def.BaseCost,
                MinRange = def.MinRange,
                MaxRange = def.MaxRange,
                AoERadius = def.AoERadius,
                Geometry = def.Geometry,
                Element = def.Element,
                SlotType = def.SlotType,
                IsImplemented = def.IsImplemented
            };

            // 1. Custo Final em Aions (Eq. 11)
            if (def.BaseCost == 0)
            {
                res.QuotedCost = 0;
            }
            else
            {
                double impeto = u.Character.Morale != null ? u.Character.Morale.Impetus : 10.0;
                double cRaw = Math.Round(def.BaseCost * (1.0 - (impeto / 100.0)));
                int aNat = u.Character.A_nat > 0 ? u.Character.A_nat : u.Character.MaxMP;
                int aEf = u.Character.MaxMP;
                int floorVal = (int)Math.Ceiling(0.01 * aNat);
                int capVal = (int)Math.Floor(0.06 * Math.Max(1, def.JobGrade) * aEf);
                if (capVal < floorVal) capVal = floorVal;

                int finalC = (int)Math.Max(floorVal, Math.Min(capVal, cRaw));
                res.QuotedCost = finalC;
            }

            // 2. Tempo de Conjuração em Turnos Próprios (Eq. 6 / Eq. 115)
            if (def.Weight == 0 || def.SlotType != "Ação" || def.ChargeTicks == 0)
            {
                res.CastTurns = 0; // Ação imediata
            }
            else
            {
                double fe = u.Character.Morale != null ? u.Character.Morale.Faith : 10.0;
                double tRaw = Math.Round(((def.Weight + 1.0) * 100.0) / (100.0 + fe));
                int redutor = 0;
                int finalT = (int)Math.Max(1, Math.Min(10, tRaw - redutor));
                res.CastTurns = finalT;
            }

            // 3. Saldo Livre de Aions (Eq. 115)
            var acc = AionsEconomy.GetAccount(unitId);
            double normalA = acc != null ? acc.CurrentNormalAions : u.Character.CurrentMP;
            double inlA = acc != null ? acc.CurrentINL : u.Character.CurrentINL;
            double pCommit = acc != null ? acc.P_Commitment : 0.0;
            double freeAions = Math.Max(0.0, normalA + inlA - pCommit);
            res.FreeAions = freeAions;

            // 4. Verificação de Disponibilidade e Motivo de Bloqueio
            if (!u.IsAlive)
            {
                res.IsAvailable = false;
                res.BlockReason = "Unidade incapacitada ou KO.";
            }
            else if (u.CombatActionsUsed >= u.CombatActionsAvailable && def.SlotType == "Ação")
            {
                res.IsAvailable = false;
                res.BlockReason = "Ação de combate já consumida neste turno.";
            }
            else if (u.HasCondition(StatusCondition.Silencio) && def.Element != ElementType.Fisico && def.BaseCost > 0)
            {
                res.IsAvailable = false;
                res.BlockReason = "Silenciado: conjuração bloqueada.";
            }
            else if (res.QuotedCost > freeAions)
            {
                res.IsAvailable = false;
                res.BlockReason = string.Format(CultureInfo.InvariantCulture,
                    "Aions insuficientes: livre {0:F1}, necessário {1}.", freeAions, res.QuotedCost);
            }
            else if (!def.IsImplemented)
            {
                res.IsAvailable = false;
                res.BlockReason = "Habilidade ainda não implementada no motor.";
            }
            else
            {
                res.IsAvailable = true;
                res.BlockReason = "Disponível.";
            }

            // Registrar no log oficial
            var logWriter = TraceSink as BattleLogWriter;
            if (logWriter != null)
            {
                string quoteId = "Q_" + logWriter.NextSeqId();
                logWriter.WriteSkillQuoteRecord(quoteId, Clocktick, unitId,
                    def.Name, def.Name, def.JobOrigin.ToString(),
                    def.BaseCost, res.QuotedCost, def.Weight, res.CastTurns,
                    def.MaxRange, def.Geometry.ToString(), res.FreeAions, res.IsAvailable, res.BlockReason);
            }

            return res;
        }

        public List<PassiveEvaluationResult> EvaluatePassivesQueue(string eventType, BattleUnitState attacker, BattleUnitState defender, string parentEventId = null)
        {
            var results = new List<PassiveEvaluationResult>();
            int order = 1;

            // 1º Atacante: Movimento -> Aura -> Suporte -> Reação (Eq. 56)
            if (attacker != null)
            {
                EvaluateSlotPassive(attacker, "Movimento", attacker.Character.EquippedMovementSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(attacker, "Aura", attacker.Character.EquippedAuraSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(attacker, "Suporte", attacker.Character.EquippedSupportSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(attacker, "Reação", attacker.Character.EquippedReactionSkillId, eventType, attacker, defender, parentEventId, ref order, results);
            }

            // 2º Defensor: Movimento -> Aura -> Suporte -> Reação (Eq. 56)
            if (defender != null)
            {
                EvaluateSlotPassive(defender, "Movimento", defender.Character.EquippedMovementSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(defender, "Aura", defender.Character.EquippedAuraSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(defender, "Suporte", defender.Character.EquippedSupportSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(defender, "Reação", defender.Character.EquippedReactionSkillId, eventType, attacker, defender, parentEventId, ref order, results);
            }

            return results;
        }

        private void EvaluateSlotPassive(BattleUnitState owner, string slotName, string skillId, string eventType,
            BattleUnitState attacker, BattleUnitState defender, string parentEventId, ref int order, List<PassiveEvaluationResult> results)
        {
            var logWriter = TraceSink as BattleLogWriter;
            long seq = logWriter != null ? logWriter.NextSeqId() : 0;
            string evalId = "PE_" + seq;

            var r = new PassiveEvaluationResult
            {
                EvalId = evalId,
                Clocktick = Clocktick,
                ParentEventId = parentEventId ?? ("EVT_" + Clocktick),
                OwnerUnitId = owner != null && owner.Character != null ? owner.Character.Id : "N/A",
                SlotName = slotName,
                SkillId = skillId ?? "",
                SkillName = skillId ?? "",
                ActorUnitId = attacker != null && attacker.Character != null ? attacker.Character.Id : "N/A",
                TargetUnitId = defender != null && defender.Character != null ? defender.Character.Id : "N/A",
                TriggerExpected = "",
                EventReceived = eventType ?? "",
                ChanceBase = 0.0,
                Modifier = 0.0,
                ChanceFinal = 0.0,
                Roll = 0.0,
                Classification = "NOT_IMPLEMENTED",
                Details = ""
            };

            if (string.IsNullOrEmpty(skillId))
            {
                r.Classification = "NOT_IMPLEMENTED";
                r.Details = "Slot vazio (nenhuma habilidade equipada).";
            }
            else if (!m_skillsCatalog.ContainsKey(skillId))
            {
                r.Classification = "NOT_IMPLEMENTED";
                r.Details = "Habilidade " + skillId + " sem comportamento implementado no catálogo.";
            }
            else
            {
                SkillDefinition def = m_skillsCatalog[skillId];
                r.SkillName = def.Name;
                r.TriggerExpected = def.TriggerCondition;
                r.ChanceBase = def.TriggerChance;

                // Verificar correspondência do gatilho
                bool triggerMatched = false;
                if (string.Equals(slotName, "Movimento", StringComparison.OrdinalIgnoreCase) && eventType == "MOVEMENT_EXECUTED")
                {
                    triggerMatched = true;
                }
                else if (string.Equals(slotName, "Aura", StringComparison.OrdinalIgnoreCase) && eventType == "UNIT_TURN_STARTED")
                {
                    triggerMatched = true;
                }
                else if (string.Equals(slotName, "Suporte", StringComparison.OrdinalIgnoreCase))
                {
                    triggerMatched = true; // Suporte contínuo
                }
                else if (string.Equals(slotName, "Reação", StringComparison.OrdinalIgnoreCase) &&
                    (eventType == "PHYSICAL_ATTACK_EXECUTED" || eventType == "DAMAGE_RECEIVED" || eventType == "PHYSICAL_ATTACK_DECLARED"))
                {
                    triggerMatched = true;
                }

                if (!triggerMatched)
                {
                    r.Classification = "NOT_ELIGIBLE";
                    r.Details = "Gatilho esperado (" + def.TriggerCondition + ") não corresponde ao evento recebido (" + eventType + ").";
                }
                else if (owner != null && !owner.IsAlive)
                {
                    r.Classification = "NOT_ELIGIBLE";
                    r.Details = "Proprietário está incapacitado ou KO.";
                }
                else
                {
                    // Elegível: realizar sorteio de probabilidade
                    r.Classification = "TRIGGER_MATCHED";
                    double mod = 0.0;
                    if (owner != null && owner.Character != null && owner.Character.Morale != null)
                    {
                        if (owner.Character.Morale.Faith >= 15) mod += 5.0; // Bônus de Fé
                    }
                    r.Modifier = mod;
                    r.ChanceFinal = Math.Min(100.0, r.ChanceBase + mod);

                    int roll = Rng != null ? Rng.Roll(1, 100) : 50;
                    r.Roll = roll;

                    if (roll > r.ChanceFinal)
                    {
                        r.Classification = "RNG_FAILED";
                        r.Details = string.Format(CultureInfo.InvariantCulture, "Elegível, mas falhou no sorteio (Chance {0:F1}%, Rolado {1}).", r.ChanceFinal, roll);
                    }
                    else
                    {
                        r.Classification = "EXECUTED";
                        r.Details = string.Format(CultureInfo.InvariantCulture, "Habilidade {0} ativada com sucesso (Chance {1:F1}%, Rolado {2}).", def.Name, r.ChanceFinal, roll);
                    }
                }
            }

            results.Add(r);

            if (logWriter != null)
            {
                logWriter.WritePassiveEvaluationRecord(r.EvalId, r.Clocktick, r.ParentEventId,
                    r.OwnerUnitId, r.SlotName, r.SkillId, r.SkillName, r.ActorUnitId, r.TargetUnitId,
                    r.TriggerExpected, r.EventReceived, r.ChanceBase, r.Modifier, r.ChanceFinal,
                    r.Roll, r.Classification, r.Details);

                if (r.Classification == "EXECUTED" || r.Classification == "QUEUED")
                {
                    string qId = "PQ_" + logWriter.NextSeqId();
                    logWriter.WritePassiveQueueRecord(qId, r.Clocktick, r.ParentEventId, r.EvalId,
                        r.OwnerUnitId, r.SlotName, r.SkillId, order++, r.Classification, r.Details);
                }
            }

            // Telemetria detalhada para REACTION_EVALUATED
            if (string.Equals(slotName, "Reação", StringComparison.OrdinalIgnoreCase) && TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.PASSIVE,
                    EventType = "REACTION_EVALUATED",
                    Clocktick = Clocktick,
                    ActorUnitId = r.OwnerUnitId,
                    Outcome = (r.Classification == "EXECUTED" ? TraceOutcome.SUCCESS : TraceOutcome.FAILED),
                    Reason = r.Details
                };
                ev.Parameters["parent_event"] = r.ParentEventId;
                ev.Parameters["owner"] = r.OwnerUnitId;
                ev.Parameters["slot"] = slotName;
                ev.Parameters["emitter"] = r.ActorUnitId;
                ev.Parameters["original_target"] = r.TargetUnitId;
                ev.Parameters["trigger_expected"] = r.TriggerExpected;
                ev.Parameters["event_received"] = r.EventReceived;
                ev.Parameters["chance_base"] = r.ChanceBase.ToString("F1", CultureInfo.InvariantCulture);
                ev.Parameters["modifier"] = r.Modifier.ToString("F1", CultureInfo.InvariantCulture);
                ev.Parameters["chance_final"] = r.ChanceFinal.ToString("F1", CultureInfo.InvariantCulture);
                ev.Parameters["roll"] = r.Roll.ToString("F0", CultureInfo.InvariantCulture);
                ev.Parameters["classification"] = r.Classification;
                TraceSink.Emit(ev);
            }
        }

        public SkillDefinition GetSkillDefinition(string skillName)'''

text = cat_pattern.sub(new_catalog_and_helpers, text)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated catalog and added QuoteSkill and EvaluatePassivesQueue successfully!")
