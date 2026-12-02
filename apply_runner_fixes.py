# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Add fields
old_fields = 'private Panel m_pnlTacticalItems;'
new_fields = '''private Panel m_pnlTacticalItems;
        private Panel m_pnlTacticalAiming;
        private Label m_lblAimingPrompt;'''

text = text.replace(old_fields, new_fields)

# 2. Add m_pnlTacticalAiming in InitializeComponent right after m_pnlTacticalItems
old_items_subpanel = '''            Button btnBackItems = CreateButton("<- Voltar", 510, 16, 105, 50, m_pnlTacticalItems, OnBtnBackToMainMenuClick);
            btnBackItems.BackColor = Color.FromArgb(70, 75, 85);
            btnBackItems.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);'''

new_aiming_subpanel = '''            Button btnBackItems = CreateButton("<- Voltar", 510, 16, 105, 50, m_pnlTacticalItems, OnBtnBackToMainMenuClick);
            btnBackItems.BackColor = Color.FromArgb(70, 75, 85);
            btnBackItems.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            // --- SUBPAINEL DE MIRA ATIVA (SelectingTarget / Aiming) ---
            m_pnlTacticalAiming = new Panel();
            m_pnlTacticalAiming.Location = new Point(4, 24);
            m_pnlTacticalAiming.Size = new Size(630, 96);
            m_pnlTacticalAiming.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalAiming);

            m_lblAimingPrompt = new Label();
            m_lblAimingPrompt.Location = new Point(8, 8);
            m_lblAimingPrompt.Size = new Size(480, 78);
            m_lblAimingPrompt.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            m_lblAimingPrompt.ForeColor = Color.FromArgb(255, 220, 100);
            m_pnlTacticalAiming.Controls.Add(m_lblAimingPrompt);

            Button btnCancelAim = CreateButton("<- Cancelar [Esc]", 494, 18, 130, 48, m_pnlTacticalAiming, OnBtnCancelAimClick);
            btnCancelAim.BackColor = Color.FromArgb(170, 45, 45);
            btnCancelAim.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);'''

text = text.replace(old_items_subpanel, new_aiming_subpanel)

# 3. Update SetTacticalState for m_pnlTacticalAiming
old_set_state = 'if (m_pnlTacticalItems != null) m_pnlTacticalItems.Visible = (newState == TacticalUIState.ItemsMenu);'
new_set_state = '''if (m_pnlTacticalItems != null) m_pnlTacticalItems.Visible = (newState == TacticalUIState.ItemsMenu);
            if (m_pnlTacticalAiming != null)
            {
                m_pnlTacticalAiming.Visible = (newState == TacticalUIState.SelectingTarget || newState == TacticalUIState.SelectingMovementDestination);
                if (newState == TacticalUIState.SelectingTarget)
                {
                    m_lblAimingPrompt.Text = string.Format(
                        "MIRA ATIVA: [{0}]\\r\\n" +
                        "Clique em um alvo destacado no mapa (Vermelho = Alcance).\\r\\n" +
                        "Ou clique em Cancelar para voltar ao menu de comandos.",
                        m_pendingSkillName ?? "Ataque Fisico");
                }
                else if (newState == TacticalUIState.SelectingMovementDestination)
                {
                    m_lblAimingPrompt.Text =
                        "MOVIMENTO ATIVO:\\r\\n" +
                        "Clique em um quadrado azul fluorescente para mover a unidade.\\r\\n" +
                        "Ou clique em Cancelar para desistir do movimento.";
                }
            }'''

text = text.replace(old_set_state, new_set_state)

# 4. Update CancelTargetingMode to restore WaitingForPlayerCommand
old_cancel = '''        private void CancelTargetingMode()
        {
            m_targetingMode = TargetingMode.None;
            m_highlightedCells.Clear();
            m_highlightedCoords.Clear();
            m_pendingSkillName = null;
            m_lblStatus.Text = "Ação cancelada. Modo de seleção normal.";
            m_boardPanel.Invalidate();
        }'''

new_cancel = '''        private void CancelTargetingMode()
        {
            m_targetingMode = TargetingMode.None;
            m_highlightedCells.Clear();
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();
            m_pendingSkillName = null;
            m_pendingTargetUnitId = null;
            m_pendingAttackPreview = null;
            m_lblStatus.Text = "Acao cancelada. Retornando ao menu principal de comandos.";
            SetTacticalState(TacticalUIState.WaitingForPlayerCommand);
            m_boardPanel.Invalidate();
        }'''

if old_cancel in text:
    text = text.replace(old_cancel, new_cancel)
    print("Replaced CancelTargetingMode!")
else:
    import re
    text = re.sub(r'private void CancelTargetingMode\(\)\s*\{[^}]*\}', new_cancel, text)
    print("Replaced CancelTargetingMode with regex!")

# 5. Update OnBtnActAttackClick for Archer
old_act_atk = 'private void OnBtnActAttackClick(object sender, EventArgs e)  { StartSkillTargeting("Ataque FÃ­sico", 1, 1, 0); }'
new_act_atk = '''private void OnBtnActAttackClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null || !m_app.Units.ContainsKey(m_app.ActiveTurnUnitId)) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];
            int minR = 1;
            int maxR = (u.Character.CurrentOficio == OficioId.Arqueiro) ? 5 : 1;
            StartSkillTargeting("Ataque Fisico", minR, maxR, 0);
        }'''

if old_act_atk in text:
    text = text.replace(old_act_atk, new_act_atk)
    print("Replaced OnBtnActAttackClick!")
else:
    import re
    text = re.sub(r'private void OnBtnActAttackClick\(object sender, EventArgs e\)\s*\{[^}]*\}', new_act_atk, text)
    print("Replaced OnBtnActAttackClick with regex!")

# 6. Update OnBtnExportFullLogClick: use ExportSnapshot() instead of Close()
old_export_close = '''                // Finalizar todos os 27 arquivos e gerar ZIP completo sem qualquer truncamento
                m_logWriter.Close();'''

new_export_close = '''                // Exportar snapshot de todos os 27 arquivos sem fechar os writers de telemetria
                m_logWriter.ExportSnapshot();'''

if old_export_close in text:
    text = text.replace(old_export_close, new_export_close)
    print("Replaced m_logWriter.Close with ExportSnapshot!")
else:
    import re
    text = re.sub(r'// Finalizar todos os 27 arquivos.*?m_logWriter\.Close\(\);', new_export_close, text, flags=re.DOTALL)
    print("Replaced with regex!")

# 7. Add Right Click support and click outside handling in OnBoardPanelMouseClick
old_mouse_click = '''        private void OnBoardPanelMouseClick(object sender, MouseEventArgs e)
        {
            int clickedX = 0, clickedY = 0;
            bool hit = m_is3DView ? TryGetCellAt3D(e.X, e.Y, out clickedX, out clickedY) : false;

            if (!hit) return;'''

new_mouse_click = '''        private void OnBoardPanelMouseClick(object sender, MouseEventArgs e)
        {
            // Botao Direito cancela miras, selecoes e menus
            if (e.Button == MouseButtons.Right)
            {
                if (m_tacticalState == TacticalUIState.SelectingMovementDestination ||
                    m_tacticalState == TacticalUIState.SelectingTarget ||
                    m_tacticalState == TacticalUIState.MoveConfirm ||
                    m_tacticalState == TacticalUIState.TargetTypePrompt ||
                    m_tacticalState == TacticalUIState.ConfirmingAction ||
                    m_tacticalState == TacticalUIState.SelectingOficioFolder ||
                    m_tacticalState == TacticalUIState.SelectingSkillFromFolder ||
                    m_tacticalState == TacticalUIState.EquippedSkillsPanel ||
                    m_tacticalState == TacticalUIState.ItemsMenu)
                {
                    CancelTargetingMode();
                    return;
                }
            }

            int clickedX = 0, clickedY = 0;
            bool hit = m_is3DView ? TryGetCellAt3D(e.X, e.Y, out clickedX, out clickedY) : false;

            if (!hit)
            {
                if (m_tacticalState == TacticalUIState.SelectingMovementDestination ||
                    m_tacticalState == TacticalUIState.SelectingTarget)
                {
                    CancelTargetingMode();
                }
                return;
            }'''

text = text.replace(old_mouse_click, new_mouse_click)

# 8. Add OnBtnCancelAimClick handler before final closing brace
cancel_handler = '''
        private void OnBtnCancelAimClick(object sender, EventArgs e)
        {
            CancelTargetingMode();
        }
'''

pos_db = text.find('public class DoubleBufferedPanel')
if pos_db != -1:
    before = text[:pos_db].rstrip()
    if before.endswith('}'):
        before = before[:-1].rstrip()
    text = before + cancel_handler + "\n    }\n\n    " + text[pos_db:]
    print("Added OnBtnCancelAimClick handler!")

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Saved updated SfNL_BattleSandbox_Runner.cs!")
