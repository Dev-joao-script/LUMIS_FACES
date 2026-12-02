import io
import re

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Substituir o trecho do MessageBox com newlines literais por \n escapado
pattern = r'MessageBox\.Show\("Relat[^\n]*\n\nArquivo:\n" \+ fullPath,'
replacement = r'MessageBox.Show("Relatorio de Batalha exportado com sucesso!\\n\\nArquivo:\\n" + fullPath,'

text = re.sub(pattern, replacement, text)

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Newline em constante corrigido com sucesso!")
