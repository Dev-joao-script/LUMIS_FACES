# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update StreamWriter constructor calls to use CreateSharedWriter
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "events.jsonl"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "events.jsonl"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "battle.log.txt"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "battle.log.txt"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "commands.jsonl"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "commands.jsonl"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "method_calls.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "method_calls.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "formula_trace.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "formula_trace.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "modifier_trace.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "modifier_trace.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "rng_trace.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "rng_trace.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "state_deltas.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "state_deltas.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "clockticks.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "clockticks.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "unit_clockticks.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "unit_clockticks.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "turns.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "turns.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "aions_initial_distribution.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "aions_initial_distribution.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "aions_tick_absorption.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "aions_tick_absorption.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "aions_ledger.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "aions_ledger.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "conjuration_commitments.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "conjuration_commitments.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "condition_events.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "condition_events.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "skill_quotes.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "skill_quotes.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "passive_evaluations.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "passive_evaluations.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "passive_trigger_queue.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "passive_trigger_queue.csv"))')
text = text.replace('new StreamWriter(Path.Combine(m_outputDirectory, "ui_state_transitions.csv"), false, Encoding.UTF8)', 'CreateSharedWriter(Path.Combine(m_outputDirectory, "ui_state_transitions.csv"))')

# 2. Add CreateSharedWriter helper if missing
helper = '''
        private static StreamWriter CreateSharedWriter(string path)
        {
            var stream = new FileStream(path, FileMode.Create, FileAccess.Write, FileShare.ReadWrite);
            return new StreamWriter(stream, Encoding.UTF8);
        }
'''
if 'private static StreamWriter CreateSharedWriter' not in text:
    pos = text.find('private void GenerateDerivativeFiles()')
    if pos != -1:
        text = text[:pos] + helper + "\n" + text[pos:]

# 3. Update WriteManifestFile to use FileShare.ReadWrite when hashing
old_hash_loop = '''                    if (File.Exists(fullPath))
                    {
                        byte[] bytes = File.ReadAllBytes(fullPath);
                        byte[] hash = sha.ComputeHash(bytes);
                        string hex = BitConverter.ToString(hash).Replace("-", "").ToLowerInvariant();
                        fileHashes[fName] = hex;
                        fileSizes[fName] = bytes.Length;
                    }'''

new_hash_loop = '''                    if (File.Exists(fullPath))
                    {
                        using (var fs = new FileStream(fullPath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                        {
                            byte[] hash = sha.ComputeHash(fs);
                            string hex = BitConverter.ToString(hash).Replace("-", "").ToLowerInvariant();
                            fileHashes[fName] = hex;
                            fileSizes[fName] = fs.Length;
                        }
                    }'''

text = text.replace(old_hash_loop, new_hash_loop)

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Applied CreateSharedWriter and safe hashing to BattleLogWriter.cs!")
