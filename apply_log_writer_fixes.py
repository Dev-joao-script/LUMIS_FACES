import os

path = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add m_sideCsvSeqCounter and NextCsvSeqId()
if 'm_sideCsvSeqCounter' not in content:
    target = '        public long NextSeqId()\n        {\n            return System.Threading.Interlocked.Increment(ref m_seqCounter);\n        }'
    replacement = '''        public long NextSeqId()
        {
            return System.Threading.Interlocked.Increment(ref m_seqCounter);
        }

        private long m_sideCsvSeqCounter = 0;
        public long NextCsvSeqId()
        {
            return System.Threading.Interlocked.Increment(ref m_sideCsvSeqCounter);
        }'''
    content = content.replace(target, replacement)

# 2. Replace NextSeqId() with NextCsvSeqId() in side CSV writers
content = content.replace('NextSeqId(), clocktick, unitId,\n                    speed.ToString', 'NextCsvSeqId(), clocktick, unitId,\n                    speed.ToString')
content = content.replace('NextSeqId(), clocktick, turnNumber, unitId,', 'NextCsvSeqId(), clocktick, turnNumber, unitId,')
content = content.replace('NextSeqId(), unitId, physiology, rawA,', 'NextCsvSeqId(), unitId, physiology, rawA,')
content = content.replace('NextSeqId(), clocktick, order, unitId, bankBefore,', 'NextCsvSeqId(), clocktick, order, unitId, bankBefore,')
content = content.replace('NextSeqId(), clocktick, castId, casterId,', 'NextCsvSeqId(), clocktick, castId, casterId,')
content = content.replace('NextSeqId(), clocktick, unitId, condId,', 'NextCsvSeqId(), clocktick, unitId, condId,')
content = content.replace('NextSeqId(), clocktick, quoteId, unitId,', 'NextCsvSeqId(), clocktick, quoteId, unitId,')
content = content.replace('NextSeqId(), clocktick, evalId, parentEventId', 'NextCsvSeqId(), clocktick, evalId, parentEventId')
content = content.replace('NextSeqId(), clocktick, queueId, parentEventId', 'NextCsvSeqId(), clocktick, queueId, parentEventId')
content = content.replace('NextSeqId(), clocktick, prevState, newState,', 'NextCsvSeqId(), clocktick, prevState, newState,')

# 3. Guard EnsureLogHeaderWritten until UnitsPosRateio is populated
old_guard = '        public void EnsureLogHeaderWritten()\n        {\n            if (m_headerWritten) return;\n            m_headerWritten = true;'
new_guard = '        public void EnsureLogHeaderWritten()\n        {\n            if (m_headerWritten) return;\n            if (m_headerData == null || m_headerData.UnitsPosRateio == null || m_headerData.UnitsPosRateio.Count == 0) return;\n            m_headerWritten = true;'
content = content.replace(old_guard, new_guard)

# 4. Safe writer closing and disposal protection
old_close = '''                if (m_eventsJsonlWriter != null) m_eventsJsonlWriter.Close();
                if (m_humanLogWriter != null) m_humanLogWriter.Close();
                if (m_commandsJsonlWriter != null) m_commandsJsonlWriter.Close();
                if (m_methodCallsCsvWriter != null) m_methodCallsCsvWriter.Close();
                if (m_formulaCsvWriter != null) m_formulaCsvWriter.Close();
                if (m_modifierCsvWriter != null) m_modifierCsvWriter.Close();
                if (m_rngCsvWriter != null) m_rngCsvWriter.Close();
                if (m_stateDeltaCsvWriter != null) m_stateDeltaCsvWriter.Close();
                if (m_clocktickCsvWriter != null) m_clocktickCsvWriter.Close();
                if (m_unitClocktickCsvWriter != null) m_unitClocktickCsvWriter.Close();
                if (m_turnsCsvWriter != null) m_turnsCsvWriter.Close();
                if (m_aionsInitialDistCsvWriter != null) m_aionsInitialDistCsvWriter.Close();
                if (m_aionsTickAbsCsvWriter != null) m_aionsTickAbsCsvWriter.Close();
                if (m_aionsLedgerCsvWriter != null) m_aionsLedgerCsvWriter.Close();
                if (m_conjurationCsvWriter != null) m_conjurationCsvWriter.Close();
                if (m_conditionCsvWriter != null) m_conditionCsvWriter.Close();
                if (m_skillQuotesCsvWriter != null) m_skillQuotesCsvWriter.Close();
                if (m_passiveEvaluationsCsvWriter != null) m_passiveEvaluationsCsvWriter.Close();
                if (m_passiveQueueCsvWriter != null) m_passiveQueueCsvWriter.Close();
                if (m_uiStateTransitionsCsvWriter != null) m_uiStateTransitionsCsvWriter.Close();'''

new_close = '''                if (m_eventsJsonlWriter != null) { try { m_eventsJsonlWriter.Close(); } catch {} m_eventsJsonlWriter = null; }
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
                if (m_uiStateTransitionsCsvWriter != null) { try { m_uiStateTransitionsCsvWriter.Close(); } catch {} m_uiStateTransitionsCsvWriter = null; }'''
content = content.replace(old_close, new_close)

# 5. Call BattleTraceVerifier.ExportViolations in WriteAuditSummaryFiles
old_export_call = '            File.WriteAllText(summaryMdPath, smd.ToString(), Encoding.UTF8);\n        }'
new_export_call = '''            File.WriteAllText(summaryMdPath, smd.ToString(), Encoding.UTF8);
            BattleTraceVerifier.ExportViolations(report, m_outputDirectory);
        }'''
content = content.replace(old_export_call, new_export_call)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Successfully updated BattleLogWriter.cs!')
