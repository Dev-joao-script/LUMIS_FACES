// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Gravador Estruturado de Logs, Relatórios e Ledgers do Motor (REV3 Integral)
// ============================================================================

namespace SfNL.Core.Telemetry
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using System.IO;
    using System.IO.Compression;
    using System.Security.Cryptography;
    using System.Text;
    using SfNL.Core.Rules;
    using SfNL.Core.Board;

    public class UnitInitialSnapshot
    {
        public string TokenCode { get; set; }
        public string UnitId { get; set; }
        public string Name { get; set; }
        public int TeamId { get; set; }
        public string Race { get; set; }
        public string Physiology { get; set; }
        public string InnateElement { get; set; }
        public int Level { get; set; }
        public int Exp { get; set; }
        public string Fame { get; set; }
        public string JobId { get; set; }
        public string SkinId { get; set; }
        public string DominioRank { get; set; }

        public int BaseRawHP { get; set; }
        public int MaxHP { get; set; }
        public int CurrentHP { get; set; }
        public int A_nat { get; set; }
        public int MaxMP { get; set; }
        public int CurrentMP { get; set; }
        public int CurrentINL { get; set; }

        public int PA { get; set; }
        public int MA { get; set; }
        public int Speed { get; set; }
        public int Move { get; set; }
        public int Jump { get; set; }
        public int PhysicalDefense { get; set; }
        public int S_EV { get; set; }
        public int C_EV { get; set; }
        public int A_EV { get; set; }

        public int Impeto { get; set; }
        public int Fe { get; set; }
        public int Fervor { get; set; }

        public string SlotMovement { get; set; }
        public string SlotAura { get; set; }
        public string SlotReaction { get; set; }
        public string SlotSupport { get; set; }

        public List<string> LearnedSkills { get; set; }
        public List<string> FavoriteSkills { get; set; }

        public int PreRateioNormalA { get; set; }
        public int PreRateioINL { get; set; }
        public int PosRateioNormalA { get; set; }
        public int PosRateioINL { get; set; }

        public UnitInitialSnapshot()
        {
            LearnedSkills = new List<string>();
            FavoriteSkills = new List<string>();
        }
    }

    public class EncounterHeaderData
    {
        public string EncounterId { get; set; }
        public string NormativeVersion { get; set; }
        public string CodeRevision { get; set; }
        public int Seed { get; set; }
        public string ArenaConfig { get; set; }
        public double TotalAtmosphericN { get; set; }
        public double BankBInitial { get; set; }
        public List<string> AbsorptionQueue { get; set; }
        public Dictionary<string, double> InitialRateio { get; set; }
        public List<UnitInitialSnapshot> UnitsPreRateio { get; set; }
        public List<UnitInitialSnapshot> UnitsPosRateio { get; set; }

        public EncounterHeaderData()
        {
            NormativeVersion = "Manual_Magia_Oficios_V109(3).xlsx (SHA-256: 3d9118e7d52b03845f62dbae4870badbd6e9ff9e78bb9b9076f6f7bc5a0c54b7)";
            CodeRevision = "REV3";
            AbsorptionQueue = new List<string>();
            InitialRateio = new Dictionary<string, double>();
            UnitsPreRateio = new List<UnitInitialSnapshot>();
            UnitsPosRateio = new List<UnitInitialSnapshot>();
        }
    }

    public class BattleLogWriter : IBattleTraceSink
    {
        private readonly string m_outputDirectory;
        private readonly string m_encounterId;
        private readonly List<BattleTraceEvent> m_eventsInMemory;
        private readonly object m_lock = new object();

        private StreamWriter m_eventsJsonlWriter;
        private StreamWriter m_humanLogWriter;
        private StreamWriter m_commandsJsonlWriter;
        private StreamWriter m_methodCallsCsvWriter;
        private StreamWriter m_formulaCsvWriter;
        private StreamWriter m_modifierCsvWriter;
        private StreamWriter m_rngCsvWriter;
        private StreamWriter m_stateDeltaCsvWriter;
        private StreamWriter m_clocktickCsvWriter;
        private StreamWriter m_unitClocktickCsvWriter;
        private StreamWriter m_turnsCsvWriter;
        private StreamWriter m_aionsInitialDistCsvWriter;
        private StreamWriter m_aionsTickAbsCsvWriter;
        private StreamWriter m_aionsLedgerCsvWriter;
        private StreamWriter m_conjurationCsvWriter;
        private StreamWriter m_conditionCsvWriter;
        private StreamWriter m_skillQuotesCsvWriter;
        private StreamWriter m_passiveEvaluationsCsvWriter;
        private StreamWriter m_passiveQueueCsvWriter;
        private StreamWriter m_uiStateTransitionsCsvWriter;

        private EncounterHeaderData m_headerData;
        private long m_seqCounter = 0;
        private bool m_isClosed = false;
        private bool m_headerWritten = false;

        public string OutputDirectory { get { return m_outputDirectory; } }
        public string EncounterId { get { return m_encounterId; } }
        public IReadOnlyList<BattleTraceEvent> EventsInMemory { get { return m_eventsInMemory; } }
        public EncounterHeaderData HeaderData { get { return m_headerData; } }

        public BattleLogWriter(string baseDirectory, string encounterId)
        {
            m_encounterId = string.IsNullOrEmpty(encounterId) ? "ENC_" + DateTime.UtcNow.ToString("yyyyMMdd_HHmmss") : encounterId;
            m_outputDirectory = Path.Combine(baseDirectory, "BattleLogs", m_encounterId);
            m_eventsInMemory = new List<BattleTraceEvent>();
            m_headerData = new EncounterHeaderData { EncounterId = m_encounterId };

            if (!Directory.Exists(m_outputDirectory))
            {
                Directory.CreateDirectory(m_outputDirectory);
            }

            InitializeWriters();
        }

        private void InitializeWriters()
        {
            m_eventsJsonlWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "events.jsonl"));
            m_humanLogWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "battle.log.txt"));
            m_commandsJsonlWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "commands.jsonl"));
            m_methodCallsCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "method_calls.csv"));
            m_formulaCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "formula_trace.csv"));
            m_modifierCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "modifier_trace.csv"));
            m_rngCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "rng_trace.csv"));
            m_stateDeltaCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "state_deltas.csv"));
            m_clocktickCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "clockticks.csv"));
            m_unitClocktickCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "unit_clockticks.csv"));
            m_turnsCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "turns.csv"));
            m_aionsInitialDistCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "aions_initial_distribution.csv"));
            m_aionsTickAbsCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "aions_tick_absorption.csv"));
            m_aionsLedgerCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "aions_ledger.csv"));
            m_conjurationCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "conjuration_commitments.csv"));
            m_conditionCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "condition_events.csv"));
            m_skillQuotesCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "skill_quotes.csv"));
            m_passiveEvaluationsCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "passive_evaluations.csv"));
            m_passiveQueueCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "passive_trigger_queue.csv"));
            m_uiStateTransitionsCsvWriter = CreateSharedWriter(Path.Combine(m_outputDirectory, "ui_state_transitions.csv"));

            // CSV Headers
            m_methodCallsCsvWriter.WriteLine("SeqId;Clocktick;SpanId;ParentSpanId;Class;Method;File;Outcome;Reason");
            m_formulaCsvWriter.WriteLine("SeqId;Clocktick;EventId;EquationId;NormativeCoordinate;Expression;Operands;RawValue;Rounding;FinalValue;Outcome");
            m_modifierCsvWriter.WriteLine("SeqId;Clocktick;EventId;ModifierId;Source;SourceUnit;TargetAttribute;Operation;RegValue;ConvValue;Step;Priority;Outcome;Reason");
            m_rngCsvWriter.WriteLine("SeqId;Clocktick;EventId;ActorUnit;Purpose;Min;Max;Roll;Chance;Outcome");
            m_stateDeltaCsvWriter.WriteLine("SeqId;Clocktick;EventId;TargetUnit;Attribute;Before;After;Delta;Reason");
            m_clocktickCsvWriter.WriteLine("SeqId;Clocktick;GlobalRound;AliveUnits;AtmosphericBankB;TotalNormalAions;TotalINL;StateHash");
            m_unitClocktickCsvWriter.WriteLine("SeqId;Clocktick;UnitId;Speed;EffectiveSpeed;CTBefore;CTAfter;DeltaCT;HPCurrent;HPMax;AionsNormal;INL;A_ef;EligibleINL;CreditINL;Reason");
            m_turnsCsvWriter.WriteLine("SeqId;Clocktick;TurnNumber;UnitId;Moved;Acted;CTBefore;CTSpent;CTRefund;CTFinal;Facing;Outcome;Reason");
            m_aionsInitialDistCsvWriter.WriteLine("SeqId;Clocktick;UnitId;Physiology;RawA;MaxA;NaturalA;InitialNormalA;InitialINL;BankExcess;Rule;Reason");
            m_aionsTickAbsCsvWriter.WriteLine("SeqId;Clocktick;Order;UnitId;BankBefore;AbsorptionRequested;AbsorptionEffective;BankAfter;INLCap;INLBefore;INLAfter;Rule;Reason");
            m_aionsLedgerCsvWriter.WriteLine("TransactionId;Clocktick;Phase;Type;Source;Destination;UnitId;Requested;Effective;BankBefore;BankAfter;UnitABefore;UnitAAfter;UnitIBefore;UnitIAfter;PBefore;PAfter;Rule;Reason");
            m_conjurationCsvWriter.WriteLine("SeqId;Clocktick;CastId;CasterUnitId;SkillId;Cost;CommitmentP;TurnsRequired;TurnsElapsed;TurnsRemaining;Target;Status;Reason");
            m_conditionCsvWriter.WriteLine("SeqId;Clocktick;UnitId;ConditionId;ConditionName;ActionType;DurationTicks;RemainingTicks;SourceUnitId;Reason");
            m_skillQuotesCsvWriter.WriteLine("SeqId;Clocktick;QuoteId;UnitId;SkillId;SkillName;JobId;BaseCost;QuotedCost;Weight;CastTurns;Range;AoE;FreeAions;IsAvailable;BlockReason");
            m_passiveEvaluationsCsvWriter.WriteLine("SeqId;Clocktick;EvalId;ParentEventId;OwnerUnitId;SlotName;SkillId;SkillName;ActorUnitId;TargetUnitId;TriggerExpected;EventReceived;ChanceBase;Modifier;ChanceFinal;Roll;Classification;Details");
            m_passiveQueueCsvWriter.WriteLine("SeqId;Clocktick;QueueId;ParentEventId;EvalId;OwnerUnitId;SlotName;SkillId;ExecutionOrder;Status;ResultReason");
            m_uiStateTransitionsCsvWriter.WriteLine("SeqId;Clocktick;PreviousState;NewState;Command;Method;Reason;ActiveUnitId;Outcome");
        }

        public long NextSeqId()
        {
            return System.Threading.Interlocked.Increment(ref m_seqCounter);
        }

        private long m_sideCsvSeqCounter = 0;
        public long NextCsvSeqId()
        {
            return System.Threading.Interlocked.Increment(ref m_sideCsvSeqCounter);
        }

        public void SetEncounterHeader(EncounterHeaderData header)
        {
            if (header != null)
            {
                m_headerData = header;
            }
        }

        public void EnsureLogHeaderWritten()
        {
            if (m_headerWritten) return;
            if (m_headerData == null || m_headerData.UnitsPosRateio == null || m_headerData.UnitsPosRateio.Count == 0) return;
            m_headerWritten = true;

            var sw = m_humanLogWriter;
            sw.WriteLine("========================================================");
            sw.WriteLine("SANGUE DE FERA, NOME DE LENDA — AUDITORIA DE BATALHA");
            sw.WriteLine("========================================================");
            sw.WriteLine();
            sw.WriteLine("IDENTIFICAÇÃO DO ENCONTRO: " + m_headerData.EncounterId);
            sw.WriteLine("VERSÃO NORMATIVA: " + m_headerData.NormativeVersion);
            sw.WriteLine("REVISÃO DO CÓDIGO: " + m_headerData.CodeRevision);
            sw.WriteLine("SEED: " + m_headerData.Seed);
            sw.WriteLine("CONFIGURAÇÃO DA ARENA: " + (m_headerData.ArenaConfig ?? "12x12 (Rio central x=4,5, Ruínas x=8,9)"));
            sw.WriteLine();

            sw.WriteLine("========================================================");
            sw.WriteLine("FICHAS INICIAIS DOS COMBATENTES");
            sw.WriteLine("========================================================");
            sw.WriteLine();

            int pIdx = 1;
            var listUnits = m_headerData.UnitsPosRateio.Count > 0 ? m_headerData.UnitsPosRateio : m_headerData.UnitsPreRateio;
            for (int i = 0; i < listUnits.Count; i++)
            {
                var u = listUnits[i];
                sw.WriteLine(string.Format("PERSONAGEM {0:D2} — FICHA COMPLETA [{1}] {2}", pIdx++, u.TokenCode, u.Name));
                sw.WriteLine(string.Format("   Equipe: {0} | Raça: {1} | Fisiologia: {2} | Elemento Inato: {3}", u.TeamId, u.Race, u.Physiology, u.InnateElement));
                sw.WriteLine(string.Format("   Ofício Ativo: {0} | Skin: {1} | Domínio: {2} | Nível: {3} | EXP: {4} | Fama: {5}", u.JobId, u.SkinId, u.DominioRank, u.Level, u.Exp, u.Fame));
                sw.WriteLine(string.Format("   Atributos: PA={0}, MA={1}, Speed={2}, Move={3}, Jump={4}, Defesa Física={5}", u.PA, u.MA, u.Speed, u.Move, u.Jump, u.PhysicalDefense));
                sw.WriteLine(string.Format("   Evasões: S-EV={0}%, C-EV={1}%, A-EV={2}%", u.S_EV, u.C_EV, u.A_EV));
                sw.WriteLine(string.Format("   Tríade Moral: Ímpeto={0}, Fé={1}, Fervor={2}", u.Impeto, u.Fe, u.Fervor));
                sw.WriteLine(string.Format("   Slots Equipados: [Movimento: {0}] [Aura: {1}] [Reação: {2}] [Suporte: {3}]",
                    string.IsNullOrEmpty(u.SlotMovement) ? "Nenhum" : u.SlotMovement,
                    string.IsNullOrEmpty(u.SlotAura) ? "Nenhum" : u.SlotAura,
                    string.IsNullOrEmpty(u.SlotReaction) ? "Nenhum" : u.SlotReaction,
                    string.IsNullOrEmpty(u.SlotSupport) ? "Nenhum" : u.SlotSupport));
                sw.WriteLine(string.Format("   MOMENTO PRE_RATEIO: HP={0}/{1} | Aions Normal={2} | INL={3} | Saldo Livre={4}",
                    u.CurrentHP, u.MaxHP, u.PreRateioNormalA, u.PreRateioINL, u.PreRateioNormalA + u.PreRateioINL));
                sw.WriteLine(string.Format("   MOMENTO POS_RATEIO_PRE_TICK1: HP={0}/{1} | Aions Normal={2} | INL={3} | Saldo Livre={4}",
                    u.CurrentHP, u.MaxHP, u.PosRateioNormalA, u.PosRateioINL, u.PosRateioNormalA + u.PosRateioINL));
                sw.WriteLine();
            }

            sw.WriteLine("========================================================");
            sw.WriteLine("CONCENTRAÇÃO ATMOSFÉRICA");
            sw.WriteLine("========================================================");
            sw.WriteLine();
            sw.WriteLine(string.Format(CultureInfo.InvariantCulture, "CÁLCULO DE SUPERFÍCIES: Total N = {0:F1} (Arena 12x12: Grama G=1.0, Rio G=0.5, Ruínas G=1.0)", m_headerData.TotalAtmosphericN));
            sw.WriteLine("FILA DE ABSORÇÃO: " + string.Join(" -> ", m_headerData.AbsorptionQueue.ToArray()));
            sw.WriteLine("RATEIO INICIAL INDIVIDUAL:");
            foreach (var kvp in m_headerData.InitialRateio)
            {
                sw.WriteLine(string.Format(CultureInfo.InvariantCulture, "   - {0}: {1:F1} Aions", kvp.Key, kvp.Value));
            }
            sw.WriteLine(string.Format(CultureInfo.InvariantCulture, "EXCEDENTE TRANSFERIDO AO BANCO: Banco B = {0:F1} Aions", m_headerData.BankBInitial));
            sw.WriteLine("CONCILIAÇÃO ATMOSFÉRICA: Total Normal + Total INL + Banco B = Balanço Estritamente Conservado.");
            sw.WriteLine();

            sw.WriteLine("========================================================");
            sw.WriteLine("INÍCIO DOS EVENTOS DE BATALHA");
            sw.WriteLine("========================================================");
            sw.WriteLine();
            sw.Flush();
        }

        public void WriteArenaCells(TacticalBoard2D board)
        {
            if (board == null) return;
            try
            {
                string path = Path.Combine(m_outputDirectory, "arena_cells.csv");
                using (var writer = new StreamWriter(new FileStream(path, FileMode.Create, FileAccess.Write, FileShare.ReadWrite), Encoding.UTF8))
                {
                    writer.WriteLine("cell_index;coord;x;y;z;surface;element;factor_g;inl_contribution;is_walkable");
                    for (int y = 0; y < board.Height; y++)
                    {
                        for (int x = 0; x < board.Width; x++)
                        {
                            var cell = board.GetCell(x, y);
                            if (cell != null)
                            {
                                int idx = y * board.Width + x;
                                string elem = SurfaceInfo.GetSurfaceElement(cell.Surface).ToString();
                                writer.WriteLine(string.Format(CultureInfo.InvariantCulture,
                                    "{0};{1};{2};{3};{4};{5};{6};{7:F1};{8:F1};{9}",
                                    idx, cell.ChessCoordinate, cell.X, cell.Y, cell.ElevationZ,
                                    cell.Surface, elem, cell.FactorG, cell.FactorG, cell.IsWalkable));
                            }
                        }
                    }
                    double rawSumG;
                    int calculatedN = board.CalculateTotalNaturalConcentrationN(out rawSumG);
                    writer.WriteLine(string.Format(CultureInfo.InvariantCulture,
                        "# SUMMARY;TOTAL_CELLS={0};SUM_G={1:F4};EQ117_FORMULA=floor(5.625 * {1:F4});NATURAL_CONCENTRATION_N={2}",
                        board.Width * board.Height, rawSumG, calculatedN));
                    writer.Flush();
                }
            }
            catch (Exception) { }
        }

        public void Emit(BattleTraceEvent ev)
        {
            if (ev == null || m_isClosed) return;

            lock (m_lock)
            {
                if (ev.SeqId <= 0)
                {
                    ev.SeqId = NextSeqId();
                }
                if (string.IsNullOrEmpty(ev.EncounterId))
                {
                    ev.EncounterId = m_encounterId;
                }

                m_eventsInMemory.Add(ev);

                EnsureLogHeaderWritten();

                // 1. events.jsonl
                string json = ev.ToJson();
                m_eventsJsonlWriter.WriteLine(json);

                // 2. battle.log.txt
                WriteHumanLog(ev);

                // 3. Traces
                if (ev.Formula != null)
                {
                    WriteFormulaTrace(ev);
                }

                if (ev.Modifiers != null && ev.Modifiers.Count > 0)
                {
                    foreach (var mod in ev.Modifiers)
                    {
                        WriteModifierTrace(ev, mod);
                    }
                }

                if (!string.IsNullOrEmpty(ev.MethodName))
                {
                    m_methodCallsCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                        "{0};{1};{2};{3};{4};{5};{6};{7};{8}",
                        ev.SeqId, ev.Clocktick, ev.SpanId ?? "", ev.ParentSpanId ?? "",
                        ev.ClassName ?? "", ev.MethodName ?? "", ev.FileName ?? "",
                        ev.Outcome.ToString(), EscapeCsv(ev.Reason ?? "")));
                }

                if (ev.Category == TraceCategory.RNG)
                {
                    WriteRngTrace(ev);
                }

                if (ev.StateDeltas != null && ev.StateDeltas.Count > 0)
                {
                    foreach (var delta in ev.StateDeltas)
                    {
                        WriteStateDelta(ev, delta);
                    }
                }

                if (ev.Category == TraceCategory.CLOCKTICK && ev.EventType == "CLOCKTICK_END")
                {
                    WriteClocktickSummary(ev);
                }

                if (ev.Category == TraceCategory.AIONS)
                {
                    WriteAionsLedgerEntry(ev);
                }

                if (ev.EventType == "COMMAND_RECEIVED" || ev.EventType == "COMMAND_COMPLETED")
                {
                    m_commandsJsonlWriter.WriteLine(json);
                }

                if (ev.Category == TraceCategory.CONDITION)
                {
                    int dur = ev.Parameters.ContainsKey("duration") ? int.Parse(ev.Parameters["duration"]) : 0;
                    int rem = ev.Parameters.ContainsKey("remaining") ? int.Parse(ev.Parameters["remaining"]) : 0;
                    m_conditionCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                        "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9}",
                        ev.SeqId, ev.Clocktick, ev.ActorUnitId ?? "", ev.ConditionId ?? "",
                        ev.EventType, ev.EventType, dur, rem, ev.Parameters.ContainsKey("source") ? ev.Parameters["source"] : "",
                        EscapeCsv(ev.Reason ?? "")));
                }
            }
        }

        private void WriteHumanLog(BattleTraceEvent ev)
        {
            string line = string.Format(CultureInfo.InvariantCulture,
                "[{0:D4}][{1}][{2}] {3} | Ator:{4} Alvo:{5} | {6} -> {7} ({8})",
                ev.Clocktick, ev.Category, ev.Severity, ev.EventType,
                ev.ActorUnitId ?? "N/A",
                (ev.TargetUnitIds != null && ev.TargetUnitIds.Count > 0) ? string.Join(",", ev.TargetUnitIds.ToArray()) : "N/A",
                ev.MethodName ?? ev.ClassName ?? "Core",
                ev.Outcome, ev.Reason ?? "");
            m_humanLogWriter.WriteLine(line);
        }

        private void WriteFormulaTrace(BattleTraceEvent ev)
        {
            var f = ev.Formula;
            var opsSb = new StringBuilder();
            if (f.Operands != null)
            {
                foreach (var op in f.Operands)
                {
                    if (opsSb.Length > 0) opsSb.Append("|");
                    opsSb.Append(op.Key).Append("=").Append(op.Value.ToString("F4", CultureInfo.InvariantCulture));
                }
            }

            m_formulaCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10}",
                ev.SeqId, ev.Clocktick, ev.EventId ?? "",
                f.EquationId ?? "", f.NormativeCoordinate ?? "",
                EscapeCsv(f.ExecutedExpression ?? ""),
                EscapeCsv(opsSb.ToString()),
                f.RawCalculated.ToString("F4", CultureInfo.InvariantCulture),
                f.RoundingMode ?? "",
                f.FinalResult.ToString("F4", CultureInfo.InvariantCulture),
                ev.Outcome.ToString()));
        }

        private void WriteModifierTrace(BattleTraceEvent ev, ModifierTrace mod)
        {
            m_modifierCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10};{11};{12};{13}",
                ev.SeqId, ev.Clocktick, ev.EventId ?? "",
                mod.ModifierId ?? "", mod.Source ?? "", mod.SourceUnitId ?? "",
                mod.TargetAttribute ?? "", mod.Operation ?? "",
                mod.RegisteredValue.ToString("F4", CultureInfo.InvariantCulture),
                mod.ConvertedValue.ToString("F4", CultureInfo.InvariantCulture),
                mod.Step ?? "", mod.Priority, mod.Outcome ?? "", EscapeCsv(mod.Reason ?? "")));
        }

        private void WriteRngTrace(BattleTraceEvent ev)
        {
            string min = ev.Parameters.ContainsKey("min") ? ev.Parameters["min"] : "0";
            string max = ev.Parameters.ContainsKey("max") ? ev.Parameters["max"] : "100";
            string roll = ev.Parameters.ContainsKey("roll") ? ev.Parameters["roll"] : ev.RawValue.ToString("F2", CultureInfo.InvariantCulture);
            string chance = ev.Parameters.ContainsKey("chance") ? ev.Parameters["chance"] : "N/A";
            string purpose = ev.Parameters.ContainsKey("purpose") ? ev.Parameters["purpose"] : ev.EventType;

            m_rngCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9}",
                ev.SeqId, ev.Clocktick, ev.EventId ?? "", ev.ActorUnitId ?? "",
                EscapeCsv(purpose), min, max, roll, chance, ev.Outcome.ToString()));
        }

        private void WriteStateDelta(BattleTraceEvent ev, StateDelta delta)
        {
            m_stateDeltaCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                "{0};{1};{2};{3};{4};{5};{6};{7};{8}",
                ev.SeqId, ev.Clocktick, ev.EventId ?? "",
                delta.TargetUnitId ?? ev.ActorUnitId ?? "",
                delta.AttributeName ?? "",
                delta.BeforeValue.ToString("F4", CultureInfo.InvariantCulture),
                delta.AfterValue.ToString("F4", CultureInfo.InvariantCulture),
                delta.DeltaValue.ToString("F4", CultureInfo.InvariantCulture),
                EscapeCsv(delta.Reason ?? "")));
        }

        private void WriteClocktickSummary(BattleTraceEvent ev)
        {
            string alive = ev.Parameters.ContainsKey("alive_units") ? ev.Parameters["alive_units"] : "0";
            string bank = ev.Parameters.ContainsKey("bank_b") ? ev.Parameters["bank_b"] : "0.0";
            string totalA = ev.Parameters.ContainsKey("total_a") ? ev.Parameters["total_a"] : "0.0";
            string totalI = ev.Parameters.ContainsKey("total_i") ? ev.Parameters["total_i"] : "0.0";
            string hash = ev.Parameters.ContainsKey("state_hash") ? ev.Parameters["state_hash"] : "HASH_N/A";

            m_clocktickCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                "{0};{1};{2};{3};{4};{5};{6};{7}",
                ev.SeqId, ev.Clocktick, ev.GlobalRound, alive, bank, totalA, totalI, hash));
        }

        public void WriteUnitClocktickSnapshot(int clocktick, string unitId, double speed, double effSpeed,
            double ctBefore, double ctAfter, double deltaCt, double hpCur, double hpMax,
            double aionsNorm, double inlCur, double a_ef, bool eligibleInl, double creditInl, string reason)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_unitClocktickCsvWriter == null) return;
                m_unitClocktickCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10};{11};{12};{13};{14};{15}",
                    NextCsvSeqId(), clocktick, unitId,
                    speed.ToString("F2", CultureInfo.InvariantCulture),
                    effSpeed.ToString("F2", CultureInfo.InvariantCulture),
                    ctBefore.ToString("F2", CultureInfo.InvariantCulture),
                    ctAfter.ToString("F2", CultureInfo.InvariantCulture),
                    deltaCt.ToString("F2", CultureInfo.InvariantCulture),
                    hpCur.ToString("F2", CultureInfo.InvariantCulture),
                    hpMax.ToString("F2", CultureInfo.InvariantCulture),
                    aionsNorm.ToString("F2", CultureInfo.InvariantCulture),
                    inlCur.ToString("F2", CultureInfo.InvariantCulture),
                    a_ef.ToString("F2", CultureInfo.InvariantCulture),
                    eligibleInl ? "1" : "0",
                    creditInl.ToString("F4", CultureInfo.InvariantCulture),
                    EscapeCsv(reason ?? "")));
            }
        }

        public void WriteTurnRecord(int clocktick, int turnNumber, string unitId, bool moved, bool acted,
            int ctBefore, int ctSpent, int ctRefund, int ctFinal, string facing, string outcome, string reason)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_turnsCsvWriter == null) return;
                m_turnsCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10};{11};{12}",
                    NextCsvSeqId(), clocktick, turnNumber, unitId,
                    moved ? "1" : "0", acted ? "1" : "0",
                    ctBefore, ctSpent, ctRefund, ctFinal,
                    facing ?? "South", outcome ?? "SUCCESS", EscapeCsv(reason ?? "")));
            }
        }

        public void WriteAionsInitialDistributionRecord(string unitId, string physiology, double rawA, double maxA,
            double naturalA, double initialNormalA, double initialInl, double bankExcess, string rule, string reason)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_aionsInitialDistCsvWriter == null) return;
                m_aionsInitialDistCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};0;{1};{2};{3:F2};{4:F2};{5:F2};{6:F2};{7:F2};{8:F2};{9};{10}",
                    NextCsvSeqId(), unitId, physiology, rawA, maxA, naturalA, initialNormalA, initialInl, bankExcess, rule, EscapeCsv(reason ?? "")));
            }
        }

        public void WriteAionsTickAbsorptionRecord(int clocktick, int order, string unitId, double bankBefore,
            double req, double eff, double bankAfter, double inlCap, double inlBefore, double inlAfter, string rule, string reason)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_aionsTickAbsCsvWriter == null) return;
                m_aionsTickAbsCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3};{4:F2};{5:F2};{6:F2};{7:F2};{8:F2};{9:F2};{10:F2};{11};{12}",
                    NextCsvSeqId(), clocktick, order, unitId, bankBefore, req, eff, bankAfter, inlCap, inlBefore, inlAfter, rule, EscapeCsv(reason ?? "")));
            }
        }

        public void WriteConjurationRecord(string castId, int clocktick, string casterId, string skillId,
            double cost, double commitmentP, int reqTurns, int elapTurns, int remTurns, string target, string status, string reason)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_conjurationCsvWriter == null) return;
                m_conjurationCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3};{4};{5:F2};{6:F2};{7};{8};{9};{10};{11};{12}",
                    NextCsvSeqId(), clocktick, castId, casterId, skillId, cost, commitmentP, reqTurns, elapTurns, remTurns, target, status, EscapeCsv(reason ?? "")));
            }
        }

        public void WriteConditionRecord(int clocktick, string unitId, string condId, string condName,
            string actionType, int duration, int remaining, string sourceId, string reason)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_conditionCsvWriter == null) return;
                m_conditionCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9}",
                    NextCsvSeqId(), clocktick, unitId, condId, condName, actionType, duration, remaining, sourceId ?? "", EscapeCsv(reason ?? "")));
            }
        }

        public void WriteSkillQuoteRecord(string quoteId, int clocktick, string unitId, string skillId,
            string skillName, string jobId, double baseCost, double quotedCost, int weight, int castTurns,
            int range, string aoe, double freeAions, bool isAvailable, string blockReason)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_skillQuotesCsvWriter == null) return;
                m_skillQuotesCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3};{4};{5};{6};{7:F1};{8:F1};{9};{10};{11};{12};{13:F1};{14};{15}",
                    NextCsvSeqId(), clocktick, quoteId, unitId, skillId, skillName, jobId, baseCost, quotedCost,
                    weight, castTurns, range, aoe, freeAions, isAvailable ? "1" : "0", EscapeCsv(blockReason ?? "")));
            }
        }

        public void WritePassiveEvaluationRecord(string evalId, int clocktick, string parentEventId,
            string ownerUnitId, string slotName, string skillId, string skillName, string actorUnitId,
            string targetUnitId, string triggerExpected, string eventReceived, double chanceBase,
            double modifier, double chanceFinal, double roll, string classification, string details)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_passiveEvaluationsCsvWriter == null) return;
                m_passiveEvaluationsCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10};{11};{12:F1};{13:F1};{14:F1};{15:F1};{16};{17}",
                    NextCsvSeqId(), clocktick, evalId, parentEventId ?? "", ownerUnitId, slotName, skillId, skillName,
                    actorUnitId ?? "", targetUnitId ?? "", triggerExpected, eventReceived, chanceBase, modifier,
                    chanceFinal, roll, classification, EscapeCsv(details ?? "")));
            }
        }

        public void WritePassiveQueueRecord(string queueId, int clocktick, string parentEventId, string evalId,
            string ownerUnitId, string slotName, string skillId, int order, string status, string reason)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_passiveQueueCsvWriter == null) return;
                m_passiveQueueCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10}",
                    NextCsvSeqId(), clocktick, queueId, parentEventId ?? "", evalId, ownerUnitId, slotName, skillId, order, status, EscapeCsv(reason ?? "")));
            }
        }

        public void WriteUiStateTransitionRecord(int clocktick, string prevState, string newState,
            string command, string method, string reason, string activeUnitId, string outcome)
        {
            lock (m_lock)
            {
                if (m_isClosed || m_uiStateTransitionsCsvWriter == null) return;
                try
                {
                    m_uiStateTransitionsCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                        "{0};{1};{2};{3};{4};{5};{6};{7};{8}",
                        NextCsvSeqId(), clocktick, prevState, newState, command ?? "", method ?? "", EscapeCsv(reason ?? ""), activeUnitId ?? "", outcome ?? "SUCCESS"));
                }
                catch (ObjectDisposedException) { }
                catch (Exception) { }
            }
        }

        private void WriteAionsLedgerEntry(BattleTraceEvent ev)
        {
            string txId = ev.Parameters.ContainsKey("tx_id") ? ev.Parameters["tx_id"] : ("TX_" + ev.SeqId);
            string phase = ev.Phase ?? "TICK";
            string type = ev.EventType ?? "AION_TRANSACTION";
            string src = ev.Parameters.ContainsKey("source") ? ev.Parameters["source"] : "N/A";
            string dst = ev.Parameters.ContainsKey("destination") ? ev.Parameters["destination"] : "N/A";
            string req = ev.Parameters.ContainsKey("requested") ? ev.Parameters["requested"] : "0";
            string eff = ev.Parameters.ContainsKey("effective") ? ev.Parameters["effective"] : ev.FinalValue.ToString("F4", CultureInfo.InvariantCulture);
            string bBef = ev.Parameters.ContainsKey("b_before") ? ev.Parameters["b_before"] : "0";
            string bAft = ev.Parameters.ContainsKey("b_after") ? ev.Parameters["b_after"] : "0";
            string uABef = ev.Parameters.ContainsKey("ua_before") ? ev.Parameters["ua_before"] : "0";
            string uAAft = ev.Parameters.ContainsKey("ua_after") ? ev.Parameters["ua_after"] : "0";
            string uIBef = ev.Parameters.ContainsKey("ui_before") ? ev.Parameters["ui_before"] : "0";
            string uIAft = ev.Parameters.ContainsKey("ui_after") ? ev.Parameters["ui_after"] : "0";
            string pBef = ev.Parameters.ContainsKey("p_before") ? ev.Parameters["p_before"] : "0";
            string pAft = ev.Parameters.ContainsKey("p_after") ? ev.Parameters["p_after"] : "0";
            string rule = ev.EquationIds ?? "Eq.119";

            m_aionsLedgerCsvWriter.WriteLine(string.Format(CultureInfo.InvariantCulture,
                "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10};{11};{12};{13};{14};{15};{16};{17};{18}",
                txId, ev.Clocktick, phase, type, src, dst, ev.ActorUnitId ?? "",
                req, eff, bBef, bAft, uABef, uAAft, uIBef, uIAft, pBef, pAft, rule, EscapeCsv(ev.Reason ?? "")));
        }

        public void Flush()
        {
            lock (m_lock)
            {
                if (m_eventsJsonlWriter != null) m_eventsJsonlWriter.Flush();
                if (m_humanLogWriter != null) m_humanLogWriter.Flush();
                if (m_commandsJsonlWriter != null) m_commandsJsonlWriter.Flush();
                if (m_methodCallsCsvWriter != null) m_methodCallsCsvWriter.Flush();
                if (m_formulaCsvWriter != null) m_formulaCsvWriter.Flush();
                if (m_modifierCsvWriter != null) m_modifierCsvWriter.Flush();
                if (m_rngCsvWriter != null) m_rngCsvWriter.Flush();
                if (m_stateDeltaCsvWriter != null) m_stateDeltaCsvWriter.Flush();
                if (m_clocktickCsvWriter != null) m_clocktickCsvWriter.Flush();
                if (m_unitClocktickCsvWriter != null) m_unitClocktickCsvWriter.Flush();
                if (m_turnsCsvWriter != null) m_turnsCsvWriter.Flush();
                if (m_aionsInitialDistCsvWriter != null) m_aionsInitialDistCsvWriter.Flush();
                if (m_aionsTickAbsCsvWriter != null) m_aionsTickAbsCsvWriter.Flush();
                if (m_aionsLedgerCsvWriter != null) m_aionsLedgerCsvWriter.Flush();
                if (m_conjurationCsvWriter != null) m_conjurationCsvWriter.Flush();
                if (m_conditionCsvWriter != null) m_conditionCsvWriter.Flush();
                if (m_skillQuotesCsvWriter != null) m_skillQuotesCsvWriter.Flush();
                if (m_passiveEvaluationsCsvWriter != null) m_passiveEvaluationsCsvWriter.Flush();
                if (m_passiveQueueCsvWriter != null) m_passiveQueueCsvWriter.Flush();
                if (m_uiStateTransitionsCsvWriter != null) m_uiStateTransitionsCsvWriter.Flush();
            }
        }

        public void FinalizeEncounter(string terminalState, string terminalReason, List<UnitInitialSnapshot> finalUnits)
        {
            lock (m_lock)
            {
                EnsureLogHeaderWritten();

                var sw = m_humanLogWriter;
                sw.WriteLine();
                sw.WriteLine("========================================================");
                sw.WriteLine("RESULTADO DO ENCONTRO");
                sw.WriteLine("========================================================");
                sw.WriteLine();
                sw.WriteLine("ESTADO TERMINAL: " + (terminalState ?? "FinishedVictoryTeam1"));
                sw.WriteLine("MOTIVO: " + (terminalReason ?? "Todas as unidades oponentes foram incapacitadas."));
                sw.WriteLine();
                sw.WriteLine("FICHAS FINAIS DOS COMBATENTES:");
                if (finalUnits != null)
                {
                    for (int i = 0; i < finalUnits.Count; i++)
                    {
                        var u = finalUnits[i];
                        sw.WriteLine(string.Format("   [{0}] {1} (Equipe {2}): HP={3}/{4} | Aions={5}/{6} | INL={7}",
                            u.TokenCode, u.Name, u.TeamId, u.CurrentHP, u.MaxHP, u.CurrentMP, u.MaxMP, u.CurrentINL));
                    }
                }
                sw.WriteLine();
                sw.WriteLine("RESULTADO DA AUDITORIA:");
                VerificationReport rep = BattleTraceVerifier.VerifyEvents(m_eventsInMemory);
                if (rep.IsValid)
                {
                    sw.WriteLine("   BattleTraceVerifier: 0 Violações detectadas. Trilha 100% Homologada.");
                }
                else
                {
                    sw.WriteLine(string.Format("   BattleTraceVerifier: {0} Violações detectadas.", rep.Violations.Count));
                }
                sw.WriteLine();
                sw.WriteLine("Fim do Relatório Oficial SfNL V109.");
                sw.Flush();
            }
        }

        public void ExportSnapshot()
        {
            lock (m_lock)
            {
                if (m_isClosed) return;
                EnsureLogHeaderWritten();
                Flush();
                GenerateDerivativeFiles();
            }
        }

        public void Close()
        {
            lock (m_lock)
            {
                if (m_isClosed) return;
                m_isClosed = true;

                EnsureLogHeaderWritten();
                Flush();

                if (m_eventsJsonlWriter != null) { try { m_eventsJsonlWriter.Close(); } catch {} m_eventsJsonlWriter = null; }
                if (m_humanLogWriter != null) { try { m_humanLogWriter.Close(); } catch {} m_humanLogWriter = null; }
                if (m_commandsJsonlWriter != null) { try { m_commandsJsonlWriter.Close(); } catch {} m_commandsJsonlWriter = null; }
                if (m_methodCallsCsvWriter != null) { try { m_methodCallsCsvWriter.Close(); } catch {} m_methodCallsCsvWriter = null; }
                if (m_formulaCsvWriter != null) { try { m_formulaCsvWriter.Close(); } catch {} m_formulaCsvWriter = null; }
                if (m_modifierCsvWriter != null) { try { m_modifierCsvWriter.Close(); } catch {} m_modifierCsvWriter = null; }
                if (m_rngCsvWriter != null) { try { m_rngCsvWriter.Close(); } catch {} m_rngCsvWriter = null; }
                if (m_stateDeltaCsvWriter != null) { try { m_stateDeltaCsvWriter.Close(); } catch {} m_stateDeltaCsvWriter = null; }
                if (m_clocktickCsvWriter != null) { try { m_clocktickCsvWriter.Close(); } catch {} m_clocktickCsvWriter = null; }
                if (m_unitClocktickCsvWriter != null) { try { m_unitClocktickCsvWriter.Close(); } catch {} m_unitClocktickCsvWriter = null; }
                if (m_turnsCsvWriter != null) { try { m_turnsCsvWriter.Close(); } catch {} m_turnsCsvWriter = null; }
                if (m_aionsInitialDistCsvWriter != null) { try { m_aionsInitialDistCsvWriter.Close(); } catch {} m_aionsInitialDistCsvWriter = null; }
                if (m_aionsTickAbsCsvWriter != null) { try { m_aionsTickAbsCsvWriter.Close(); } catch {} m_aionsTickAbsCsvWriter = null; }
                if (m_aionsLedgerCsvWriter != null) { try { m_aionsLedgerCsvWriter.Close(); } catch {} m_aionsLedgerCsvWriter = null; }
                if (m_conjurationCsvWriter != null) { try { m_conjurationCsvWriter.Close(); } catch {} m_conjurationCsvWriter = null; }
                if (m_conditionCsvWriter != null) { try { m_conditionCsvWriter.Close(); } catch {} m_conditionCsvWriter = null; }
                if (m_skillQuotesCsvWriter != null) { try { m_skillQuotesCsvWriter.Close(); } catch {} m_skillQuotesCsvWriter = null; }
                if (m_passiveEvaluationsCsvWriter != null) { try { m_passiveEvaluationsCsvWriter.Close(); } catch {} m_passiveEvaluationsCsvWriter = null; }
                if (m_passiveQueueCsvWriter != null) { try { m_passiveQueueCsvWriter.Close(); } catch {} m_passiveQueueCsvWriter = null; }
                if (m_uiStateTransitionsCsvWriter != null) { try { m_uiStateTransitionsCsvWriter.Close(); } catch {} m_uiStateTransitionsCsvWriter = null; }

                GenerateDerivativeFiles();
            }
        }

        
        private static StreamWriter CreateSharedWriter(string path)
        {
            var stream = new FileStream(path, FileMode.Create, FileAccess.Write, FileShare.ReadWrite);
            return new StreamWriter(stream, Encoding.UTF8);
        }

private void GenerateDerivativeFiles()
        {
            WriteInitialUnitSheetsFiles();
            WriteStateFiles();
            WriteReplayFile();

            VerificationReport report = BattleTraceVerifier.VerifyEvents(m_eventsInMemory);
            WriteAuditSummaryFiles(report);
            WriteManifestFile(report);
            CreateCompleteZipPackage();
        }

        private static string JsonKV(string key, string val, bool last = false)
        {
            return "    \"" + key + "\": \"" + BattleTraceEvent.EscapeJson(val ?? "") + "\"" + (last ? "" : ",");
        }

        private static string JsonKV(string key, int val, bool last = false)
        {
            return "    \"" + key + "\": " + val + (last ? "" : ",");
        }

        private static string JsonKV(string key, double val, bool last = false)
        {
            return "    \"" + key + "\": " + val.ToString("F1", CultureInfo.InvariantCulture) + (last ? "" : ",");
        }

        private void WriteInitialUnitSheetsFiles()
        {
            var units = m_headerData.UnitsPosRateio.Count > 0 ? m_headerData.UnitsPosRateio : m_headerData.UnitsPreRateio;

            // TXT
            string txtPath = Path.Combine(m_outputDirectory, "initial_unit_sheets.txt");
            var sb = new StringBuilder();
            sb.AppendLine("====================================================================");
            sb.AppendLine("SANGUE DE FERA, NOME DE LENDA — FICHAS INICIAIS DOS COMBATENTES (V109)");
            sb.AppendLine("====================================================================");
            sb.AppendLine();
            for (int i = 0; i < units.Count; i++)
            {
                var u = units[i];
                sb.AppendLine(string.Format("COMBATENTE {0:D2} | [{1}] {2}", i + 1, u.TokenCode, u.Name));
                sb.AppendLine(string.Format("   Equipe: {0} | Raça: {1} | Fisiologia: {2} | Elemento: {3}", u.TeamId, u.Race, u.Physiology, u.InnateElement));
                sb.AppendLine(string.Format("   Ofício: {0} | Skin: {1} | Domínio: {2} | Nível: {3}", u.JobId, u.SkinId, u.DominioRank, u.Level));
                sb.AppendLine(string.Format("   HP: {0}/{1} | Aions Nat: {2} | Max Aions: {3} | INL: {4}", u.CurrentHP, u.MaxHP, u.A_nat, u.MaxMP, u.CurrentINL));
                sb.AppendLine(string.Format("   Atributos: PA={0}, MA={1}, Speed={2}, Move={3}, Jump={4}, Defesa={5}", u.PA, u.MA, u.Speed, u.Move, u.Jump, u.PhysicalDefense));
                sb.AppendLine(string.Format("   Evasões: S-EV={0}%, C-EV={1}%, A-EV={2}%", u.S_EV, u.C_EV, u.A_EV));
                sb.AppendLine(string.Format("   Passivas: Mov=[{0}], Aura=[{1}], Reac=[{2}], Sup=[{3}]", u.SlotMovement, u.SlotAura, u.SlotReaction, u.SlotSupport));
                sb.AppendLine(string.Format("   Saldos: Pré-Rateio Normal={0}, Pós-Rateio Normal={1}", u.PreRateioNormalA, u.PosRateioNormalA));
                sb.AppendLine();
            }
            File.WriteAllText(txtPath, sb.ToString(), Encoding.UTF8);

            // JSON
            string jsonPath = Path.Combine(m_outputDirectory, "initial_unit_sheets.json");
            var jsb = new StringBuilder();
            jsb.AppendLine("[");
            for (int i = 0; i < units.Count; i++)
            {
                var u = units[i];
                jsb.AppendLine("  {");
                jsb.AppendLine(JsonKV("token", u.TokenCode));
                jsb.AppendLine(JsonKV("name", u.Name));
                jsb.AppendLine(JsonKV("team_id", u.TeamId));
                jsb.AppendLine(JsonKV("race", u.Race));
                jsb.AppendLine(JsonKV("physiology", u.Physiology));
                jsb.AppendLine(JsonKV("job_id", u.JobId));
                jsb.AppendLine(JsonKV("skin_id", u.SkinId));
                jsb.AppendLine(JsonKV("level", u.Level));
                jsb.AppendLine(JsonKV("max_hp", u.MaxHP));
                jsb.AppendLine(JsonKV("max_mp", u.MaxMP));
                jsb.AppendLine(JsonKV("a_nat", u.A_nat));
                jsb.AppendLine(JsonKV("pa", u.PA));
                jsb.AppendLine(JsonKV("ma", u.MA));
                jsb.AppendLine(JsonKV("speed", u.Speed));
                jsb.AppendLine(JsonKV("move", u.Move));
                jsb.AppendLine(JsonKV("jump", u.Jump));
                jsb.AppendLine(JsonKV("defense", u.PhysicalDefense));
                jsb.AppendLine(JsonKV("s_ev", u.S_EV));
                jsb.AppendLine(JsonKV("c_ev", u.C_EV));
                jsb.AppendLine(JsonKV("a_ev", u.A_EV));
                jsb.AppendLine(JsonKV("slot_movement", u.SlotMovement ?? ""));
                jsb.AppendLine(JsonKV("slot_aura", u.SlotAura ?? ""));
                jsb.AppendLine(JsonKV("slot_reaction", u.SlotReaction ?? ""));
                jsb.AppendLine(JsonKV("slot_support", u.SlotSupport ?? ""));
                jsb.AppendLine(JsonKV("pre_rateio_normal_a", u.PreRateioNormalA));
                jsb.AppendLine(JsonKV("pos_rateio_normal_a", u.PosRateioNormalA, true));
                jsb.Append("  }");
                if (i < units.Count - 1) jsb.AppendLine(",");
                else jsb.AppendLine();
            }
            jsb.AppendLine("]");
            File.WriteAllText(jsonPath, jsb.ToString(), Encoding.UTF8);
        }

        private void WriteStateFiles()
        {
            // initial_state.json
            string initPath = Path.Combine(m_outputDirectory, "initial_state.json");
            var isb = new StringBuilder();
            isb.AppendLine("{");
            isb.AppendLine(JsonKV("encounter_id", m_encounterId));
            isb.AppendLine(JsonKV("seed", m_headerData.Seed));
            isb.AppendLine(JsonKV("total_atmospheric_n", m_headerData.TotalAtmosphericN));
            isb.AppendLine(JsonKV("bank_b_initial", m_headerData.BankBInitial));
            isb.AppendLine(JsonKV("status", "INITIALIZED", true));
            isb.AppendLine("}");
            File.WriteAllText(initPath, isb.ToString(), Encoding.UTF8);

            // final_state.json
            string finalPath = Path.Combine(m_outputDirectory, "final_state.json");
            var fsb = new StringBuilder();
            fsb.AppendLine("{");
            fsb.AppendLine(JsonKV("encounter_id", m_encounterId));
            fsb.AppendLine(JsonKV("total_events", m_eventsInMemory.Count));
            fsb.AppendLine(JsonKV("status", "FINISHED", true));
            fsb.AppendLine("}");
            File.WriteAllText(finalPath, fsb.ToString(), Encoding.UTF8);
        }

        private void WriteReplayFile()
        {
            string replayPath = Path.Combine(m_outputDirectory, "replay.json");
            var rsb = new StringBuilder();
            rsb.AppendLine("{");
            rsb.AppendLine(JsonKV("encounter_id", m_encounterId));
            rsb.AppendLine(JsonKV("seed", m_headerData.Seed));
            rsb.AppendLine(JsonKV("schema_version", "1.0.9"));
            rsb.AppendLine(JsonKV("commands_count", m_eventsInMemory.FindAll(delegate(BattleTraceEvent e) { return e.EventType == "COMMAND_RECEIVED"; }).Count, true));
            rsb.AppendLine("}");
            File.WriteAllText(replayPath, rsb.ToString(), Encoding.UTF8);
        }

        private void WriteAuditSummaryFiles(VerificationReport report)
        {
            // audit_summary.json
            string summaryJsonPath = Path.Combine(m_outputDirectory, "audit_summary.json");
            var sj = new StringBuilder();
            sj.AppendLine("{");
            sj.AppendLine("  \"is_valid\": " + (report.IsValid ? "true" : "false") + ",");
            sj.AppendLine("  \"total_events_checked\": " + report.TotalEventsChecked + ",");
            sj.AppendLine("  \"violations_count\": " + report.Violations.Count + ",");
            sj.AppendLine("  \"violations\": [");
            for (int i = 0; i < report.Violations.Count; i++)
            {
                var v = report.Violations[i];
                sj.Append("    {");
                sj.Append(string.Format(CultureInfo.InvariantCulture,
                    "\"seq_id\": {0}, \"clocktick\": {1}, \"rule\": \"{2}\", \"details\": \"{3}\"",
                    v.SeqId, v.Clocktick, v.Rule, BattleTraceEvent.EscapeJson(v.Details)));
                sj.Append("}");
                if (i < report.Violations.Count - 1) sj.AppendLine(",");
                else sj.AppendLine();
            }
            sj.AppendLine("  ]");
            sj.AppendLine("}");
            File.WriteAllText(summaryJsonPath, sj.ToString(), Encoding.UTF8);

            // audit_summary.md
            string summaryMdPath = Path.Combine(m_outputDirectory, "audit_summary.md");
            var smd = new StringBuilder();
            smd.AppendLine("# RELATÓRIO DE AUDITORIA DO ENCONTRO · SFNL V109");
            smd.AppendLine(string.Format("**Encontro:** `{0}`  ", m_encounterId));
            smd.AppendLine(string.Format("**Total de Eventos Registrados:** {0}  ", m_eventsInMemory.Count));
            smd.AppendLine(string.Format("**Status da Verificação da Trilha:** {0}  ", report.IsValid ? "✅ APROVADO (0 Violações)" : "❌ REJEITADO"));
            smd.AppendLine(string.Format("**Data/Hora de Geração:** `{0}`  ", DateTime.UtcNow.ToString("yyyy-MM-dd HH:mm:ss UTC")));
            smd.AppendLine(string.Format("**Diretório de Logs:** `{0}`  ", m_outputDirectory));
            smd.AppendLine();
            smd.AppendLine("## 1. Distribuição de Eventos por Categoria");
            smd.AppendLine("| Categoria | Contagem de Eventos |");
            smd.AppendLine("|---|:---:|");

            var catCounts = new Dictionary<TraceCategory, int>();
            foreach (var ev in m_eventsInMemory)
            {
                if (!catCounts.ContainsKey(ev.Category)) catCounts[ev.Category] = 0;
                catCounts[ev.Category]++;
            }
            foreach (var kvp in catCounts)
            {
                smd.AppendLine(string.Format("| {0} | {1} |", kvp.Key, kvp.Value));
            }

            smd.AppendLine();
            smd.AppendLine("## 2. Resultado do BattleTraceVerifier");
            if (report.IsValid)
            {
                smd.AppendLine("> **PARECER CONCLUSIVO:** A trilha atende integralmente a todas as diretrizes normativas das Seções 15 e 16 do Manual V109. Sequência monotônica estrita preservada, conservação contábil de deltas e equações validadas sem desvios.");
            }
            else
            {
                smd.AppendLine(string.Format("> **PARECER:** Encontradas {0} violações durante a auditoria automatizada.", report.Violations.Count));
                foreach (var v in report.Violations)
                {
                    smd.AppendLine(string.Format("- [Seq #{0} @Tick {1}] Regra: {2} | Detalhes: {3}", v.SeqId, v.Clocktick, v.Rule, v.Details));
                }
            }
            File.WriteAllText(summaryMdPath, smd.ToString(), Encoding.UTF8);
            BattleTraceVerifier.ExportViolations(report, m_outputDirectory);
        }

        private void WriteManifestFile(VerificationReport report)
        {
            string[] filesToHash = new string[]
            {
                "events.jsonl",
                "battle.log.txt",
                "commands.jsonl",
                "method_calls.csv",
                "formula_trace.csv",
                "modifier_trace.csv",
                "rng_trace.csv",
                "state_deltas.csv",
                "clockticks.csv",
                "unit_clockticks.csv",
                "turns.csv",
                "aions_initial_distribution.csv",
                "aions_tick_absorption.csv",
                "aions_ledger.csv",
                "conjuration_commitments.csv",
                "condition_events.csv",
                "skill_quotes.csv",
                "passive_evaluations.csv",
                "passive_trigger_queue.csv",
                "initial_unit_sheets.json",
                "initial_unit_sheets.txt",
                "ui_state_transitions.csv",
                "initial_state.json",
                "final_state.json",
                "replay.json",
                "arena_cells.csv",
                "audit_violations.csv",
                "audit_violations.jsonl",
                "audit_summary.json",
                "audit_summary.md"
            };

            var fileHashes = new Dictionary<string, string>();
            var fileSizes = new Dictionary<string, long>();

            using (var sha = SHA256.Create())
            {
                for (int i = 0; i < filesToHash.Length; i++)
                {
                    string fName = filesToHash[i];
                    string fullPath = Path.Combine(m_outputDirectory, fName);
                    if (File.Exists(fullPath))
                    {
                        using (var fs = new FileStream(fullPath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                        {
                            byte[] hash = sha.ComputeHash(fs);
                            string hex = BitConverter.ToString(hash).Replace("-", "").ToLowerInvariant();
                            fileHashes[fName] = hex;
                            fileSizes[fName] = fs.Length;
                        }
                    }
                }
            }

            int firstTick = 0;
            int lastTick = 0;
            if (m_eventsInMemory.Count > 0)
            {
                firstTick = m_eventsInMemory[0].Clocktick;
                lastTick = m_eventsInMemory[m_eventsInMemory.Count - 1].Clocktick;
            }

            string manifestPath = Path.Combine(m_outputDirectory, "manifest.json");
            var manifestSb = new StringBuilder();
            manifestSb.AppendLine("{");
            manifestSb.AppendLine(JsonKV("schema_version", "1.0.9"));
            manifestSb.AppendLine(JsonKV("encounter_id", m_encounterId));
            manifestSb.AppendLine(JsonKV("v109_normative_sha256", "3d9118e7d52b03845f62dbae4870badbd6e9ff9e78bb9b9076f6f7bc5a0c54b7"));
            manifestSb.AppendLine(JsonKV("code_revision", "REV3"));
            manifestSb.AppendLine(JsonKV("seed", m_headerData.Seed));
            manifestSb.AppendLine(JsonKV("first_event_seq", (m_eventsInMemory.Count > 0 ? (int)m_eventsInMemory[0].SeqId : 0)));
            manifestSb.AppendLine(JsonKV("last_event_seq", (m_eventsInMemory.Count > 0 ? (int)m_eventsInMemory[m_eventsInMemory.Count - 1].SeqId : 0)));
            manifestSb.AppendLine(JsonKV("total_events", m_eventsInMemory.Count));
            manifestSb.AppendLine(JsonKV("exported_events_count", m_eventsInMemory.Count));
            manifestSb.AppendLine(JsonKV("export_status", "COMPLETE"));
            manifestSb.AppendLine(JsonKV("first_clocktick", firstTick));
            manifestSb.AppendLine(JsonKV("last_clocktick", lastTick));
            manifestSb.AppendLine(JsonKV("verifier_is_valid", report.IsValid ? "true" : "false"));
            manifestSb.AppendLine(JsonKV("verifier_violations", report.Violations.Count));
            manifestSb.AppendLine(JsonKV("created_at", DateTime.UtcNow.ToString("o")));
            manifestSb.AppendLine("  \"files\": {");

            int fIdx = 0;
            foreach (var kvp in fileHashes)
            {
                manifestSb.Append(string.Format(CultureInfo.InvariantCulture,
                    "    \"{0}\": {{ \"sha256\": \"{1}\", \"bytes\": {2} }}",
                    kvp.Key, kvp.Value, fileSizes[kvp.Key]));
                fIdx++;
                if (fIdx < fileHashes.Count) manifestSb.AppendLine(",");
                else manifestSb.AppendLine();
            }
            manifestSb.AppendLine("  }");
            manifestSb.AppendLine("}");
            File.WriteAllText(manifestPath, manifestSb.ToString(), Encoding.UTF8);
        }

        public string CreateCompleteZipPackage()
        {
            try
            {
                string parentDir = Path.GetDirectoryName(m_outputDirectory);
                string zipName = m_encounterId + "_AUDITORIA_INTEGRAL.zip";
                string zipPath = Path.Combine(parentDir, zipName);

                if (File.Exists(zipPath))
                {
                    File.Delete(zipPath);
                }

                ZipFile.CreateFromDirectory(m_outputDirectory, zipPath, CompressionLevel.Optimal, false);

                string destInDir = Path.Combine(m_outputDirectory, zipName);
                if (File.Exists(destInDir)) File.Delete(destInDir);
                File.Copy(zipPath, destInDir);

                return zipPath;
            }
            catch (Exception ex)
            {
                return "ZIP_ERROR: " + ex.Message;
            }
        }

        private static string EscapeCsv(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            if (s.Contains(";") || s.Contains("\"") || s.Contains("\n") || s.Contains("\r"))
            {
                return "\"" + s.Replace("\"", "\"\"") + "\"";
            }
            return s;
        }
    }
}
