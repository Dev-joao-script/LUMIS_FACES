# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'r', encoding='utf-8') as f:
    text = f.read()

# Remove the incorrectly placed handlers from the end
marker = '// REV3: REPERTORIO UNIVERSAL, OFICIOS & COTACOES PREVIAS'
if marker in text:
    pos = text.find('// ================================================================\n        // REV3: REPERTORIO UNIVERSAL')
    if pos != -1:
        handlers_code = text[pos:]
        text = text[:pos].strip()
        # strip extra closing braces
        while text.endswith('}'):
            text = text[:-1].rstrip()
    else:
        # try without leading comment
        pos = text.find('private void OnBtnTacOficiosClick')
        handlers_code = text[pos:]
        text = text[:pos].strip()
        while text.endswith('}'):
            text = text[:-1].rstrip()
else:
    handlers_code = ""

# Now text ends before DoubleBufferedPanel or after it. Let's see if DoubleBufferedPanel is in text:
db_pos = text.find('public class DoubleBufferedPanel')
if db_pos != -1:
    # DoubleBufferedPanel is present. Find the closing brace of BattleSandboxForm just before db_pos
    before_db = text[:db_pos].rstrip()
    if before_db.endswith('}'):
        before_db = before_db[:-1].rstrip()
    
    # insert handlers_code inside BattleSandboxForm
    clean_handlers = '''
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
    }

    public class DoubleBufferedPanel : Panel
    {
        public DoubleBufferedPanel()
        {
            this.DoubleBuffered = true;
            this.SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint | ControlStyles.OptimizedDoubleBuffer, true);
            this.UpdateStyles();
        }
    }
}
'''
    text = before_db + clean_handlers
    with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Correctly placed handlers inside BattleSandboxForm!")
