# -*- coding: utf-8 -*-
import os, re

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Replace main panel button creation
old_pnl_main = '''            // --- 1. Subpainel: Menu Principal TÃ¡tico (Mover, AÃ§Ã£o, Esperar, Status) ---
            m_pnlTacticalMain = new Panel();
            m_pnlTacticalMain.Location = new Point(4, 26);
            m_pnlTacticalMain.Size = new Size(630, 92);
            m_actionsPanel.Controls.Add(m_pnlTacticalMain);

            m_btnTacMove = CreateButton("Mover [M]", 6, 8, 140, 36, m_pnlTacticalMain, OnBtnTacMoveClick);
            m_btnTacMove.BackColor = Color.FromArgb(20, 95, 170);
            m_btnTacMove.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            m_btnTacAct = CreateButton("AÃ§Ã£o (Act) [A]", 156, 8, 140, 36, m_pnlTacticalMain, OnBtnTacActClick);
            m_btnTacAct.BackColor = Color.FromArgb(160, 45, 45);
            m_btnTacAct.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            m_btnTacWait = CreateButton("Esperar (Wait) [W]", 306, 8, 145, 36, m_pnlTacticalMain, OnBtnTacWaitClick);
            m_btnTacWait.BackColor = Color.FromArgb(95, 60, 35);
            m_btnTacWait.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            m_btnTacStatus = CreateButton("Ficha (Status)", 461, 8, 140, 36, m_pnlTacticalMain, OnBtnTacStatusClick);
            m_btnTacStatus.BackColor = Color.FromArgb(50, 60, 75);
            m_btnTacStatus.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            Label lblQuickHelp = new Label();
            lblQuickHelp.Location = new Point(8, 52);
            lblQuickHelp.Size = new Size(610, 34);
            lblQuickHelp.Font = new Font("Segoe UI", 8.25f);
            lblQuickHelp.ForeColor = Color.FromArgb(180, 195, 215);
            lblQuickHelp.Text = "Regras V109: Movimento gasta pontos de Move e Jump. Magias consom Aions e geram carga (Ticks). Unidade com HP 0 Ã© eliminada.";
            m_pnlTacticalMain.Controls.Add(lblQuickHelp);'''

new_pnl_main = '''            // --- 1. Subpainel: Menu Principal Tatico (Hierarquia REV3 - Imagem 1) ---
            m_pnlTacticalMain = new Panel();
            m_pnlTacticalMain.Location = new Point(4, 24);
            m_pnlTacticalMain.Size = new Size(630, 96);
            m_actionsPanel.Controls.Add(m_pnlTacticalMain);

            // Linha 1: Mover, Atacar, Oficios, Passivas, Esperar
            m_btnTacMove = CreateButton("Mover [M]", 4, 6, 120, 38, m_pnlTacticalMain, OnBtnTacMoveClick);
            m_btnTacMove.BackColor = Color.FromArgb(20, 95, 170);
            m_btnTacMove.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            Button btnTacDirectAttack = CreateButton("Atacar [1]", 128, 6, 115, 38, m_pnlTacticalMain, OnBtnActAttackClick);
            btnTacDirectAttack.BackColor = Color.FromArgb(160, 45, 45);
            btnTacDirectAttack.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            Button btnTacOficios = CreateButton("Oficios [O]", 247, 6, 120, 38, m_pnlTacticalMain, OnBtnTacOficiosClick);
            btnTacOficios.BackColor = Color.FromArgb(140, 70, 180);
            btnTacOficios.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            Button btnTacPassivas = CreateButton("Passivas [H]", 371, 6, 125, 38, m_pnlTacticalMain, OnBtnTacEquippedClick);
            btnTacPassivas.BackColor = Color.FromArgb(40, 120, 110);
            btnTacPassivas.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_btnTacWait = CreateButton("Esperar [W]", 500, 6, 124, 38, m_pnlTacticalMain, OnBtnTacWaitClick);
            m_btnTacWait.BackColor = Color.FromArgb(95, 60, 35);
            m_btnTacWait.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            // Linha 2: Itens, Ficha BD, e Acoes Extras
            Button btnTacItems = CreateButton("Itens [I]", 4, 48, 120, 38, m_pnlTacticalMain, OnBtnTacItemsClick);
            btnTacItems.BackColor = Color.FromArgb(160, 110, 30);
            btnTacItems.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_btnTacStatus = CreateButton("Ficha BD [F]", 128, 48, 115, 38, m_pnlTacticalMain, OnBtnTacStatusClick);
            m_btnTacStatus.BackColor = Color.FromArgb(50, 60, 75);
            m_btnTacStatus.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_btnTacAct = CreateButton("Acoes Extras", 247, 48, 120, 38, m_pnlTacticalMain, OnBtnTacActClick);
            m_btnTacAct.BackColor = Color.FromArgb(80, 50, 90);
            m_btnTacAct.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            Label lblQuickHelp = new Label();
            lblQuickHelp.Location = new Point(375, 48);
            lblQuickHelp.Size = new Size(250, 42);
            lblQuickHelp.Font = new Font("Segoe UI", 8f);
            lblQuickHelp.ForeColor = Color.FromArgb(200, 215, 235);
            lblQuickHelp.Text = "Economia REV3: MOVE e ACT independentes. Custo Eq.11 e Tempo Eq.6 cotados pre-mira.";
            m_pnlTacticalMain.Controls.Add(lblQuickHelp);

            // --- SUBPAINEL: PASTAS DE OFICIOS & FAVORITOS (Imagem 1) ---
            m_pnlTacticalOficios = new Panel();
            m_pnlTacticalOficios.Location = new Point(4, 24);
            m_pnlTacticalOficios.Size = new Size(630, 96);
            m_pnlTacticalOficios.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalOficios);

            m_lstOficiosFolders = new ListBox();
            m_lstOficiosFolders.Location = new Point(6, 6);
            m_lstOficiosFolders.Size = new Size(490, 84);
            m_lstOficiosFolders.Font = new Font("Consolas", 9f);
            m_lstOficiosFolders.BackColor = Color.FromArgb(18, 20, 26);
            m_lstOficiosFolders.ForeColor = Color.FromArgb(240, 230, 180);
            m_pnlTacticalOficios.Controls.Add(m_lstOficiosFolders);

            Button btnOpenFolder = CreateButton("Abrir ->", 504, 6, 120, 40, m_pnlTacticalOficios, OnBtnOpenOficioFolderClick);
            btnOpenFolder.BackColor = Color.FromArgb(40, 130, 80);
            btnOpenFolder.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            Button btnBackOficios = CreateButton("<- Voltar", 504, 50, 120, 40, m_pnlTacticalOficios, OnBtnBackToMainMenuClick);
            btnBackOficios.BackColor = Color.FromArgb(70, 75, 85);
            btnBackOficios.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            // --- SUBPAINEL: COTACAO PREVIA E LISTA DE HABILIDADES (Secao 7.5) ---
            m_pnlTacticalSkillList = new Panel();
            m_pnlTacticalSkillList.Location = new Point(4, 24);
            m_pnlTacticalSkillList.Size = new Size(630, 96);
            m_pnlTacticalSkillList.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalSkillList);

            m_lstFolderSkills = new ListBox();
            m_lstFolderSkills.Location = new Point(6, 6);
            m_lstFolderSkills.Size = new Size(490, 84);
            m_lstFolderSkills.Font = new Font("Consolas", 8.5f);
            m_lstFolderSkills.BackColor = Color.FromArgb(16, 18, 24);
            m_lstFolderSkills.ForeColor = Color.FromArgb(200, 240, 255);
            m_pnlTacticalSkillList.Controls.Add(m_lstFolderSkills);

            Button btnSelectSkill = CreateButton("Mirar [OK]", 504, 6, 120, 40, m_pnlTacticalSkillList, OnBtnSelectSkillFromListClick);
            btnSelectSkill.BackColor = Color.FromArgb(180, 50, 50);
            btnSelectSkill.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            Button btnBackSkills = CreateButton("<- Pastas", 504, 50, 120, 40, m_pnlTacticalSkillList, OnBtnBackToOficiosFoldersClick);
            btnBackSkills.BackColor = Color.FromArgb(70, 75, 85);
            btnBackSkills.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            // --- SUBPAINEL: SLOTS DE HABILIDADES EQUIPADAS (Imagem 2 / Secao 7.6) ---
            m_pnlTacticalEquipped = new Panel();
            m_pnlTacticalEquipped.Location = new Point(4, 24);
            m_pnlTacticalEquipped.Size = new Size(630, 96);
            m_pnlTacticalEquipped.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalEquipped);

            m_lblSkillDetailQuote = new Label();
            m_lblSkillDetailQuote.Location = new Point(6, 4);
            m_lblSkillDetailQuote.Size = new Size(500, 88);
            m_lblSkillDetailQuote.Font = new Font("Consolas", 8.5f);
            m_lblSkillDetailQuote.ForeColor = Color.FromArgb(220, 240, 200);
            m_pnlTacticalEquipped.Controls.Add(m_lblSkillDetailQuote);

            Button btnBackEquipped = CreateButton("<- Voltar", 512, 28, 110, 40, m_pnlTacticalEquipped, OnBtnBackToMainMenuClick);
            btnBackEquipped.BackColor = Color.FromArgb(70, 75, 85);
            btnBackEquipped.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            // --- SUBPAINEL: ITENS DE COMBATE ---
            m_pnlTacticalItems = new Panel();
            m_pnlTacticalItems.Location = new Point(4, 24);
            m_pnlTacticalItems.Size = new Size(630, 96);
            m_pnlTacticalItems.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalItems);

            Button btnItemPotion = CreateButton("Pocao Cura (Recupera HP)", 20, 16, 230, 50, m_pnlTacticalItems, OnBtnActPotionClick);
            btnItemPotion.BackColor = Color.FromArgb(30, 120, 70);
            btnItemPotion.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            Button btnItemPhoenix = CreateButton("Po de Fenix (Reviver KO)", 265, 16, 230, 50, m_pnlTacticalItems, OnBtnActPhoenixClick);
            btnItemPhoenix.BackColor = Color.FromArgb(170, 100, 30);
            btnItemPhoenix.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            Button btnBackItems = CreateButton("<- Voltar", 510, 16, 105, 50, m_pnlTacticalItems, OnBtnBackToMainMenuClick);
            btnBackItems.BackColor = Color.FromArgb(70, 75, 85);
            btnBackItems.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);'''

if old_pnl_main in text:
    text = text.replace(old_pnl_main, new_pnl_main)
    print("Replaced main tactical panel layout!")
else:
    # check normalized
    old_pnl_norm = re.sub(r'\s+', ' ', old_pnl_main.strip())
    text_norm = re.sub(r'\s+', ' ', text)
    if 'Subpainel: Menu Principal' in text:
        print("Subpainel: Menu Principal found, using regex substitution...")
        text = re.sub(r'// --- 1\. Subpainel: Menu Principal.*?(?=// --- 2\. Subpainel: Confirma)', new_pnl_main + '\n\n', text, flags=re.DOTALL)
        print("Regex replaced successfully!")

# 2. Update SetTacticalState panel visibilities
old_state_block = '''            m_pnlTacticalMain.Visible = (newState == TacticalUIState.WaitingForPlayerCommand);
            m_pnlTacticalMoveConfirm.Visible = (newState == TacticalUIState.MoveConfirm);
            m_pnlTacticalActMenu.Visible = (newState == TacticalUIState.SelectingAction);
            m_pnlTacticalTargetPrompt.Visible = (newState == TacticalUIState.TargetTypePrompt);
            m_pnlTacticalForecast.Visible = (newState == TacticalUIState.ConfirmingAction);
            m_pnlTacticalWaitFacing.Visible = (newState == TacticalUIState.SelectingFacing);'''

new_state_block = '''            if (m_logWriter != null && m_app != null)
            {
                m_logWriter.WriteUiStateTransitionRecord(m_app.Clocktick, m_tacticalState.ToString(), newState.ToString(), "SET_STATE", "SetTacticalState", "Mudanca de estado da interface", m_app.ActiveTurnUnitId, "SUCCESS");
            }

            m_pnlTacticalMain.Visible = (newState == TacticalUIState.WaitingForPlayerCommand);
            m_pnlTacticalMoveConfirm.Visible = (newState == TacticalUIState.MoveConfirm);
            m_pnlTacticalActMenu.Visible = (newState == TacticalUIState.SelectingAction);
            if (m_pnlTacticalOficios != null) m_pnlTacticalOficios.Visible = (newState == TacticalUIState.SelectingOficioFolder);
            if (m_pnlTacticalSkillList != null) m_pnlTacticalSkillList.Visible = (newState == TacticalUIState.SelectingSkillFromFolder);
            if (m_pnlTacticalEquipped != null) m_pnlTacticalEquipped.Visible = (newState == TacticalUIState.EquippedSkillsPanel);
            if (m_pnlTacticalItems != null) m_pnlTacticalItems.Visible = (newState == TacticalUIState.ItemsMenu);
            m_pnlTacticalTargetPrompt.Visible = (newState == TacticalUIState.TargetTypePrompt);
            m_pnlTacticalForecast.Visible = (newState == TacticalUIState.ConfirmingAction);
            m_pnlTacticalWaitFacing.Visible = (newState == TacticalUIState.SelectingFacing);'''

if old_state_block in text:
    text = text.replace(old_state_block, new_state_block)
    print("Replaced SetTacticalState visibilities!")
else:
    text = re.sub(r'm_pnlTacticalMain\.Visible = \(newState == TacticalUIState\.WaitingForPlayerCommand\);.*?m_pnlTacticalWaitFacing\.Visible = \(newState == TacticalUIState\.SelectingFacing\);', new_state_block, text, flags=re.DOTALL)
    print("Replaced SetTacticalState with regex!")

# 3. Add Event Handlers before the final closing brace
handlers = '''
        // ================================================================
        // REV3: REPERTORIO UNIVERSAL, OFICIOS & COTACOES PREVIAS (Secoes 7.4-7.6)
        // ================================================================
        private void OnBtnTacOficiosClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null || !m_app.Units.ContainsKey(m_app.ActiveTurnUnitId)) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];

            m_lstOficiosFolders.Items.Clear();
            m_lstOficiosFolders.Items.Add(string.Format("* [FAVORITOS] ({0} encantamentos fixados)", u.Character.FavoriteSkillIds.Count));

            foreach (var kvp in u.Character.UnlockedJobs)
            {
                m_lstOficiosFolders.Items.Add(string.Format("[PASTA] {0} (Grau {1})", kvp.Key, (int)kvp.Value.Rank));
            }

            if (m_lstOficiosFolders.Items.Count > 0) m_lstOficiosFolders.SelectedIndex = 0;
            SetTacticalState(TacticalUIState.SelectingOficioFolder);
        }

        private void OnBtnOpenOficioFolderClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null || !m_app.Units.ContainsKey(m_app.ActiveTurnUnitId)) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];

            if (m_lstOficiosFolders.SelectedIndex < 0) return;
            int idx = m_lstOficiosFolders.SelectedIndex;

            m_lstFolderSkills.Items.Clear();

            if (idx == 0) // Favoritos
            {
                m_isViewingFavorites = true;
                m_selectedOficioFolder = null;
                foreach (string sId in u.Character.FavoriteSkillIds)
                {
                    SkillQuoteResult q = m_app.QuoteSkill(u.Character.Id, sId);
                    if (q != null)
                    {
                        string line = string.Format("{0} | Custo: {1} Aions | Tempo: {2}t | R:{3} AoE:{4} | {5}",
                            q.SkillName, q.QuotedCost, q.CastTurns, q.MaxRange, q.AoERadius, q.IsAvailable ? "DISP" : q.BlockReason);
                        m_lstFolderSkills.Items.Add(line);
                    }
                }
            }
            else
            {
                m_isViewingFavorites = false;
                var jobsList = new List<OficioId>(u.Character.UnlockedJobs.Keys);
                if (idx - 1 < jobsList.Count)
                {
                    m_selectedOficioFolder = jobsList[idx - 1];
                    foreach (string sId in u.Character.LearnedSkillIds)
                    {
                        var def = m_app.GetSkillDefinition(sId);
                        if (def != null && def.JobOrigin == m_selectedOficioFolder.Value)
                        {
                            SkillQuoteResult q = m_app.QuoteSkill(u.Character.Id, sId);
                            if (q != null)
                            {
                                string line = string.Format("{0} | Custo: {1} Aions | Tempo: {2}t | R:{3} AoE:{4} | {5}",
                                    q.SkillName, q.QuotedCost, q.CastTurns, q.MaxRange, q.AoERadius, q.IsAvailable ? "DISP" : q.BlockReason);
                                m_lstFolderSkills.Items.Add(line);
                            }
                        }
                    }
                }
            }

            if (m_lstFolderSkills.Items.Count == 0)
            {
                m_lstFolderSkills.Items.Add("(Nenhum encantamento aprendido nesta pasta)");
            }
            else
            {
                m_lstFolderSkills.SelectedIndex = 0;
            }

            SetTacticalState(TacticalUIState.SelectingSkillFromFolder);
        }

        private void OnBtnSelectSkillFromListClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null || !m_app.Units.ContainsKey(m_app.ActiveTurnUnitId)) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];

            if (m_lstFolderSkills.SelectedIndex < 0) return;
            string selectedLine = m_lstFolderSkills.SelectedItem.ToString();
            if (selectedLine.StartsWith("(")) return;

            string skillName = selectedLine.Split('|')[0].Trim();
            SkillQuoteResult q = m_app.QuoteSkill(u.Character.Id, skillName);
            if (q == null || !q.IsAvailable)
            {
                MessageBox.Show("Esta habilidade nao pode ser executada no momento: " + (q != null ? q.BlockReason : "Desconhecido"),
                    "Habilidade Bloqueada", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            StartSkillTargeting(skillName, q.MinRange, q.MaxRange, q.AoERadius);
        }

        private void OnBtnBackToOficiosFoldersClick(object sender, EventArgs e)
        {
            SetTacticalState(TacticalUIState.SelectingOficioFolder);
        }

        private void OnBtnBackToMainMenuClick(object sender, EventArgs e)
        {
            SetTacticalState(TacticalUIState.WaitingForPlayerCommand);
        }

        private void OnBtnTacEquippedClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null || !m_app.Units.ContainsKey(m_app.ActiveTurnUnitId)) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];

            StringBuilder sb = new StringBuilder();
            sb.AppendLine("=== HABILIDADES EQUIPADAS DA UNIDADE (Imagem 2 / Secao 7.6) ===");
            sb.AppendLine(string.Format("* [MOVIMENTO]: {0} - Modificadores de deslocamento [BLOQUEADO EM COMBATE]",
                string.IsNullOrEmpty(u.Character.EquippedMovementSkillId) ? "Nenhum" : u.Character.EquippedMovementSkillId));
            sb.AppendLine(string.Format("* [AURA]: {0} - Habilidade equipada / efeito / alcance",
                string.IsNullOrEmpty(u.Character.EquippedAuraSkillId) ? "(Nenhuma)" : u.Character.EquippedAuraSkillId));
            sb.AppendLine(string.Format("* [REACAO]: {0} - Gatilho: ao sofrer ataque fisico (Chance: 35%)",
                string.IsNullOrEmpty(u.Character.EquippedReactionSkillId) ? "(Nenhuma)" : u.Character.EquippedReactionSkillId));
            sb.AppendLine(string.Format("* [SUPORTE]: {0} - Modificadores e permissoes passivas",
                string.IsNullOrEmpty(u.Character.EquippedSupportSkillId) ? "(Nenhuma)" : u.Character.EquippedSupportSkillId));
            m_lblSkillDetailQuote.Text = sb.ToString();

            SetTacticalState(TacticalUIState.EquippedSkillsPanel);
        }

        private void OnBtnTacItemsClick(object sender, EventArgs e)
        {
            SetTacticalState(TacticalUIState.ItemsMenu);
        }
'''

# Find last closing brace
last_brace = text.rfind('}')
if last_brace != -1:
    text = text[:last_brace] + handlers + "\n    }\n}\n"

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Applied clean panels and handlers!")
