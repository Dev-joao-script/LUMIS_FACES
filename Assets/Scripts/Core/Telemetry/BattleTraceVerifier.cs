// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Verificador Independente de Integridade e Conformidade da Trilha de Logs
// ============================================================================

namespace SfNL.Core.Telemetry
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using System.IO;
    using System.Text;

    public class AuditViolation
    {
        public long SeqId { get; set; }
        public string Code { get; set; }
        public string Severity { get; set; }
        public int Clocktick { get; set; }
        public string EventId { get; set; }
        public string RootCommandId { get; set; }
        public string UnitId { get; set; }
        public string ResponsibleFunction { get; set; }
        public string FileLine { get; set; }
        public string NormativeRule { get; set; }
        public string ExpectedState { get; set; }
        public string ObservedState { get; set; }
        public string Difference { get; set; }
        public string RelatedEvents { get; set; }
        public string LastValidState { get; set; }
        public string Details { get; set; }
        public string EventType { get; set; }

        public string Rule { get { return NormativeRule; } set { NormativeRule = value; } }
        public string Expected { get { return ExpectedState; } set { ExpectedState = value; } }
        public string Actual { get { return ObservedState; } set { ObservedState = value; } }

        public string ToJson()
        {
            var sb = new StringBuilder();
            sb.Append("{");
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"code\":\"{0}\",", EscapeJson(Code ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"severity\":\"{0}\",", EscapeJson(Severity ?? "ERROR"));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"seq_id\":{0},", SeqId);
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"clocktick\":{0},", Clocktick);
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"event_id\":\"{0}\",", EscapeJson(EventId ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"root_command_id\":\"{0}\",", EscapeJson(RootCommandId ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"unit_id\":\"{0}\",", EscapeJson(UnitId ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"responsible_function\":\"{0}\",", EscapeJson(ResponsibleFunction ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"file_line\":\"{0}\",", EscapeJson(FileLine ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"normative_rule\":\"{0}\",", EscapeJson(NormativeRule ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"expected_state\":\"{0}\",", EscapeJson(ExpectedState ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"observed_state\":\"{0}\",", EscapeJson(ObservedState ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"difference\":\"{0}\",", EscapeJson(Difference ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"related_events\":\"{0}\",", EscapeJson(RelatedEvents ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"last_valid_state\":\"{0}\",", EscapeJson(LastValidState ?? ""));
            sb.AppendFormat(CultureInfo.InvariantCulture, "\"details\":\"{0}\"", EscapeJson(Details ?? ""));
            sb.Append("}");
            return sb.ToString();
        }

        private static string EscapeJson(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            return s.Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\r", "").Replace("\n", " ");
        }

        public string ToCsv()
        {
            return string.Format(CultureInfo.InvariantCulture,
                "{0};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10};{11};{12};{13};{14};\"{15}\"",
                SeqId, Code, Severity, Clocktick, EventId ?? "", RootCommandId ?? "", UnitId ?? "",
                ResponsibleFunction ?? "", FileLine ?? "", NormativeRule ?? "",
                ExpectedState ?? "", ObservedState ?? "", Difference ?? "",
                RelatedEvents ?? "", LastValidState ?? "", (Details ?? "").Replace("\"", "\"\""));
        }
    }

    public class VerificationReport
    {
        public bool IsValid { get { return Violations.Count == 0; } }
        public int TotalEventsChecked { get; set; }
        public List<AuditViolation> Violations { get; set; }

        public VerificationReport()
        {
            Violations = new List<AuditViolation>();
        }
    }

    public class BattleTraceVerifier
    {
        public static VerificationReport VerifyEvents(IEnumerable<BattleTraceEvent> events)
        {
            var report = new VerificationReport();
            long expectedSeqId = 1;
            string lastValidState = "INIT_SEQ_0";

            foreach (var ev in events)
            {
                report.TotalEventsChecked++;

                // 1. Monotonic sequence continuity check
                if (ev.SeqId != expectedSeqId)
                {
                    report.Violations.Add(new AuditViolation
                    {
                        SeqId = ev.SeqId,
                        Code = "VIO-" + (report.Violations.Count + 1).ToString("D3"),
                        Severity = "ERROR",
                        Clocktick = ev.Clocktick,
                        EventId = ev.EventId ?? ("EV_" + ev.SeqId),
                        RootCommandId = ev.RootCommandId ?? "",
                        UnitId = ev.ActorUnitId ?? "",
                        ResponsibleFunction = ev.MethodName ?? "BattleTraceVerifier.VerifyEvents",
                        FileLine = ev.FileName ?? "BattleLogWriter.cs:290",
                        NormativeRule = "SEQ_MONOTONIC_CONTINUITY",
                        EventType = ev.EventType,
                        ExpectedState = expectedSeqId.ToString(CultureInfo.InvariantCulture),
                        ObservedState = ev.SeqId.ToString(CultureInfo.InvariantCulture),
                        Difference = (ev.SeqId - expectedSeqId).ToString(CultureInfo.InvariantCulture),
                        RelatedEvents = string.Format(CultureInfo.InvariantCulture, "PrevSeq={0}, CurrSeq={1}", expectedSeqId - 1, ev.SeqId),
                        LastValidState = lastValidState,
                        Details = "Sequência monotônica de eventos violada (gap ou duplicação)."
                    });
                }
                expectedSeqId = ev.SeqId + 1;
                lastValidState = string.Format(CultureInfo.InvariantCulture, "SeqId={0}, EventType={1}, Tick={2}", ev.SeqId, ev.EventType, ev.Clocktick);

                // 2. State delta mathematical coherence
                if (ev.StateDeltas != null)
                {
                    foreach (var delta in ev.StateDeltas)
                    {
                        double calculatedDelta = delta.AfterValue - delta.BeforeValue;
                        if (Math.Abs(calculatedDelta - delta.DeltaValue) > 0.001)
                        {
                            report.Violations.Add(new AuditViolation
                            {
                                SeqId = ev.SeqId,
                                Code = "VIO-" + (report.Violations.Count + 1).ToString("D3"),
                                Severity = "ERROR",
                                Clocktick = ev.Clocktick,
                                EventId = ev.EventId ?? ("EV_" + ev.SeqId),
                                RootCommandId = ev.RootCommandId ?? "",
                                UnitId = delta.TargetUnitId ?? ev.ActorUnitId ?? "",
                                ResponsibleFunction = ev.MethodName ?? "CombatFormulas.ApplyDelta",
                                FileLine = ev.FileName ?? "BattleApplication.cs",
                                NormativeRule = "STATE_DELTA_MATH",
                                EventType = ev.EventType,
                                ExpectedState = delta.DeltaValue.ToString("F4", CultureInfo.InvariantCulture),
                                ObservedState = calculatedDelta.ToString("F4", CultureInfo.InvariantCulture),
                                Difference = Math.Abs(calculatedDelta - delta.DeltaValue).ToString("F4", CultureInfo.InvariantCulture),
                                RelatedEvents = ev.EventId ?? "",
                                LastValidState = lastValidState,
                                Details = string.Format(CultureInfo.InvariantCulture,
                                    "Delta incoerente no atributo {0} da unidade {1}: Before={2}, After={3}, Delta={4}",
                                    delta.AttributeName, delta.TargetUnitId, delta.BeforeValue, delta.AfterValue, delta.DeltaValue)
                            });
                        }
                    }
                }

                // 3. Formula trace coherence
                if (ev.Formula != null)
                {
                    var f = ev.Formula;
                    if (double.IsNaN(f.FinalResult) || double.IsInfinity(f.FinalResult))
                    {
                        report.Violations.Add(new AuditViolation
                        {
                            SeqId = ev.SeqId,
                            Code = "VIO-" + (report.Violations.Count + 1).ToString("D3"),
                            Severity = "CRITICAL",
                            Clocktick = ev.Clocktick,
                            EventId = ev.EventId ?? ("EV_" + ev.SeqId),
                            RootCommandId = ev.RootCommandId ?? "",
                            UnitId = ev.ActorUnitId ?? "",
                            ResponsibleFunction = ev.MethodName ?? f.EquationId ?? "FormulaEvaluator",
                            FileLine = ev.FileName ?? "CombatFormulas.cs",
                            NormativeRule = "FORMULA_NUMERICAL_VALIDITY",
                            EventType = ev.EventType,
                            ExpectedState = "Finite real number",
                            ObservedState = f.FinalResult.ToString(CultureInfo.InvariantCulture),
                            Difference = "NaN/Infinity",
                            RelatedEvents = ev.EventId ?? "",
                            LastValidState = lastValidState,
                            Details = "Fórmula " + f.EquationId + " produziu valor numérico inválido."
                        });
                    }
                }
            }

            return report;
        }

        public static void ExportViolations(VerificationReport report, string outputDir)
        {
            if (report == null || string.IsNullOrEmpty(outputDir) || !Directory.Exists(outputDir)) return;

            string csvPath = Path.Combine(outputDir, "audit_violations.csv");
            using (var sw = new StreamWriter(csvPath, false, Encoding.UTF8))
            {
                sw.WriteLine("SeqId;Code;Severity;Clocktick;EventId;RootCommandId;UnitId;ResponsibleFunction;FileLine;NormativeRule;ExpectedState;ObservedState;Difference;RelatedEvents;LastValidState;Details");
                foreach (var v in report.Violations)
                {
                    sw.WriteLine(v.ToCsv());
                }
            }

            string jsonlPath = Path.Combine(outputDir, "audit_violations.jsonl");
            using (var sw = new StreamWriter(jsonlPath, false, Encoding.UTF8))
            {
                foreach (var v in report.Violations)
                {
                    sw.WriteLine(v.ToJson());
                }
            }
        }
    }
}
