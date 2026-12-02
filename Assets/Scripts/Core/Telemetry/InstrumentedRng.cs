// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// RNG Centralizado e Instrumentado com Suporte a Fixtures Controladas
// ============================================================================

namespace SfNL.Core.Telemetry
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;

    public class InstrumentedRng
    {
        private readonly int m_initialSeed;
        private System.Random m_random;
        private long m_rollIndex = 0;
        private readonly Queue<int> m_forcedIntQueue;
        private readonly Queue<double> m_forcedDoubleQueue;
        private IBattleTraceSink m_traceSink;

        public int InitialSeed { get { return m_initialSeed; } }
        public long RollIndex { get { return m_rollIndex; } }

        public InstrumentedRng(int seed, IBattleTraceSink sink = null)
        {
            m_initialSeed = seed;
            m_random = new System.Random(seed);
            m_forcedIntQueue = new Queue<int>();
            m_forcedDoubleQueue = new Queue<double>();
            m_traceSink = sink;
        }

        public void SetSink(IBattleTraceSink sink)
        {
            m_traceSink = sink;
        }

        public void ForceNextInt(int value)
        {
            m_forcedIntQueue.Enqueue(value);
        }

        public void ForceNextDouble(double value)
        {
            m_forcedDoubleQueue.Enqueue(value);
        }

        public int Next(int minInclusive, int maxExclusive, string purpose = "GENERIC", string actorUnitId = null, int clocktick = 0)
        {
            m_rollIndex++;
            int result;
            bool isForced = false;

            if (m_forcedIntQueue.Count > 0)
            {
                result = m_forcedIntQueue.Dequeue();
                isForced = true;
            }
            else
            {
                result = m_random.Next(minInclusive, maxExclusive);
            }

            if (m_traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.RNG,
                    EventType = "RNG_ROLL_INT",
                    Clocktick = clocktick,
                    ActorUnitId = actorUnitId,
                    RawValue = result,
                    Outcome = isForced ? TraceOutcome.ACCEPTED : TraceOutcome.SUCCESS,
                    Reason = isForced ? "FORCED_DEBUG_ROLL" : "NATURAL_RNG"
                };
                ev.Parameters["purpose"] = purpose;
                ev.Parameters["min"] = minInclusive.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["max"] = maxExclusive.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["roll"] = result.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["roll_index"] = m_rollIndex.ToString(CultureInfo.InvariantCulture);
                m_traceSink.Emit(ev);
            }

            return result;
        }

        public double NextDouble(string purpose = "GENERIC", string actorUnitId = null, int clocktick = 0)
        {
            m_rollIndex++;
            double result;
            bool isForced = false;

            if (m_forcedDoubleQueue.Count > 0)
            {
                result = m_forcedDoubleQueue.Dequeue();
                isForced = true;
            }
            else
            {
                result = m_random.NextDouble();
            }

            if (m_traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.RNG,
                    EventType = "RNG_ROLL_DOUBLE",
                    Clocktick = clocktick,
                    ActorUnitId = actorUnitId,
                    RawValue = result,
                    Outcome = isForced ? TraceOutcome.ACCEPTED : TraceOutcome.SUCCESS,
                    Reason = isForced ? "FORCED_DEBUG_ROLL" : "NATURAL_RNG"
                };
                ev.Parameters["purpose"] = purpose;
                ev.Parameters["min"] = "0.0";
                ev.Parameters["max"] = "1.0";
                ev.Parameters["roll"] = result.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["roll_index"] = m_rollIndex.ToString(CultureInfo.InvariantCulture);
                m_traceSink.Emit(ev);
            }

            return result;
        }
    }
}
