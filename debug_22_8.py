import subprocess

res = subprocess.run(["cmd", "/c", "compile_standalone_engine.bat"], cwd=r"c:\Users\theho\OneDrive\Desktop\fft_unity", capture_output=True, text=True)
for line in res.stdout.splitlines():
    if "22.8" in line or "FAIL" in line or "FALHOU" in line:
        print(line)
