# Python script to apply all REV3 enhancements to BattleApplication.cs
import os, re

path = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update StartBattle
start_battle_pattern = re.compile(r'public void StartBattle\(\)\s*\{.*?State = BattleState\.InProgress;\s*if \(TraceSink != null\)\s*\{.*?TraceSink\.Emit\(ev\);\s*\}\s*\}', re.DOTALL)

new_start_battle = '''public void StartBattle()
        {
            if (State != BattleState.NotStarted) return;

            // Capturar Snapshots Pré-Rateio
            var header = new EncounterHeaderData
            {
                EncounterId = EncounterId,
                Seed = m_seed
            };

            foreach (var kvp in Units)
            {
                var u = kvp.Value;
                var snap = new UnitInitialSnapshot
                {
                    TokenCode = u.TokenCode,
                    UnitId = u.Character.Id,
                    Name = u.Character.Name,
                    TeamId = u.TeamId,
                    Race = u.Character.DisplayedRace.ToString(),
                    Physiology = u.Character.Physiology.ToString(),
                    InnateElement = u.Character.InnateElement.ToString(),
                    Level = u.Character.Level,
                    Exp = u.Character.Exp,
                    Fame = u.Character.Fame.ToString(),
                    JobId = u.Character.CurrentOficio.ToString(),
                    SkinId = u.Character.CurrentSkin.ToString(),
                    DominioRank = u.Character.CurrentDominio.ToString(),
                    MaxHP = u.Character.MaxHP,
                    CurrentHP = u.Character.CurrentHP,
                    A_nat = u.Character.A_nat > 0 ? u.Character.A_nat : u.Character.MaxMP,
                    MaxMP = u.Character.MaxMP,
                    CurrentMP = u.Character.CurrentMP,
                    CurrentINL = u.Character.CurrentINL,
                    PA = u.Character.PA,
                    MA = u.Character.MA,
                    Speed = u.Character.Speed,
                    Move = u.Character.Move,
                    Jump = u.Character.Jump,
                    PhysicalDefense = u.Character.PhysicalDefense,
                    S_EV = u.Character.ShieldPhysicalEvade,
                    C_EV = u.Character.ClassEvade,
                    A_EV = u.Character.ArmorEvade,
                    Impeto = u.Character.Morale != null ? u.Character.Morale.Impetus : 10,
                    Fe = u.Character.Morale != null ? u.Character.Morale.Faith : 10,
                    Fervor = u.Character.Morale != null ? u.Character.Morale.Fervor : 10,
                    SlotMovement = u.Character.EquippedMovementSkillId,
                    SlotAura = u.Character.EquippedAuraSkillId,
                    SlotReaction = u.Character.EquippedReactionSkillId,
                    SlotSupport = u.Character.EquippedSupportSkillId,
                    PreRateioNormalA = u.Character.CurrentMP,
                    PreRateioINL = u.Character.CurrentINL
                };
                snap.LearnedSkills.AddRange(u.Character.LearnedSkillIds);
                snap.FavoriteSkills.AddRange(u.Character.FavoriteSkillIds);
                header.UnitsPreRateio.Add(snap);
            }

            // 1. Calcular concentração natural da arena N (Eq. 117)
            double sumG;
            int N = Board.CalculateTotalNaturalConcentrationN(out sumG);
            AionsEconomy.SetNaturalConcentrationN(N);

            header.ArenaConfig = string.Format("12x12 (Rio central x=4,5, Ruínas x=8,9 - Total N={0:F1})", N);
            header.TotalAtmosphericN = N;

            // 2. Realizar Rateio Inicial antes do Tick 1
            AionsEconomy.PerformInitialRateio(0);
            header.BankBInitial = AionsEconomy.AtmosphericBankB;

            // Capturar Fila de Absorção e Rateio Inicial Individual
            foreach (var kvp in Units)
            {
                var acc = AionsEconomy.GetAccount(kvp.Key);
                if (acc != null)
                {
                    kvp.Value.Character.CurrentMP = (int)acc.A;
                    kvp.Value.Character.CurrentINL = (int)acc.I;
                    kvp.Value.Character.INL_Max = (int)acc.INL_max;
                    header.InitialRateio[kvp.Value.TokenCode] = acc.A;
                    header.AbsorptionQueue.Add(kvp.Value.TokenCode);
                }
            }

            // Capturar Snapshots Pós-Rateio
            foreach (var kvp in Units)
            {
                var u = kvp.Value;
                var snap = new UnitInitialSnapshot
                {
                    TokenCode = u.TokenCode,
                    UnitId = u.Character.Id,
                    Name = u.Character.Name,
                    TeamId = u.TeamId,
                    Race = u.Character.DisplayedRace.ToString(),
                    Physiology = u.Character.Physiology.ToString(),
                    InnateElement = u.Character.InnateElement.ToString(),
                    Level = u.Character.Level,
                    Exp = u.Character.Exp,
                    Fame = u.Character.Fame.ToString(),
                    JobId = u.Character.CurrentOficio.ToString(),
                    SkinId = u.Character.CurrentSkin.ToString(),
                    DominioRank = u.Character.CurrentDominio.ToString(),
                    MaxHP = u.Character.MaxHP,
                    CurrentHP = u.Character.CurrentHP,
                    A_nat = u.Character.A_nat > 0 ? u.Character.A_nat : u.Character.MaxMP,
                    MaxMP = u.Character.MaxMP,
                    CurrentMP = u.Character.CurrentMP,
                    CurrentINL = u.Character.CurrentINL,
                    PA = u.Character.PA,
                    MA = u.Character.MA,
                    Speed = u.Character.Speed,
                    Move = u.Character.Move,
                    Jump = u.Character.Jump,
                    PhysicalDefense = u.Character.PhysicalDefense,
                    S_EV = u.Character.ShieldPhysicalEvade,
                    C_EV = u.Character.ClassEvade,
                    A_EV = u.Character.ArmorEvade,
                    Impeto = u.Character.Morale != null ? u.Character.Morale.Impetus : 10,
                    Fe = u.Character.Morale != null ? u.Character.Morale.Faith : 10,
                    Fervor = u.Character.Morale != null ? u.Character.Morale.Fervor : 10,
                    SlotMovement = u.Character.EquippedMovementSkillId,
                    SlotAura = u.Character.EquippedAuraSkillId,
                    SlotReaction = u.Character.EquippedReactionSkillId,
                    SlotSupport = u.Character.EquippedSupportSkillId,
                    PreRateioNormalA = snap.PreRateioNormalA,
                    PreRateioINL = snap.PreRateioINL,
                    PosRateioNormalA = u.Character.CurrentMP,
                    PosRateioINL = u.Character.CurrentINL
                };
                snap.LearnedSkills.AddRange(u.Character.LearnedSkillIds);
                snap.FavoriteSkills.AddRange(u.Character.FavoriteSkillIds);
                header.UnitsPosRateio.Add(snap);
            }

            var logWriter = TraceSink as BattleLogWriter;
            if (logWriter != null)
            {
                logWriter.SetEncounterHeader(header);
                logWriter.EnsureLogHeaderWritten();

                // Registrar distribuição inicial de Aions em aions_initial_distribution.csv
                foreach (var u in header.UnitsPosRateio)
                {
                    logWriter.WriteAionsInitialDistributionRecord(u.TokenCode, u.Physiology,
                        u.MaxMP, u.MaxMP, u.A_nat, u.PosRateioNormalA, u.PosRateioINL, header.BankBInitial,
                        "Eq.117", "Rateio Inicial Concluído");
                }
            }

            State = BattleState.InProgress;

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.BATTLE,
                    EventType = "BATTLE_STARTED",
                    Clocktick = 0,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Batalha iniciada. N={0} (Soma G={1:F2}). Total de unidades: {2}", N, sumG, Units.Count)
                };
                TraceSink.Emit(ev);
            }
        }'''

text = start_battle_pattern.sub(new_start_battle, text)

# 2. Update CheckVictoryConditions
check_victory_pattern = re.compile(r'private void CheckVictoryConditions\(\)\s*\{.*?else if \(team2Alive > 0 && team1Alive == 0\)\s*\{\s*State = BattleState\.FinishedVictoryTeam2;\s*\}\s*\}', re.DOTALL)

new_check_victory = '''private void CheckVictoryConditions()
        {
            int team1Alive = 0;
            int team2Alive = 0;

            foreach (var u in Units.Values)
            {
                if (u.IsAlive && !u.HasCondition(StatusCondition.Petrificacao))
                {
                    if (u.TeamId == 1) team1Alive++;
                    else if (u.TeamId == 2) team2Alive++;
                }
            }

            BattleState previousState = State;
            if (team1Alive == 0 && team2Alive == 0)
            {
                State = BattleState.Draw;
            }
            else if (team1Alive > 0 && team2Alive == 0)
            {
                State = BattleState.FinishedVictoryTeam1;
            }
            else if (team2Alive > 0 && team1Alive == 0)
            {
                State = BattleState.FinishedVictoryTeam2;
            }

            if ((State == BattleState.FinishedVictoryTeam1 || State == BattleState.FinishedVictoryTeam2 || State == BattleState.Draw) && previousState == BattleState.InProgress)
            {
                ActiveTurnUnitId = null;

                if (TraceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.BATTLE,
                        EventType = "BATTLE_FINISHED",
                        Clocktick = Clocktick,
                        GlobalRound = GlobalRound,
                        Outcome = TraceOutcome.SUCCESS,
                        Reason = "Batalha encerrada com estado terminal: " + State.ToString()
                    };
                    TraceSink.Emit(ev);

                    var logWriter = TraceSink as BattleLogWriter;
                    if (logWriter != null)
                    {
                        var finalSnapshots = new List<UnitInitialSnapshot>();
                        foreach (var kvp in Units)
                        {
                            var u = kvp.Value;
                            var s = new UnitInitialSnapshot
                            {
                                TokenCode = u.TokenCode,
                                UnitId = u.Character.Id,
                                Name = u.Character.Name,
                                TeamId = u.TeamId,
                                CurrentHP = u.Character.CurrentHP,
                                MaxHP = u.Character.MaxHP,
                                CurrentMP = u.Character.CurrentMP,
                                MaxMP = u.Character.MaxMP,
                                CurrentINL = u.Character.CurrentINL
                            };
                            finalSnapshots.Add(s);
                        }
                        logWriter.FinalizeEncounter(State.ToString(), "Batalha encerrada com vitória comprovada pelo motor.", finalSnapshots);
                        logWriter.Close();
                    }
                }
            }
        }'''

text = check_victory_pattern.sub(new_check_victory, text)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated StartBattle and CheckVictoryConditions successfully in BattleApplication.cs")
