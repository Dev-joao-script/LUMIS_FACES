import os, re

unity_dir = r"c:\Users\theho\OneDrive\Desktop\fft_unity"
scripts_dir = os.path.join(unity_dir, "Assets", "Scripts")
tests_dir = os.path.join(unity_dir, "Tests")

def replace_in_file(path, replacements):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    orig = content
    for pattern, repl in replacements:
        content = re.sub(pattern, repl, content)
    if content != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Updated: {os.path.relpath(path, unity_dir)}")

# 1. Update all C# files in Assets/Scripts and Tests
cs_replacements = [
    (r"\bnamespace\s+FFT\.Tactics\.", "namespace SfNL."),
    (r"\bnamespace\s+FFT\.Tactics\b", "namespace SfNL"),
    (r"\busing\s+FFT\.Tactics\.", "using SfNL."),
    (r"\busing\s+FFT\.Tactics\b", "using SfNL"),
    (r"\[MenuItem\(\"FFT Tactics/", '[MenuItem("Sangue de Fera/'),
    (r"FFT\.Tactics\.Editor\.CrossPlatformBuildPipeline", "SfNL.Editor.CrossPlatformBuildPipeline"),
    (r"\"EscamasAmarelas_FFTTactics\"", '"SangueDeFera_NomeDeLenda"'),
    (r"FFT TACTICS", "SANGUE DE FERA, NOME DE LENDA (SfNL)"),
    (r"FFT Tactics", "Sangue de Fera, Nome de Lenda (SfNL)"),
    (r"FFTTactics", "SangueDeFera_NomeDeLenda"),
]

for root, dirs, files in os.walk(scripts_dir):
    for f in files:
        if f.endswith(".cs"):
            replace_in_file(os.path.join(root, f), cs_replacements)

for root, dirs, files in os.walk(tests_dir):
    for f in files:
        if f.endswith(".cs"):
            replace_in_file(os.path.join(root, f), cs_replacements)

# 2. Update Assembly-CSharp.csproj
replace_in_file(os.path.join(unity_dir, "Assembly-CSharp.csproj"), [
    (r"<RootNamespace>FFT\.Tactics</RootNamespace>", "<RootNamespace>SfNL</RootNamespace>")
])

# 3. Rename and update .sln
old_sln = os.path.join(unity_dir, "FFT_Tactics_Engine.sln")
new_sln = os.path.join(unity_dir, "SfNL_Engine.sln")
if os.path.exists(old_sln):
    if os.path.exists(new_sln): os.remove(new_sln)
    os.rename(old_sln, new_sln)
    print("Renamed FFT_Tactics_Engine.sln -> SfNL_Engine.sln")

# 4. Update batch files
batch_replacements = [
    (r"FFT_Tactics_Engine\.dll", "SfNL_Engine.dll"),
    (r"FFT TACTICS", "SANGUE DE FERA, NOME DE LENDA (SfNL)"),
    (r"FFT Tactics", "Sangue de Fera, Nome de Lenda (SfNL)")
]
for bf in ["compile_standalone_engine.bat", "build_windows.bat", "build_android.bat", "build_all.bat"]:
    replace_in_file(os.path.join(unity_dir, bf), batch_replacements)

# 5. Update build_pipeline.py
replace_in_file(os.path.join(unity_dir, "build_pipeline.py"), [
    (r"FFT_Tactics_Engine\.dll", "SfNL_Engine.dll"),
    (r"FFT\.Tactics\.Editor\.CrossPlatformBuildPipeline", "SfNL.Editor.CrossPlatformBuildPipeline"),
    (r"FFT Tactics", "Sangue de Fera, Nome de Lenda (SfNL)")
])

print("Rebranding script completed successfully.")
