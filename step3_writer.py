import io

runner_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with io.open(runner_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. UpdateAllViews
target_update_views = """        private void UpdateAllViews()
        {
            m_boardPanel.Invalidate();

            UpdateInspectorView();
            UpdateCombatPreviewView();
            UpdateEconomyAndTimelineView();
            UpdateEventsView();
        }"""

replacement_update_views = """        private void UpdateAllViews()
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

            SetTacticalState(m_tacticalState);

            UpdateInspectorView();
            UpdateCombatPreviewView();
            UpdateEconomyAndTimelineView();
            UpdateEventsView();
            UpdateUnitsListView();

            m_atListPanel.Invalidate();
            m_boardPanel.Invalidate();
        }"""

if target_update_views in code:
    code = code.replace(target_update_views, replacement_update_views, 1)
    print("UpdateAllViews substituído com sucesso!")
else:
    print("AVISO: target_update_views não encontrado com precisão exata, procurando alternativo...")
    idx = code.find("private void UpdateAllViews()")
    if idx != -1:
        end_idx = code.find("}", idx) + 1
        code = code[:idx] + replacement_update_views.strip() + code[end_idx:]
        print("UpdateAllViews substituído via index!")

# 2. OnBoardPanelMouseMove
idx_mm = code.find("private void OnBoardPanelMouseMove(object sender, MouseEventArgs e)")
if idx_mm != -1:
    end_mm = code.find("private bool TryGetCellAt3D", idx_mm)
    if end_mm != -1:
        new_mouse_move = """private void OnBoardPanelMouseMove(object sender, MouseEventArgs e)
        {
            if (m_is3DView)
            {
                int hx, hy;
                if (TryGetCellAt3D(e.X, e.Y, out hx, out hy))
                {
                    if (hx != m_hoveredCellX || hy != m_hoveredCellY)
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
                        }
                        else if (m_hoverAoECoords.Count > 0)
                        {
                            m_hoverAoECoords.Clear();
                        }
                        m_boardPanel.Invalidate();
                    }
                }
                else
                {
                    if (m_hoveredCellX != -1 || m_hoveredCellY != -1 || m_hoverAoECoords.Count > 0)
                    {
                        m_hoveredCellX = -1;
                        m_hoveredCellY = -1;
                        m_hoverAoECoords.Clear();
                        m_boardPanel.Invalidate();
                    }
                }
            }
        }

        """
        code = code[:idx_mm] + new_mouse_move + code[end_mm:]
        print("OnBoardPanelMouseMove substituído com sucesso!")

with io.open(runner_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Etapa 3 aplicada com sucesso!")
