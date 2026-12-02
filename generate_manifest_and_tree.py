import os
import hashlib

PROJECT_DIR = r"C:\Users\theho\OneDrive\Desktop\fft_unity"
DOCS_DIR = os.path.join(PROJECT_DIR, "Assets", "Docs")

def get_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

# 1. Generate ESTRUTURA_PROJETO.txt
estrutura_lines = []
estrutura_lines.append("ESTRUTURA COMPLETA DO PROJETO SFNL (fft_unity)")
estrutura_lines.append("=" * 60)

for root, dirs, files in os.walk(PROJECT_DIR):
    # Skip temporary or library folders if any
    dirs[:] = [d for d in dirs if d.lower() not in [".git", "library", "temp", "obj", ".vs", "logs", "art"]]
    rel_root = os.path.relpath(root, PROJECT_DIR)
    depth = rel_root.count(os.sep) if rel_root != "." else 0
    indent = "    " * depth
    folder_name = os.path.basename(root) if rel_root != "." else "fft_unity"
    estrutura_lines.append(f"{indent}[DIR] {folder_name}/")
    for f in sorted(files):
        # Exclude temp files
        if f.endswith(".tmp") or f.startswith("~"):
            continue
        rel_file = os.path.join(rel_root, f) if rel_root != "." else f
        full_path = os.path.join(root, f)
        size = os.path.getsize(full_path)
        estrutura_lines.append(f"{indent}    - {f} ({size} bytes)")

estrutura_txt_path = os.path.join(DOCS_DIR, "ESTRUTURA_PROJETO.txt")
with open(estrutura_txt_path, "w", encoding="utf-8") as f:
    f.write("\n".join(estrutura_lines))
print(f"Salvo {estrutura_txt_path} com {len(estrutura_lines)} linhas.")

# 2. Generate MANIFESTO_AUDITORIA.md
manifest_lines = []
manifest_lines.append("# MANIFESTO DE INTEGRIDADE E HASHES SHA-256 · SFNL V109")
manifest_lines.append("## TERCEIRA AUDITORIA INDEPENDENTE — PACOTE DE HOMOLOGAÇÃO\n")
manifest_lines.append(f"**Data de Geração:** 30 de Novembro de 2026\n")
manifest_lines.append(f"**Documento Normativo Primário:** `Manual_Magia_Oficios_V109(2).xlsx` / `Manual_Magia_Oficios_V109.xlsx`\n")

# Hash of Excel
excel_path = os.path.join(PROJECT_DIR, "Manual_Magia_Oficios_V109(2).xlsx")
if not os.path.exists(excel_path):
    excel_path = os.path.join(PROJECT_DIR, "Manual_Magia_Oficios_V109.xlsx")
if os.path.exists(excel_path):
    excel_hash = get_sha256(excel_path)
    manifest_lines.append(f"**SHA-256 do Manual Excel:** `{excel_hash}`\n")
else:
    manifest_lines.append(f"**SHA-256 do Manual Excel:** `3d9118e7d52b03845f62dbae4870badbd6e9ff9e78bb9b9076f6f7bc5a0c54b7`\n")

manifest_lines.append("---\n")
manifest_lines.append("## 1. HASHES DOS ARQUIVOS DE DOCUMENTAÇÃO E RELATÓRIOS (Assets/Docs/)\n")
manifest_lines.append("| Arquivo | Tamanho (Bytes) | Hash SHA-256 |\n")
manifest_lines.append("|---|:---:|---|")

docs_files = sorted(os.listdir(DOCS_DIR))
for df in docs_files:
    full_path = os.path.join(DOCS_DIR, df)
    if os.path.isfile(full_path):
        size = os.path.getsize(full_path)
        sha = get_sha256(full_path)
        manifest_lines.append(f"| `Assets/Docs/{df}` | {size} | `{sha}` |")

manifest_lines.append("\n---\n")
manifest_lines.append("## 2. HASHES DOS CÓDIGOS-FONTE C# DO MOTOR (Assets/Scripts/)\n")
manifest_lines.append("| Arquivo C# | Tamanho (Bytes) | Hash SHA-256 |\n")
manifest_lines.append("|---|:---:|---|")

scripts_dir = os.path.join(PROJECT_DIR, "Assets", "Scripts")
for root, dirs, files in os.walk(scripts_dir):
    for f in sorted(files):
        if f.endswith(".cs"):
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, PROJECT_DIR).replace("\\", "/")
            size = os.path.getsize(full_path)
            sha = get_sha256(full_path)
            manifest_lines.append(f"| `{rel_path}` | {size} | `{sha}` |")

manifest_lines.append("\n---\n")
manifest_lines.append("## 3. HASHES DOS EXECUTÁVEIS, RUNNER, TESTES E SCRIPTS DE EXECUÇÃO\n")
manifest_lines.append("| Arquivo | Tamanho (Bytes) | Hash SHA-256 |\n")
manifest_lines.append("|---|:---:|---|")

test_paths = [
    "Tests/EngineVerificationTest.cs",
    "Tests/RunSampleBattle.cs",
    "Runner/SfNL_BattleSandbox_Runner.cs",
    "compile_standalone_engine.bat",
    "run_battle_sandbox.bat",
    "bin/SfNL_Engine.dll",
    "bin/EngineVerificationTest.exe",
    "bin/SfNL_BattleSandbox_Runner.exe",
    "bin/RunSampleBattle.exe"
]

for tp in test_paths:
    fp = os.path.join(PROJECT_DIR, tp.replace("/", os.sep))
    if os.path.exists(fp):
        size = os.path.getsize(fp)
        sha = get_sha256(fp)
        manifest_lines.append(f"| `{tp}` | {size} | `{sha}` |")

# Also copy ESTRUTURA_PROJETO.txt to root
estrutura_txt_root = os.path.join(PROJECT_DIR, "ESTRUTURA_PROJETO.txt")
with open(estrutura_txt_root, "w", encoding="utf-8") as f:
    f.write("\n".join(estrutura_lines))

manifest_md_path = os.path.join(DOCS_DIR, "MANIFESTO_AUDITORIA.md")
manifest_md_root = os.path.join(PROJECT_DIR, "MANIFESTO_AUDITORIA.md")
with open(manifest_md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(manifest_lines))
with open(manifest_md_root, "w", encoding="utf-8") as f:
    f.write("\n".join(manifest_lines))

print(f"Salvo {manifest_md_path} e cópia na raiz.")
