import io
import sys

runner_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with io.open(runner_path, 'r', encoding='utf-8') as f:
    code = f.read()

print("Lendo Runner para aplicar Etapa 2. Tamanho:", len(code))

# ====================================================================
# A. Adicionar Métodos de Controle Tático Estilo FFT e Exportação de Log
# ====================================================================
# Vamos localizar o início de OnBtnMoveClick
move_start_idx = code.find("        private void OnBtnMoveClick(object sender, EventArgs e)")
end_turn_end_idx = code.find("        private string FindTargetUnitIdAt(int x, int y)")

if move_start_idx == -1 or end_turn_end_idx == -1:
    print("ERRO ao localizar marcadores de OnBtnMoveClick e FindTargetUnitIdAt:", move_start_idx, end_turn_end_idx)
    sys.exit(1)

tactical_methods = """        // ================================================================
        // MÁQUINA DE ESTADOS TÁTICOS (ESTILO FINAL FANTASY TACTICS)
        // ================================================================
        public void SetTacticalState(TacticalMenuState newState)
        {
            m_tacticalState = newState;

            m_pnlTacticalMain.Visible = (newState == TacticalMenuState.MainMenu);
            m_pnlTacticalMoveConfirm.Visible = (newState == TacticalMenuState.MoveConfirm);
            m_pnlTacticalActMenu.Visible = (newState == TacticalMenuState.ActSelectAction);
            m_pnlTacticalTargetPrompt.Visible = (newState == TacticalMenuState.TargetTypePrompt);
            m_pnlTacticalForecast.Visible = (newState == TacticalMenuState.ForecastConfirm);
            m_pnlTacticalWaitFacing.Visible = (newState == TacticalMenuState.WaitSelectFacing);

            if (m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
            {
                BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];
                m_btnTacMove.Enabled = !u.HasMovedThisTurn;
                m_btnTacAct.Enabled = !u.HasActedThisTurn;

                switch (newState)
                {
                    case TacticalMenuState.MainMenu:
                        m_lblTacticalPrompt.Text = string.Format("TURNO ATIVO: [{0}] {1} (HP: {2}/{3} | Aions: {4} | Move: {5} | Jump: {6})",
                            u.TokenCode != null ? u.TokenCode : u.Character.Id, u.Character.Name,
                            u.Character.CurrentHP, u.Character.MaxHP, (int)u.Character.CurrentAions,
                            u.Character.Move, u.Character.Jump);
                        break;
                    case TacticalMenuState.MovingSelectTarget:
                        m_lblTacticalPrompt.Text = "MOVER: Selecione o quadrado de destino destacado em Azul Fluorescente no mapa.";
                        break;
                    case TacticalMenuState.MoveConfirm:
                        m_lblTacticalPrompt.Text = string.Format("CONFIRMAR: Personagem posicionado em ({0}, {1}). Deseja fixar ou desfazer?", u.GridX, u.GridY);
                        break;
                    case TacticalMenuState.ActSelectAction:
                        m_lblTacticalPrompt.Text = "AÇÃO: Escolha o ataque físico, magia de ofício ou item no menu abaixo:";
                        break;
                    case TacticalMenuState.ActSelectTarget:
                        m_lblTacticalPrompt.Text = string.Format("MIRA: Selecione o alvo de {0} no mapa (Alcance em Vermelho / AoE em Laranja).", m_pendingSkillName);
                        break;
                    case TacticalMenuState.TargetTypePrompt:
                        m_lblTacticalPrompt.Text = string.Format("MODO DE MIRA: Deseja mirar na Unidade ou fixar no Quadrado para {0}?", m_pendingSkillName);
                        break;
                    case TacticalMenuState.ForecastConfirm:
                        m_lblTacticalPrompt.Text = "PREVISÃO DE COMBATE: Verifique as estimativas e confirme a execução.";
                        break;
                    case TacticalMenuState.WaitSelectFacing:
                        m_lblTacticalPrompt.Text = "ESPERAR: Escolha a orientação de frente final para a unidade:";
                        break;
                }
            }
            else
            {
                m_lblTacticalPrompt.Text = "Nenhuma unidade possui o turno ativo. Clique em 'Próximo Turno' ou 'Avançar 1 Tick'.";
            }
        }

        private void OnBtnTacMoveClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }
            if (m_app.ActiveTurnUnitId == null)
            {
                m_lblStatus.Text = "Nenhuma unidade com turno ativo.";
                return;
            }

            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];
            if (u.HasMovedThisTurn)
            {
                m_lblStatus.Text = "A unidade ativa já se movimentou neste turno.";
                return;
            }

            m_targetingMode = TargetingMode.Move;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();

            bool isNaga = (u.Character.OriginalRace == RaceType.Naga);
            HashSet<string> enemyCoords = new HashSet<string>();
            foreach (var kvp in m_app.Units)
            {
                if (kvp.Value.IsAlive && kvp.Value.TeamId != u.TeamId)
                {
                    enemyCoords.Add(kvp.Value.GridX + "," + kvp.Value.GridY);
                }
            }

            List<TacticalGridCell> reachable = m_app.Board.FindValidMoveTargets(u.GridX, u.GridY, u.Character.Move, u.Character.Jump, isNaga, enemyCoords);
            for (int i = 0; i < reachable.Count; i++)
            {
                m_highlightedCoords.Add(reachable[i].X + "," + reachable[i].Y);
            }

            SetTacticalState(TacticalMenuState.MovingSelectTarget);
            m_boardPanel.Invalidate();
        }

        private void OnBtnConfirmMoveClick(object sender, EventArgs e)
        {
            m_targetingMode = TargetingMode.None;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();
            SetTacticalState(TacticalMenuState.MainMenu);
            UpdateAllViews();
        }

        private void OnBtnUndoMoveClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId != null)
            {
                string reason;
                if (m_app.CommandUndoMove(m_app.ActiveTurnUnitId, out reason))
                {
                    m_lblStatus.Text = reason;
                    // Volta a exibir os quadrados azuis de alcance
                    OnBtnTacMoveClick(this, EventArgs.Empty);
                }
                else
                {
                    m_lblStatus.Text = reason;
                    SetTacticalState(TacticalMenuState.MainMenu);
                }
            }
            UpdateAllViews();
        }

        private void OnBtnTacActClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }
            if (m_app.ActiveTurnUnitId == null) return;

            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];
            if (u.HasActedThisTurn)
            {
                m_lblStatus.Text = "A unidade ativa já agiu neste turno.";
                return;
            }

            SetTacticalState(TacticalMenuState.ActSelectAction);
        }

        private void OnBtnActBackClick(object sender, EventArgs e)
        {
            m_targetingMode = TargetingMode.None;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();
            SetTacticalState(TacticalMenuState.MainMenu);
            m_boardPanel.Invalidate();
        }

        private void StartSkillTargeting(string skillName, int minRange, int maxRange, int aoeRadius)
        {
            if (m_app.ActiveTurnUnitId == null) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];

            m_pendingSkillName = skillName;
            m_pendingMinRange = minRange;
            m_pendingMaxRange = maxRange;
            m_pendingAoERadius = aoeRadius;

            m_targetingMode = (skillName == "Ataque Físico") ? TargetingMode.Attack : TargetingMode.Skill;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();

            int ux = u.GridX;
            int uy = u.GridY;

            for (int x = 0; x < 10; x++)
            {
                for (int y = 0; y < 10; y++)
                {
                    int dist = Math.Abs(x - ux) + Math.Abs(y - uy);
                    if (dist >= minRange && dist <= maxRange)
                    {
                        m_highlightedCoords.Add(x + "," + y);
                    }
                }
            }

            SetTacticalState(TacticalMenuState.ActSelectTarget);
            m_boardPanel.Invalidate();
        }

        private void OnBtnActAttackClick(object sender, EventArgs e)  { StartSkillTargeting("Ataque Físico", 1, 1, 0); }
        private void OnBtnActIgnisClick(object sender, EventArgs e)   { StartSkillTargeting("Ignis Orbis!", 1, 4, 1); }
        private void OnBtnActVentusClick(object sender, EventArgs e)  { StartSkillTargeting("Ventus Orbis!", 1, 4, 1); }
        private void OnBtnActGlacieClick(object sender, EventArgs e)  { StartSkillTargeting("Glacie Orbis!", 1, 4, 1); }
        private void OnBtnActTriaDonoClick(object sender, EventArgs e){ StartSkillTargeting("Tria Dono", 0, 3, 1); }
        private void OnBtnActPassusClick(object sender, EventArgs e)  { StartSkillTargeting("Passus Celerior", 0, 0, 0); }
        private void OnBtnActPotionClick(object sender, EventArgs e)  { StartSkillTargeting("Poção de Cura", 0, 1, 0); }
        private void OnBtnActPhoenixClick(object sender, EventArgs e) { StartSkillTargeting("Pó de Fênix", 1, 1, 0); }

        private void OnBtnTargetUnitClick(object sender, EventArgs e)
        {
            m_pendingTargetsUnit = true;
            ShowForecastForPendingTarget();
        }

        private void OnBtnTargetTileClick(object sender, EventArgs e)
        {
            m_pendingTargetsUnit = false;
            ShowForecastForPendingTarget();
        }

        private void OnBtnCancelTargetPromptClick(object sender, EventArgs e)
        {
            SetTacticalState(TacticalMenuState.ActSelectAction);
        }

        private void ShowForecastForPendingTarget()
        {
            if (m_pendingSkillName == "Ataque Físico")
            {
                if (m_pendingAttackPreview != null)
                {
                    m_lblForecastDetails.Text = string.Format("PREVISÃO: {0} -> {1} | Dano Estimado: {2} | Acerto: {3}% | Direção: {4}",
                        m_app.ActiveTurnUnitId, m_pendingTargetUnitId,
                        m_pendingAttackPreview.DamageEstimate, m_pendingAttackPreview.HitChancePercent,
                        m_pendingAttackPreview.FacingRelative);
                }
            }
            else
            {
                string targetDesc = m_pendingTargetsUnit ? ("Unidade " + m_pendingTargetUnitId) : string.Format("Painel ({0}, {1})", m_pendingTargetX, m_pendingTargetY);
                m_lblForecastDetails.Text = string.Format("PREVISÃO: {0} conjurará {1} em {2} (AoE: {3}) | Acerto: 100%",
                    m_app.ActiveTurnUnitId, m_pendingSkillName, targetDesc, m_pendingAoERadius);
            }
            SetTacticalState(TacticalMenuState.ForecastConfirm);
        }

        private void OnBtnConfirmActionClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null) return;
            string reason = "";

            if (m_pendingSkillName == "Ataque Físico")
            {
                if (m_pendingTargetUnitId != null)
                {
                    m_app.CommandAttack(m_app.ActiveTurnUnitId, m_pendingTargetUnitId, out reason);
                }
            }
            else
            {
                BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];
                // Registra conjuração com tempo de carga e marca visual no personagem
                u.ActiveCastingSkill = m_pendingSkillName;
                u.CastingTicksRemaining = (m_pendingSkillName.Contains("Orbis")) ? 2 : 1;
                u.CastTargetsUnit = m_pendingTargetsUnit;
                u.CastTargetUnitId = m_pendingTargetUnitId;
                u.CastTargetX = m_pendingTargetX;
                u.CastTargetY = m_pendingTargetY;
                u.CastAoERadius = m_pendingAoERadius;
                u.HasActedThisTurn = true;

                reason = string.Format("Conjuração iniciada: {0} (Tempo de Carga: {1} Ticks).", m_pendingSkillName, u.CastingTicksRemaining);
            }

            m_lblStatus.Text = reason;
            m_targetingMode = TargetingMode.None;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();

            SetTacticalState(TacticalMenuState.MainMenu);
            UpdateAllViews();
        }

        private void OnBtnCancelForecastClick(object sender, EventArgs e)
        {
            SetTacticalState(TacticalMenuState.ActSelectAction);
        }

        private void OnBtnTacWaitClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }
            if (m_app.ActiveTurnUnitId == null) return;

            SetTacticalState(TacticalMenuState.WaitSelectFacing);
        }

        private void FinishTurnWithFacing(UnitFacing8? facing)
        {
            if (m_app.ActiveTurnUnitId == null) return;
            string finishedUnitId = m_app.ActiveTurnUnitId;
            CancelTargetingMode();

            string reason;
            bool ok = m_app.CommandEndTurn(finishedUnitId, facing, out reason);
            m_lblStatus.Text = reason;

            SetTacticalState(TacticalMenuState.MainMenu);
            UpdateAllViews();
        }

        private void OnBtnTacStatusClick(object sender, EventArgs e)
        {
            m_tabControl.SelectedTab = m_tabControl.TabPages[1];
        }

        // ================================================================
        // ORDEM DE TURNOS LATERAL (AT LIST ESTILO FFT)
        // ================================================================
        private void OnAtListPanelPaint(object sender, PaintEventArgs e)
        {
            Graphics g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;

            // Fundo e borda do painel lateral
            using (SolidBrush bg = new SolidBrush(Color.FromArgb(18, 20, 26)))
            {
                g.FillRectangle(bg, 0, 0, m_atListPanel.Width, m_atListPanel.Height);
            }

            // Cabeçalho AT
            using (SolidBrush hbg = new SolidBrush(Color.FromArgb(28, 34, 46)))
            using (Pen hpen = new Pen(Color.FromArgb(50, 60, 80), 1f))
            using (Font hfont = new Font("Segoe UI", 8f, FontStyle.Bold))
            using (Brush hbrush = new SolidBrush(Color.FromArgb(240, 220, 140)))
            {
                g.FillRectangle(hbg, 4, 4, m_atListPanel.Width - 8, 24);
                g.DrawRectangle(hpen, 4, 4, m_atListPanel.Width - 8, 24);
                g.DrawString("ORDEM AT", hfont, hbrush, 22, 9);
            }

            if (m_app == null || m_app.Units == null) return;

            // Montar lista de unidades ordenadas por prioridade de turno
            List<BattleUnitState> sortedUnits = new List<BattleUnitState>();
            BattleUnitState activeUnit = null;

            foreach (var kvp in m_app.Units)
            {
                if (kvp.Key == m_app.ActiveTurnUnitId)
                {
                    activeUnit = kvp.Value;
                }
                else
                {
                    sortedUnits.Add(kvp.Value);
                }
            }

            // Ordenar por CT decrescente
            sortedUnits.Sort(delegate(BattleUnitState a, BattleUnitState b) {
                return b.CT.CompareTo(a.CT);
            });

            if (activeUnit != null)
            {
                sortedUnits.Insert(0, activeUnit);
            }

            int cardY = 34;
            int cardH = 64;
            int cardW = m_atListPanel.Width - 8;

            using (Font codeFont = new Font("Segoe UI", 9f, FontStyle.Bold))
            using (Font infoFont = new Font("Segoe UI", 7f, FontStyle.Regular))
            using (Font ctFont = new Font("Consolas", 7f, FontStyle.Bold))
            {
                for (int i = 0; i < sortedUnits.Count && cardY + cardH < m_atListPanel.Height; i++)
                {
                    BattleUnitState u = sortedUnits[i];
                    bool isActive = (u.Character.Id == m_app.ActiveTurnUnitId);
                    bool isDead = (!u.IsAlive || u.Character.CurrentHP <= 0);

                    Rectangle rect = new Rectangle(4, cardY, cardW, cardH);

                    Color cardBg = isDead ? Color.FromArgb(28, 28, 32) :
                                   isActive ? Color.FromArgb(190, 30, 45) :
                                   (u.TeamId == 1 ? Color.FromArgb(24, 42, 68) : Color.FromArgb(64, 30, 36));

                    Color borderCol = isDead ? Color.FromArgb(60, 60, 65) :
                                      isActive ? Color.FromArgb(255, 60, 80) :
                                      (u.TeamId == 1 ? Color.FromArgb(40, 95, 170) : Color.FromArgb(170, 50, 60));

                    using (SolidBrush b = new SolidBrush(cardBg))
                    using (Pen p = new Pen(borderCol, isActive ? 2.5f : 1f))
                    {
                        g.FillRectangle(b, rect);
                        g.DrawRectangle(p, rect);
                    }

                    // Token e Nome
                    string code = u.TokenCode != null ? u.TokenCode : u.Character.Id;
                    Brush textBrush = isDead ? Brushes.Gray : Brushes.White;
                    g.DrawString(code, codeFont, textBrush, 8, cardY + 4);

                    if (isActive)
                    {
                        using (Brush starBrush = new SolidBrush(Color.Gold))
                        {
                            g.DrawString("★ VEZ", infoFont, starBrush, 58, cardY + 5);
                        }
                    }
                    else if (isDead)
                    {
                        using (Brush skullBrush = new SolidBrush(Color.Red))
                        {
                            g.DrawString("☠ KO", infoFont, skullBrush, 58, cardY + 5);
                        }
                    }

                    // Classe / HP
                    string jobName = u.Character.CurrentJob.ToString();
                    if (jobName.Length > 12) jobName = jobName.Substring(0, 11) + "..";
                    g.DrawString(jobName, infoFont, isDead ? Brushes.DarkGray : Brushes.LightGray, 8, cardY + 22);

                    string hpStr = string.Format("HP: {0}/{1}", u.Character.CurrentHP, u.Character.MaxHP);
                    g.DrawString(hpStr, infoFont, isDead ? Brushes.DarkGray : Brushes.LightGreen, 8, cardY + 35);

                    // Barra de CT
                    int barW = cardW - 12;
                    int barH = 7;
                    int fillW = (int)Math.Max(0, Math.Min(barW, (u.CT / 100.0f) * barW));

                    using (SolidBrush barBg = new SolidBrush(Color.FromArgb(10, 12, 16)))
                    using (SolidBrush barFill = new SolidBrush(isActive ? Color.Gold : (u.CT >= 100 ? Color.Cyan : Color.FromArgb(70, 160, 240))))
                    {
                        g.FillRectangle(barBg, 6, cardY + 50, barW, barH);
                        if (!isDead && fillW > 0)
                        {
                            g.FillRectangle(barFill, 6, cardY + 50, fillW, barH);
                        }
                        g.DrawRectangle(Pens.Black, 6, cardY + 50, barW, barH);
                    }

                    // Se estiver conjurando, desenhar tag de carga
                    if (u.CastingTicksRemaining > 0)
                    {
                        using (SolidBrush castBg = new SolidBrush(Color.FromArgb(90, 40, 120)))
                        using (Brush castBr = new SolidBrush(Color.Yellow))
                        {
                            g.FillRectangle(castBg, cardW - 32, cardY + 20, 28, 14);
                            g.DrawString("⏳" + u.CastingTicksRemaining, infoFont, castBr, cardW - 30, cardY + 21);
                        }
                    }

                    cardY += cardH + 5;
                }
            }
        }

        private void OnAtListPanelMouseClick(object sender, MouseEventArgs e)
        {
            if (m_app == null || m_app.Units == null) return;
            int cardH = 64 + 5;
            int clickedIdx = (e.Y - 34) / cardH;

            List<BattleUnitState> list = new List<BattleUnitState>(m_app.Units.Values);
            list.Sort(delegate(BattleUnitState a, BattleUnitState b) {
                if (a.Character.Id == m_app.ActiveTurnUnitId) return -1;
                if (b.Character.Id == m_app.ActiveTurnUnitId) return 1;
                return b.CT.CompareTo(a.CT);
            });

            if (clickedIdx >= 0 && clickedIdx < list.Count)
            {
                m_selectedUnitId = list[clickedIdx].Character.Id;
                m_tabControl.SelectedTab = m_tabControl.TabPages[1];
                UpdateInspectorView();
            }
        }

        // ================================================================
        // EXPORTAÇÃO INTEGRAL DE LOGS EM TXT (DESKTOP)
        // ================================================================
        private void OnBtnExportFullLogClick(object sender, EventArgs e)
        {
            try
            {
                string desktopPath = Environment.GetFolderPath(Environment.SpecialFolder.Desktop);
                string fileName = string.Format("SfNL_LOG_BATALHA_{0}.txt", DateTime.Now.ToString("yyyyMMdd_HHmmss"));
                string fullPath = Path.Combine(desktopPath, fileName);

                using (StreamWriter sw = new StreamWriter(fullPath, false, System.Text.Encoding.UTF8))
                {
                    sw.WriteLine("====================================================================");
                    sw.WriteLine("  SANGUE DE FERA, NOME DE LENDA (SfNL) — RELATÓRIO COMPLETO DE BATALHA");
                    sw.WriteLine("====================================================================");
                    sw.WriteLine("Data / Hora do Registro: " + DateTime.Now.ToString("dd/MM/yyyy HH:mm:ss"));
                    sw.WriteLine("Estado Atual da Batalha: " + m_app.State);
                    sw.WriteLine("Relógio Global (Clockticks): T+" + m_app.Engine.CurrentClocktick);
                    int h = m_app.Engine.CurrentClocktick / 60;
                    int m = m_app.Engine.CurrentClocktick % 60;
                    sw.WriteLine(string.Format("Tempo Decorrido Simulado: {0:D2}h {1:D2}m", h, m));
                    sw.WriteLine("Rodada Atual: " + m_app.CurrentRound);
                    sw.WriteLine("Saldo no Banco B (Aions Atmosféricos): " + m_app.Engine.Atmosphere.BankB_Aions);
                    sw.WriteLine();

                    sw.WriteLine("--------------------------------------------------------------------");
                    sw.WriteLine("  FICHAS E STATUS ATUAL DOS COMBATENTES");
                    sw.WriteLine("--------------------------------------------------------------------");
                    foreach (var kvp in m_app.Units)
                    {
                        BattleUnitState u = kvp.Value;
                        sw.WriteLine(string.Format("[{0}] {1} (Equipe {2}):", u.TokenCode, u.Character.Name, u.TeamId));
                        sw.WriteLine(string.Format("   HP: {0}/{1} | Aions: {2} | CT: {3}/100 | Pos: ({4},{5}) | Vivo: {6}",
                            u.Character.CurrentHP, u.Character.MaxHP, u.Character.CurrentAions, u.CT, u.GridX, u.GridY, u.IsAlive));
                        sw.WriteLine(string.Format("   Atributos: PA={0}, MA={1}, Spd={2}, Move={3}, Jump={4}, Def={5}",
                            u.Character.PA, u.Character.MA, u.Character.Speed, u.Character.Move, u.Character.Jump, u.Character.BasePhysicalDefense));
                        sw.WriteLine();
                    }

                    sw.WriteLine("--------------------------------------------------------------------");
                    sw.WriteLine("  HISTÓRICO INTEGRAL DE EVENTOS DE TELEMETRIA");
                    sw.WriteLine("--------------------------------------------------------------------");
                    for (int i = 0; i < m_lstEvents.Items.Count; i++)
                    {
                        sw.WriteLine(m_lstEvents.Items[i].ToString());
                    }
                    sw.WriteLine();
                    sw.WriteLine("Fim do Relatório Oficial SfNL V109.");
                }

                MessageBox.Show("Relatório de Batalha exportado com sucesso para a Área de Trabalho!\n\nArquivo:\n" + fullPath,
                    "Exportação Concluída", MessageBoxButtons.OK, MessageBoxIcon.Information);

                System.Diagnostics.Process.Start("notepad.exe", fullPath);
            }
            catch (Exception ex)
            {
                MessageBox.Show("Erro ao exportar relatório: " + ex.Message, "Falha na Exportação", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }
"""

code = code[:move_start_idx] + tactical_methods + code[end_turn_end_idx:]
print("A. Métodos táticos substituídos com sucesso!")

# ====================================================================
# B. Atualizar DrawBoard3D para renderizar o AoE em Laranja
# ====================================================================
aoe_check = "if (isHighlighted)"
new_aoe_check = """// Destaque de Área de Efeito AoE (Laranja Fluorescente)
                    if (m_hoverAoECoords.Contains(coordKey))
                    {
                        using (SolidBrush aoeFill = new SolidBrush(Color.FromArgb(215, 255, 140, 20)))
                        {
                            g.FillPolygon(aoeFill, topFace);
                        }
                        using (Pen aoePen = new Pen(Color.FromArgb(255, 255, 220, 50), 2.2f))
                        {
                            g.DrawPolygon(aoePen, topFace);
                        }
                    }
                    else if (isHighlighted)"""

if aoe_check in code:
    code = code.replace(aoe_check, new_aoe_check, 1)
    print("B. Destaque de AoE em Laranja adicionado a DrawBoard3D!")
else:
    print("AVISO: aoe_check não encontrado em DrawBoard3D!")

# ====================================================================
# C. Atualizar DrawCharacterCube3D para Cubo Preto ☠ e Marcador de Carga ⏳
# ====================================================================
cube_dead_target = """            if (!unit.IsAlive)
            {
                teamTop = Color.FromArgb(90, 90, 90);
                teamLeft = Color.FromArgb(70, 70, 70);
                teamRight = Color.FromArgb(50, 50, 50);
            }"""

cube_dead_replacement = """            if (!unit.IsAlive || unit.Character.CurrentHP <= 0)
            {
                teamTop = Color.FromArgb(28, 28, 30);
                teamLeft = Color.FromArgb(20, 20, 22);
                teamRight = Color.FromArgb(14, 14, 16);
            }"""

if cube_dead_target in code:
    code = code.replace(cube_dead_target, cube_dead_replacement, 1)
    print("C1. Cubo do Personagem Morto atualizado para Preto Absoluto!")

cube_vez_target = """            // Tag "VEZ" no topo
            if (isActiveTurn)
            {
                using (Font tagFont = new Font("Segoe UI", 6.8f, FontStyle.Bold))
                using (Brush tagBrush = new SolidBrush(Color.Gold))
                {
                    g.DrawString("★ VEZ", tagFont, tagBrush, cx - 14, topCy - ch - 16);
                }
            }"""

cube_vez_replacement = """            // Tag "VEZ" no topo
            if (isActiveTurn)
            {
                using (Font tagFont = new Font("Segoe UI", 7.2f, FontStyle.Bold))
                using (Brush tagBrush = new SolidBrush(Color.Gold))
                {
                    g.DrawString("★ VEZ", tagFont, tagBrush, cx - 14, topCy - ch - 18);
                }
            }

            // Marcador de Morte (Caveira ☠)
            if (!unit.IsAlive || unit.Character.CurrentHP <= 0)
            {
                using (Font skullFont = new Font("Segoe UI", 11f, FontStyle.Bold))
                using (Brush skullBrush = new SolidBrush(Color.Red))
                {
                    g.DrawString("☠", skullFont, skullBrush, cx - 8, topCy - ch - 14);
                }
            }

            // Marcador de Tempo de Carga sobre a Cabeça: ⏳ [Magia] X Ticks
            if (unit.CastingTicksRemaining > 0 && !string.IsNullOrEmpty(unit.ActiveCastingSkill))
            {
                string castText = string.Format("⏳ [{0}] {1} Ticks", unit.ActiveCastingSkill, unit.CastingTicksRemaining);
                using (Font castFont = new Font("Segoe UI", 7.5f, FontStyle.Bold))
                {
                    SizeF csz = g.MeasureString(castText, castFont);
                    float bx = cx - (csz.Width / 2f);
                    float by = topCy - ch - 32;

                    using (SolidBrush cbBg = new SolidBrush(Color.FromArgb(95, 30, 130)))
                    using (Pen cbPen = new Pen(Color.FromArgb(240, 200, 80), 1.2f))
                    using (Brush cbTxt = new SolidBrush(Color.White))
                    {
                        g.FillRectangle(cbBg, bx - 3, by - 2, csz.Width + 6, csz.Height + 4);
                        g.DrawRectangle(cbPen, bx - 3, by - 2, csz.Width + 6, csz.Height + 4);
                        g.DrawString(castText, castFont, cbTxt, bx, by);
                    }
                }
            }"""

if cube_vez_target in code:
    code = code.replace(cube_vez_target, cube_vez_replacement, 1)
    print("C2. Caveira e Marcador de Carga ⏳ adicionados ao cubo 3D!")

# ====================================================================
# D. Atualizar OnBoardPanelMouseMove para calcular AoE dinamicamente
# ====================================================================
mouse_move_target = """        private void OnBoardPanelMouseMove(object sender, MouseEventArgs e)
        {
            int hx, hy;
            if (TryGetCellAt3D(e.X, e.Y, out hx, out hy))
            {
                m_hoveredCellX = hx;
                m_hoveredCellY = hy;
            }
            else
            {
                m_hoveredCellX = -1;
                m_hoveredCellY = -1;
            }
        }"""

mouse_move_replacement = """        private void OnBoardPanelMouseMove(object sender, MouseEventArgs e)
        {
            int hx, hy;
            if (TryGetCellAt3D(e.X, e.Y, out hx, out hy))
            {
                m_hoveredCellX = hx;
                m_hoveredCellY = hy;

                if (m_tacticalState == TacticalMenuState.ActSelectTarget && m_highlightedCoords.Contains(hx + "," + hy))
                {
                    m_hoverAoECoords.Clear();
                    if (m_pendingAoERadius > 0)
                    {
                        TacticalGridCell centerCell = m_app.Board.GetCell(hx, hy);
                        int cz = centerCell != null ? centerCell.ElevationZ : 0;

                        for (int dx = -m_pendingAoERadius; dx <= m_pendingAoERadius; dx++)
                        {
                            for (int dy = -m_pendingAoERadius; dy <= m_pendingAoERadius; dy++)
                            {
                                if (Math.Abs(dx) + Math.Abs(dy) <= m_pendingAoERadius)
                                {
                                    int tx = hx + dx;
                                    int ty = hy + dy;
                                    if (tx >= 0 && tx < 10 && ty >= 0 && ty < 10)
                                    {
                                        TacticalGridCell tc = m_app.Board.GetCell(tx, ty);
                                        if (tc != null && Math.Abs(tc.ElevationZ - cz) <= 2)
                                        {
                                            m_hoverAoECoords.Add(tx + "," + ty);
                                        }
                                    }
                                }
                            }
                        }
                    }
                    else
                    {
                        m_hoverAoECoords.Add(hx + "," + hy);
                    }
                    m_boardPanel.Invalidate();
                }
            }
            else
            {
                m_hoveredCellX = -1;
                m_hoveredCellY = -1;
                if (m_hoverAoECoords.Count > 0)
                {
                    m_hoverAoECoords.Clear();
                    m_boardPanel.Invalidate();
                }
            }
        }"""

if mouse_move_target in code:
    code = code.replace(mouse_move_target, mouse_move_replacement, 1)
    print("D. Hover AoE dinâmico adicionado a OnBoardPanelMouseMove!")

# ====================================================================
# E. Atualizar OnBoardPanelMouseClick para os Modos Táticos
# ====================================================================
mouse_click_start = code.find("        private void OnBoardPanelMouseClick(object sender, MouseEventArgs e)")
mouse_click_end = code.find("        private void UpdateAllViews()")

new_mouse_click = """        private void OnBoardPanelMouseClick(object sender, MouseEventArgs e)
        {
            int clickedX, clickedY;
            bool hit = m_is3DView ? TryGetCellAt3D(e.X, e.Y, out clickedX, out clickedY) : false;

            if (!hit) return;

            string coordKey = clickedX + "," + clickedY;

            // 1. Estado de Movimento: clicar no quadrado azul move e pede confirmação com Desfazer
            if (m_tacticalState == TacticalMenuState.MovingSelectTarget)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    string reason;
                    if (m_app.CommandMove(m_app.ActiveTurnUnitId, clickedX, clickedY, out reason))
                    {
                        m_lblStatus.Text = reason;
                        m_highlightedCoords.Clear();
                        SetTacticalState(TacticalMenuState.MoveConfirm);
                        m_boardPanel.Invalidate();
                    }
                    else
                    {
                        m_lblStatus.Text = "Movimento bloqueado: " + reason;
                    }
                }
                return;
            }

            // 2. Estado de Mira (Act Target): selecionar alvo de ataque ou magia
            if (m_tacticalState == TacticalMenuState.ActSelectTarget)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    m_pendingTargetX = clickedX;
                    m_pendingTargetY = clickedY;
                    m_pendingTargetUnitId = FindTargetUnitIdAt(clickedX, clickedY);

                    if (m_pendingSkillName == "Ataque Físico")
                    {
                        if (m_pendingTargetUnitId == null)
                        {
                            m_lblStatus.Text = "Selecione uma unidade inimiga como alvo do ataque físico.";
                            return;
                        }
                        m_pendingAttackPreview = m_app.PreviewAttack(m_app.ActiveTurnUnitId, m_pendingTargetUnitId);
                        m_pendingTargetsUnit = true;
                        ShowForecastForPendingTarget();
                    }
                    else
                    {
                        // Para magias em área com carga
                        if (m_pendingAoERadius > 0)
                        {
                            SetTacticalState(TacticalMenuState.TargetTypePrompt);
                        }
                        else
                        {
                            m_pendingTargetsUnit = (m_pendingTargetUnitId != null);
                            ShowForecastForPendingTarget();
                        }
                    }
                    m_boardPanel.Invalidate();
                }
                return;
            }

            // 3. Inspeção padrão ao clicar em qualquer célula
            m_selectedCellX = clickedX;
            m_selectedCellY = clickedY;
            string occupant = FindTargetUnitIdAt(clickedX, clickedY);
            if (occupant != null)
            {
                m_selectedUnitId = occupant;
                m_tabControl.SelectedTab = m_tabControl.TabPages[1];
            }
            UpdateAllViews();
        }
"""

if mouse_click_start != -1 and mouse_click_end != -1:
    code = code[:mouse_click_start] + new_mouse_click + code[mouse_click_end:]
    print("E. OnBoardPanelMouseClick atualizado para suporte tático!")

# ====================================================================
# F. Atualizar UpdateAllViews com Relógio Digital e Atualização da AT List
# ====================================================================
update_views_target = """        private void UpdateAllViews()
        {
            UpdateInspectorView();
            UpdateCombatPreviewView();
            UpdateEconomyAndTimelineView();
            UpdateEventsView();
            UpdateUnitsListView();
            m_boardPanel.Invalidate();
        }"""

update_views_replacement = """        private void UpdateAllViews()
        {
            // Atualizar Relógio Digital de Horas / Clockticks
            if (m_app != null && m_app.Engine != null)
            {
                int ticks = m_app.Engine.CurrentClocktick;
                int hours = ticks / 60;
                int mins = ticks % 60;
                m_lblBattleClock.Text = string.Format("⏱ TEMPO: {0:D2}h {1:D2}m · TICK T+{2} · RODADA {3}",
                    hours, mins, ticks, m_app.CurrentRound);
            }

            UpdateInspectorView();
            UpdateCombatPreviewView();
            UpdateEconomyAndTimelineView();
            UpdateEventsView();
            UpdateUnitsListView();

            SetTacticalState(m_tacticalState);

            m_atListPanel.Invalidate();
            m_boardPanel.Invalidate();
        }"""

if update_views_target in code:
    code = code.replace(update_views_target, update_views_replacement, 1)
    print("F. Relógio Digital e AT List adicionados a UpdateAllViews!")

with io.open(runner_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Todas as etapas aplicadas com sucesso! Linhas:", len(code.splitlines()))
