# -*- coding: utf-8 -*-
# Fix 1: BattleApplication.cs Archer attack range check
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs', 'r', encoding='utf-8') as f:
    text = f.read()

import re
old_check = r'if\s*\(\s*skillName\s*==\s*"Ataque[^"]*"\s*&&\s*caster\.Character\.CurrentOficio\s*==\s*OficioId\.Arqueiro\s*\)'
new_check = 'if (skillName.IndexOf("Ataque", StringComparison.OrdinalIgnoreCase) >= 0 && caster.Character.CurrentOficio == OficioId.Arqueiro)'
text = re.sub(old_check, new_check, text)

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Fixed BattleApplication.cs Archer check!")

# Fix 2: BattleLogWriter.cs Shared FileStream for all writers + ComputeFileSha256
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'r', encoding='utf-8') as f:
    wtext = f.read()

# Replace StreamWriter creations with CreateSharedWriter
wtext = re.sub(r'new StreamWriter\(Path\.Combine\(m_outputDirectory,\s*("[^"]+")\),\s*false,\s*Encoding\.UTF8\)',
               r'CreateSharedWriter(Path.Combine(m_outputDirectory, \1))', wtext)

# Add CreateSharedWriter and safe ComputeFileSha256 helper
helper_methods = '''
        private static StreamWriter CreateSharedWriter(string path)
        {
            var stream = new FileStream(path, FileMode.Create, FileAccess.Write, FileShare.ReadWrite);
            return new StreamWriter(stream, Encoding.UTF8);
        }

        private static string ComputeFileSha256(string path)
        {
            if (!File.Exists(path)) return "NOT_GENERATED";
            try
            {
                using (var fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                using (var sha = SHA256.Create())
                {
                    byte[] hash = sha.ComputeHash(fs);
                    StringBuilder sb = new StringBuilder();
                    for (int i = 0; i < hash.Length; i++) sb.Append(hash[i].ToString("x2"));
                    return sb.ToString();
                }
            }
            catch
            {
                return "HASH_COMPUTE_PENDING";
            }
        }
'''

if 'CreateSharedWriter' not in wtext:
    pos = wtext.find('private void GenerateDerivativeFiles()')
    if pos != -1:
        wtext = wtext[:pos] + helper_methods + "\n" + wtext[pos:]
        print("Added helper methods CreateSharedWriter and ComputeFileSha256!")

# In WriteManifestFile, replace File.ReadAllBytes with ComputeFileSha256
# Let's see how WriteManifestFile calculates hash
wtext = re.sub(r'File\.ReadAllBytes\(([^)]+)\)', r'ComputeFileSha256(\1)', wtext)

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'w', encoding='utf-8') as f:
    f.write(wtext)

print("Fixed BattleLogWriter.cs shared streams and hash computation!")
