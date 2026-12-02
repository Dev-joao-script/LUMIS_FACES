with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'r', encoding='utf-8') as f:
    text = f.read()

if 'using System.IO;' not in text:
    text = "using System.IO;\n" + text

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Added using System.IO; to EngineVerificationTest.cs")
