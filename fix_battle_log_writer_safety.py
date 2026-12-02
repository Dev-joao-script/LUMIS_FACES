# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Add ExportSnapshot method before Close()
old_close = '''        public void Close()
        {
            lock (m_lock)
            {
                if (m_isClosed) return;
                m_isClosed = true;'''

new_close = '''        public void ExportSnapshot()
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
                m_isClosed = true;'''

text = text.replace(old_close, new_close)

# 2. Add safety guards in each Write method
methods_to_guard = [
    ('public void WriteUnitClocktickSnapshot(', 'm_unitClocktickCsvWriter'),
    ('public void WriteTurnRecord(', 'm_turnsCsvWriter'),
    ('public void WriteAionsInitialDistributionRecord(', 'm_aionsInitialDistCsvWriter'),
    ('public void WriteAionsTickAbsorptionRecord(', 'm_aionsTickAbsCsvWriter'),
    ('public void WriteConjurationRecord(', 'm_conjurationCsvWriter'),
    ('public void WriteConditionRecord(', 'm_conditionCsvWriter'),
    ('public void WriteSkillQuoteRecord(', 'm_skillQuotesCsvWriter'),
    ('public void WritePassiveEvaluationRecord(', 'm_passiveEvaluationsCsvWriter'),
    ('public void WritePassiveQueueRecord(', 'm_passiveQueueCsvWriter'),
    ('public void WriteUiStateTransitionRecord(', 'm_uiStateTransitionsCsvWriter'),
]

for method_sig, writer_name in methods_to_guard:
    pos = text.find(method_sig)
    if pos != -1:
        lock_pos = text.find('lock (m_lock)', pos)
        if lock_pos != -1:
            brace_pos = text.find('{', lock_pos)
            if brace_pos != -1:
                guard = '\n                if (m_isClosed || ' + writer_name + ' == null) return;'
                # check if not already present
                snippet = text[brace_pos:brace_pos+100]
                if 'if (m_isClosed' not in snippet:
                    text = text[:brace_pos+1] + guard + text[brace_pos+1:]
                    print("Guarded " + method_sig.split('(')[0])

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Saved BattleLogWriter.cs with full safety guards!")
