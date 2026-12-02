import io
import os

print("Escrevendo gerador completo do Runner com Interface Tática Estilo FFT...")

runner_cs_content = r'''// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// RUNNER STANDALONE C# WINDOWS FORMS (ESTILO FINAL FANTASY TACTICS PURO)
// ====================================================================
// Suporte integral a:
// 1. Tabuleiro 3D Isométrico 10x10 com elevações variáveis Z=0..3 e rotação de câmera
// 2. Ordem de Turnos Vertical (AT List) à esquerda com unidade ativa em Vermelho Vivo
// 3. Marcador Claro de Horas / Tempo / CT (00h 14m · T+14 Ticks · Rodada 1)
// 4. Menu Tático Flutuante (Mover, Ação, Esperar, Status)
// 5. Mover com Confirmação e Desfazer (Undo Move)
// 6. Destaque dinâmico de Alcance (Vermelho) e Área de Efeito AoE (Laranja) no hover
// 7. Escolha de Alvo (Unit vs Tile) e Janela de Previsão de Combate (Forecast)
// 8. Marcador de Tempo sobre a cabeça do conjurador: ⏳ [Magia] X Ticks
// 9. Personagem Morto (KO) em cubo preto ☠ sem ganho de CT ou turnos
// 10. Botão para Exportação Integral de Log em TXT para a Área de Trabalho
// ====================================================================

using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Globalization;
using System.IO;
using System.Windows.Forms;
using SfNL.Core.Application;
using SfNL.Core.Board;
using SfNL.Core.Rules;
using SfNL.Core.Tracing;

namespace SfNL.Runner
{
    public class BattleSandboxForm : Form
    {
        // Máquina de Estados da Interface Tática Estilo FFT
        private enum TacticalMenuState
        {
            MainMenu,
            MovingSelectTarget,
            MoveConfirm,
            ActSelectAction,
            ActSelectTarget,
            TargetTypePrompt,
            ForecastConfirm,
            WaitSelectFacing
        }

        // Subconjunto de Targeting clássico
        private enum TargetingMode
        {
            None,
            Move,
            Attack,
            Skill
        }

        // Estado do Motor de Batalha
        private BattleApplication m_app;
        private BattleTelemetrySink m_logWriter;
        private Timer m_autoPlayTimer;
        private bool m_autoPlayActive = false;

        // Estado da Câmera 3D Isométrica
        private int m_cameraAngleIndex = 0; // 0=0°(Sul), 1=90°(Leste), 2=180°(Norte), 3=270°(Oeste)
        private bool m_is3DView = true;

        // Estado de Seleção Tática
        private TacticalMenuState m_tacticalState = TacticalMenuState.MainMenu;
        private TargetingMode m_targetingMode = TargetingMode.None;
        private HashSet<string> m_highlightedCoords = new HashSet<string>();
        private HashSet<string> m_hoverAoECoords = new HashSet<string>();

        private string m_pendingSkillName = null;
        private int m_pendingMinRange = 0;
        private int m_pendingMaxRange = 0;
        private int m_pendingAoERadius = 0;
        private int m_pendingTargetX = -1;
        private int m_pendingTargetY = -1;
        private string m_pendingTargetUnitId = null;
        private bool m_pendingTargetsUnit = true;
        private AttackPreviewResult m_pendingAttackPreview = null;

        // Controles de Topo
        private Label m_lblHeader;
        private Label m_lblStatus;
        private Label m_lblBattleClock;
        private Button m_btnRotateLeft;
        private Button m_btnRotateRight;
        private Button m_btnToggleView;
        private Label m_lblCameraAngle;
        private Button m_btnExportLog;

        // Painel Lateral da Ordem de Turnos (AT List)
        private DoubleBufferedPanel m_atListPanel;

        // Painel Central do Tabuleiro (3D Isométrico)
        private DoubleBufferedPanel m_boardPanel;

        // Painel Inferior de Ações e Confirmações Táticas (Estilo FFT)
        private Panel m_actionsPanel;
        private Label m_lblTacticalPrompt;
        private Panel m_pnlTacticalMain;
        private Panel m_pnlTacticalMoveConfirm;
        private Panel m_pnlTacticalActMenu;
        private Panel m_pnlTacticalTargetPrompt;
        private Panel m_pnlTacticalForecast;
        private Panel m_pnlTacticalWaitFacing;

        // Botões do Menu Principal Tático
        private Button m_btnTacMove;
        private Button m_btnTacAct;
        private Button m_btnTacWait;
        private Button m_btnTacStatus;

        // Botões de Confirmação de Movimento (Com Desfazer / Undo)
        private Button m_btnConfirmMove;
        private Button m_btnUndoMove;

        // Botões de Ações e Magias (Act Menu)
        private Button m_btnActAttack;
        private Button m_btnActIgnis;
        private Button m_btnActVentus;
        private Button m_btnActGlacie;
        private Button m_btnActTriaDono;
        private Button m_btnActPassus;
        private Button m_btnActPotion;
        private Button m_btnActPhoenix;
        private Button m_btnActBack;

        // Botões de Escolha de Alvo (Unit vs Tile)
        private Button m_btnTargetUnit;
        private Button m_btnTargetTile;
        private Button m_btnCancelTargetPrompt;

        // Botões de Janela de Previsão (Forecast)
        private Label m_lblForecastDetails;
        private Button m_btnConfirmAction;
        private Button m_btnCancelForecast;

        // Botões de Orientação ao Esperar (Wait)
        private Button m_btnFacingNorth;
        private Button m_btnFacingSouth;
        private Button m_btnFacingWest;
        private Button m_btnFacingEast;
        private Button m_btnFacingKeep;

        // Controles das Abas da Direita
        private TabControl m_tabControl;
        private Button m_btnStart;
        private Button m_btnStepTick;
        private Button m_btnNextTurn;
        private Button m_btnAutoPlay;
        private Button m_btnAiStep;
        private Button m_btnReset;
        private Button m_btnOpenLogs;
        private TextBox m_txtCombatPreview;
        private TextBox m_txtInspector;
        private TextBox m_txtEconomy;
        private TextBox m_txtTimeline;
        private ListBox m_lstEvents;

        // Tab 5: Criador e Editor de Fichas
        private ComboBox m_cmbNewTeam;
        private ComboBox m_cmbNewRace;
        private ComboBox m_cmbNewPhys;
        private ComboBox m_cmbNewJob;
        private NumericUpDown m_numNewLevel;
        private NumericUpDown m_numNewJobRank;
        private NumericUpDown m_numNewX;
        private NumericUpDown m_numNewY;
        private Button m_btnAddCustomUnit;
        private ListBox m_lstUnitsInField;
        private Button m_btnCopySelectedSheet;
        private Button m_btnCopyAllSheets;
        private Button m_btnDuplicateUnit;
        private Button m_btnRemoveUnit;
        private Label m_lblSheetCopiedFeedback;

        // Constantes da Projeção 3D Isométrica (10x10)
        private const float ISO_OX = 320f;
        private const float ISO_OY = 175f;
        private const float ISO_HW = 27f;
        private const float ISO_HH = 14f;
        private const float ISO_ZSTEP = 18f;

        // Constantes do Modo 2D Fallback
        private const int CELL_SIZE_2D = 48;
        private const int BOARD_2D_OFFSET_X = 50;
        private const int BOARD_2D_OFFSET_Y = 50;

        public BattleSandboxForm()
        {
            InitializeComponent();
            InitializeBattleEncounter(3);
        }

        private void InitializeComponent()
        {
            this.Text = "Sangue de Fera, Nome de Lenda (SfNL) — Battle Sandbox V109 · Motor Tático FFT Isométrico 3D";
            this.Size = new Size(1420, 870);
            this.StartPosition = FormStartPosition.CenterScreen;
            this.BackColor = Color.FromArgb(18, 20, 26);
            this.ForeColor = Color.White;
            this.Font = new Font("Segoe UI", 9f);
            this.KeyPreview = true;
            this.KeyDown += new KeyEventHandler(OnFormKeyDown);

            // ================================================================
            // TOP HEADER PANEL COM CONTROLES DE CÂMERA 3D E RELÓGIO (Estilo FFT)
            // ================================================================
            Panel topPanel = new Panel();
            topPanel.Dock = DockStyle.Top;
            topPanel.Height = 74;
            topPanel.BackColor = Color.FromArgb(14, 16, 22);
            this.Controls.Add(topPanel);

            m_lblHeader = new Label();
            m_lblHeader.Text = "SfNL — BATTLE SANDBOX V109 · TABULEIRO 3D ISOMÉTRICO (10x10)";
            m_lblHeader.Font = new Font("Segoe UI", 11.5f, FontStyle.Bold);
            m_lblHeader.ForeColor = Color.FromArgb(235, 205, 115);
            m_lblHeader.Location = new Point(14, 6);
            m_lblHeader.AutoSize = true;
            topPanel.Controls.Add(m_lblHeader);

            m_lblStatus = new Label();
            m_lblStatus.Text = "Inicializando encontro de batalha...";
            m_lblStatus.Font = new Font("Segoe UI", 9f);
            m_lblStatus.ForeColor = Color.FromArgb(140, 210, 255);
            m_lblStatus.Location = new Point(15, 28);
            m_lblStatus.AutoSize = true;
            topPanel.Controls.Add(m_lblStatus);

            // Relógio Digital de Batalha (Horas / Minutos / Clockticks)
            m_lblBattleClock = new Label();
            m_lblBattleClock.Text = "⏱ TEMPO: 00h 00m · TICK T+0 · RODADA 1";
            m_lblBattleClock.Font = new Font("Consolas", 10f, FontStyle.Bold);
            m_lblBattleClock.ForeColor = Color.FromArgb(255, 220, 90);
            m_lblBattleClock.BackColor = Color.FromArgb(24, 28, 38);
            m_lblBattleClock.BorderStyle = BorderStyle.FixedSingle;
            m_lblBattleClock.TextAlign = ContentAlignment.MiddleCenter;
            m_lblBattleClock.Location = new Point(14, 48);
            m_lblBattleClock.Size = new Size(390, 22);
            topPanel.Controls.Add(m_lblBattleClock);

            // Controles de Câmera 3D
            m_btnRotateLeft = CreateButton("◄ Girar [Q]", 680, 18, 90, 36, topPanel, OnBtnRotateLeftClick);
            m_btnRotateLeft.BackColor = Color.FromArgb(32, 50, 75);
            m_btnRotateLeft.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            m_lblCameraAngle = new Label();
            m_lblCameraAngle.Text = "Ângulo: 0° [Sul]";
            m_lblCameraAngle.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            m_lblCameraAngle.ForeColor = Color.FromArgb(240, 230, 170);
            m_lblCameraAngle.TextAlign = ContentAlignment.MiddleCenter;
            m_lblCameraAngle.Location = new Point(775, 24);
            m_lblCameraAngle.Size = new Size(125, 24);
            topPanel.Controls.Add(m_lblCameraAngle);

            m_btnRotateRight = CreateButton("Girar [W] ►", 905, 18, 90, 36, topPanel, OnBtnRotateRightClick);
            m_btnRotateRight.BackColor = Color.FromArgb(32, 50, 75);
            m_btnRotateRight.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            m_btnToggleView = CreateButton("Modo: 3D [V]", 1005, 18, 105, 36, topPanel, OnBtnToggleViewClick);
            m_btnToggleView.BackColor = Color.FromArgb(60, 40, 85);
            m_btnToggleView.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            // Botão Prominente de Exportar Log (.txt)
            m_btnExportLog = CreateButton("💾 Exportar Log (.txt)", 1120, 18, 160, 36, topPanel, OnBtnExportFullLogClick);
            m_btnExportLog.BackColor = Color.FromArgb(25, 95, 65);
            m_btnExportLog.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            // ================================================================
            // PAINEL LATERAL VERTICAL: ORDEM DE TURNOS (AT LIST ESTILO FFT)
            // ================================================================
            m_atListPanel = new DoubleBufferedPanel();
            m_atListPanel.Location = new Point(12, 80);
            m_atListPanel.Size = new Size(115, 620);
            m_atListPanel.BackColor = Color.FromArgb(20, 22, 28);
            m_atListPanel.BorderStyle = BorderStyle.FixedSingle;
            m_atListPanel.Paint += new PaintEventHandler(OnAtListPanelPaint);
            m_atListPanel.MouseClick += new MouseEventHandler(OnAtListPanelMouseClick);
            this.Controls.Add(m_atListPanel);

            // ================================================================
            // PAINEL CENTRAL: TABULEIRO TÁTICO (3D ISOMÉTRICO 10x10)
            // ================================================================
            m_boardPanel = new DoubleBufferedPanel();
            m_boardPanel.Location = new Point(134, 80);
            m_boardPanel.Size = new Size(640, 600);
            m_boardPanel.BackColor = Color.FromArgb(22, 24, 30);
            m_boardPanel.BorderStyle = BorderStyle.FixedSingle;
            m_boardPanel.Paint += new PaintEventHandler(OnBoardPanelPaint);
            m_boardPanel.MouseClick += new MouseEventHandler(OnBoardPanelMouseClick);
            m_boardPanel.MouseMove += new MouseEventHandler(OnBoardPanelMouseMove);
            this.Controls.Add(m_boardPanel);

            // ================================================================
            // PAINEL INFERIOR: COMANDOS E CONFIRMAÇÕES TÁTICAS (Estilo FFT)
            // ================================================================
            m_actionsPanel = new Panel();
            m_actionsPanel.Location = new Point(134, 688);
            m_actionsPanel.Size = new Size(640, 125);
            m_actionsPanel.BackColor = Color.FromArgb(24, 26, 34);
            m_actionsPanel.BorderStyle = BorderStyle.FixedSingle;
            this.Controls.Add(m_actionsPanel);

            m_lblTacticalPrompt = new Label();
            m_lblTacticalPrompt.Location = new Point(8, 4);
            m_lblTacticalPrompt.Size = new Size(622, 20);
            m_lblTacticalPrompt.Font = new Font("Segoe UI", 9f, FontStyle.Bold);
            m_lblTacticalPrompt.ForeColor = Color.FromArgb(255, 230, 140);
            m_lblTacticalPrompt.Text = "COMANDOS DA UNIDADE ATIVA (Estilo FFT):";
            m_actionsPanel.Controls.Add(m_lblTacticalPrompt);

            // --- 1. Subpainel: Menu Principal Tático (Mover, Ação, Esperar, Status) ---
            m_pnlTacticalMain = new Panel();
            m_pnlTacticalMain.Location = new Point(4, 26);
            m_pnlTacticalMain.Size = new Size(630, 92);
            m_actionsPanel.Controls.Add(m_pnlTacticalMain);

            m_btnTacMove = CreateButton("Mover [M]", 6, 8, 140, 36, m_pnlTacticalMain, OnBtnTacMoveClick);
            m_btnTacMove.BackColor = Color.FromArgb(20, 95, 170);
            m_btnTacMove.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            m_btnTacAct = CreateButton("Ação (Act) [A]", 156, 8, 140, 36, m_pnlTacticalMain, OnBtnTacActClick);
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
            lblQuickHelp.Text = "Regras V109: Movimento gasta pontos de Move e Jump. Magias consom Aions e geram carga (Ticks). Unidade com HP 0 é eliminada.";
            m_pnlTacticalMain.Controls.Add(lblQuickHelp);

            // --- 2. Subpainel: Confirmação de Movimento (com Desfazer / Undo) ---
            m_pnlTacticalMoveConfirm = new Panel();
            m_pnlTacticalMoveConfirm.Location = new Point(4, 26);
            m_pnlTacticalMoveConfirm.Size = new Size(630, 92);
            m_pnlTacticalMoveConfirm.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalMoveConfirm);

            Label lblMoveConfirmNotice = new Label();
            lblMoveConfirmNotice.Location = new Point(10, 8);
            lblMoveConfirmNotice.Size = new Size(610, 22);
            lblMoveConfirmNotice.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            lblMoveConfirmNotice.ForeColor = Color.FromArgb(100, 225, 255);
            lblMoveConfirmNotice.Text = "Posição selecionada! Deseja fixar o personagem neste quadrado ou desfazer?";
            m_pnlTacticalMoveConfirm.Controls.Add(lblMoveConfirmNotice);

            m_btnConfirmMove = CreateButton("✓ Confirmar Posição", 100, 36, 190, 42, m_pnlTacticalMoveConfirm, OnBtnConfirmMoveClick);
            m_btnConfirmMove.BackColor = Color.FromArgb(30, 130, 70);
            m_btnConfirmMove.Font = new Font("Segoe UI", 10f, FontStyle.Bold);

            m_btnUndoMove = CreateButton("✕ Desfazer (Voltar)", 320, 36, 190, 42, m_pnlTacticalMoveConfirm, OnBtnUndoMoveClick);
            m_btnUndoMove.BackColor = Color.FromArgb(170, 50, 50);
            m_btnUndoMove.Font = new Font("Segoe UI", 10f, FontStyle.Bold);

            // --- 3. Subpainel: Menu de Ações e Magias (Act Menu) ---
            m_pnlTacticalActMenu = new Panel();
            m_pnlTacticalActMenu.Location = new Point(4, 26);
            m_pnlTacticalActMenu.Size = new Size(630, 92);
            m_pnlTacticalActMenu.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalActMenu);

            m_btnActAttack = CreateButton("Ataque Físico [1]", 6, 6, 115, 34, m_pnlTacticalActMenu, OnBtnActAttackClick);
            m_btnActAttack.BackColor = Color.FromArgb(150, 40, 40);

            m_btnActIgnis = CreateButton("Ignis Orbis! [2]", 127, 6, 115, 34, m_pnlTacticalActMenu, OnBtnActIgnisClick);
            m_btnActVentus = CreateButton("Ventus Orbis!", 248, 6, 115, 34, m_pnlTacticalActMenu, OnBtnActVentusClick);
            m_btnActGlacie = CreateButton("Glacie Orbis!", 369, 6, 115, 34, m_pnlTacticalActMenu, OnBtnActGlacieClick);
            m_btnActTriaDono = CreateButton("Tria Dono", 490, 6, 115, 34, m_pnlTacticalActMenu, OnBtnActTriaDonoClick);

            m_btnActPassus = CreateButton("Passus Celerior", 6, 46, 115, 34, m_pnlTacticalActMenu, OnBtnActPassusClick);
            m_btnActPotion = CreateButton("Poção Cura", 127, 46, 115, 34, m_pnlTacticalActMenu, OnBtnActPotionClick);
            m_btnActPhoenix = CreateButton("Pó de Fênix", 248, 46, 115, 34, m_pnlTacticalActMenu, OnBtnActPhoenixClick);

            m_btnActBack = CreateButton("◄ Voltar", 490, 46, 115, 34, m_pnlTacticalActMenu, OnBtnActBackClick);
            m_btnActBack.BackColor = Color.FromArgb(70, 75, 85);

            // --- 4. Subpainel: Escolha de Alvo (Unit vs Tile) ---
            m_pnlTacticalTargetPrompt = new Panel();
            m_pnlTacticalTargetPrompt.Location = new Point(4, 26);
            m_pnlTacticalTargetPrompt.Size = new Size(630, 92);
            m_pnlTacticalTargetPrompt.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalTargetPrompt);

            Label lblTargetPrompt = new Label();
            lblTargetPrompt.Location = new Point(10, 8);
            lblTargetPrompt.Size = new Size(610, 22);
            lblTargetPrompt.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            lblTargetPrompt.ForeColor = Color.FromArgb(255, 215, 90);
            lblTargetPrompt.Text = "Modo de Mira Tático: Mirar na Unidade ou fixar no Quadrado?";
            m_pnlTacticalTargetPrompt.Controls.Add(lblTargetPrompt);

            m_btnTargetUnit = CreateButton("Mirar na Unidade (Unit)", 30, 36, 185, 42, m_pnlTacticalTargetPrompt, OnBtnTargetUnitClick);
            m_btnTargetUnit.BackColor = Color.FromArgb(30, 90, 160);
            m_btnTargetUnit.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            m_btnTargetTile = CreateButton("Mirar no Terreno (Tile)", 230, 36, 185, 42, m_pnlTacticalTargetPrompt, OnBtnTargetTileClick);
            m_btnTargetTile.BackColor = Color.FromArgb(130, 80, 25);
            m_btnTargetTile.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            m_btnCancelTargetPrompt = CreateButton("✕ Cancelar", 430, 36, 150, 42, m_pnlTacticalTargetPrompt, OnBtnCancelTargetPromptClick);
            m_btnCancelTargetPrompt.BackColor = Color.FromArgb(90, 40, 40);

            // --- 5. Subpainel: Janela de Previsão de Combate (Forecast) ---
            m_pnlTacticalForecast = new Panel();
            m_pnlTacticalForecast.Location = new Point(4, 26);
            m_pnlTacticalForecast.Size = new Size(630, 92);
            m_pnlTacticalForecast.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalForecast);

            m_lblForecastDetails = new Label();
            m_lblForecastDetails.Location = new Point(10, 6);
            m_lblForecastDetails.Size = new Size(610, 32);
            m_lblForecastDetails.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            m_lblForecastDetails.ForeColor = Color.FromArgb(255, 230, 100);
            m_lblForecastDetails.Text = "PREVISÃO: Atacante -> Defensor | Dano Estimado: 0 | Acerto: 100%";
            m_pnlTacticalForecast.Controls.Add(m_lblForecastDetails);

            m_btnConfirmAction = CreateButton("✓ Confirmar e Executar Ação", 100, 42, 220, 40, m_pnlTacticalForecast, OnBtnConfirmActionClick);
            m_btnConfirmAction.BackColor = Color.FromArgb(35, 140, 75);
            m_btnConfirmAction.Font = new Font("Segoe UI", 10f, FontStyle.Bold);

            m_btnCancelForecast = CreateButton("✕ Cancelar", 340, 42, 170, 40, m_pnlTacticalForecast, OnBtnCancelForecastClick);
            m_btnCancelForecast.BackColor = Color.FromArgb(140, 50, 50);
            m_btnCancelForecast.Font = new Font("Segoe UI", 10f, FontStyle.Bold);

            // --- 6. Subpainel: Escolha de Orientação ao Esperar (Wait) ---
            m_pnlTacticalWaitFacing = new Panel();
            m_pnlTacticalWaitFacing.Location = new Point(4, 26);
            m_pnlTacticalWaitFacing.Size = new Size(630, 92);
            m_pnlTacticalWaitFacing.Visible = false;
            m_actionsPanel.Controls.Add(m_pnlTacticalWaitFacing);

            Label lblWaitPrompt = new Label();
            lblWaitPrompt.Location = new Point(10, 8);
            lblWaitPrompt.Size = new Size(610, 22);
            lblWaitPrompt.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            lblWaitPrompt.ForeColor = Color.FromArgb(230, 210, 150);
            lblWaitPrompt.Text = "Escolha a direção de orientação final para o personagem:";
            m_pnlTacticalWaitFacing.Controls.Add(lblWaitPrompt);

            m_btnFacingNorth = CreateButton("▲ Norte", 20, 36, 100, 40, m_pnlTacticalWaitFacing, delegate { FinishTurnWithFacing(UnitFacing8.North); });
            m_btnFacingSouth = CreateButton("▼ Sul", 130, 36, 100, 40, m_pnlTacticalWaitFacing, delegate { FinishTurnWithFacing(UnitFacing8.South); });
            m_btnFacingWest  = CreateButton("◄ Oeste", 240, 36, 100, 40, m_pnlTacticalWaitFacing, delegate { FinishTurnWithFacing(UnitFacing8.West); });
            m_btnFacingEast  = CreateButton("► Leste", 350, 36, 100, 40, m_pnlTacticalWaitFacing, delegate { FinishTurnWithFacing(UnitFacing8.East); });
            m_btnFacingKeep  = CreateButton("Manter Atual", 465, 36, 130, 40, m_pnlTacticalWaitFacing, delegate { FinishTurnWithFacing(null); });

            // ================================================================
            // PAINEL LATERAL DIREITO: ABAS DE TELEMETRIA E CRIAÇÃO (5 Abas)
            // ================================================================
            m_tabControl = new TabControl();
            m_tabControl.Location = new Point(782, 80);
            m_tabControl.Size = new Size(615, 733);
            m_tabControl.Font = new Font("Segoe UI", 9f);
            this.Controls.Add(m_tabControl);

            TabPage tabSim = new TabPage("Controle da Simulação");
            tabSim.BackColor = Color.FromArgb(24, 26, 32);
            m_tabControl.TabPages.Add(tabSim);

            TabPage tabInspect = new TabPage("Inspeção & Atributos");
            tabInspect.BackColor = Color.FromArgb(24, 26, 32);
            m_tabControl.TabPages.Add(tabInspect);

            TabPage tabEcon = new TabPage("Economia Aions & Timeline");
            tabEcon.BackColor = Color.FromArgb(24, 26, 32);
            m_tabControl.TabPages.Add(tabEcon);

            TabPage tabEvents = new TabPage("Telemetria & Eventos");
            tabEvents.BackColor = Color.FromArgb(24, 26, 32);
            m_tabControl.TabPages.Add(tabEvents);

            TabPage tabTeams = new TabPage("Equipes & Fichas");
            tabTeams.BackColor = Color.FromArgb(24, 26, 32);
            m_tabControl.TabPages.Add(tabTeams);

            // --- TAB 1: CONTROLE DA SIMULAÇÃO ---
            Label lblSimTitle = new Label();
            lblSimTitle.Text = "CONTROLE DE CLOCKTICKS E EXECUÇÃO:";
            lblSimTitle.Font = new Font("Segoe UI", 9f, FontStyle.Bold);
            lblSimTitle.ForeColor = Color.FromArgb(220, 200, 120);
            lblSimTitle.Location = new Point(15, 12);
            lblSimTitle.AutoSize = true;
            tabSim.Controls.Add(lblSimTitle);

            m_btnStart = CreateButton("Iniciar Batalha", 15, 35, 130, 36, tabSim, OnBtnStartClick);
            m_btnStart.BackColor = Color.FromArgb(35, 110, 60);
            m_btnStepTick = CreateButton("Avançar 1 Tick [Espaço]", 155, 35, 150, 36, tabSim, OnBtnStepTickClick);
            m_btnNextTurn = CreateButton("Próximo Turno [Enter]", 315, 35, 140, 36, tabSim, OnBtnNextTurnClick);
            m_btnAutoPlay = CreateButton("Auto-Play [A]", 465, 35, 120, 36, tabSim, OnBtnAutoPlayClick);

            m_btnAiStep = CreateButton("Passo IA [I]", 15, 78, 130, 32, tabSim, OnBtnAiStepClick);
            m_btnReset = CreateButton("Reiniciar Encontro [R]", 155, 78, 150, 32, tabSim, OnBtnResetClick);
            m_btnOpenLogs = CreateButton("Abrir Pasta de Logs", 315, 78, 140, 32, tabSim, OnBtnOpenLogsClick);

            Label lblPreviewTitle = new Label();
            lblPreviewTitle.Text = "PRÉVIA DE COMBATE DETALHADA (Seção 12 / Eq. 53):";
            lblPreviewTitle.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            lblPreviewTitle.ForeColor = Color.FromArgb(210, 220, 230);
            lblPreviewTitle.Location = new Point(15, 125);
            lblPreviewTitle.AutoSize = true;
            tabSim.Controls.Add(lblPreviewTitle);

            m_txtCombatPreview = new TextBox();
            m_txtCombatPreview.Multiline = true;
            m_txtCombatPreview.ReadOnly = true;
            m_txtCombatPreview.ScrollBars = ScrollBars.Vertical;
            m_txtCombatPreview.Font = new Font("Consolas", 8.5f);
            m_txtCombatPreview.BackColor = Color.FromArgb(16, 18, 22);
            m_txtCombatPreview.ForeColor = Color.FromArgb(220, 235, 255);
            m_txtCombatPreview.Location = new Point(15, 148);
            m_txtCombatPreview.Size = new Size(575, 520);
            tabSim.Controls.Add(m_txtCombatPreview);

            // --- TAB 2: INSPEÇÃO & ATRIBUTOS ---
            m_txtInspector = new TextBox();
            m_txtInspector.Multiline = true;
            m_txtInspector.ReadOnly = true;
            m_txtInspector.ScrollBars = ScrollBars.Vertical;
            m_txtInspector.Font = new Font("Consolas", 8.5f);
            m_txtInspector.BackColor = Color.FromArgb(16, 18, 22);
            m_txtInspector.ForeColor = Color.FromArgb(225, 240, 255);
            m_txtInspector.Location = new Point(15, 15);
            m_txtInspector.Size = new Size(575, 600);
            tabInspect.Controls.Add(m_txtInspector);

            // Botão para Copiar Ficha do Inspetor
            Button btnCopyInsp = CreateButton("Copiar Ficha Completa para Clipboard", 15, 625, 260, 34, tabInspect, OnBtnCopyCurrentInspectorSheet);
            btnCopyInsp.BackColor = Color.FromArgb(30, 85, 140);

            // Botões de Decomposição (Breakdown)
            CreateButton("Decomp HP", 285, 625, 75, 34, tabInspect, OnBtnDecompHp);
            CreateButton("Decomp PA", 365, 625, 75, 34, tabInspect, OnBtnDecompPa);
            CreateButton("Decomp MA", 445, 625, 75, 34, tabInspect, OnBtnDecompMa);
            CreateButton("Decomp Spd", 525, 625, 65, 34, tabInspect, OnBtnDecompSpeed);

            // --- TAB 3: ECONOMIA AIONS & TIMELINE ---
            Label lblEconTitle = new Label();
            lblEconTitle.Text = "ESTADO DO BANCO B E POOL ATMOSFÉRICO (Eq. 01..10):";
            lblEconTitle.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            lblEconTitle.ForeColor = Color.FromArgb(210, 220, 230);
            lblEconTitle.Location = new Point(15, 12);
            lblEconTitle.AutoSize = true;
            tabEcon.Controls.Add(lblEconTitle);

            m_txtEconomy = new TextBox();
            m_txtEconomy.Multiline = true;
            m_txtEconomy.ReadOnly = true;
            m_txtEconomy.Font = new Font("Consolas", 8.5f);
            m_txtEconomy.BackColor = Color.FromArgb(16, 18, 22);
            m_txtEconomy.ForeColor = Color.FromArgb(180, 255, 200);
            m_txtEconomy.Location = new Point(15, 32);
            m_txtEconomy.Size = new Size(575, 240);
            tabEcon.Controls.Add(m_txtEconomy);

            Label lblTimeTitle = new Label();
            lblTimeTitle.Text = "TIMELINE PREDITIVA DE TURNOS (PRÓXIMAS ATIVAÇÕES):";
            lblTimeTitle.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            lblTimeTitle.ForeColor = Color.FromArgb(210, 220, 230);
            lblTimeTitle.Location = new Point(15, 285);
            lblTimeTitle.AutoSize = true;
            tabEcon.Controls.Add(lblTimeTitle);

            m_txtTimeline = new TextBox();
            m_txtTimeline.Multiline = true;
            m_txtTimeline.ReadOnly = true;
            m_txtTimeline.ScrollBars = ScrollBars.Vertical;
            m_txtTimeline.Font = new Font("Consolas", 8.5f);
            m_txtTimeline.BackColor = Color.FromArgb(16, 18, 22);
            m_txtTimeline.ForeColor = Color.FromArgb(255, 240, 180);
            m_txtTimeline.Location = new Point(15, 308);
            m_txtTimeline.Size = new Size(575, 360);
            tabEcon.Controls.Add(m_txtTimeline);

            // --- TAB 4: TELEMETRIA & EVENTOS ---
            Label lblEventsTitle = new Label();
            lblEventsTitle.Text = "EVENTOS DE COMBATE EM TEMPO REAL:";
            lblEventsTitle.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            lblEventsTitle.ForeColor = Color.FromArgb(210, 220, 230);
            lblEventsTitle.Location = new Point(15, 12);
            lblEventsTitle.AutoSize = true;
            tabEvents.Controls.Add(lblEventsTitle);

            m_lstEvents = new ListBox();
            m_lstEvents.Font = new Font("Consolas", 8f);
            m_lstEvents.BackColor = Color.FromArgb(16, 18, 22);
            m_lstEvents.ForeColor = Color.FromArgb(230, 230, 230);
            m_lstEvents.Location = new Point(15, 35);
            m_lstEvents.Size = new Size(575, 630);
            tabEvents.Controls.Add(m_lstEvents);

            // --- TAB 5: EQUIPES & FICHAS ---
            InitializeTeamsConfigTab(tabTeams);

            // Timer para Auto-Play
            m_autoPlayTimer = new Timer();
            m_autoPlayTimer.Interval = 120;
            m_autoPlayTimer.Tick += new EventHandler(OnAutoPlayTick);
        }

        private Button CreateButton(string text, int x, int y, int w, int h, Control parent, EventHandler onClick)
        {
            Button btn = new Button();
            btn.Text = text;
            btn.Location = new Point(x, y);
            btn.Size = new Size(w, h);
            btn.FlatStyle = FlatStyle.Flat;
            btn.FlatAppearance.BorderSize = 1;
            btn.FlatAppearance.BorderColor = Color.FromArgb(80, 95, 120);
            btn.BackColor = Color.FromArgb(40, 44, 56);
            btn.ForeColor = Color.White;
            btn.Cursor = Cursors.Hand;
            if (onClick != null) btn.Click += onClick;
            if (parent != null) parent.Controls.Add(btn);
            return btn;
        }
'''

print("Escrevendo o restante dos métodos e motor tático...")

with io.open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs', 'w', encoding='utf-8') as f:
    f.write(runner_cs_content)

print("Cabeçalho e componentes gravados com sucesso.")
