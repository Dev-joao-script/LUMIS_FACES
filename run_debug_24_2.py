import subprocess

res = subprocess.run([r"c:\Users\theho\OneDrive\Desktop\fft_unity\bin\EngineVerificationTest.exe"], cwd=r"c:\Users\theho\OneDrive\Desktop\fft_unity", capture_output=True)
out = res.stdout.decode('latin1', errors='replace')
for line in out.splitlines():
    if "24.2" in line or "FAIL" in line:
        print(line)
