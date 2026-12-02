with open(r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix the broken literal in line 881-882
bad1 = 'smd.AppendLine(string.Format("**Diretório de Logs:** `{0}`  \n", m_outputDirectory));'
# let's see how it appears in text
import re
text = re.sub(r'smd\.AppendLine\(string\.Format\("\*\*Diretório de Logs:\*\* `\{0\}`\s*\n\s*", m_outputDirectory\)\);',
              r'smd.AppendLine(string.Format("**Diretório de Logs:** `{0}`", m_outputDirectory));', text)

text = re.sub(r'smd\.AppendLine\("\s*\n## 2\. Resultado',
              r'smd.AppendLine("");\n            smd.AppendLine("## 2. Resultado', text)

# Fix EscapeCsv
old_escape = '''        private static string EscapeCsv(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            if (s.Contains(";") || s.Contains(""") || s.Contains("\\n") || s.Contains("\\r"))
            {
                return "\\"" + s.Replace("\\"", "\\"\\"") + "\\"";
            }
            return s;
        }'''

new_escape = '''        private static string EscapeCsv(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            if (s.Contains(";") || s.Contains("\\\"") || s.Contains("\\n") || s.Contains("\\r"))
            {
                return "\\\"" + s.Replace("\\\"", "\\\"\\\"") + "\\\"";
            }
            return s;
        }'''

if old_escape in text:
    text = text.replace(old_escape, new_escape)
else:
    # use regex
    text = re.sub(r'private static string EscapeCsv.*?return s;\s*\}', new_escape.strip(), text, flags=re.DOTALL)

with open(r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Telemetry\BattleLogWriter.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print('fix_escape.py executed successfully!')
