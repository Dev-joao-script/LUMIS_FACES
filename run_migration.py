import os

UNITY_DIR = r"c:\Users\theho\OneDrive\Desktop\fft_unity"
SCRIPTS_DIR = os.path.join(UNITY_DIR, "Assets", "Scripts")

def write_script(rel_path, content):
    full_path = os.path.join(SCRIPTS_DIR, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Generated: {rel_path} ({len(content)} chars)")

print("=== STARTING C# FULL ENGINE MIGRATION ===")
