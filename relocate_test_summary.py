p = r"C:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs"
with open(p, "r", encoding="utf-8") as f:
    c = f.read()

# Remove the premature summary print before Section 22
premature = 'Console.WriteLine("====================================================================");\n            Console.WriteLine(string.Format("RESULTADO DOS TESTES: {0} PASSOU, {1} FALHOU", s_passed, s_failed));\n            '
c = c.replace(premature, "")

# Make sure the final summary is at the very end
final_marker = 'Console.WriteLine("====================================================================");\n\n            return s_failed > 0 ? 1 : 0;'

full_final = 'Console.WriteLine("====================================================================");\n            Console.WriteLine(string.Format("RESULTADO DOS TESTES: {0} PASSOU, {1} FALHOU", s_passed, s_failed));\n            Console.WriteLine("====================================================================");\n\n            return s_failed > 0 ? 1 : 0;'

c = c.replace(final_marker, full_final)

with open(p, "w", encoding="utf-8") as f:
    f.write(c)

print("Summary relocated successfully!")
