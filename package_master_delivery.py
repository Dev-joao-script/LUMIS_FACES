# -*- coding: utf-8 -*-
import os, zipfile

base_dir = r"C:\Users\theho\OneDrive\Desktop\fft_unity"
desktop_dir = r"C:\Users\theho\OneDrive\Desktop"
zip_path = os.path.join(desktop_dir, "SfNL_AUDITORIA_CODIGO_V110.zip")

print(f"Empacotando {zip_path}...")

# Arquivos e pastas a incluir no pacote mestre
include_dirs = [
    (os.path.join(base_dir, "Assets", "Scripts"), "Assets/Scripts"),
    (os.path.join(base_dir, "Assets", "Docs"), "Assets/Docs"),
    (os.path.join(base_dir, "Runner"), "Runner"),
    (os.path.join(base_dir, "Tests"), "Tests"),
    (os.path.join(base_dir, "bin"), "bin"),
    (os.path.join(desktop_dir, "Fluxogramas_SfNL_V110"), "Fluxogramas_SfNL_V110")
]

include_files = [
    (os.path.join(base_dir, "compile_standalone_engine.bat"), "compile_standalone_engine.bat"),
    (os.path.join(desktop_dir, "Fluxogramas_SfNL_V110.zip"), "Fluxogramas_SfNL_V110.zip")
]

# Adicionar planilha se existir
for possible_excel in ["Manual_Magia_Oficios_V110.xlsx", "Manual_Magia_Oficios_V109(3).xlsx", "Manual_Magia_Oficios_V109(2).xlsx"]:
    p = os.path.join(base_dir, possible_excel)
    if os.path.exists(p):
        include_files.append((p, possible_excel))
    p_desk = os.path.join(desktop_dir, possible_excel)
    if os.path.exists(p_desk):
        include_files.append((p_desk, possible_excel))

with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for src_dir, arc_dir in include_dirs:
        if os.path.exists(src_dir):
            for root, dirs, files in os.walk(src_dir):
                for f in files:
                    full_p = os.path.join(root, f)
                    rel_p = os.path.relpath(full_p, src_dir)
                    arc_p = os.path.join(arc_dir, rel_p).replace("\\", "/")
                    zf.write(full_p, arc_p)
    
    for src_file, arc_file in include_files:
        if os.path.exists(src_file):
            zf.write(src_file, arc_file)

file_size = os.path.getsize(zip_path)
print(f"[OK] Pacote Mestre gerado com sucesso: {zip_path}")
print(f"Tamanho total: {file_size / (1024*1024):.2f} MB ({file_size} bytes)")
