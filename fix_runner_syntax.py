with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix the string literal newlines in OnBtnExportFullLogClick
target = '''                string msg = string.Format(
                    "Auditoria Integral SfNL V109 exportada com sucesso (SEM TRUNCAMENTO)!

" +
                    "Total de Eventos Gravados: {0} eventos contÃ­nuos
" +
                    "Arquivos Normativos Gerados: 27 arquivos derivados (JSONL, CSV, TXT, MD)

" +
                    "Pacote ZIP Oficial na Ã rea de Trabalho:
{1}

" +
                    "DiretÃ³rio Completo de Auditoria:
{2}

" +
                    "Deseja abrir o relatÃ³rio oficial 'battle.log.txt' agora?",
                    m_logWriter.EventsInMemory.Count, desktopZip, encounterDir);'''

replacement = '''                string msg = string.Format(
                    "Auditoria Integral SfNL V109 exportada com sucesso (SEM TRUNCAMENTO)!\\r\\n\\r\\n" +
                    "Total de Eventos Gravados: {0} eventos continuos\\r\\n" +
                    "Arquivos Normativos Gerados: 27 arquivos derivados (JSONL, CSV, TXT, MD)\\r\\n\\r\\n" +
                    "Pacote ZIP Oficial na Area de Trabalho:\\r\\n{1}\\r\\n\\r\\n" +
                    "Diretorio Completo de Auditoria:\\r\\n{2}\\r\\n\\r\\n" +
                    "Deseja abrir o relatorio oficial 'battle.log.txt' agora?",
                    m_logWriter.EventsInMemory.Count, desktopZip, encounterDir);'''

if target in text:
    text = text.replace(target, replacement)
    print("Found and replaced target!")
else:
    # Use regex or line by line search
    import re
    text = re.sub(r'string msg = string\.Format\(\s*"Auditoria Integral SfNL V109 exportada.*?m_logWriter\.EventsInMemory\.Count, desktopZip, encounterDir\);', replacement, text, flags=re.DOTALL)
    print("Replaced with regex!")

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Done fixing runner syntax!")
