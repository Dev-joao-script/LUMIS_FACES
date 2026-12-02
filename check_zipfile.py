import subprocess, os

with open('temp_test.cs', 'w', encoding='utf-8') as f:
    f.write('public class Test { public static void Foo() { System.IO.Compression.ZipFile.CreateFromDirectory("a", "b"); } }\n')

res = subprocess.run([r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '/r:System.IO.Compression.FileSystem.dll', '/target:library', 'temp_test.cs'], capture_output=True, text=True)
print('CSC Return code:', res.returncode)
print('CSC Output:\n', res.stdout)
if os.path.exists('temp_test.cs'): os.remove('temp_test.cs')
if os.path.exists('temp_test.dll'): os.remove('temp_test.dll')
