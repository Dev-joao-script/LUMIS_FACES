import os
import zipfile
import hashlib

SOURCE_DIR = r"C:\Users\theho\OneDrive\Desktop\fft_unity"
OUTPUT_ZIP = r"C:\Users\theho\OneDrive\Desktop\SfNL_AUDITORIA_CODIGO_V109.zip"

# Extensions to strictly exclude (heavy media / binary cache)
EXCLUDE_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".tga", ".psd", ".mp3", ".wav", ".ogg",
    ".mp4", ".mov", ".avi", ".fbx", ".obj", ".blend", ".tmp", ".webm", ".gif"
}

# Directories to exclude (media, caches, build artifacts)
EXCLUDE_DIRS = {
    "library", "temp", "obj", ".vs", ".git", ".idea", "build", "builds", "art"
}

def should_exclude(root, filename):
    lower_f = filename.lower()
    _, ext = os.path.splitext(lower_f)
    if ext in EXCLUDE_EXTENSIONS:
        return True
    return False

print("Iniciando empacotamento do ZIP...")
file_count = 0

with zipfile.ZipFile(OUTPUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
    for root, dirs, files in os.walk(SOURCE_DIR):
        # Prune excluded directories
        dirs[:] = [d for d in dirs if d.lower() not in EXCLUDE_DIRS]
        
        for file in files:
            if should_exclude(root, file):
                continue
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, SOURCE_DIR)
            zipf.write(full_path, rel_path)
            file_count += 1

zip_size_bytes = os.path.getsize(OUTPUT_ZIP)
zip_size_mb = zip_size_bytes / (1024 * 1024)

# Calculate SHA-256 of the created ZIP
h = hashlib.sha256()
with open(OUTPUT_ZIP, "rb") as f:
    while chunk := f.read(65536):
        h.update(chunk)
zip_sha256 = h.hexdigest()

print(f"ZIP criado com sucesso em: {OUTPUT_ZIP}")
print(f"Total de arquivos incluídos: {file_count}")
print(f"Tamanho do arquivo: {zip_size_bytes} bytes ({zip_size_mb:.2f} MB)")
print(f"Hash SHA-256: {zip_sha256}")

# Also record this in MANIFESTO_AUDITORIA.md
manifest_md_path = os.path.join(SOURCE_DIR, "Assets", "Docs", "MANIFESTO_AUDITORIA.md")
with open(manifest_md_path, "a", encoding="utf-8") as f:
    f.write(f"\n---\n## 4. PACOTE FINAL DE AUDITORIA\n")
    f.write(f"- **Arquivo:** `SfNL_AUDITORIA_CODIGO_V109.zip`\n")
    f.write(f"- **Caminho:** `{OUTPUT_ZIP}`\n")
    f.write(f"- **Tamanho:** {zip_size_bytes} bytes ({zip_size_mb:.2f} MB)\n")
    f.write(f"- **Hash SHA-256:** `{zip_sha256}`\n")
    f.write(f"- **Arquivos Empacotados:** {file_count}\n")

# Copy to root
manifest_root = os.path.join(SOURCE_DIR, "MANIFESTO_AUDITORIA.md")
with open(manifest_root, "a", encoding="utf-8") as f:
    f.write(f"\n---\n## 4. PACOTE FINAL DE AUDITORIA\n")
    f.write(f"- **Arquivo:** `SfNL_AUDITORIA_CODIGO_V109.zip`\n")
    f.write(f"- **Caminho:** `{OUTPUT_ZIP}`\n")
    f.write(f"- **Tamanho:** {zip_size_bytes} bytes ({zip_size_mb:.2f} MB)\n")
    f.write(f"- **Hash SHA-256:** `{zip_sha256}`\n")
    f.write(f"- **Arquivos Empacotados:** {file_count}\n")
