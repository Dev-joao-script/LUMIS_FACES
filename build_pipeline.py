import os
import sys
import argparse
import subprocess

UNITY_PROJECT_DIR = os.path.abspath(os.path.dirname(__file__))

UNITY_SEARCH_PATHS = [
    r"C:\Program Files\Unity\Hub\Editor\2022.3.20f1\Editor\Unity.exe",
    r"C:\Program Files\Unity\Editor\Unity.exe",
    r"C:\Program Files\Unity Hub\Editor\2022.3.20f1\Editor\Unity.exe",
    r"D:\Unity\2022.3.20f1\Editor\Unity.exe",
    r"C:\Program Files\Unity\Hub\Editor\*\Editor\Unity.exe"
]

def find_unity():
    import glob
    for p in UNITY_SEARCH_PATHS:
        matches = glob.glob(p)
        if matches:
            return matches[0]
    return None

def build_with_unity(unity_exe, method_name, log_file):
    print(f"[BuildPipeline] Usando Unity: {unity_exe}")
    print(f"[BuildPipeline] Executando Método: {method_name}")
    print(f"[BuildPipeline] Projeto: {UNITY_PROJECT_DIR}")
    cmd = [
        unity_exe,
        "-batchmode",
        "-quit",
        "-projectPath", UNITY_PROJECT_DIR,
        "-executeMethod", method_name,
        "-logFile", os.path.join(UNITY_PROJECT_DIR, log_file)
    ]
    ret = subprocess.run(cmd)
    if ret.returncode == 0:
        print(f"[BuildPipeline] Build concluído com SUCESSO! Log salvo em: {log_file}")
    else:
        print(f"[BuildPipeline] Build falhou com código {ret.returncode}. Verifique {log_file}")
    return ret.returncode

def build_standalone_dll():
    print("[BuildPipeline] Compilando SfNL_Engine.dll via compilador .NET C#...")
    csc_path = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    bin_dir = os.path.join(UNITY_PROJECT_DIR, "bin")
    os.makedirs(bin_dir, exist_ok=True)
    dll_path = os.path.join(bin_dir, "SfNL_Engine.dll")
    
    cmd = [
        csc_path,
        "/target:library",
        f"/out:{dll_path}",
        f"/recurse:{os.path.join(UNITY_PROJECT_DIR, 'Assets', 'Scripts', '*.cs')}"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print(f"[BuildPipeline] DLL gerada com SUCESSO: {dll_path} ({os.path.getsize(dll_path)} bytes)")
    else:
        print(f"[BuildPipeline] Erro de compilação:\n{res.stdout}\n{res.stderr}")
    return res.returncode

def main():
    parser = argparse.ArgumentParser(description="Sangue de Fera, Nome de Lenda (SfNL) Multiplatform Build System")
    parser.add_argument("--target", choices=["windows", "android", "all", "standalone"], default="all",
                        help="Alvo de compilação: windows (EXE), android (APK), all (ambos) ou standalone (DLL C#)")
    parser.add_argument("--unity-path", default=None, help="Caminho explícito para Unity.exe")
    args = parser.parse_args()

    if args.target == "standalone":
        sys.exit(build_standalone_dll())

    unity_exe = args.unity_path or find_unity()
    if not unity_exe or not os.path.exists(unity_exe):
        print("[BuildPipeline] Unity.exe não encontrado nos caminhos padrão.")
        print("[BuildPipeline] Executando fallback: Compilação de verificação standalone do motor...")
        code = build_standalone_dll()
        print("\nPara gerar o executável Windows (.exe) ou o pacote mobile Android (.apk), passe o caminho do Unity:")
        print("python build_pipeline.py --target windows --unity-path \"<CAMINHO_PARA_UNITY.EXE>\"")
        print("python build_pipeline.py --target android --unity-path \"<CAMINHO_PARA_UNITY.EXE>\"")
        sys.exit(code)

    if args.target == "windows":
        code = build_with_unity(unity_exe, "SfNL.Editor.CrossPlatformBuildPipeline.BuildWindowsCLI", "build_windows.log")
    elif args.target == "android":
        code = build_with_unity(unity_exe, "SfNL.Editor.CrossPlatformBuildPipeline.BuildAndroidCLI", "build_android.log")
    elif args.target == "all":
        code_win = build_with_unity(unity_exe, "SfNL.Editor.CrossPlatformBuildPipeline.BuildWindowsCLI", "build_windows.log")
        code_apk = build_with_unity(unity_exe, "SfNL.Editor.CrossPlatformBuildPipeline.BuildAndroidCLI", "build_android.log")
        code = code_win if code_win != 0 else code_apk

    sys.exit(code)

if __name__ == "__main__":
    main()
