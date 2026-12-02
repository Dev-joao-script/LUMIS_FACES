import io

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. OnFormKeyDown redirections
text = text.replace("OnBtnMoveClick(this, EventArgs.Empty);", "OnBtnTacMoveClick(this, EventArgs.Empty);")
text = text.replace("OnBtnAttackClick(this, EventArgs.Empty);", "OnBtnActAttackClick(this, EventArgs.Empty);")
text = text.replace("OnBtnIgnisClick(this, EventArgs.Empty);", "OnBtnActIgnisClick(this, EventArgs.Empty);")
text = text.replace("OnBtnEndTurnClick(this, EventArgs.Empty);", "OnBtnTacWaitClick(this, EventArgs.Empty);")

# 2. AttackPreviewResult: DamageEstimate -> EstimatedLiquidDamage
text = text.replace("m_pendingAttackPreview.DamageEstimate", "m_pendingAttackPreview.EstimatedLiquidDamage")

# 3. CharacterData: CurrentJob -> CurrentSkin
text = text.replace("u.Character.CurrentJob.ToString()", "u.Character.CurrentSkin.ToString()")

# 4. OnBoardPanelMouseClick: int clickedX, clickedY -> int clickedX = 0, clickedY = 0;
text = text.replace("int clickedX, clickedY;", "int clickedX = 0, clickedY = 0;")

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Erros de compilação corrigidos!")
