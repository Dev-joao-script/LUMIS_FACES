with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Replace enum TacticalUIState
old_enum = '''        public enum TacticalUIState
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

new_enum = '''        public enum TacticalUIState
        {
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
            SelectingFacing
        }'''

if old_enum in text:
    text = text.replace(old_enum, new_enum)
    print("Replaced TacticalUIState enum successfully!")
else:
    print("Warning: old_enum not found directly, checking regex...")
    import re
    text = re.sub(r'public enum TacticalUIState\s*\{[^}]*\}', new_enum, text)
    print("Replaced with regex!")

# 2. Fix BD-069 ConvertAll
old_bd069 = 'sb.AppendLine(string.Format("BD-069 [OfÃ­cios Desbloqueados]: {0}", string.Join(", ", new List<string>(c.UnlockedJobs.Keys.ConvertAll(delegate(OficioId k) { return k.ToString(); })).ToArray())));'
new_bd069 = 'sb.AppendLine(string.Format("BD-069 [Oficios Desbloqueados]: {0}", string.Join(", ", new List<OficioId>(c.UnlockedJobs.Keys).ConvertAll(delegate(OficioId k) { return k.ToString(); }).ToArray())));'

if old_bd069 in text:
    text = text.replace(old_bd069, new_bd069)
    print("Replaced BD-069!")
else:
    import re
    text = re.sub(r'sb\.AppendLine\(string\.Format\("BD-069.*?\)\)\);', new_bd069, text)
    print("Replaced BD-069 with regex!")

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Finished updating Runner!")
