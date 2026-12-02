import os, re

path = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update TacticalMenuState enum to TacticalUIState
old_enum = '''    public enum TacticalMenuState
    {
        MainMenu,
        MovingSelectTarget,
        MoveConfirm,
        ActSelectAction,
        ActSelectTarget,
        TargetTypePrompt,
        ForecastConfirm,
        WaitSelectFacing
    }'''

new_enum = '''    public enum TacticalUIState
    {
        Setup,
        Initializing,
        AdvancingClocktick,
        WaitingForPlayerCommand,
        SelectingMovementDestination,
        MoveConfirm,
        SelectingAction,
        SelectingOficioFolder,
        SelectingSkillFromFolder,
        EquippedSkillsPanel,
        ItemsMenu,
        SelectingTarget,
        TargetTypePrompt,
        ConfirmingAction,
        ResolvingAction,
        SelectingFacing,
        EndingUnitTurn,
        ExecutingAI,
        Paused,
        BattleFinished,
        Error
    }'''

text = text.replace(old_enum, new_enum)
text = text.replace('TacticalMenuState', 'TacticalUIState')
text = text.replace('TacticalUIState.MainMenu', 'TacticalUIState.WaitingForPlayerCommand')
text = text.replace('TacticalUIState.MovingSelectTarget', 'TacticalUIState.SelectingMovementDestination')
text = text.replace('TacticalUIState.ActSelectAction', 'TacticalUIState.SelectingAction')
text = text.replace('TacticalUIState.ActSelectTarget', 'TacticalUIState.SelectingTarget')
text = text.replace('TacticalUIState.ForecastConfirm', 'TacticalUIState.ConfirmingAction')
text = text.replace('TacticalUIState.WaitSelectFacing', 'TacticalUIState.SelectingFacing')

# Replace field definition
text = text.replace('private TacticalUIState m_tacticalState = TacticalUIState.WaitingForPlayerCommand;',
                    '''private TacticalUIState m_tacticalState = TacticalUIState.WaitingForPlayerCommand;
        private Panel m_pnlTacticalOficios;
        private Panel m_pnlTacticalSkillList;
        private Panel m_pnlTacticalEquipped;
        private Panel m_pnlTacticalItems;
        private ListBox m_lstOficiosFolders;
        private ListBox m_lstFolderSkills;
        private Label m_lblSkillDetailQuote;
        private OficioId? m_selectedOficioFolder = null;
        private bool m_isViewingFavorites = false;''')

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Step 1 of Runner upgrade complete.")
