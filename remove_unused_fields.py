import io

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    text = f.read()

unused_fields = """        private Button m_btnMove;
        private Button m_btnAttack;
        private Button m_btnIgnis;
        private Button m_btnVentus;
        private Button m_btnGlacie;
        private Button m_btnTriaDono;
        private Button m_btnPassus;
        private Button m_btnPotion;
        private Button m_btnPhoenix;
        private Button m_btnEndTurn;"""

if unused_fields in text:
    text = text.replace(unused_fields, "")
    print("Campos antigos não usados removidos com sucesso!")

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(text)
