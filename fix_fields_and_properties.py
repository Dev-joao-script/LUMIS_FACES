import io
import re

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Garantir que m_targetingMode e m_highlightedCoords estão declarados no topo da classe
fields_anchor = "private TacticalMenuState m_tacticalState = TacticalMenuState.MainMenu;"
fields_insert = """private TacticalMenuState m_tacticalState = TacticalMenuState.MainMenu;
        private TargetingMode m_targetingMode = TargetingMode.None;
        private HashSet<string> m_highlightedCoords = new HashSet<string>();"""

if fields_anchor in text:
    text = text.replace(fields_anchor, fields_insert, 1)
    print("1. m_targetingMode e m_highlightedCoords garantidos!")

# 2. Corrigir chamadas a m_app.Engine.CurrentClocktick e m_app.CurrentRound
text = text.replace("m_app.Engine.CurrentClocktick", "m_app.Clocktick")
text = text.replace("m_app.CurrentRound", "((m_app.Clocktick / 100) + 1)")
text = text.replace("m_app.Engine.Atmosphere.BankB_Aions", "m_app.AionsEconomy.BankINL")

# 3. Corrigir no UpdateAllViews
text = text.replace("m_app.Engine != null", "m_app != null")

# 4. Corrigir CharacterData: CurrentAions -> CurrentMP, BasePhysicalDefense -> PhysicalDefense
text = text.replace("u.Character.CurrentAions", "u.Character.CurrentMP")
text = text.replace("u.Character.BasePhysicalDefense", "u.Character.PhysicalDefense")

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Propriedades e campos corrigidos com sucesso!")
