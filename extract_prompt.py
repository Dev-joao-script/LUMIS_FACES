import json

full_path = r'C:\Users\theho\.gemini\antigravity\brain\11ca9e90-d64f-424b-905c-0161f459ce14\.system_generated\logs\transcript_full.jsonl'
with open(full_path, 'r', encoding='utf-8') as f:
    for line in f:
        if '"step_index":11331' in line or '"step_index": 11331' in line:
            data = json.loads(line)
            content = data.get('content', '')
            print('Found! Length:', len(content))
            with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\last_user_prompt_full.txt', 'w', encoding='utf-8') as out:
                out.write(content)
            break
