with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if 'string msg = string.Format(' in line:
        new_lines.append('                string msg = string.Format(\n')
        new_lines.append('                    "Auditoria Integral SfNL V109 exportada com sucesso (SEM TRUNCAMENTO)!\\r\\n\\r\\n" +\n')
        new_lines.append('                    "Total de Eventos Gravados: {0} eventos continuos\\r\\n" +\n')
        new_lines.append('                    "Arquivos Normativos Gerados: 27 arquivos derivados (JSONL, CSV, TXT, MD)\\r\\n\\r\\n" +\n')
        new_lines.append('                    "Pacote ZIP Oficial na Area de Trabalho:\\r\\n{1}\\r\\n\\r\\n" +\n')
        new_lines.append('                    "Diretorio Completo de Auditoria:\\r\\n{2}\\r\\n\\r\\n" +\n')
        new_lines.append('                    "Deseja abrir o relatorio oficial \'battle.log.txt\' agora?",\n')
        new_lines.append('                    m_logWriter.EventsInMemory.Count, desktopZip, encounterDir);\n')
        skip = True
    elif skip:
        if 'm_logWriter.EventsInMemory.Count, desktopZip, encounterDir);' in line:
            skip = False
        continue
    else:
        new_lines.append(line)

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Cleanly fixed msg string!")
