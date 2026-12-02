import io

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Remover a declaração duplicada mais abaixo:
old_block = """        // Modo de mira e sinalização de quadrados (Estilo FFT)
        private TargetingMode m_targetingMode = TargetingMode.None;
        private string m_pendingSkillName = null;
        private List<TacticalGridCell> m_highlightedCells = new List<TacticalGridCell>();
        private HashSet<string> m_highlightedCoords = new HashSet<string>();"""

if old_block in text:
    text = text.replace(old_block, "        // Listas e caches gráficos\n        private List<TacticalGridCell> m_highlightedCells = new List<TacticalGridCell>();", 1)
    print("Bloco duplicado substituído com sucesso!")
else:
    print("Procurando com variações de encoding/whitespace...")
    idx = text.find("private string m_pendingSkillName = null;")
    idx2 = text.find("private string m_pendingSkillName = null;", idx + 1)
    if idx2 != -1:
        line_start = text.rfind("\n", 0, idx2) + 1
        line_end = text.find("\n", idx2) + 1
        text = text[:line_start] + text[line_end:]
        print("Segunda ocorrência de m_pendingSkillName removida!")

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(text)
