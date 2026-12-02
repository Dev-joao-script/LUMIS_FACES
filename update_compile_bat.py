import os

path = r'C:\Users\theho\OneDrive\Desktop\fft_unity\compile_standalone_engine.bat'
with open(path, 'r', encoding='utf-8') as f:
    c = f.read()

c = c.replace(r'/target:library /out:"%~dp0bin\SfNL_Engine.dll"', r'/target:library /out:"%~dp0bin\SfNL_Engine.dll" /r:System.IO.Compression.FileSystem.dll')
c = c.replace(r'/reference:"%~dp0bin\SfNL_Engine.dll",System.Windows.Forms.dll,System.Drawing.dll', r'/reference:"%~dp0bin\SfNL_Engine.dll",System.Windows.Forms.dll,System.Drawing.dll,System.IO.Compression.FileSystem.dll')

with open(path, 'w', encoding='utf-8') as f:
    f.write(c)

print('Updated compile_standalone_engine.bat successfully!')
