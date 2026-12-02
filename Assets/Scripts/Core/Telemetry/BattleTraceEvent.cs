// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Sistema de Telemetria, Rastreamento Estruturado e Auditoria do Motor
// ============================================================================

namespace SfNL.Core.Telemetry
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using System.Text;

    public enum TraceCategory
    {
        BATTLE,
        TRACE,
        FORMULA,
        MODIFIER,
        RNG,
        CLOCKTICK,
        TURN,
        AIONS,
        CONDITION,
        MOVEMENT,
        DAMAGE,
        HEAL,
        INVENTORY,
        JOB,
        PROGRESSION,
        ACTION,
        CASTING,
        PASSIVE,
        UI,
        AI,
        STATE,
        VALIDATION,
        DEBUG,
        ERROR,
        AUDIT
    }

    public enum TraceSeverity
    {
        TRACE,
        INFO,
        WARN,
        ERROR
    }

    public enum TraceContext
    {
        EXECUTION,
        PREVIEW,
        DEBUG,
        REPLAY,
        TEST
    }

    public enum TraceOutcome
    {
        ACCEPTED,
        REJECTED,
        IGNORED,
        NO_CHANGE,
        FAILED,
        APPLIED,
        NOT_APPLICABLE,
        SUPPRESSED,
        EXPIRED,
        NO_ROLL,
        SUCCESS
    }

    public class FormulaTrace
    {
        public string EquationId { get; set; }
        public string NormativeCoordinate { get; set; }
        public string NormativeExpression { get; set; }
        public string ExecutedExpression { get; set; }
        public Dictionary<string, double> Operands { get; set; }
        public string ValueUnit { get; set; }
        public double RawCalculated { get; set; }
        public string RoundingMode { get; set; }
        public double FinalResult { get; set; }

        public FormulaTrace()
        {
            Operands = new Dictionary<string, double>();
        }
    }

    public class ModifierTrace
    {
        public string ModifierId { get; set; }
        public string Source { get; set; }
        public string SourceUnitId { get; set; }
        public string TargetAttribute { get; set; }
        public string Operation { get; set; }
        public double RegisteredValue { get; set; }
        public double ConvertedValue { get; set; }
        public string Step { get; set; }
        public int Priority { get; set; }
        public string Outcome { get; set; }
        public string Reason { get; set; }
    }

    public class StateDelta
    {
        public string TargetUnitId { get; set; }
        public string AttributeName { get; set; }
        public double BeforeValue { get; set; }
        public double AfterValue { get; set; }
        public double DeltaValue { get; set; }
        public string Reason { get; set; }
    }

    public class BattleTraceEvent
    {
        // 1. Envelope e Metadados Globais
        public string SchemaVersion { get; set; }
        public string EncounterId { get; set; }
        public string SessionId { get; set; }
        public string V109Hash { get; set; }
        public string CodeRevision { get; set; }
        public string CatalogVersion { get; set; }

        // 2. Sequenciamento e Causalidade
        public long SeqId { get; set; }
        public string EventId { get; set; }
        public string ParentEventId { get; set; }
        public string RootCommandId { get; set; }
        public string SpanId { get; set; }
        public string ParentSpanId { get; set; }

        // 3. Temporização
        public int Clocktick { get; set; }
        public int GlobalRound { get; set; }
        public int UnitTurnCounter { get; set; }
        public string Phase { get; set; }
        public int OrderInPhase { get; set; }
        public long TimestampMs { get; set; }

        // 4. Classificação
        public TraceCategory Category { get; set; }
        public TraceSeverity Severity { get; set; }
        public TraceContext Context { get; set; }
        public string EventType { get; set; }
        public TraceOutcome Outcome { get; set; }

        // 5. Participantes e Entidades
        public string ActorUnitId { get; set; }
        public List<string> TargetUnitIds { get; set; }
        public int TeamId { get; set; }
        public string Race { get; set; }
        public string JobId { get; set; }
        public string SkillId { get; set; }
        public string ConditionId { get; set; }
        public string ItemId { get; set; }
        public string Position { get; set; }
        public string Facing { get; set; }

        // 6. Rastreamento de Código e Norma
        public string ClassName { get; set; }
        public string MethodName { get; set; }
        public string FileName { get; set; }
        public string EquationIds { get; set; }
        public string NormativeCoordinates { get; set; }

        // 7. Dados Numéricos e Derivados
        public Dictionary<string, string> Parameters { get; set; }
        public Dictionary<string, string> DerivedVariables { get; set; }
        public List<ModifierTrace> Modifiers { get; set; }
        public FormulaTrace Formula { get; set; }
        public double RawValue { get; set; }
        public string RoundingMode { get; set; }
        public double FinalValue { get; set; }
        public string ReturnValue { get; set; }

        // 8. Deltas e Justificativa
        public List<StateDelta> StateDeltas { get; set; }
        public string Reason { get; set; }

        public BattleTraceEvent()
        {
            SchemaVersion = "1.0.9";
            V109Hash = "3d9118e7d52b03845f62dbae4870badbd6e9ff9e78bb9b9076f6f7bc5a0c54b7";
            CatalogVersion = "V109";
            TargetUnitIds = new List<string>();
            Parameters = new Dictionary<string, string>();
            DerivedVariables = new Dictionary<string, string>();
            Modifiers = new List<ModifierTrace>();
            StateDeltas = new List<StateDelta>();
            Context = TraceContext.EXECUTION;
            Severity = TraceSeverity.INFO;
            Outcome = TraceOutcome.SUCCESS;
        }

        public string ToJson()
        {
            var sb = new StringBuilder();
            sb.Append("{");
            AppendField(sb, "schema_version", SchemaVersion, true);
            AppendField(sb, "encounter_id", EncounterId);
            AppendField(sb, "session_id", SessionId);
            AppendField(sb, "v109_hash", V109Hash);
            AppendField(sb, "seq_id", SeqId.ToString(CultureInfo.InvariantCulture), isRaw: true);
            AppendField(sb, "event_id", EventId);
            AppendField(sb, "parent_event_id", ParentEventId);
            AppendField(sb, "root_command_id", RootCommandId);
            AppendField(sb, "span_id", SpanId);
            AppendField(sb, "parent_span_id", ParentSpanId);
            AppendField(sb, "clocktick", Clocktick.ToString(CultureInfo.InvariantCulture), isRaw: true);
            AppendField(sb, "global_round", GlobalRound.ToString(CultureInfo.InvariantCulture), isRaw: true);
            AppendField(sb, "unit_turn_counter", UnitTurnCounter.ToString(CultureInfo.InvariantCulture), isRaw: true);
            AppendField(sb, "phase", Phase);
            AppendField(sb, "order_in_phase", OrderInPhase.ToString(CultureInfo.InvariantCulture), isRaw: true);
            AppendField(sb, "category", Category.ToString());
            AppendField(sb, "severity", Severity.ToString());
            AppendField(sb, "context", Context.ToString());
            AppendField(sb, "event_type", EventType);
            AppendField(sb, "outcome", Outcome.ToString());
            AppendField(sb, "actor_unit_id", ActorUnitId);
            AppendField(sb, "team_id", TeamId.ToString(CultureInfo.InvariantCulture), isRaw: true);
            AppendField(sb, "skill_id", SkillId);
            AppendField(sb, "condition_id", ConditionId);
            AppendField(sb, "item_id", ItemId);
            AppendField(sb, "position", Position);
            AppendField(sb, "class_name", ClassName);
            AppendField(sb, "method_name", MethodName);
            AppendField(sb, "equation_ids", EquationIds);
            AppendField(sb, "normative_coordinates", NormativeCoordinates);
            AppendField(sb, "raw_value", RawValue.ToString("F4", CultureInfo.InvariantCulture), isRaw: true);
            AppendField(sb, "rounding_mode", RoundingMode);
            AppendField(sb, "final_value", FinalValue.ToString("F4", CultureInfo.InvariantCulture), isRaw: true);
            AppendField(sb, "reason", Reason);

            // Targets list
            sb.Append(",\"targets\":[");
            for (int i = 0; i < TargetUnitIds.Count; i++)
            {
                if (i > 0) sb.Append(",");
                sb.Append("\"").Append(EscapeJson(TargetUnitIds[i])).Append("\"");
            }
            sb.Append("]");

            // Parameters
            sb.Append(",\"parameters\":{");
            int pCount = 0;
            foreach (var kvp in Parameters)
            {
                if (pCount++ > 0) sb.Append(",");
                sb.Append("\"").Append(EscapeJson(kvp.Key)).Append("\":\"").Append(EscapeJson(kvp.Value)).Append("\"");
            }
            sb.Append("}");

            // Deltas
            sb.Append(",\"deltas\":[");
            for (int i = 0; i < StateDeltas.Count; i++)
            {
                if (i > 0) sb.Append(",");
                var d = StateDeltas[i];
                sb.Append("{")
                  .Append("\"unit\":\"").Append(EscapeJson(d.TargetUnitId)).Append("\",")
                  .Append("\"attr\":\"").Append(EscapeJson(d.AttributeName)).Append("\",")
                  .Append("\"before\":").Append(d.BeforeValue.ToString("F4", CultureInfo.InvariantCulture)).Append(",")
                  .Append("\"after\":").Append(d.AfterValue.ToString("F4", CultureInfo.InvariantCulture)).Append(",")
                  .Append("\"delta\":").Append(d.DeltaValue.ToString("F4", CultureInfo.InvariantCulture)).Append(",")
                  .Append("\"reason\":\"").Append(EscapeJson(d.Reason)).Append("\"")
                  .Append("}");
            }
            sb.Append("]");

            sb.Append("}");
            return sb.ToString();
        }

        private static void AppendField(StringBuilder sb, string key, string val, bool first = false, bool isRaw = false)
        {
            if (!first) sb.Append(",");
            sb.Append("\"").Append(key).Append("\":");
            if (val == null)
            {
                sb.Append("null");
            }
            else if (isRaw)
            {
                sb.Append(val);
            }
            else
            {
                sb.Append("\"").Append(EscapeJson(val)).Append("\"");
            }
        }

        public static string EscapeJson(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            return s.Replace("\\", "\\\\")
                    .Replace("\"", "\\\"")
                    .Replace("\r", "\\r")
                    .Replace("\n", "\\n")
                    .Replace("\t", "\\t");
        }
    }

    public interface IBattleTraceSink
    {
        void Emit(BattleTraceEvent traceEvent);
        void Flush();
        void Close();
    }
}
