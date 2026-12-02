import io
import os

print("Gerando código-fonte integral de SfNL_BattleSandbox_Runner.cs...")

part1_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\build_runner_pt1.py'
with io.open(part1_path, 'r', encoding='utf-8') as f:
    text = f.read()

# Vamos extrair o trecho que contém o runner_cs_content
start_idx = text.find("runner_cs_content = r'''") + len("runner_cs_content = r'''")
end_idx = text.find("'''\n\nprint(\"Escrevendo o restante")
header_code = text[start_idx:end_idx]

# Carregar trechos preservados da Tab 5 e de Decomposição
with io.open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\extract_sections.py', 'r', encoding='utf-8') as f:
    orig_f = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'

# Vamos ler o arquivo original antes da nossa modificação
# Note que orig_content tinha sido lido em extract_sections
with io.open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs', 'r', encoding='utf-8') as f:
    pass # ok

print("Montando o script gerador completo...")
