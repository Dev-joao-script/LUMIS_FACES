# Fix BattleApplication.cs and BattleLogWriter.cs
import os, re

# 1. Fix BattleApplication.cs
with open(r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs', 'r', encoding='utf-8') as f:
    app_text = f.read()

# Add Seed property
if 'public int Seed { get; private set; }' not in app_text:
    app_text = app_text.replace(
        'public string EncounterId { get; private set; }',
        'public string EncounterId { get; private set; }\n        public int Seed { get; private set; }'
    )
    app_text = app_text.replace(
        'EncounterId = string.IsNullOrEmpty(encounterId) ? "ENC_" + DateTime.UtcNow.ToString("yyyyMMdd_HHmmss") : encounterId;',
        'EncounterId = string.IsNullOrEmpty(encounterId) ? "ENC_" + DateTime.UtcNow.ToString("yyyyMMdd_HHmmss") : encounterId;\n            Seed = seed;'
    )

# Replace m_seed with Seed
app_text = app_text.replace('Seed = m_seed', 'Seed = Seed')

# Replace Morale checks
app_text = re.sub(r'Impeto = u\.Character\.Morale != null \? u\.Character\.Morale\.Impetus : 10,', 'Impeto = u.Character.Morale.Impeto,', app_text)
app_text = re.sub(r'Fe = u\.Character\.Morale != null \? u\.Character\.Morale\.Faith : 10,', 'Fe = u.Character.Morale.Fe,', app_text)
app_text = re.sub(r'Fervor = u\.Character\.Morale != null \? u\.Character\.Morale\.Fervor : 10,', 'Fervor = u.Character.Morale.Fervor,', app_text)

# Replace in QuoteSkill
app_text = app_text.replace('double impeto = u.Character.Morale != null ? u.Character.Morale.Impetus : 10.0;', 'double impeto = u.Character.Morale.Impeto;')
app_text = app_text.replace('double fe = u.Character.Morale != null ? u.Character.Morale.Faith : 10.0;', 'double fe = u.Character.Morale.Fe;')

# Replace in EvaluateSlotPassive
app_text = app_text.replace('if (owner.Character.Morale.Faith >= 15)', 'if (owner.Character.Morale.Fe >= 15)')
app_text = app_text.replace('if (owner != null && owner.Character != null && owner.Character.Morale != null)', 'if (owner != null && owner.Character != null)')

# Replace AtmosphericBankB
app_text = app_text.replace('AionsEconomy.AtmosphericBankB', 'AionsEconomy.BankINL')

# Replace snap.PreRateioNormalA in posSnapshots
app_text = app_text.replace('PreRateioNormalA = snap.PreRateioNormalA,\n                    PreRateioINL = snap.PreRateioINL,', 'PreRateioNormalA = u.Character.CurrentMP,\n                    PreRateioINL = u.Character.CurrentINL,')

with open(r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs', 'w', encoding='utf-8') as f:
    f.write(app_text)
print('Fixed BattleApplication.cs')

# 2. Fix BattleLogWriter.cs
with open(r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'r', encoding='utf-8') as f:
    writer_text = f.read()

# Fix all JSON AppendLine lines in BattleLogWriter.cs
lines = writer_text.splitlines()
fixed_lines = []
for line in lines:
    l = line
    # If line is appending to manifestSb, jsb, isb, fsb, rsb, sj
    # fix unescaped double quotes inside the string literal
    if ('manifestSb.AppendLine(' in l or 'jsb.AppendLine(' in l or 'isb.AppendLine(' in l or 'fsb.AppendLine(' in l or 'rsb.AppendLine(' in l or 'sj.AppendLine(' in l or 'manifestSb.Append(' in l or 'sj.Append(' in l or 'jsb.Append(' in l):
        # Example: manifestSb.AppendLine("  "schema_version": "1.0.9",");
        # We want: manifestSb.AppendLine("  \"schema_version\": \"1.0.9\",");
        # Let's fix lines matching: `AppendLine("  "` etc.
        m = re.match(r'^(\s*[a-zA-Z0-9_]+\.(?:AppendLine|Append)\()"(.*)"(\);|\)\s*)$', l)
        if m:
            prefix = m.group(1)
            inner = m.group(2)
            suffix = m.group(3)
            # if inner has quotes that are not escaped
            # Replace any " inside inner with \" except if it's already escaped or part of string concatenation
            # Actually, let's fix known manifest and json keys:
            # "schema_version": -> \"schema_version\":
            for key in ["schema_version", "encounter_id", "v109_normative_sha256", "code_revision", "seed",
                        "first_event_seq", "last_event_seq", "total_events", "exported_events_count",
                        "export_status", "first_clocktick", "last_clocktick", "verifier_is_valid",
                        "verifier_violations", "created_at", "files", "token", "name", "team_id",
                        "race", "physiology", "job_id", "skin_id", "level", "max_hp", "max_mp", "a_nat",
                        "pa", "ma", "speed", "move", "jump", "defense", "s_ev", "c_ev", "a_ev",
                        "slot_movement", "slot_aura", "slot_reaction", "slot_support",
                        "pre_rateio_normal_a", "pos_rateio_normal_a", "commands_count", "status",
                        "total_atmospheric_n", "bank_b_initial", "is_valid", "total_events_checked",
                        "violations_count", "violations", "seq_id", "clocktick", "rule", "details"]:
                inner = inner.replace(f'"{key}":', f'\\"{key}\\":')
                inner = inner.replace(f'"{key}"', f'\\"{key}\\"')
            inner = inner.replace('"1.0.9"', '\\"1.0.9\\"')
            inner = inner.replace('"REV3"', '\\"REV3\\"')
            inner = inner.replace('"COMPLETE"', '\\"COMPLETE\\"')
            inner = inner.replace('"INITIALIZED"', '\\"INITIALIZED\\"')
            inner = inner.replace('"FINISHED"', '\\"FINISHED\\"')
            inner = inner.replace('"{0}":', '\\"{0}\\":')
            inner = inner.replace('"sha256": "{1}"', '\\"sha256\\": \\"{1}\\"')
            inner = inner.replace('"bytes": {2}', '\\"bytes\\": {2}')
            l = prefix + '"' + inner + '"' + suffix
    fixed_lines.append(l)

writer_text = '\n'.join(fixed_lines)

with open(r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'w', encoding='utf-8') as f:
    f.write(writer_text)

print('Fixed BattleLogWriter.cs')
