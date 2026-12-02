// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Componente Unity do Laboratório de Batalhas Táticas (Camada 3 - Apresentação Provisória)
// ============================================================================

namespace SfNL.UI.Sandbox
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using UnityEngine;
    using SfNL.Core.Application;
    using SfNL.Core.Atmosphere;
    using SfNL.Core.Board;
    using SfNL.Core.Data;
    using SfNL.Core.Items;
    using SfNL.Core.Jobs;
    using SfNL.Core.Rules;
    using SfNL.Core.Skills;
    using SfNL.Core.Telemetry;

    public class SfNL_BattleSandbox : MonoBehaviour
    {
        private BattleApplication m_app;
        private BattleLogWriter m_logWriter;

        private string m_selectedUnitId = null;
        private int m_selectedCellX = -1;
        private int m_selectedCellY = -1;
        private string m_inspectionText = "Selecione uma unidade ou célula para inspecionar.";
        private string m_statusMessage = "SfNL Battle Sandbox V109 pronto. Clique em 'Iniciar Batalha'.";

        // Modo de seleção e sinalização de alcance estilo FFT
        public enum TargetingMode { None, Move, Attack, Skill }
        private TargetingMode m_targetingMode = TargetingMode.None;
        private string m_pendingSkillName = null;
        private HashSet<string> m_highlightedCoords = new HashSet<string>();

        // Modo de controle automático
        private bool m_autoPlay = false;
        private float m_autoPlayTimer = 0f;
        private float m_autoPlayInterval = 0.5f;

        private void Awake()
        {
            InitializeSandboxEncounter();
        }

        public void InitializeSandboxEncounter()
        {
            string encId = "SANDBOX_" + DateTime.UtcNow.ToString("yyyyMMdd_HHmmss");
            string logBaseDir = Application.dataPath;
            m_logWriter = new BattleLogWriter(logBaseDir, encId);

            m_app = new BattleApplication(encId, 10, 10, 12345, m_logWriter);

            // 1. Rio Central de Água (Coluna X = 3)
            for (int y = 0; y < 10; y++)
            {
                m_app.Board.GetCell(3, y).Surface = SurfaceType.Agua;
            }

            // 2. Elevações (Z = 1, 2, 3)
            for (int y = 2; y <= 7; y++)
            {
                m_app.Board.SetCell(6, y, SurfaceType.Pedra, 1);
                m_app.Board.SetCell(7, y, SurfaceType.Pedra, 1);
            }
            m_app.Board.SetCell(7, 3, SurfaceType.Pedra, 2);
            m_app.Board.SetCell(7, 4, SurfaceType.Pedra, 2);
            m_app.Board.SetCell(7, 5, SurfaceType.Pedra, 2);
            m_app.Board.SetCell(8, 4, SurfaceType.Pedra, 3);
            m_app.Board.SetCell(8, 5, SurfaceType.Pedra, 3);

            m_app.Board.SetCell(1, 2, SurfaceType.Terra, 1);
            m_app.Board.SetCell(1, 7, SurfaceType.Terra, 1);
            m_app.Board.GetCell(4, 4).Surface = SurfaceType.Obstaculo;
            m_app.Board.GetCell(4, 4).IsWalkable = false;

            // Equipe 1 (Aliados - Azul)
            var darin = CharacterFactory.CreateCanonicalCharacter("DARIN", "Darin", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador, m_logWriter);
            var melissa = CharacterFactory.CreateCanonicalCharacter("MELISSA", "Melissa", RaceType.Elfico, OficioId.Mago, 10, PhysiologyTag.Desconexo, m_logWriter);
            var naomi = CharacterFactory.CreateCanonicalCharacter("NAOMI", "Naomi", RaceType.Naga, OficioId.Alquimista, 10, PhysiologyTag.Inalador, m_logWriter);

            m_app.AddUnit(darin, 1, 1, 2, UnitFacing8.East, "C01");
            m_app.AddUnit(melissa, 1, 1, 4, UnitFacing8.East, "M01");
            m_app.AddUnit(naomi, 1, 1, 6, UnitFacing8.East, "N01");

            // Equipe 2 (Inimigos - Vermelho)
            var berserk = CharacterFactory.CreateCanonicalCharacter("BERSERK", "Gorgoroth", RaceType.Oni, OficioId.Soldado, 10, PhysiologyTag.Exalador, m_logWriter);
            var merc = CharacterFactory.CreateCanonicalCharacter("MERC", "Sylvana", RaceType.Elfico, OficioId.Arqueiro, 10, PhysiologyTag.Desconexo, m_logWriter);
            var arcano = CharacterFactory.CreateCanonicalCharacter("ARCANO", "Sariha", RaceType.Naga, OficioId.Mago, 10, PhysiologyTag.Inalador, m_logWriter);

            m_app.AddUnit(berserk, 2, 8, 2, UnitFacing8.West, "K01");
            m_app.AddUnit(merc, 2, 8, 4, UnitFacing8.West, "A01");
            m_app.AddUnit(arcano, 2, 8, 6, UnitFacing8.West, "N02");

            // Iniciar batalha e selecionar automaticamente o combatente com CT >= 100
            m_app.StartBattle();
            m_app.AdvanceToNextTurn();
            SyncActiveTurnSelection();
        }

        private void SyncActiveTurnSelection()
        {
            if (m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
            {
                m_selectedUnitId = m_app.ActiveTurnUnitId;
                var activeUnit = m_app.Units[m_selectedUnitId];
                m_selectedCellX = activeUnit.GridX;
                m_selectedCellY = activeUnit.GridY;
                InspectSelectedUnit();
                string teamLabel = activeUnit.TeamId == 1 ? "Equipe 1 [Aliado]" : "Equipe 2 [Inimigo]";
                m_statusMessage = string.Format("TURNO ATIVO: {0} ({1}) — {2}! Escolha 'Mover' ou 'Ataque Físico'.",
                    activeUnit.Character.Name, activeUnit.TokenCode, teamLabel);
            }
        }

        private void Update()
        {
            if (m_autoPlay && m_app != null && m_app.State == BattleState.InProgress)
            {
                m_autoPlayTimer += Time.deltaTime;
                if (m_autoPlayTimer >= m_autoPlayInterval)
                {
                    m_autoPlayTimer = 0f;
                    ExecuteNextAutoStep();
                }
            }
        }

        private void ExecuteNextAutoStep()
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
            }
            else
            {
                SfNL.Core.AI.SimpleTestAi.ExecuteTurn(m_app, m_app.ActiveTurnUnitId);
            }
        }

        private void OnDestroy()
        {
            if (m_logWriter != null)
            {
                m_logWriter.Close();
            }
        }

        private void OnGUI()
        {
            // Barra de título e status superior
            GUI.Box(new Rect(10, 10, 1200, 35), "SfNL — BATTLE SANDBOX V109 · TABULEIRO TÁTICO EXPERIMENTAL");
            GUI.Label(new Rect(20, 45, 800, 25), "Status: " + m_statusMessage);

            // 1. Painel de Controle de Tempo e Batalha (Esquerda Superior)
            DrawControlPanel(new Rect(10, 75, 260, 220));

            // 2. Tabuleiro Tático 12x12 (Centro)
            DrawTacticalBoard(new Rect(280, 75, 520, 520));

            // 3. Painel de Informações Globais e Timeline (Direita)
            DrawGlobalAndTimelinePanel(new Rect(810, 75, 400, 240));

            // 4. Painel de Inspeção da Unidade Selecionada (Direita Inferior)
            DrawUnitInspectorPanel(new Rect(810, 325, 400, 370));

            // 5. Painel de Comandos de Batalha (Esquerda Inferior)
            DrawCommandsPanel(new Rect(10, 305, 260, 290));
        }

        private void DrawControlPanel(Rect area)
        {
            GUI.BeginGroup(area, GUI.skin.box);
            GUI.Label(new Rect(10, 5, 240, 25), "<b>CONTROLE DE TEMPO (Seção 9)</b>");

            if (m_app.State == BattleState.NotStarted)
            {
                if (GUI.Button(new Rect(10, 30, 240, 30), "Iniciar Batalha"))
                {
                    m_app.StartBattle();
                    m_statusMessage = "Batalha iniciada. Rateio N processado.";
                }
            }
            else
            {
                if (GUI.Button(new Rect(10, 30, 115, 30), "Avançar 1 Tick"))
                {
                    m_app.AdvanceOneClocktick();
                    m_statusMessage = "Clocktick avançado para " + m_app.Clocktick;
                }

                if (GUI.Button(new Rect(135, 30, 115, 30), "Próximo Turno"))
                {
                    bool ok = m_app.AdvanceToNextTurn();
                    m_statusMessage = ok ? "Turno de: " + m_app.ActiveTurnUnitId : "Avanço concluído.";
                }

                if (GUI.Button(new Rect(10, 65, 115, 30), m_autoPlay ? "Pausar Auto" : "Auto-Play"))
                {
                    m_autoPlay = !m_autoPlay;
                    m_statusMessage = m_autoPlay ? "Auto-Play ativado." : "Auto-Play pausado.";
                }

                if (GUI.Button(new Rect(135, 65, 115, 30), "Passo IA"))
                {
                    ExecuteNextAutoStep();
                }

                if (GUI.Button(new Rect(10, 100, 240, 30), "Reiniciar Encontro"))
                {
                    m_autoPlay = false;
                    InitializeSandboxEncounter();
                }
            }

            GUI.Label(new Rect(10, 140, 240, 20), "Estado: " + m_app.State);
            GUI.Label(new Rect(10, 160, 240, 20), "Clocktick Global: " + m_app.Clocktick);
            GUI.Label(new Rect(10, 180, 240, 20), "Rodada: " + m_app.GlobalRound);
            GUI.Label(new Rect(10, 200, 240, 20), "Turno Atual: " + (m_app.ActiveTurnUnitId ?? "Nenhum"));

            GUI.EndGroup();
        }

        private void DrawTacticalBoard(Rect area)
        {
            GUI.BeginGroup(area, GUI.skin.box);
            float cellSize = 46f;
            float offsetX = 30f;
            float offsetY = 30f;

            // Cabeçalho de colunas (A a J)
            for (int col = 0; col < 10; col++)
            {
                char c = (char)('A' + col);
                GUI.Label(new Rect(offsetX + (col * cellSize) + (cellSize / 2) - 5, 5, cellSize, 20), c.ToString());
            }

            // Cabeçalho de linhas (1 a 10)
            for (int row = 0; row < 10; row++)
            {
                GUI.Label(new Rect(5, offsetY + (row * cellSize) + 12, 25, 20), (row + 1).ToString());
            }

            // Células do tabuleiro 10x10
            for (int x = 0; x < 10; x++)
            {
                for (int y = 0; y < 10; y++)
                {
                    var cell = m_app.Board.GetCell(x, y);
                    Rect cellRect = new Rect(offsetX + (x * cellSize), offsetY + (y * cellSize), cellSize - 2, cellSize - 2);

                    string coordKey = x + "," + y;
                    bool isHighlighted = m_highlightedCoords.Contains(coordKey);

                    // Cor de fundo do terreno ou sinalização de alcance estilo FFT
                    Color prevBg = GUI.backgroundColor;

                    if (isHighlighted)
                    {
                        if (m_targetingMode == TargetingMode.Move)
                        {
                            // Azul Fluorescente / Cyan Elétrico estilo FFT
                            GUI.backgroundColor = new Color(0.0f, 0.85f, 1.0f);
                        }
                        else
                        {
                            // Vermelho Fluorescente / Neon Ruby estilo FFT
                            GUI.backgroundColor = new Color(1.0f, 0.15f, 0.25f);
                        }
                    }
                    else
                    {
                        GUI.backgroundColor = GetSurfaceColor(cell.Surface);
                    }

                    string occupantId = cell.OccupantUnitId;
                    string cellLabel = "";

                    if (!string.IsNullOrEmpty(occupantId) && m_app.Units.ContainsKey(occupantId))
                    {
                        var u = m_app.Units[occupantId];
                        cellLabel = u.TokenCode;
                        if (!isHighlighted)
                        {
                            GUI.backgroundColor = (u.TeamId == 1) ? new Color(0.3f, 0.5f, 1.0f) : new Color(1.0f, 0.3f, 0.3f);
                        }
                        if (m_app.ActiveTurnUnitId == occupantId)
                        {
                            cellLabel = "[" + cellLabel + "]";
                        }
                    }
                    else if (cell.ElevationZ > 0)
                    {
                        cellLabel = "z" + cell.ElevationZ;
                    }

                    if (GUI.Button(cellRect, cellLabel))
                    {
                        OnCellClicked(x, y);
                    }

                    GUI.backgroundColor = prevBg;
                }
            }

            GUI.EndGroup();
        }

        private Color GetSurfaceColor(SurfaceType surface)
        {
            switch (surface)
            {
                case SurfaceType.Grama:     return new Color(0.3f, 0.7f, 0.3f);
                case SurfaceType.Terra:     return new Color(0.6f, 0.4f, 0.2f);
                case SurfaceType.Pedra:     return new Color(0.7f, 0.7f, 0.7f);
                case SurfaceType.Agua:      return new Color(0.2f, 0.5f, 0.9f);
                case SurfaceType.Metal:     return new Color(0.85f, 0.85f, 0.9f);
                case SurfaceType.Madeira:   return new Color(0.8f, 0.6f, 0.4f);
                case SurfaceType.Obstaculo: return new Color(0.2f, 0.2f, 0.2f);
                default: return Color.gray;
            }
        }

        private void OnCellClicked(int x, int y)
        {
            string coordKey = x + "," + y;

            // 1. MODO DE MOVIMENTO (Azul Fluorescente)
            if (m_targetingMode == TargetingMode.Move)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    string activeId = m_app.ActiveTurnUnitId;
                    string reason;
                    bool ok = m_app.CommandMove(activeId, x, y, out reason);
                    m_statusMessage = ok ? string.Format("Movido para ({0}, {1}).", x, y) : "Movimento rejeitado: " + reason;
                    CancelTargeting();
                    m_selectedCellX = x;
                    m_selectedCellY = y;
                    SyncActiveTurnSelection();
                }
                else
                {
                    m_statusMessage = "Quadrado fora do alcance de movimento! Clique no azul ou cancele.";
                }
                return;
            }

            // 2. MODO DE ATAQUE (Vermelho Fluorescente)
            if (m_targetingMode == TargetingMode.Attack)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    var cellTarget = m_app.Board.GetCell(x, y);
                    string targetId = cellTarget.OccupantUnitId;
                    if (!string.IsNullOrEmpty(targetId))
                    {
                        string reason;
                        bool ok = m_app.CommandAttack(m_app.ActiveTurnUnitId, targetId, out reason);
                        m_statusMessage = ok ? "Ataque físico realizado com sucesso!" : "Ataque rejeitado: " + reason;
                        CancelTargeting();
                        SyncActiveTurnSelection();
                    }
                    else
                    {
                        m_statusMessage = "Nenhum combatente no quadrado vermelho selecionado.";
                    }
                }
                else
                {
                    m_statusMessage = "Quadrado fora do alcance de ataque! Clique no vermelho ou cancele.";
                }
                return;
            }

            // 3. MODO DE HABILIDADE (Vermelho Fluorescente)
            if (m_targetingMode == TargetingMode.Skill)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    string activeId = m_app.ActiveTurnUnitId;
                    BattleUnitState caster = m_app.Units[activeId];
                    var cellTarget = m_app.Board.GetCell(x, y);
                    string targetId = cellTarget.OccupantUnitId;
                    BattleUnitState target = (!string.IsNullOrEmpty(targetId) && m_app.Units.ContainsKey(targetId)) ? m_app.Units[targetId] : caster;

                    var res = PrioritySkillsManager.ExecuteSkill(m_pendingSkillName, caster, target, m_app);
                    m_statusMessage = res.Message;
                    CancelTargeting();
                    SyncActiveTurnSelection();
                }
                else
                {
                    m_statusMessage = "Quadrado fora do alcance da habilidade! Clique no vermelho ou cancele.";
                }
                return;
            }

            // 4. MODO NORMAL (Seleção e Inspeção)
            m_selectedCellX = x;
            m_selectedCellY = y;
            var cell = m_app.Board.GetCell(x, y);

            if (!string.IsNullOrEmpty(cell.OccupantUnitId))
            {
                m_selectedUnitId = cell.OccupantUnitId;
                InspectSelectedUnit();
            }
            else
            {
                m_inspectionText = string.Format(CultureInfo.InvariantCulture,
                    "Célula: {0} ({1},{2})\nSuperfície: {3}\nFator G: {4:F1}\nElevação Z: {5}\nAndável: {6}",
                    cell.ChessCoordinate, x, y, cell.Surface, cell.FactorG, cell.ElevationZ, cell.IsWalkable);
            }
        }

        private void InspectSelectedUnit()
        {
            if (m_selectedUnitId == null || !m_app.Units.ContainsKey(m_selectedUnitId)) return;
            var u = m_app.Units[m_selectedUnitId];
            var c = u.Character;

            var sb = new System.Text.StringBuilder();
            sb.AppendLine("=== UNIDADE SELECIONADA ===");
            sb.AppendLine("Nome: " + c.Name + " (" + u.TokenCode + ") | Time: " + (u.TeamId == 1 ? "Aliado" : "Inimigo"));
            sb.AppendLine("Raça: " + c.OriginalRace + " | Ofício: " + c.CurrentOficio + " | LVL: " + c.Level);
            sb.AppendLine("HP: " + c.CurrentHP + " / " + c.MaxHP + " | CT: " + u.CT + " | Speed: " + c.Speed);
            sb.AppendLine("Aions Normais (A): " + c.CurrentMP + " / " + c.MaxMP + " | INL (I): " + c.CurrentINL + " / " + c.INL_Max);
            sb.AppendLine("PA: " + c.PA + " | MA: " + c.MA + " | Move: " + c.Move + " | Jump: " + c.Jump + " | DEF: " + c.PhysicalDefensePoints);
            sb.AppendLine("Moral: Ímpeto=" + c.Morale.Impeto + ", Fé=" + c.Morale.Fe + ", Fervor=" + c.Morale.Fervor);
            sb.AppendLine("Condições Ativas:");
            if (u.Conditions.Count == 0) sb.AppendLine("  (Nenhuma)");
            foreach (var cond in u.Conditions)
            {
                sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "  [{0}] {1} (Ticks: {2})", cond.Id, cond.Status, cond.RemainingDurationTicks));
            }

            m_inspectionText = sb.ToString();
        }

        private void DrawGlobalAndTimelinePanel(Rect area)
        {
            GUI.BeginGroup(area, GUI.skin.box);
            GUI.Label(new Rect(10, 5, 380, 25), "<b>PAINEL GLOBAL E ECONOMIA DE AIONS (Seção 8 e 16)</b>");

            GUI.Label(new Rect(10, 30, 380, 20), "Banco INL Atmosférico (B): " + m_app.AionsEconomy.BankINL.ToString("F2", CultureInfo.InvariantCulture));
            GUI.Label(new Rect(10, 50, 380, 20), "Concentração Natural N: " + m_app.AionsEconomy.NaturalConcentrationN);

            // Ordem prevista dos próximos turnos (Timeline)
            GUI.Label(new Rect(10, 75, 380, 20), "<b>TIMELINE (Ordem dos Turnos):</b>");
            int yPos = 95;
            foreach (var u in m_app.Units.Values)
            {
                if (!u.IsAlive) continue;
                string statusBadge = u.HasCondition(StatusCondition.Petrificacao) ? "[PET]" :
                                     u.HasCondition(StatusCondition.Sono) ? "[SON]" :
                                     u.HasCondition(StatusCondition.Silencio) ? "[SIL]" : "";

                GUI.Label(new Rect(10, yPos, 380, 20), string.Format(CultureInfo.InvariantCulture,
                    "{0} ({1}) | CT: {2} | Spd: {3} {4}",
                    u.Character.Name, u.TokenCode, u.CT, u.Character.Speed, statusBadge));
                yPos += 20;
                if (yPos > 215) break;
            }

            GUI.EndGroup();
        }

        private void DrawUnitInspectorPanel(Rect area)
        {
            GUI.BeginGroup(area, GUI.skin.box);
            GUI.Label(new Rect(10, 5, 380, 25), "<b>INSPEÇÃO DA UNIDADE (Seção 11 e 12)</b>");

            GUI.TextArea(new Rect(10, 30, 380, 300), m_inspectionText);

            if (m_selectedUnitId != null && GUI.Button(new Rect(10, 335, 185, 25), "Composição HP"))
            {
                var br = AttributeInspector.Inspect(m_app.Units[m_selectedUnitId].Character, "hp");
                m_inspectionText = br.FormatInspectorText();
            }

            if (m_selectedUnitId != null && GUI.Button(new Rect(205, 335, 185, 25), "Composição Speed"))
            {
                var br = AttributeInspector.Inspect(m_app.Units[m_selectedUnitId].Character, "speed");
                m_inspectionText = br.FormatInspectorText();
            }

            GUI.EndGroup();
        }

        private void DrawCommandsPanel(Rect area)
        {
            GUI.BeginGroup(area, GUI.skin.box);
            GUI.Label(new Rect(10, 5, 240, 25), "<b>COMANDOS ESTILO FFT (Seção 13)</b>");

            if (GUI.Button(new Rect(10, 30, 115, 30), "Mover [M]"))
            {
                StartMoveTargeting();
            }

            if (GUI.Button(new Rect(135, 30, 115, 30), "Ataque Físico [1]"))
            {
                StartAttackTargeting();
            }

            if (GUI.Button(new Rect(10, 65, 115, 30), "Ignis Orbis! [2]"))
            {
                StartSkillTargeting("Ignis Orbis!");
            }

            if (GUI.Button(new Rect(135, 65, 115, 30), "Ventus Orbis!"))
            {
                StartSkillTargeting("Ventus Orbis!");
            }

            if (GUI.Button(new Rect(10, 100, 115, 30), "Glacie Orbis!"))
            {
                StartSkillTargeting("Glacie Orbis!");
            }

            if (GUI.Button(new Rect(135, 100, 115, 30), "Tria Dono"))
            {
                StartSkillTargeting("Tria Dono");
            }

            if (GUI.Button(new Rect(10, 135, 115, 30), "Passus Celerior"))
            {
                StartSkillTargeting("Passus Celerior");
            }

            if (GUI.Button(new Rect(135, 135, 115, 30), "Poção Cura"))
            {
                StartSkillTargeting("Poção de Cura");
            }

            if (GUI.Button(new Rect(10, 170, 115, 30), "Pó de Fênix"))
            {
                StartSkillTargeting("Pó de Fênix");
            }

            if (GUI.Button(new Rect(135, 170, 115, 30), "Cancelar Mira"))
            {
                CancelTargeting();
            }

            if (GUI.Button(new Rect(10, 205, 240, 30), "Finalizar Turno [E]"))
            {
                if (m_app.ActiveTurnUnitId != null)
                {
                    string reason;
                    m_app.CommandEndTurn(m_app.ActiveTurnUnitId, out reason);
                    m_app.AdvanceToNextTurn();
                    SyncActiveTurnSelection();
                }
            }

            GUI.Label(new Rect(10, 240, 240, 45), "Ao clicar em Mover (Azul) ou Atacar (Vermelho), clique no quadrado desejado.");
            GUI.EndGroup();
        }

        private void StartMoveTargeting()
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }

            if (m_app.ActiveTurnUnitId == null)
            {
                m_statusMessage = "Nenhuma unidade possui o turno ativo.";
                return;
            }

            var activeUnit = m_app.Units[m_app.ActiveTurnUnitId];
            if (activeUnit.HasMovedThisTurn)
            {
                m_statusMessage = activeUnit.Character.Name + " já se movimentou neste turno!";
                return;
            }

            bool isNaga = (activeUnit.Character.OriginalRace == RaceType.Naga);
            var enemyCoords = new HashSet<string>();
            foreach (var kvp in m_app.Units)
            {
                if (kvp.Value.IsAlive && kvp.Value.TeamId != activeUnit.TeamId)
                {
                    enemyCoords.Add(kvp.Value.GridX + "," + kvp.Value.GridY);
                }
            }
            var cells = m_app.Board.FindValidMoveTargets(activeUnit.GridX, activeUnit.GridY, activeUnit.Character.Move, activeUnit.Character.Jump, isNaga, enemyCoords);
            m_highlightedCoords.Clear();
            for (int i = 0; i < cells.Count; i++)
            {
                m_highlightedCoords.Add(cells[i].X + "," + cells[i].Y);
            }

            m_targetingMode = TargetingMode.Move;
            m_statusMessage = string.Format("ALCANCE DE MOVIMENTO: Clique em um dos {0} quadrados em AZUL FLUORESCENTE para mover {1}.",
                cells.Count, activeUnit.Character.Name);
        }

        private void StartAttackTargeting()
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }

            if (m_app.ActiveTurnUnitId == null)
            {
                m_statusMessage = "Nenhuma unidade possui o turno ativo.";
                return;
            }

            var activeUnit = m_app.Units[m_app.ActiveTurnUnitId];
            if (activeUnit.HasActedThisTurn)
            {
                m_statusMessage = activeUnit.Character.Name + " já agiu neste turno!";
                return;
            }

            int range = 1;
            var cells = m_app.Board.FindValidAttackTargets(activeUnit.GridX, activeUnit.GridY, 1, range);
            m_highlightedCoords.Clear();
            for (int i = 0; i < cells.Count; i++)
            {
                m_highlightedCoords.Add(cells[i].X + "," + cells[i].Y);
            }

            m_targetingMode = TargetingMode.Attack;
            m_statusMessage = string.Format("ALCANCE DE ATAQUE: Clique em um dos quadrados em VERMELHO FLUORESCENTE com inimigo.", cells.Count);
        }

        private void StartSkillTargeting(string skillName)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }

            if (m_app.ActiveTurnUnitId == null)
            {
                m_statusMessage = "Nenhuma unidade possui o turno ativo.";
                return;
            }

            var activeUnit = m_app.Units[m_app.ActiveTurnUnitId];
            if (activeUnit.HasActedThisTurn)
            {
                m_statusMessage = activeUnit.Character.Name + " já agiu neste turno!";
                return;
            }

            m_pendingSkillName = skillName;
            int range = 4;
            var cells = m_app.Board.FindValidAttackTargets(activeUnit.GridX, activeUnit.GridY, 0, range);
            m_highlightedCoords.Clear();
            for (int i = 0; i < cells.Count; i++)
            {
                m_highlightedCoords.Add(cells[i].X + "," + cells[i].Y);
            }

            m_targetingMode = TargetingMode.Skill;
            m_statusMessage = string.Format("HABILIDADE [{0}]: Clique em um quadrado VERMELHO para conjurar.", skillName);
        }

        private void CancelTargeting()
        {
            m_targetingMode = TargetingMode.None;
            m_highlightedCoords.Clear();
            m_pendingSkillName = null;
            m_statusMessage = "Modo de seleção normal.";
        }
    }
}
