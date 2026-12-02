# -*- coding: utf-8 -*-
import os, sys

path_app = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path_app, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Add fields to BattleApplication
field_target = '        public bool AutoAdvanceTimeline { get; set; }'
new_fields = '''        public bool AutoAdvanceTimeline { get; set; }
        public string LastActiveUnitId { get; set; }

        public class SummonQueueEntry
        {
            public string SummonerId;
            public CharacterData CloneData;
            public int CT;
            public int TeamId;
            public int DesiredX;
            public int DesiredY;
            public int CreatedClocktick;
        }
        public List<SummonQueueEntry> SummonQueue = new List<SummonQueueEntry>();'''

if field_target in code and 'LastActiveUnitId' not in code:
    code = code.replace(field_target, new_fields)
    print("Fields and SummonQueue added.")

# 2. Add IsProcellaTurn to BattleUnitState
unitstate_target = '        public bool IsProcellaConsecutiveSpecial { get; set; }'
new_unitstate_props = '''        public bool IsProcellaConsecutiveSpecial { get; set; }
        public bool IsProcellaTurn { get; set; }'''

if unitstate_target in code and 'IsProcellaTurn' not in code:
    code = code.replace(unitstate_target, new_unitstate_props)
    print("IsProcellaTurn added to BattleUnitState.")

# 3. Update Eq. 93 in AdvanceOneClocktick
old_eq93 = '''            // Prioridade 0 (Letal): Confirmação de unidades com HP <= 0
            foreach (var u in Units.Values)
            {
                if (u.Character.CurrentHP <= 0 && !u.Character.IsDead)
                {
                    if (u.Character.KOCountdown > 0)
                    {
                        if (!u.HasCondition(StatusCondition.Moribundo))
                        {
                            u.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, u.Character, null, 999, 1f, "KO", Clocktick));
                        }
                    }
                }
            }

            // Prioridade 1: Encantamentos de Ofício programados e elegíveis

            // Prioridade 2 (Dano por Clocktick): Ex: Frio Periódico (COND-39)
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                if (u.HasCondition(StatusCondition.FrioPeriodico))
                {
                    var cond = u.GetCondition(StatusCondition.FrioPeriodico);
                    int tickDmg = Math.Max(1, (int)cond.Intensity);
                    u.Character.CurrentHP = Math.Max(0, u.Character.CurrentHP - tickDmg);

                    if (TraceSink != null)
                    {
                        var ev = new BattleTraceEvent
                        {
                            Category = TraceCategory.DAMAGE,
                            EventType = "PERIODIC_TICK_DAMAGE",
                            Clocktick = Clocktick,
                            ActorUnitId = u.Character.Id,
                            FinalValue = tickDmg,
                            Reason = "Dano periódico de Frio Periódico (COND-39)"
                        };
                        TraceSink.Emit(ev);
                    }
                }
            }

            // Prioridade 3: Retornos programados e Auto-Ressurreições

            // Prioridade 4 (Recuperação): Regen (COND-19) e Regeneração Naga na água
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                if (u.HasCondition(StatusCondition.Regen))
                {
                    int heal = Math.Max(1, (int)Math.Floor(u.Character.MaxHP * 0.05));
                    u.Character.CurrentHP = Math.Min(u.Character.MaxHP, u.Character.CurrentHP + heal);
                }
                var cell = Board.GetCell(u.GridX, u.GridY);
                if (cell != null && cell.Surface == SurfaceType.Agua && u.Character.OriginalRace == RaceType.Naga)
                {
                    u.Character.NagaAionRegenAccumulator += (float)(u.Character.MaxMP * 0.05 / 10.0);
                    if (u.Character.NagaAionRegenAccumulator >= 1.0f)
                    {
                        int aHeal = (int)Math.Floor(u.Character.NagaAionRegenAccumulator);
                        u.Character.NagaAionRegenAccumulator -= aHeal;
                        u.Character.CurrentMP = Math.Min(u.Character.MaxMP, u.Character.CurrentMP + aHeal);
                    }
                }
            }

            // Prioridade 5 (Expiração per Eq. 91): Decremento e expiração de condições
            // Seção 8/9: Se possuir efeito elegível no mesmo tick da expiração, executa antes da remoção
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                bool isPetrified = u.HasCondition(StatusCondition.Petrificacao);

                for (int i = u.Conditions.Count - 1; i >= 0; i--)
                {
                    var cond = u.Conditions[i];
                    if (!isPetrified)
                    {
                        if (cond.RemainingDurationTicks > 0)
                        {
                            cond.RemainingDurationTicks--;
                        }

                        if (cond.RemainingDurationTicks <= 0 && !cond.IsPermanent)
                        {
                            // Execução de último efeito antes da remoção (Seção 8 & Teste 09)
                            if (cond.OnExpiringAction != null)
                            {
                                cond.OnExpiringAction(u.Character);
                            }

                            u.Conditions.RemoveAt(i);
                            if (TraceSink != null)
                            {
                                var ev = new BattleTraceEvent
                                {
                                    Category = TraceCategory.CONDITION,
                                    EventType = "CONDITION_EXPIRED",
                                    Clocktick = Clocktick,
                                    ActorUnitId = u.Character.Id,
                                    ConditionId = cond.Id,
                                    Outcome = TraceOutcome.EXPIRED,
                                    Reason = "Duração da condição expirada naturalmente"
                                };
                                TraceSink.Emit(ev);
                            }
                        }
                    }
                }
            }

            // Prioridade 6: Vitória / Derrota
            CheckVictoryConditions();'''

new_eq93 = '''            // Prioridade 0 (Letal per COND-41 / Eq. 55 / Eq. 93):
            // Aplicação elegível => HP_atual = 0 imediatamente; sem dano.
            // Verifica imunidades (Petrificação imune) e sobrevivência de Ofício: Mors Negata! mantém vivo se Aions>0 e existir aliado vivo.
            foreach (var u in Units.Values)
            {
                if (u.HasCondition(StatusCondition.Letal))
                {
                    u.RemoveCondition(StatusCondition.Letal);
                    if (u.HasCondition(StatusCondition.Petrificacao))
                    {
                        if (TraceSink != null)
                        {
                            var ev = new BattleTraceEvent
                            {
                                Category = TraceCategory.CONDITION,
                                EventType = "LETAL_IMMUNE",
                                Clocktick = Clocktick,
                                ActorUnitId = u.Character.Id,
                                Reason = "Unidade imune a Letal por Petrificação (COND-03)."
                            };
                            TraceSink.Emit(ev);
                        }
                    }
                    else
                    {
                        bool hasMorsNegata = (u.Character != null && (u.Character.IsSkillLearned("Mors Negata!") || u.Character.EquippedReactionSkillId == "Mors Negata!"));
                        var acc = AionsEconomy.GetAccount(u.Character.Id);
                        double currentA = acc != null ? acc.A : u.Character.CurrentMP;
                        bool hasAliveAlly = false;
                        foreach (var other in Units.Values)
                        {
                            if (other.TeamId == u.TeamId && other.Character.Id != u.Character.Id && other.IsAlive && other.Character.CurrentHP > 0)
                            {
                                hasAliveAlly = true;
                                break;
                            }
                        }

                        u.Character.CurrentHP = 0;
                        if (hasMorsNegata && currentA > 0 && hasAliveAlly)
                        {
                            if (TraceSink != null)
                            {
                                var ev = new BattleTraceEvent
                                {
                                    Category = TraceCategory.REACTION,
                                    EventType = "MORS_NEGATA_SURVIVED",
                                    Clocktick = Clocktick,
                                    ActorUnitId = u.Character.Id,
                                    Reason = "Mors Negata! manteve a unidade viva com HP=0."
                                };
                                TraceSink.Emit(ev);
                            }
                        }
                        else
                        {
                            if (!u.HasCondition(StatusCondition.Moribundo))
                            {
                                u.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, u.Character, null, 999, 1f, "KO", Clocktick));
                            }
                            u.Character.EnterKOCondition();
                            // Limpa condições temporárias per Eq. 55 / Eq. 85
                            u.Conditions.RemoveAll(c => c.Status != StatusCondition.Moribundo && !c.IsPermanent);
                        }
                    }
                }

                // Confirmação de unidades que chegaram a HP <= 0 por dano
                if (u.Character.CurrentHP <= 0 && !u.Character.IsDead && !u.HasCondition(StatusCondition.Moribundo))
                {
                    bool hasMorsNegata = (u.Character != null && (u.Character.IsSkillLearned("Mors Negata!") || u.Character.EquippedReactionSkillId == "Mors Negata!"));
                    var acc = AionsEconomy.GetAccount(u.Character.Id);
                    double currentA = acc != null ? acc.A : u.Character.CurrentMP;
                    bool hasAliveAlly = false;
                    foreach (var other in Units.Values)
                    {
                        if (other.TeamId == u.TeamId && other.Character.Id != u.Character.Id && other.IsAlive && other.Character.CurrentHP > 0)
                        {
                            hasAliveAlly = true;
                            break;
                        }
                    }

                    if (hasMorsNegata && currentA > 0 && hasAliveAlly)
                    {
                        // Permanece vivo com HP=0
                    }
                    else
                    {
                        u.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, u.Character, null, 999, 1f, "KO", Clocktick));
                        u.Character.EnterKOCondition();
                    }
                }
            }

            // Prioridade 1: Encantamentos de Ofício programados e elegíveis (Eq. 93 P1)

            // Prioridade 2: Efeitos periódicos de dano (Eq. 93 P2 / Eq. 55 / Eq. 56)
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                if (u.HasCondition(StatusCondition.FrioPeriodico))
                {
                    var cond = u.GetCondition(StatusCondition.FrioPeriodico);
                    int tickDmg = Math.Max(1, (int)cond.Intensity);
                    u.Character.CurrentHP = Math.Max(0, u.Character.CurrentHP - tickDmg);

                    if (TraceSink != null)
                    {
                        var ev = new BattleTraceEvent
                        {
                            Category = TraceCategory.DAMAGE,
                            EventType = "PERIODIC_TICK_DAMAGE",
                            Clocktick = Clocktick,
                            ActorUnitId = u.Character.Id,
                            FinalValue = tickDmg,
                            Reason = "Dano periódico de Frio Periódico (COND-39)"
                        };
                        TraceSink.Emit(ev);
                    }
                }
            }

            // Prioridade 3: Retornos programados e Auto-Ressurreições (Eq. 93 P3 / Eq. 92)
            foreach (var u in Units.Values)
            {
                if (u.HasCondition(StatusCondition.AutoRessurreicao) && (u.IsKO || u.Character.CurrentHP <= 0))
                {
                    var autoCond = u.GetCondition(StatusCondition.AutoRessurreicao);
                    if (autoCond.RemainingDurationTicks <= 0)
                    {
                        int reviveHp = Math.Max(1, (int)Math.Floor(u.Character.MaxHP * 0.125));
                        u.Character.CurrentHP = reviveHp;
                        u.RemoveCondition(StatusCondition.AutoRessurreicao);
                        u.RemoveCondition(StatusCondition.Moribundo);
                        u.Character.IsKO = false;
                        if (TraceSink != null)
                        {
                            var ev = new BattleTraceEvent
                            {
                                Category = TraceCategory.VITAL,
                                EventType = "AUTO_REVIVE_TRIGGERED",
                                Clocktick = Clocktick,
                                ActorUnitId = u.Character.Id,
                                FinalValue = reviveHp,
                                Reason = "Auto-Ressurreição executada per Eq. 92 (P3 da Eq. 93)"
                            };
                            TraceSink.Emit(ev);
                        }
                    }
                }
            }

            // Prioridade 4: Efeitos periódicos de recuperação (Eq. 93 P4)
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                if (u.HasCondition(StatusCondition.Regen))
                {
                    int heal = Math.Max(1, (int)Math.Floor(u.Character.MaxHP * 0.05));
                    u.Character.CurrentHP = Math.Min(u.Character.MaxHP, u.Character.CurrentHP + heal);
                }
                var cell = Board.GetCell(u.GridX, u.GridY);
                if (cell != null && cell.Surface == SurfaceType.Agua && u.Character.OriginalRace == RaceType.Naga)
                {
                    u.Character.NagaAionRegenAccumulator += (float)(u.Character.MaxMP * 0.05 / 10.0);
                    if (u.Character.NagaAionRegenAccumulator >= 1.0f)
                    {
                        int aHeal = (int)Math.Floor(u.Character.NagaAionRegenAccumulator);
                        u.Character.NagaAionRegenAccumulator -= aHeal;
                        u.Character.CurrentMP = Math.Min(u.Character.MaxMP, u.Character.CurrentMP + aHeal);
                    }
                }
            }

            // Prioridade 5: Expiração de condições (Eq. 93 P5 / Eq. 91)
            // Se possuir efeito elegível no mesmo tick da expiração, executa antes da remoção!
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                bool isPetrified = u.HasCondition(StatusCondition.Petrificacao);

                for (int i = u.Conditions.Count - 1; i >= 0; i--)
                {
                    var cond = u.Conditions[i];
                    if (!isPetrified)
                    {
                        if (cond.RemainingDurationTicks > 0)
                        {
                            cond.RemainingDurationTicks--;
                        }

                        if (cond.RemainingDurationTicks <= 0 && !cond.IsPermanent)
                        {
                            // Execução de último efeito antes da remoção (Eq. 91 / Seção 1 e Teste 2)
                            if (cond.OnExpiringAction != null)
                            {
                                cond.OnExpiringAction(u.Character);
                            }

                            u.Conditions.RemoveAt(i);
                            if (TraceSink != null)
                            {
                                var ev = new BattleTraceEvent
                                {
                                    Category = TraceCategory.CONDITION,
                                    EventType = "CONDITION_EXPIRED",
                                    Clocktick = Clocktick,
                                    ActorUnitId = u.Character.Id,
                                    ConditionId = cond.Id,
                                    Outcome = TraceOutcome.EXPIRED,
                                    Reason = "Duração da condição expirada naturalmente per Eq. 91"
                                };
                                TraceSink.Emit(ev);
                            }
                        }
                    }
                }
            }

            // Prioridade 6: Verificação de Vitória / Derrota (Eq. 93 P6)
            CheckVictoryConditions();'''

if old_eq93 in code:
    code = code.replace(old_eq93, new_eq93)
    print("Eq. 93 full order updated in AdvanceOneClocktick.")
else:
    print("Eq. 93 pattern not found.")

# 4. Update TryOpenTurnForReadyUnit with victory recheck and LastActiveUnitId
old_open = '''        public bool TryOpenTurnForReadyUnit()
        {
            if (State != BattleState.InProgress) return false;
            if (ActiveTurnUnitId != null) return true;'''

new_open = '''        public bool TryOpenTurnForReadyUnit()
        {
            CheckVictoryConditions();
            if (State != BattleState.InProgress) return false;
            if (ActiveTurnUnitId != null) return true;'''

if old_open in code:
    code = code.replace(old_open, new_open)
    print("TryOpenTurnForReadyUnit victory check prepended.")

old_turn_assign = '''            var readyUnit = readyUnits[0];
            ActiveTurnUnitId = readyUnit.Character.Id;
            readyUnit.OwnTurnIndex++;'''

new_turn_assign = '''            var readyUnit = readyUnits[0];
            if (readyUnit.Character.Id != LastActiveUnitId)
            {
                // Reinicia sequência de Procella se outra unidade receber turno
                foreach (var u in Units.Values)
                {
                    u.ProcellaConsecutiveCount = 0;
                }
            }
            LastActiveUnitId = readyUnit.Character.Id;

            ActiveTurnUnitId = readyUnit.Character.Id;
            readyUnit.OwnTurnIndex++;'''

if old_turn_assign in code:
    code = code.replace(old_turn_assign, new_turn_assign)
    print("Procella reset on different unit turn added.")

# 5. Update Procella in CommandExecuteSkill
old_instant_skill = '''            // Habilidade Instantânea (Charge == 0)
            SkillPreviewResult preview = CalculateSkillAoEPreview(casterId, skillName, targetX, targetY, targetUnit);'''

new_instant_skill = '''            // Exceção Homologada Encantamentos x Ofícios!H225:J225: Procella Fārum Ludibria
            if (skillName.IndexOf("Procella", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                bool hasSword = caster.Character.EquippedRightHand != null &&
                    (caster.Character.EquippedRightHand.Name.IndexOf("Espada", StringComparison.OrdinalIgnoreCase) >= 0 ||
                     caster.Character.EquippedRightHand.Description.IndexOf("espada", StringComparison.OrdinalIgnoreCase) >= 0 ||
                     caster.Character.EquippedRightHand.Category == ItemCategory.Arma);
                bool isPassistaSkin = caster.Character.CurrentOficio == OficioId.PassistaDaMorte ||
                    (caster.Character.SkinId != null && caster.Character.SkinId.IndexOf("Passista", StringComparison.OrdinalIgnoreCase) >= 0);
                if (!hasSword || !isPassistaSkin)
                {
                    reason = "Procella Fārum Ludibria exige estar equipado com espada e na skin de Passista da Morte.";
                    return false;
                }

                caster.IsProcellaTurn = true;
                int procellaCost = 0;
                if (caster.ProcellaConsecutiveCount == 0 || caster.ProcellaConsecutiveCount == 1)
                {
                    procellaCost = (int)Math.Ceiling(0.60 * caster.Character.CurrentMP);
                }
                else
                {
                    procellaCost = 0; // 3º uso consecutivo é gratuito!
                }

                if (procellaCost > 0)
                {
                    var acc = AionsEconomy.GetAccount(casterId);
                    if (acc != null)
                    {
                        double dI = Math.Min(acc.I, procellaCost);
                        double dA = procellaCost - dI;
                        acc.I -= dI;
                        acc.A -= dA;
                        caster.Character.CurrentMP = (int)acc.A;
                        caster.Character.CurrentINL = (int)acc.I;
                    }
                    else
                    {
                        caster.Character.CurrentMP = Math.Max(0, caster.Character.CurrentMP - procellaCost);
                    }
                }

                caster.CombatActionsUsed++;
                caster.HasActedThisTurn = true;
                reason = string.Format(CultureInfo.InvariantCulture,
                    "Procella Fārum Ludibria executada com sucesso (Uso consecutivo {0}, Custo {1} Aions).",
                    caster.ProcellaConsecutiveCount + 1, procellaCost);
                return true;
            }

            // Habilidade Instantânea (Charge == 0)
            SkillPreviewResult preview = CalculateSkillAoEPreview(casterId, skillName, targetX, targetY, targetUnit);'''

if old_instant_skill in code and 'Procella Fārum Ludibria executada com sucesso' not in code:
    code = code.replace(old_instant_skill, new_instant_skill)
    print("Procella handling added to CommandExecuteSkill.")

# 6. Update Procella in CommandEndTurn
old_procella_deduct = '''            if (unit.IsProcellaConsecutiveSpecial)
            {
                // GL-P05 / Seção 15 / H225:J225: Procella Fārum Ludibria mantém fórmula especial sem teto comum de 60 CT
                finalResidual = unit.ProcellaCalculatedResidual;
                discardedByCap = 0;
            }'''

new_procella_deduct = '''            if (unit.IsProcellaTurn)
            {
                unit.IsProcellaTurn = false;
                unit.ProcellaConsecutiveCount++;
                int ctResidual = Math.Max(0, ctInitial - 100);
                int effSpeed = CalculateCTIncrement(unit);
                int bonus = (unit.ProcellaConsecutiveCount == 1) ? 50 : (unit.ProcellaConsecutiveCount == 2) ? 40 : 0;

                if (unit.ProcellaConsecutiveCount >= 3)
                {
                    finalResidual = 0;
                    unit.Character.CurrentMP = 0;
                    var acc = AionsEconomy.GetAccount(unitId);
                    if (acc != null) acc.A = 0;
                    unit.ProcellaConsecutiveCount = 0;
                }
                else
                {
                    finalResidual = ctResidual + effSpeed + bonus;
                }
                discardedByCap = 0;
            }
            else if (unit.IsProcellaConsecutiveSpecial)
            {
                finalResidual = unit.ProcellaCalculatedResidual;
                discardedByCap = 0;
            }'''

if old_procella_deduct in code:
    code = code.replace(old_procella_deduct, new_procella_deduct)
    print("Procella deduction sequence added to CommandEndTurn.")

# 7. Add QueueCloneCreation helper method
old_queue_helper = '''        public BattleState State { get; private set; }'''
new_queue_helper = '''        public BattleState State { get; private set; }

        public bool QueueCloneCreation(string summonerId, CharacterData clone, int desiredX, int desiredY, out string reason)
        {
            BattleUnitState summoner = GetUnit(summonerId);
            if (summoner == null)
            {
                reason = "Invocador não encontrado.";
                return false;
            }

            int birthCT = summoner.CT;
            int teamId = summoner.TeamId;

            TacticalGridCell cell = Board.GetCell(desiredX, desiredY);
            if (cell != null && string.IsNullOrEmpty(cell.OccupantUnitId))
            {
                AddUnit(clone, teamId, desiredX, desiredY, UnitFacing8.East, "CLM");
                var spawned = GetUnit(clone.Id);
                if (spawned != null)
                {
                    spawned.CT = birthCT;
                    spawned.Character.CurrentCT = birthCT;
                }
                reason = string.Format("Clone {0} criado imediatamente na posição ({1}, {2}) com CT herdado {3}.", clone.Id, desiredX, desiredY, birthCT);
                return true;
            }
            else
            {
                SummonQueue.Add(new SummonQueueEntry
                {
                    SummonerId = summonerId,
                    CloneData = clone,
                    CT = birthCT,
                    TeamId = teamId,
                    DesiredX = desiredX,
                    DesiredY = desiredY,
                    CreatedClocktick = Clocktick
                });
                reason = string.Format("Espaço ocupado. Clone {0} enfileirado na FIFO com CT={1}.", clone.Id, birthCT);
                return true;
            }
        }'''

if old_queue_helper in code and 'QueueCloneCreation' not in code:
    code = code.replace(old_queue_helper, new_queue_helper)
    print("QueueCloneCreation added.")

with open(path_app, 'w', encoding='utf-8') as f:
    f.write(code)

print("Batch 2 applied successfully.")
