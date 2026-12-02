import json

mech_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\v109_mechanics_extracted.json'
with open(mech_path, 'r', encoding='utf-8') as f:
    d = json.load(f)

print("Keys in v109_mechanics_extracted.json:")
for k in d.keys():
    print(f" - {repr(k)}: {len(d[k]) if isinstance(d[k], list) else type(d[k])}")
