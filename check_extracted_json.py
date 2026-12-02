import json

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\v109_catalogs_extracted.json'
with open(path, 'r', encoding='utf-8') as f:
    data = json.load(f)

for k, v in data.items():
    if isinstance(v, list):
        print(f"Key: {k}, Count: {len(v)}")
    else:
        print(f"Key: {k}, Type: {type(v)}")
