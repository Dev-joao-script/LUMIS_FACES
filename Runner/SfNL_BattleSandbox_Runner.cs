// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Standalone Windows GUI Runner (Visual 3D Isometric Board, Teams Config & Telemetry)
// ============================================================================

namespace SfNL.Runner
{
    using System;
    using System.Collections.Generic;
    using System.Drawing;
    using System.Drawing.Drawing2D;
    using System.Globalization;
    using System.IO;
    using System.Text;
    using System.Windows.Forms;
    using SfNL.Core.AI;
    using SfNL.Core.Application;
    using SfNL.Core.Atmosphere;
    using SfNL.Core.Board;
    using SfNL.Core.Data;
    using SfNL.Core.Items;
    using SfNL.Core.Jobs;
    using SfNL.Core.Rules;
    using SfNL.Core.Skills;
    using SfNL.Core.Telemetry;

    public enum TargetingMode
    {
        None,
        Move,
        Attack,
        Skill
    }

    public class BattleSandboxForm : Form
    {
        // ================================================================
        // MÁQUINA DE ESTADOS TÁTICOS (ESTILO FFT PURO)
        // ================================================================
        public enum TacticalUIState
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
        }

        private TacticalUIState m_tacticalState = TacticalUIState.WaitingForPlayerCommand;
        private Panel m_pnlTacticalOficios;
        private Panel m_pnlTacticalSkillList;
        private Panel m_pnlTacticalEquipped;
        private Panel m_pnlTacticalItems;
        private Panel m_pnlTacticalAiming;
        private Label m_lblAimingPrompt;
        private ListBox m_lstOficiosFolders;
        private ListBox m_lstFolderSkills;
        private Label m_lblSkillDetailQuote;
        private OficioId? m_selectedOficioFolder = null;
        private bool m_isViewingFavorites = false;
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

        // Controles de Topo e Relógio
        private Label m_lblBattleClock;
        private Button m_btnExportLog;

        // Painel Lateral da Ordem de Turnos (AT List)
        private DoubleBufferedPanel m_atListPanel;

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

        private BattleApplication m_app;
        private BattleLogWriter m_logWriter;
        private Timer m_autoPlayTimer;
        private bool m_isAutoPlaying;

        private string m_selectedUnitId;
        private int m_selectedCellX = -1;
        private int m_selectedCellY = -1;
        private int m_targetCellX = -1;
        private int m_targetCellY = -1;

        // Listas e caches gráficos
        private List<TacticalGridCell> m_highlightedCells = new List<TacticalGridCell>();

        // Visualização 3D Isométrica e Rotação de Câmera
        private bool m_is3DView = true;
        private int m_cameraRotation = 0; // 0=0° (Sul), 1=90° (Leste), 2=180° (Norte), 3=270° (Oeste)
        private int m_hoveredCellX = -1;
        private int m_hoveredCellY = -1;

        // UI Controls Principais
        private Panel m_boardPanel;
        private Label m_lblHeader;
        private Label m_lblStatus;
        private Label m_lblAtmosphericBank;
        private readonly List<string> m_combatActionLog = new List<string>();
        private Label m_lblCameraAngle;
        private Button m_btnRotateLeft;
        private Button m_btnRotateRight;
        private Button m_btnToggleView;
        private Button m_btnToggleSprites;

        // Sistema de Sprites Animados 8-Direções (Motor Corpo Inteiro V4.3)
        private bool m_useAnimatedSprites = true;
        private int m_currentPresetCount = 5;
        private Timer m_spriteAnimTimer;
        private string m_spritesRootDir;
        private readonly Dictionary<string, Bitmap> m_spriteSheetCache = new Dictionary<string, Bitmap>();
        private readonly Dictionary<string, SpriteAnimState> m_unitAnimStates = new Dictionary<string, SpriteAnimState>();
        private double m_spriteAnimClock = 0.0;
        private DateTime m_lastSpriteTickUtc = DateTime.UtcNow;

        private class SpriteAnimState
        {
            public bool Initialized;
            public int LastGridX;
            public int LastGridY;
            public int LastHP;
            public bool LastHasActed;
            public double PhaseOffset;

            public bool IsDashing;
            public int DashFromX;
            public int DashFromY;
            public int DashToX;
            public int DashToY;
            public double DashElapsed;
            public double DashDuration;
            public UnitFacing8 DashFacing;

            public string OverrideClip;
            public double OverrideElapsed;
            public double OverrideDuration;
            public bool HasOverrideFacing;
            public UnitFacing8 OverrideFacing;
        }

        private TabControl m_tabControl;
        private TextBox m_txtInspector;
        private TextBox m_txtPreview;
        private DoubleBufferedPanel m_pnlCastingProgressCard;
        private TextBox m_txtEconomy;
        private ListBox m_lstEvents;
        private ListBox m_lstTimeline;

        // Command Buttons da Unidade Ativa


        // Tab 1 Buttons
        private Button m_btnStart;
        private Button m_btnStepTick;
        private Button m_btnNextTurn;
        private Button m_btnAutoPlay;
        private Button m_btnAiStep;
        private Button m_btnReset;
        private Button m_btnOpenLogs;

        // Tab 5: Editor de Equipes e Fichas
        private ComboBox m_cmbNewTeam;
        private TextBox m_txtNewName;
        private TextBox m_txtNewToken;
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

        // Constantes base da Projeção 3D Isométrica (10x10)
        private const float ISO_OX = 290f;
        private const float ISO_OY = 165f;
        private const float ISO_HW = 25f;
        private const float ISO_HH = 13f;
        private const float ISO_ZSTEP = 18f;

        // Controle de Zoom e Pan da Câmera 3D (1.24x = cenário 10x10 preenchendo a câmera)
        private const float ZOOM_DEFAULT = 1.24f;
        private const float ZOOM_MIN = 0.85f;
        private const float ZOOM_MAX = 1.85f;
        private float m_cameraZoom = ZOOM_DEFAULT;
        private float m_cameraPanX = 0f;
        private float m_cameraPanY = 0f;
        private bool m_isPanningCamera = false;
        private Point m_panLastMousePos;
        private Button m_btnZoomOut;
        private Button m_btnZoomReset;
        private Button m_btnZoomIn;

        private float IsoHW { get { return ISO_HW * m_cameraZoom; } }
        private float IsoHH { get { return ISO_HH * m_cameraZoom; } }
        private float IsoZStep { get { return ISO_ZSTEP * m_cameraZoom; } }
        private float IsoOriginX
        {
            get
            {
                float panelW = (m_boardPanel != null && m_boardPanel.Width > 0) ? (float)m_boardPanel.Width : 640f;
                return (panelW * 0.50f) + m_cameraPanX;
            }
        }
        private float IsoOriginY
        {
            get
            {
                float panelH = (m_boardPanel != null && m_boardPanel.Height > 0) ? (float)m_boardPanel.Height : 600f;
                return (panelH * 0.54f) - (9.0f * IsoHH) + m_cameraPanY;
            }
        }

        // Constantes do Modo 2D Fallback
        private const int CELL_SIZE_2D = 48;
        private const int BOARD_2D_OFFSET_X = 50;
        private const int BOARD_2D_OFFSET_Y = 50;

        public BattleSandboxForm()
        {
            m_spritesRootDir = ResolveSpritesDirectory();
            InitializeComponent();
            InitializeBattleEncounter(m_currentPresetCount);
        }

        private void InitializeComponent()
        {
            this.Text = "Sangue de Fera, Nome de Lenda (SfNL) — Battle Sandbox V110 · Motor Tático FFT 3D + Sprites Animados";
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
            m_lblHeader.Text = "SfNL — BATTLE SANDBOX V110 · TABULEIRO 3D ISOMÉTRICO (10x10)";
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

            // Banco Atmosférico INL do Cenário (B e N)
            m_lblAtmosphericBank = new Label();
            m_lblAtmosphericBank.Text = "🏛️ BANCO INL (B): 0.0 | ARENA N: 0";
            m_lblAtmosphericBank.Font = new Font("Consolas", 9.5f, FontStyle.Bold);
            m_lblAtmosphericBank.ForeColor = Color.FromArgb(120, 255, 180);
            m_lblAtmosphericBank.BackColor = Color.FromArgb(18, 32, 25);
            m_lblAtmosphericBank.BorderStyle = BorderStyle.FixedSingle;
            m_lblAtmosphericBank.TextAlign = ContentAlignment.MiddleCenter;
            m_lblAtmosphericBank.Location = new Point(410, 48);
            m_lblAtmosphericBank.Size = new Size(260, 22);
            topPanel.Controls.Add(m_lblAtmosphericBank);

            // Controles de Rotação de Câmera 3D (Estilo L1 / R1 do FFT)
            m_btnRotateLeft = CreateButton("◄ Girar [Q]", 680, 18, 90, 36, topPanel, OnBtnRotateLeftClick);
            m_btnRotateLeft.BackColor = Color.FromArgb(32, 50, 75);
            m_btnRotateLeft.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            m_lblCameraAngle = new Label();
            m_lblCameraAngle.Text = "Ângulo: 0° [Sul]";
            m_lblCameraAngle.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            m_lblCameraAngle.ForeColor = Color.FromArgb(240, 230, 170);
            m_lblCameraAngle.TextAlign = ContentAlignment.MiddleCenter;
            m_lblCameraAngle.Location = new Point(772, 24);
            m_lblCameraAngle.Size = new Size(130, 24);
            topPanel.Controls.Add(m_lblCameraAngle);

            m_btnRotateRight = CreateButton("Girar [W] ►", 905, 18, 90, 36, topPanel, OnBtnRotateRightClick);
            m_btnRotateRight.BackColor = Color.FromArgb(32, 50, 75);
            m_btnRotateRight.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            m_btnToggleView = CreateButton("Modo: 3D [V]", 1002, 18, 102, 36, topPanel, OnBtnToggleViewClick);
            m_btnToggleView.BackColor = Color.FromArgb(60, 40, 85);
            m_btnToggleView.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            m_btnToggleSprites = CreateButton("Sprites: ON [S]", 1110, 18, 122, 36, topPanel, OnBtnToggleSpritesClick);
            m_btnToggleSprites.BackColor = Color.FromArgb(26, 102, 92);
            m_btnToggleSprites.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            // Botão Prominente de Exportar Log (.txt)
            m_btnExportLog = CreateButton("💾 Exportar Log (.txt)", 1238, 18, 160, 36, topPanel, OnBtnExportFullLogClick);
            m_btnExportLog.BackColor = Color.FromArgb(25, 95, 65);
            m_btnExportLog.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            // ================================================================
            // PAINEL LATERAL VERTICAL: ORDEM DE TURNOS (AT LIST ESTILO FFT)
            // ================================================================
            m_atListPanel = new DoubleBufferedPanel();
            m_atListPanel.Location = new Point(12, 80);
            m_atListPanel.Size = new Size(115, 600);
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
            m_boardPanel.MouseDown += new MouseEventHandler(OnBoardPanelMouseDown);
            m_boardPanel.MouseUp += new MouseEventHandler(OnBoardPanelMouseUp);
            this.MouseWheel += new MouseEventHandler(OnFormMouseWheel);
            this.Controls.Add(m_boardPanel);

            // Controles Compactos de Zoom no canto inferior direito do Tabuleiro 3D
            m_btnZoomOut = CreateButton("−", 494, 566, 28, 26, m_boardPanel, OnBtnZoomOutClick);
            m_btnZoomOut.BackColor = Color.FromArgb(30, 36, 48);
            m_btnZoomOut.Font = new Font("Segoe UI", 10f, FontStyle.Bold);

            m_btnZoomReset = CreateButton("🔍 124%", 524, 566, 78, 26, m_boardPanel, OnBtnZoomResetClick);
            m_btnZoomReset.BackColor = Color.FromArgb(26, 42, 62);
            m_btnZoomReset.Font = new Font("Segoe UI", 8f, FontStyle.Bold);

            m_btnZoomIn = CreateButton("+", 604, 566, 28, 26, m_boardPanel, OnBtnZoomInClick);
            m_btnZoomIn.BackColor = Color.FromArgb(30, 36, 48);
            m_btnZoomIn.Font = new Font("Segoe UI", 10f, FontStyle.Bold);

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

                        // --- 1. Subpainel: Menu Principal Tatico (Hierarquia REV3 - Imagem 1) ---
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
            btnCancelAim.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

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

            m_btnActPassus = CreateButton("Ferrum Custodiat!", 6, 46, 115, 34, m_pnlTacticalActMenu, OnBtnActPassusClick);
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

            // Card de Progresso da Conjuração e Recitação Dinâmica (Estilo Imagem 8 / REV3)
            m_pnlCastingProgressCard = new DoubleBufferedPanel();
            m_pnlCastingProgressCard.Location = new Point(15, 148);
            m_pnlCastingProgressCard.Size = new Size(575, 230);
            m_pnlCastingProgressCard.BackColor = Color.FromArgb(22, 25, 34);
            m_pnlCastingProgressCard.BorderStyle = BorderStyle.FixedSingle;
            m_pnlCastingProgressCard.Visible = false;
            m_pnlCastingProgressCard.Paint += new PaintEventHandler(OnCastingProgressCardPaint);
            tabSim.Controls.Add(m_pnlCastingProgressCard);

            m_txtPreview = new TextBox();
            m_txtPreview.Multiline = true;
            m_txtPreview.ReadOnly = true;
            m_txtPreview.ScrollBars = ScrollBars.Vertical;
            m_txtPreview.Font = new Font("Consolas", 8.5f);
            m_txtPreview.BackColor = Color.FromArgb(16, 18, 22);
            m_txtPreview.ForeColor = Color.FromArgb(220, 235, 255);
            m_txtPreview.Location = new Point(15, 148);
            m_txtPreview.Size = new Size(575, 520);
            tabSim.Controls.Add(m_txtPreview);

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

            m_lstTimeline = new ListBox();
            m_lstTimeline.Font = new Font("Consolas", 8.5f);
            m_lstTimeline.BackColor = Color.FromArgb(16, 18, 22);
            m_lstTimeline.ForeColor = Color.FromArgb(255, 240, 180);
            m_lstTimeline.Location = new Point(15, 308);
            m_lstTimeline.Size = new Size(575, 360);
            tabEcon.Controls.Add(m_lstTimeline);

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

            // Timer visual (~18 FPS) exclusivo para animar sprites 2D (sem alterar clockticks/regras)
            m_spriteAnimTimer = new Timer();
            m_spriteAnimTimer.Interval = 55;
            m_spriteAnimTimer.Tick += new EventHandler(OnSpriteAnimTick);
            m_lastSpriteTickUtc = DateTime.UtcNow;
            m_spriteAnimTimer.Start();
        }
        private void InitializeTeamsConfigTab(TabPage tab)
        {
            Label lblTitle = new Label();
            lblTitle.Text = "GERENCIADOR DE COMBATENTES E EXPORTAÇÃO DE FICHAS";
            lblTitle.Font = new Font("Segoe UI", 10.5f, FontStyle.Bold);
            lblTitle.ForeColor = Color.FromArgb(235, 205, 115);
            lblTitle.Location = new Point(15, 10);
            lblTitle.AutoSize = true;
            tab.Controls.Add(lblTitle);

            // 1. Lista de Combatentes no Cenário Atual
            Label lblFieldUnits = new Label();
            lblFieldUnits.Text = "COMBATENTES PRESENTES NO CENÁRIO (10x10):";
            lblFieldUnits.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            lblFieldUnits.ForeColor = Color.FromArgb(200, 215, 230);
            lblFieldUnits.Location = new Point(15, 34);
            lblFieldUnits.AutoSize = true;
            tab.Controls.Add(lblFieldUnits);

            m_lstUnitsInField = new ListBox();
            m_lstUnitsInField.Location = new Point(15, 54);
            m_lstUnitsInField.Size = new Size(630, 160);
            m_lstUnitsInField.BackColor = Color.FromArgb(16, 18, 22);
            m_lstUnitsInField.ForeColor = Color.FromArgb(220, 235, 245);
            m_lstUnitsInField.Font = new Font("Consolas", 9f);
            tab.Controls.Add(m_lstUnitsInField);

            // Botões de Cópia e Ações da Ficha
            m_btnCopySelectedSheet = CreateButton("📋 Copiar Ficha Selecionada", 15, 220, 195, 34, tab, OnBtnCopySelectedSheetClick);
            m_btnCopySelectedSheet.BackColor = Color.FromArgb(35, 110, 65);
            m_btnCopySelectedSheet.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_btnCopyAllSheets = CreateButton("📋 Copiar TODAS as Fichas", 215, 220, 180, 34, tab, OnBtnCopyAllSheetsClick);
            m_btnCopyAllSheets.BackColor = Color.FromArgb(40, 95, 130);
            m_btnCopyAllSheets.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_btnDuplicateUnit = CreateButton("Duplicar Unidade", 400, 220, 125, 34, tab, OnBtnDuplicateUnitClick);
            m_btnRemoveUnit = CreateButton("Remover", 530, 220, 115, 34, tab, OnBtnRemoveUnitClick);
            m_btnRemoveUnit.BackColor = Color.FromArgb(130, 45, 45);

            m_lblSheetCopiedFeedback = new Label();
            m_lblSheetCopiedFeedback.Text = "Selecione um personagem acima e clique em 'Copiar Ficha' para colar no Bloco de Notas ou Word.";
            m_lblSheetCopiedFeedback.Font = new Font("Segoe UI", 8.5f, FontStyle.Italic);
            m_lblSheetCopiedFeedback.ForeColor = Color.FromArgb(140, 225, 175);
            m_lblSheetCopiedFeedback.Location = new Point(15, 260);
            m_lblSheetCopiedFeedback.AutoSize = true;
            tab.Controls.Add(m_lblSheetCopiedFeedback);

            // 2. Painel de Criação de Novo Combatente
            GroupBox grpCreate = new GroupBox();
            grpCreate.Text = " CRIAR NOVO COMBATENTE E POSICIONAR NO CENÁRIO ";
            grpCreate.Font = new Font("Segoe UI", 9f, FontStyle.Bold);
            grpCreate.ForeColor = Color.FromArgb(230, 210, 120);
            grpCreate.Location = new Point(15, 285);
            grpCreate.Size = new Size(630, 275);
            grpCreate.BackColor = Color.FromArgb(22, 24, 32);
            tab.Controls.Add(grpCreate);

            // Linha 1: Equipe, Nome, Token
            Label lblTeam = new Label(); lblTeam.Text = "Equipe:"; lblTeam.Location = new Point(15, 28); lblTeam.AutoSize = true; grpCreate.Controls.Add(lblTeam);
            m_cmbNewTeam = new ComboBox();
            m_cmbNewTeam.DropDownStyle = ComboBoxStyle.DropDownList;
            m_cmbNewTeam.Items.AddRange(new object[] { "Equipe 1 [Aliado - Azul]", "Equipe 2 [Inimigo - Vermelho]" });
            m_cmbNewTeam.SelectedIndex = 0;
            m_cmbNewTeam.Location = new Point(70, 25);
            m_cmbNewTeam.Size = new Size(185, 25);
            grpCreate.Controls.Add(m_cmbNewTeam);

            Label lblName = new Label(); lblName.Text = "Nome:"; lblName.Location = new Point(270, 28); lblName.AutoSize = true; grpCreate.Controls.Add(lblName);
            m_txtNewName = new TextBox();
            m_txtNewName.Text = "Cavaleiro Real";
            m_txtNewName.Location = new Point(320, 25);
            m_txtNewName.Size = new Size(170, 25);
            grpCreate.Controls.Add(m_txtNewName);

            Label lblTok = new Label(); lblTok.Text = "Token:"; lblTok.Location = new Point(505, 28); lblTok.AutoSize = true; grpCreate.Controls.Add(lblTok);
            m_txtNewToken = new TextBox();
            m_txtNewToken.Text = "T01";
            m_txtNewToken.Location = new Point(555, 25);
            m_txtNewToken.Size = new Size(60, 25);
            grpCreate.Controls.Add(m_txtNewToken);

            // Linha 2: Raça e Fisiologia
            Label lblRace = new Label(); lblRace.Text = "Raça:"; lblRace.Location = new Point(15, 68); lblRace.AutoSize = true; grpCreate.Controls.Add(lblRace);
            m_cmbNewRace = new ComboBox();
            m_cmbNewRace.DropDownStyle = ComboBoxStyle.DropDownList;
            foreach (RaceType r in Enum.GetValues(typeof(RaceType)))
            {
                m_cmbNewRace.Items.Add(r);
            }
            m_cmbNewRace.SelectedItem = RaceType.Humano;
            m_cmbNewRace.Location = new Point(70, 65);
            m_cmbNewRace.Size = new Size(185, 25);
            grpCreate.Controls.Add(m_cmbNewRace);

            Label lblPhys = new Label(); lblPhys.Text = "Fisiologia:"; lblPhys.Location = new Point(270, 68); lblPhys.AutoSize = true; grpCreate.Controls.Add(lblPhys);
            m_cmbNewPhys = new ComboBox();
            m_cmbNewPhys.DropDownStyle = ComboBoxStyle.DropDownList;
            m_cmbNewPhys.Items.AddRange(new object[] { "Inalador (Move 3, Jump 1)", "Exalador (Move 4, Jump 2)", "Desconexo (Move 3, Jump 1)" });
            m_cmbNewPhys.SelectedIndex = 0;
            m_cmbNewPhys.Location = new Point(340, 65);
            m_cmbNewPhys.Size = new Size(275, 25);
            grpCreate.Controls.Add(m_cmbNewPhys);

            // Linha 3: Ofício, Nível da Unidade, Grau do Ofício
            Label lblJob = new Label(); lblJob.Text = "Ofício:"; lblJob.Location = new Point(15, 108); lblJob.AutoSize = true; grpCreate.Controls.Add(lblJob);
            m_cmbNewJob = new ComboBox();
            m_cmbNewJob.DropDownStyle = ComboBoxStyle.DropDownList;
            foreach (OficioId j in Enum.GetValues(typeof(OficioId)))
            {
                m_cmbNewJob.Items.Add(j);
            }
            m_cmbNewJob.SelectedItem = OficioId.Soldado;
            m_cmbNewJob.Location = new Point(70, 105);
            m_cmbNewJob.Size = new Size(220, 25);
            grpCreate.Controls.Add(m_cmbNewJob);

            Label lblLvl = new Label(); lblLvl.Text = "LVL Unidade:"; lblLvl.Location = new Point(305, 108); lblLvl.AutoSize = true; grpCreate.Controls.Add(lblLvl);
            m_numNewLevel = new NumericUpDown();
            m_numNewLevel.Minimum = 1; m_numNewLevel.Maximum = 99; m_numNewLevel.Value = 10;
            m_numNewLevel.Location = new Point(395, 105);
            m_numNewLevel.Size = new Size(60, 25);
            grpCreate.Controls.Add(m_numNewLevel);

            Label lblRank = new Label(); lblRank.Text = "Grau Ofício:"; lblRank.Location = new Point(470, 108); lblRank.AutoSize = true; grpCreate.Controls.Add(lblRank);
            m_numNewJobRank = new NumericUpDown();
            m_numNewJobRank.Minimum = 1; m_numNewJobRank.Maximum = 9; m_numNewJobRank.Value = 5;
            m_numNewJobRank.Location = new Point(555, 105);
            m_numNewJobRank.Size = new Size(60, 25);
            grpCreate.Controls.Add(m_numNewJobRank);

            // Linha 4: Posição Inicial X e Y e Botão de Adição
            Label lblPosX = new Label(); lblPosX.Text = "Posição X (0..9):"; lblPosX.Location = new Point(15, 148); lblPosX.AutoSize = true; grpCreate.Controls.Add(lblPosX);
            m_numNewX = new NumericUpDown();
            m_numNewX.Minimum = 0; m_numNewX.Maximum = 9; m_numNewX.Value = 2;
            m_numNewX.Location = new Point(125, 145);
            m_numNewX.Size = new Size(50, 25);
            grpCreate.Controls.Add(m_numNewX);

            Label lblPosY = new Label(); lblPosY.Text = "Posição Y (0..9):"; lblPosY.Location = new Point(195, 148); lblPosY.AutoSize = true; grpCreate.Controls.Add(lblPosY);
            m_numNewY = new NumericUpDown();
            m_numNewY.Minimum = 0; m_numNewY.Maximum = 9; m_numNewY.Value = 2;
            m_numNewY.Location = new Point(305, 145);
            m_numNewY.Size = new Size(50, 25);
            grpCreate.Controls.Add(m_numNewY);

            m_btnAddCustomUnit = CreateButton("+ Adicionar ao Tabuleiro", 380, 142, 235, 32, grpCreate, OnBtnAddCustomUnitClick);
            m_btnAddCustomUnit.BackColor = Color.FromArgb(30, 125, 60);
            m_btnAddCustomUnit.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            // Linha 5: Presets Rápidos de Batalha (1v1 a 5v5)
            Label lblPresets = new Label();
            lblPresets.Text = "Presets Rápidos de Batalha:";
            lblPresets.Location = new Point(15, 195);
            lblPresets.AutoSize = true;
            grpCreate.Controls.Add(lblPresets);

            Button p1 = CreateButton("1v1", 15, 220, 70, 32, grpCreate, delegate { InitializeBattleEncounter(1); });
            Button p2 = CreateButton("2v2", 95, 220, 70, 32, grpCreate, delegate { InitializeBattleEncounter(2); });
            Button p3 = CreateButton("3v3 Padrão", 175, 220, 100, 32, grpCreate, delegate { InitializeBattleEncounter(3); });
            p3.BackColor = Color.FromArgb(40, 80, 130);
            Button p4 = CreateButton("4v4", 285, 220, 70, 32, grpCreate, delegate { InitializeBattleEncounter(4); });
            Button p5 = CreateButton("5v5 Clássico FFT", 365, 220, 135, 32, grpCreate, delegate { InitializeBattleEncounter(5); });
            p5.BackColor = Color.FromArgb(110, 60, 30);
        }

        private Button CreateButton(string text, int x, int y, int w, int h, Control parent, EventHandler onClick)
        {
            Button btn = new Button();
            btn.Text = text;
            btn.Location = new Point(x, y);
            btn.Size = new Size(w, h);
            btn.BackColor = Color.FromArgb(45, 50, 62);
            btn.ForeColor = Color.White;
            btn.FlatStyle = FlatStyle.Flat;
            btn.FlatAppearance.BorderColor = Color.FromArgb(70, 75, 90);
            btn.Click += onClick;
            parent.Controls.Add(btn);
            return btn;
        }

        // ====================================================================
        // INICIALIZAÇÃO DO ENCONTRO NO CENÁRIO 10x10 COM VARIAÇÕES DE ALTURA
        // ====================================================================
        private void InitializeBattleEncounter(int presetUnitsPerTeam = 5)
        {
            m_currentPresetCount = presetUnitsPerTeam;
            m_unitAnimStates.Clear();
            string encId = "SANDBOX_" + DateTime.UtcNow.ToString("yyyyMMdd_HHmmss");
            string logBaseDir = Application.StartupPath;
            m_logWriter = new BattleLogWriter(logBaseDir, encId);

            // Cenário rigorosamente 10x10 quadrados
            m_app = new BattleApplication(encId, 10, 10, 12345, m_logWriter);
            m_app.OnCombatActionLogged += OnCombatActionLogged;
            TacticalBoard2D board = m_app.Board;

            // 1. Rio Central de Água (Coluna X = 3)
            for (int y = 0; y < 10; y++)
            {
                board.GetCell(3, y).Surface = SurfaceType.Agua;
            }

            // 2. Elevação / Platô Central e Montanha a Leste
            // Altura 1 (Z = 1): Colunas 6 e 7
            for (int y = 2; y <= 7; y++)
            {
                board.SetCell(6, y, SurfaceType.Pedra, 1);
                board.SetCell(7, y, SurfaceType.Pedra, 1);
            }

            // Altura 2 (Z = 2): Colina Rochosa
            board.SetCell(7, 3, SurfaceType.Pedra, 2);
            board.SetCell(7, 4, SurfaceType.Pedra, 2);
            board.SetCell(7, 5, SurfaceType.Pedra, 2);

            // Altura 3 (Z = 3): Pico Escarpado (Para testar Jump 1 vs Jump 2)
            board.SetCell(8, 4, SurfaceType.Pedra, 3);
            board.SetCell(8, 5, SurfaceType.Pedra, 3);

            // 3. Posto Elevado a Oeste (Z = 1)
            board.SetCell(1, 2, SurfaceType.Terra, 1);
            board.SetCell(1, 7, SurfaceType.Terra, 1);

            // 4. Obstáculos Intransponíveis
            board.GetCell(4, 4).Surface = SurfaceType.Obstaculo;
            board.GetCell(4, 4).IsWalkable = false;

            double rawSumG;
            int n = board.CalculateTotalNaturalConcentrationN(out rawSumG);
            m_app.AionsEconomy.SetNaturalConcentrationN(n);

            // Equipes Configuradas segundo o Preset
            AddPresetUnits(presetUnitsPerTeam);

            // Iniciar batalha e avançar automaticamente até o primeiro turno conforme regras de CT!
            m_app.StartBattle();
            m_app.AdvanceToNextTurn();

            SyncActiveTurnSelection();
            SetTacticalState(TacticalUIState.WaitingForPlayerCommand);
            UpdateUnitsListView();
            UpdateAllViews();
        }

        private void AddPresetUnits(int count)
        {
            // Equipe 1 (Aliados - Azul)
            if (count >= 1)
            {
                CharacterData u1 = CharacterFactory.CreateCanonicalCharacter("U1_HUMAN", "Darin", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador, m_logWriter);
                m_app.AddUnit(u1, 1, 1, 2, UnitFacing8.East, "C01");
            }
            if (count >= 2)
            {
                CharacterData u2 = CharacterFactory.CreateCanonicalCharacter("U2_MAGE", "Melissa", RaceType.Elfico, OficioId.Mago, 10, PhysiologyTag.Desconexo, m_logWriter);
                m_app.AddUnit(u2, 1, 1, 4, UnitFacing8.East, "M01");
            }
            if (count >= 3)
            {
                CharacterData u3 = CharacterFactory.CreateCanonicalCharacter("U3_FERAL", "Kael", RaceType.Feral, OficioId.Soldado, 10, PhysiologyTag.Inalador, m_logWriter);
                m_app.AddUnit(u3, 1, 1, 6, UnitFacing8.East, "G01");
            }
            if (count >= 4)
            {
                CharacterData u4 = CharacterFactory.CreateCanonicalCharacter("U4_KNIGHT", "Arthur", RaceType.Humano, OficioId.Escudeiro, 10, PhysiologyTag.Exalador, m_logWriter);
                m_app.AddUnit(u4, 1, 2, 3, UnitFacing8.East, "E01");
            }
            if (count >= 5)
            {
                CharacterData u5 = CharacterFactory.CreateCanonicalCharacter("U5_ALCH", "Naomi", RaceType.Naga, OficioId.Alquimista, 10, PhysiologyTag.Inalador, m_logWriter);
                m_app.AddUnit(u5, 1, 2, 5, UnitFacing8.East, "N01");
            }

            // Equipe 2 (Inimigos - Vermelho)
            if (count >= 1)
            {
                CharacterData e1 = CharacterFactory.CreateCanonicalCharacter("E1_ONI", "Gorgoroth", RaceType.Oni, OficioId.Soldado, 10, PhysiologyTag.Exalador, m_logWriter);
                m_app.AddUnit(e1, 2, 8, 2, UnitFacing8.West, "K01");
            }
            if (count >= 2)
            {
                CharacterData e2 = CharacterFactory.CreateCanonicalCharacter("E2_ARCHER", "Sylvana", RaceType.Elfico, OficioId.Arqueiro, 10, PhysiologyTag.Desconexo, m_logWriter);
                m_app.AddUnit(e2, 2, 8, 4, UnitFacing8.West, "A01");
            }
            if (count >= 3)
            {
                CharacterData e3 = CharacterFactory.CreateCanonicalCharacter("E3_NAGA", "Sariha", RaceType.Naga, OficioId.Mago, 10, PhysiologyTag.Inalador, m_logWriter);
                m_app.AddUnit(e3, 2, 8, 6, UnitFacing8.West, "N02");
            }
            if (count >= 4)
            {
                CharacterData e4 = CharacterFactory.CreateCanonicalCharacter("E4_FERAL", "Fenrir", RaceType.Feral, OficioId.Soldado, 10, PhysiologyTag.Inalador, m_logWriter);
                m_app.AddUnit(e4, 2, 7, 1, UnitFacing8.West, "F01");
            }
            if (count >= 5)
            {
                CharacterData e5 = CharacterFactory.CreateCanonicalCharacter("E5_DRAC", "Dracos", RaceType.Draconiano, OficioId.Soldado, 10, PhysiologyTag.Exalador, m_logWriter);
                m_app.AddUnit(e5, 2, 7, 7, UnitFacing8.West, "D01");
            }
        }

        private void OnCombatActionLogged(string message)
        {
            m_combatActionLog.Add(message);
            if (m_combatActionLog.Count > 200) m_combatActionLog.RemoveAt(0);

            if (m_lstEvents != null)
            {
                m_lstEvents.Items.Add(message);
                m_lstEvents.SelectedIndex = m_lstEvents.Items.Count - 1;
            }

            if (m_txtPreview != null && m_pendingAttackPreview == null)
            {
                UpdateCombatPreviewView();
            }
        }

        private void SyncActiveTurnSelection()
        {
            if (m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
            {
                m_selectedUnitId = m_app.ActiveTurnUnitId;
                BattleUnitState activeUnit = m_app.Units[m_selectedUnitId];
                m_selectedCellX = activeUnit.GridX;
                m_selectedCellY = activeUnit.GridY;

                string teamLabel = activeUnit.TeamId == 1 ? "Equipe 1 [Aliado]" : "Equipe 2 [Inimigo]";
                string physLabel = activeUnit.Character.Physiology == PhysiologyTag.Exalador ? "Exalador (Move 4, Jump 2)" : "Inalador (Move 3, Jump 1)";
                m_lblStatus.Text = string.Format("TURNO ATIVO: {0} ({1}) — {2} [{3}]! Pressione [M] para mover ou [1] para atacar.",
                    activeUnit.Character.Name, activeUnit.TokenCode, teamLabel, physLabel);
            }
        }

        // ================================================================
        // ROTATION AND PROJECTION TRANSFORMATIONS
        // ================================================================
        private void RotateCoords(int x, int y, out int rx, out int ry)
        {
            int n = 9; // Grid 10x10 (0 a 9)
            switch (m_cameraRotation)
            {
                case 1: // 90°
                    rx = y;
                    ry = n - x;
                    break;
                case 2: // 180°
                    rx = n - x;
                    ry = n - y;
                    break;
                case 3: // 270°
                    rx = n - y;
                    ry = x;
                    break;
                default: // 0°
                    rx = x;
                    ry = y;
                    break;
            }
        }

        private void UnrotateCoords(int rx, int ry, out int x, out int y)
        {
            int n = 9;
            switch (m_cameraRotation)
            {
                case 1:
                    x = n - ry;
                    y = rx;
                    break;
                case 2:
                    x = n - rx;
                    y = n - ry;
                    break;
                case 3:
                    x = ry;
                    y = n - rx;
                    break;
                default:
                    x = rx;
                    y = ry;
                    break;
            }
        }

        private void OnBtnRotateLeftClick(object sender, EventArgs e)
        {
            m_cameraRotation = (m_cameraRotation + 3) % 4;
            UpdateCameraAngleLabel();
            m_boardPanel.Invalidate();
        }

        private void OnBtnRotateRightClick(object sender, EventArgs e)
        {
            m_cameraRotation = (m_cameraRotation + 1) % 4;
            UpdateCameraAngleLabel();
            m_boardPanel.Invalidate();
        }

        private void OnBtnToggleViewClick(object sender, EventArgs e)
        {
            m_is3DView = !m_is3DView;
            m_btnToggleView.Text = m_is3DView ? "Modo: 3D [V]" : "Modo: 2D [V]";
            m_boardPanel.Invalidate();
        }

        private void OnBtnToggleSpritesClick(object sender, EventArgs e)
        {
            m_useAnimatedSprites = !m_useAnimatedSprites;
            if (m_btnToggleSprites != null)
            {
                m_btnToggleSprites.Text = m_useAnimatedSprites ? "Sprites: ON [S]" : "Cubos 3D [S]";
                m_btnToggleSprites.BackColor = m_useAnimatedSprites
                    ? Color.FromArgb(26, 102, 92)
                    : Color.FromArgb(65, 65, 78);
            }
            m_boardPanel.Invalidate();
        }

        private void SetCameraZoom(float newZoom)
        {
            float clamped = Math.Max(ZOOM_MIN, Math.Min(ZOOM_MAX, newZoom));
            m_cameraZoom = clamped;
            if (m_cameraZoom <= ZOOM_DEFAULT + 0.02f)
            {
                m_cameraPanX = 0f;
                m_cameraPanY = 0f;
            }
            else
            {
                ClampCameraPan();
            }
            if (m_btnZoomReset != null)
            {
                m_btnZoomReset.Text = string.Format("🔍 {0}%", (int)Math.Round(m_cameraZoom * 100f));
            }
            if (m_boardPanel != null) m_boardPanel.Invalidate();
        }

        private void ClampCameraPan()
        {
            float maxPanX = Math.Max(0f, (m_cameraZoom - 1.15f) * 260f);
            float maxPanY = Math.Max(0f, (m_cameraZoom - 1.15f) * 220f);
            m_cameraPanX = Math.Max(-maxPanX, Math.Min(maxPanX, m_cameraPanX));
            m_cameraPanY = Math.Max(-maxPanY, Math.Min(maxPanY, m_cameraPanY));
        }

        private void OnBtnZoomInClick(object sender, EventArgs e)
        {
            SetCameraZoom(m_cameraZoom + 0.12f);
        }

        private void OnBtnZoomOutClick(object sender, EventArgs e)
        {
            SetCameraZoom(m_cameraZoom - 0.12f);
        }

        private void OnBtnZoomResetClick(object sender, EventArgs e)
        {
            m_cameraPanX = 0f;
            m_cameraPanY = 0f;
            SetCameraZoom(ZOOM_DEFAULT);
        }

        private void OnBoardPanelMouseWheel(object sender, MouseEventArgs e)
        {
            if (!m_is3DView) return;
            float delta = e.Delta > 0 ? 0.10f : -0.10f;
            SetCameraZoom(m_cameraZoom + delta);
        }

        private void OnFormMouseWheel(object sender, MouseEventArgs e)
        {
            if (!m_is3DView || m_boardPanel == null) return;
            Point pt = m_boardPanel.PointToClient(Cursor.Position);
            if (m_boardPanel.ClientRectangle.Contains(pt))
            {
                float delta = e.Delta > 0 ? 0.10f : -0.10f;
                SetCameraZoom(m_cameraZoom + delta);
            }
        }

        private void OnBoardPanelMouseDown(object sender, MouseEventArgs e)
        {
            if (m_is3DView && e.Button == MouseButtons.Middle)
            {
                m_isPanningCamera = true;
                m_panLastMousePos = e.Location;
                m_boardPanel.Cursor = Cursors.SizeAll;
            }
        }

        private void OnBoardPanelMouseUp(object sender, MouseEventArgs e)
        {
            if (e.Button == MouseButtons.Middle && m_isPanningCamera)
            {
                m_isPanningCamera = false;
                m_boardPanel.Cursor = Cursors.Default;
            }
        }

        private void UpdateCameraAngleLabel()
        {
            string[] angles = new string[] { "Ângulo: 0° [Sul]", "Ângulo: 90° [Leste]", "Ângulo: 180° [Norte]", "Ângulo: 270° [Oeste]" };
            m_lblCameraAngle.Text = angles[m_cameraRotation];
        }

        // ================================================================
        // KEYBOARD SHORTCUTS
        // ================================================================
        private void OnFormKeyDown(object sender, KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Escape)
            {
                CancelTargetingMode();
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.Q)
            {
                OnBtnRotateLeftClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.W)
            {
                OnBtnRotateRightClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.V)
            {
                OnBtnToggleViewClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.S)
            {
                OnBtnToggleSpritesClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.Add || e.KeyCode == Keys.Oemplus)
            {
                OnBtnZoomInClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.Subtract || e.KeyCode == Keys.OemMinus)
            {
                OnBtnZoomOutClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.D0 || e.KeyCode == Keys.NumPad0)
            {
                OnBtnZoomResetClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.Space)
            {
                OnBtnStepTickClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.Enter)
            {
                OnBtnNextTurnClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.A)
            {
                OnBtnAutoPlayClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.I)
            {
                OnBtnAiStepClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.R)
            {
                OnBtnResetClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.M)
            {
                OnBtnTacMoveClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.D1)
            {
                OnBtnActAttackClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.D2)
            {
                OnBtnActIgnisClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.E)
            {
                OnBtnTacWaitClick(this, EventArgs.Empty);
                e.Handled = true;
            }
        }

        private void CancelTargetingMode()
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
        }

        // ================================================================
        // EXECUTION & COMMAND CONTROLS
        // ================================================================
        private void OnBtnStartClick(object sender, EventArgs e)
        {
            if (m_app.State == BattleState.NotStarted)
            {
                m_app.StartBattle();
            }
            m_app.AdvanceToNextTurn();
            SyncActiveTurnSelection();
            UpdateAllViews();
        }

        private void OnBtnStepTickClick(object sender, EventArgs e)
        {
            CancelTargetingMode();
            if (m_app.State == BattleState.NotStarted)
            {
                m_app.StartBattle();
            }
            if (m_app.State == BattleState.InProgress)
            {
                m_app.AdvanceOneClocktick();
                SyncActiveTurnSelection();
                UpdateAllViews();
            }
        }

        private void OnBtnNextTurnClick(object sender, EventArgs e)
        {
            if (m_app.State == BattleState.NotStarted)
            {
                m_app.StartBattle();
            }
            if (m_app.State == BattleState.InProgress)
            {
                CancelTargetingMode();
                m_app.AdvanceToNextTurn(1000);
                SyncActiveTurnSelection();
                UpdateAllViews();
            }
        }

        private void OnBtnAutoPlayClick(object sender, EventArgs e)
        {
            m_isAutoPlaying = !m_isAutoPlaying;
            if (m_isAutoPlaying)
            {
                m_btnAutoPlay.Text = "Pausar Auto [A]";
                m_btnAutoPlay.BackColor = Color.FromArgb(130, 40, 40);
                m_autoPlayTimer.Start();
            }
            else
            {
                m_btnAutoPlay.Text = "Auto-Play [A]";
                m_btnAutoPlay.BackColor = Color.FromArgb(45, 50, 60);
                m_autoPlayTimer.Stop();
            }
        }

        private void OnAutoPlayTick(object sender, EventArgs e)
        {
            if (m_app.State == BattleState.FinishedVictoryTeam1 || m_app.State == BattleState.FinishedVictoryTeam2 || m_app.State == BattleState.Draw)
            {
                m_autoPlayTimer.Stop();
                m_isAutoPlaying = false;
                m_btnAutoPlay.Text = "Auto-Play [A]";
                m_btnAutoPlay.BackColor = Color.FromArgb(45, 50, 60);
                return;
            }

            CancelTargetingMode();

            if (m_app.ActiveTurnUnitId != null)
            {
                SimpleTestAi.ExecuteTurn(m_app, m_app.ActiveTurnUnitId);
                m_app.AdvanceToNextTurn(1000);
            }
            else
            {
                m_app.AdvanceOneClocktick();
            }

            SyncActiveTurnSelection();
            UpdateAllViews();
        }

        private void OnBtnAiStepClick(object sender, EventArgs e)
        {
            CancelTargetingMode();
            if (m_app.State == BattleState.InProgress && m_app.ActiveTurnUnitId != null)
            {
                SimpleTestAi.ExecuteTurn(m_app, m_app.ActiveTurnUnitId);
                m_app.AdvanceToNextTurn(500);
            }
            else
            {
                m_app.AdvanceToNextTurn(500);
                if (m_app.ActiveTurnUnitId != null)
                {
                    SimpleTestAi.ExecuteTurn(m_app, m_app.ActiveTurnUnitId);
                    m_app.AdvanceToNextTurn(500);
                }
            }
            SyncActiveTurnSelection();
            UpdateAllViews();
        }

        private void OnBtnResetClick(object sender, EventArgs e)
        {
            if (m_logWriter != null)
            {
                m_logWriter.Close();
            }
            if (m_isAutoPlaying)
            {
                m_autoPlayTimer.Stop();
                m_isAutoPlaying = false;
                m_btnAutoPlay.Text = "Auto-Play [A]";
                m_btnAutoPlay.BackColor = Color.FromArgb(45, 50, 60);
            }
            CancelTargetingMode();
            InitializeBattleEncounter(m_currentPresetCount);
        }

        private void OnBtnOpenLogsClick(object sender, EventArgs e)
        {
            if (m_logWriter != null && Directory.Exists(m_logWriter.OutputDirectory))
            {
                m_logWriter.Flush();
                System.Diagnostics.Process.Start("explorer.exe", m_logWriter.OutputDirectory);
            }
            else
            {
                MessageBox.Show("Diretório de logs ainda não gerado.", "SfNL Telemetria", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
        }

        // ====================================================================
        // SELEÇÃO DE MOVIMENTO E ALCANCE COM AZUL FLUORESCENTE (Estilo FFT)
        // ====================================================================
        // ================================================================
        // MÁQUINA DE ESTADOS TÁTICOS (ESTILO FINAL FANTASY TACTICS)
        // ================================================================
        public void SetTacticalState(TacticalUIState newState)
        {
            m_tacticalState = newState;

            if (m_logWriter != null && m_app != null)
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
            if (m_pnlTacticalAiming != null)
            {
                m_pnlTacticalAiming.Visible = (newState == TacticalUIState.SelectingTarget || newState == TacticalUIState.SelectingMovementDestination);
                if (newState == TacticalUIState.SelectingTarget)
                {
                    m_lblAimingPrompt.Text = string.Format(
                        "MIRA ATIVA: [{0}]\r\n" +
                        "Clique em um alvo destacado no mapa (Vermelho = Alcance).\r\n" +
                        "Ou clique em Cancelar para voltar ao menu de comandos.",
                        (!string.IsNullOrEmpty(m_pendingSkillName) ? m_pendingSkillName : "Ataque Físico"));
                }
                else if (newState == TacticalUIState.SelectingMovementDestination)
                {
                    m_lblAimingPrompt.Text =
                        "MOVIMENTO ATIVO:\r\n" +
                        "Clique em um quadrado azul fluorescente para mover a unidade.\r\n" +
                        "Ou clique em Cancelar para desistir do movimento.";
                }
            }
            m_pnlTacticalTargetPrompt.Visible = (newState == TacticalUIState.TargetTypePrompt);
            m_pnlTacticalForecast.Visible = (newState == TacticalUIState.ConfirmingAction);
            m_pnlTacticalWaitFacing.Visible = (newState == TacticalUIState.SelectingFacing);

            if (m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
            {
                BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];

                // Badges da Economia de Ações (DISPONÍVEL, USADO, BLOQUEADO)
                if (u.CanMove)
                {
                    m_btnTacMove.Enabled = true;
                    m_btnTacMove.Text = "Mover [M] ✓ DISP";
                    m_btnTacMove.BackColor = Color.FromArgb(20, 110, 190);
                }
                else if (u.MoveActionsUsed > 0)
                {
                    m_btnTacMove.Enabled = false;
                    m_btnTacMove.Text = "Mover [M] • USADO";
                    m_btnTacMove.BackColor = Color.FromArgb(100, 90, 30);
                }
                else
                {
                    m_btnTacMove.Enabled = false;
                    m_btnTacMove.Text = "Mover [M] ✕ BLOQ";
                    m_btnTacMove.BackColor = Color.FromArgb(100, 40, 40);
                }

                if (u.CanAct)
                {
                    m_btnTacAct.Enabled = true;
                    m_btnTacAct.Text = "Ação (Act) [A] ✓ DISP";
                    m_btnTacAct.BackColor = Color.FromArgb(170, 45, 45);
                }
                else if (u.CombatActionsUsed > 0)
                {
                    m_btnTacAct.Enabled = false;
                    m_btnTacAct.Text = "Ação (Act) [A] • USADO";
                    m_btnTacAct.BackColor = Color.FromArgb(100, 90, 30);
                }
                else
                {
                    m_btnTacAct.Enabled = false;
                    m_btnTacAct.Text = "Ação (Act) [A] ✕ BLOQ";
                    m_btnTacAct.BackColor = Color.FromArgb(100, 40, 40);
                }

                m_btnTacWait.Enabled = true;

                switch (newState)
                {
                    case TacticalUIState.WaitingForPlayerCommand:
                        var acc = m_app.AionsEconomy != null ? m_app.AionsEconomy.GetAccount(u.Character.Id) : null;
                        double normA = acc != null ? acc.A : u.Character.CurrentMP;
                        double inlA = acc != null ? acc.I : u.Character.CurrentINL;
                        double pCom = acc != null ? acc.P : 0.0;
                        double freeA = Math.Max(0.0, normA + inlA - pCom);
                        string castInfo = !string.IsNullOrEmpty(u.ActiveCastingSkill)
                            ? string.Format(" | ⏳ Recitando: {0} ({1}t restantes)", u.ActiveCastingSkill, u.CastingTicksRemaining)
                            : "";
                        m_lblTacticalPrompt.Text = string.Format(
                            "TURNO ATIVO: [{0}] {1} (HP: {2}/{3} | Aions Livres: {4:F0} [Normal: {5:F0} | INL: {6:F0}/{7:F0}] | Move: {8} | Jump: {9}){10}",
                            u.TokenCode != null ? u.TokenCode : u.Character.Id, u.Character.Name,
                            u.Character.CurrentHP, u.Character.MaxHP, freeA, normA, inlA, u.Character.INL_Max,
                            u.Character.Move, u.Character.Jump, castInfo);
                        break;
                    case TacticalUIState.SelectingMovementDestination:
                        m_lblTacticalPrompt.Text = "MOVER: Selecione o quadrado de destino destacado em Azul Fluorescente no mapa.";
                        break;
                    case TacticalUIState.MoveConfirm:
                        m_lblTacticalPrompt.Text = string.Format("CONFIRMAR: Personagem posicionado em ({0}, {1}). Deseja fixar ou desfazer?", u.GridX, u.GridY);
                        break;
                    case TacticalUIState.SelectingAction:
                        m_lblTacticalPrompt.Text = "AÇÃO: Escolha o ataque físico, magia de ofício ou item no menu abaixo:";
                        break;
                    case TacticalUIState.SelectingTarget:
                        m_lblTacticalPrompt.Text = string.Format("MIRA: Selecione o alvo de {0} no mapa (Alcance em Vermelho / AoE em Laranja).", m_pendingSkillName);
                        break;
                    case TacticalUIState.TargetTypePrompt:
                        m_lblTacticalPrompt.Text = string.Format("MODO DE MIRA: Deseja mirar na Unidade ou fixar no Quadrado para {0}?", m_pendingSkillName);
                        break;
                    case TacticalUIState.ConfirmingAction:
                        m_lblTacticalPrompt.Text = "PREVISÃO DE COMBATE: Verifique as estimativas e confirme a execução.";
                        break;
                    case TacticalUIState.SelectingFacing:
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

            SetTacticalState(TacticalUIState.SelectingMovementDestination);
            m_boardPanel.Invalidate();
        }

        private void OnBtnConfirmMoveClick(object sender, EventArgs e)
        {
            m_targetingMode = TargetingMode.None;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();

            if (m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
            {
                BattleUnitState activeUnit = m_app.Units[m_app.ActiveTurnUnitId];
                if (!activeUnit.CanAct && !activeUnit.CanMove)
                {
                    SetTacticalState(TacticalUIState.SelectingFacing);
                    UpdateAllViews();
                    return;
                }
            }

            SetTacticalState(TacticalUIState.WaitingForPlayerCommand);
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
                    SetTacticalState(TacticalUIState.WaitingForPlayerCommand);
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

            SetTacticalState(TacticalUIState.SelectingAction);
        }

        private void OnBtnActBackClick(object sender, EventArgs e)
        {
            m_targetingMode = TargetingMode.None;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();
            SetTacticalState(TacticalUIState.WaitingForPlayerCommand);
            m_boardPanel.Invalidate();
        }

        private void StartSkillTargeting(string skillName, int minRange, int maxRange, int aoeRadius)
        {
            if (m_app.ActiveTurnUnitId == null) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];

            SkillDefinition def = m_app.GetSkillDefinition(skillName);
            if (def != null && BattleApplication.IsPassiveSkill(def))
            {
                MessageBox.Show(
                    string.Format("'{0}' é uma habilidade passiva ({1}) e já permanece ativa automaticamente enquanto equipada no slot.", def.Name, def.SlotType),
                    "Habilidade Passiva", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }

            m_pendingSkillName = skillName;
            m_pendingMinRange = minRange;
            m_pendingMaxRange = maxRange;
            m_pendingAoERadius = aoeRadius;

            m_targetingMode = (skillName != null && skillName.IndexOf("Ataque", StringComparison.OrdinalIgnoreCase) >= 0) ? TargetingMode.Attack : TargetingMode.Skill;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();

            // Habilidade exclusiva de auto-alvo (Self-only, MaxRange == 0): dispensa mira no mapa e vai direto à previsão/confirmação!
            if (minRange == 0 && maxRange == 0)
            {
                m_pendingTargetX = u.GridX;
                m_pendingTargetY = u.GridY;
                m_pendingTargetUnitId = u.Character.Id;
                m_pendingTargetsUnit = true;
                m_targetingMode = TargetingMode.None;
                ShowForecastForPendingTarget();
                m_boardPanel.Invalidate();
                return;
            }

            var validCells = m_app.CalculateSkillRange(m_app.ActiveTurnUnitId, skillName);
            for (int i = 0; i < validCells.Count; i++)
            {
                m_highlightedCoords.Add(validCells[i].X + "," + validCells[i].Y);
            }

            SetTacticalState(TacticalUIState.SelectingTarget);
            m_boardPanel.Invalidate();
        }

        private void OnBtnActAttackClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null || !m_app.Units.ContainsKey(m_app.ActiveTurnUnitId)) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];
            int minR = 1;
            int maxR = (u.Character.CurrentOficio == OficioId.Arqueiro) ? 5 : 1;
            StartSkillTargeting("Ataque Físico", minR, maxR, 0);
        }
        private void OnBtnActIgnisClick(object sender, EventArgs e)   { StartSkillTargeting("Ignis Orbis!", 1, 4, 1); }
        private void OnBtnActVentusClick(object sender, EventArgs e)  { StartSkillTargeting("Ventus Orbis!", 1, 4, 1); }
        private void OnBtnActGlacieClick(object sender, EventArgs e)  { StartSkillTargeting("Glacie Orbis!", 1, 4, 1); }
        private void OnBtnActTriaDonoClick(object sender, EventArgs e){ StartSkillTargeting("Tria Dono", 0, 3, 1); }
        private void OnBtnActPassusClick(object sender, EventArgs e)  { StartSkillTargeting("Ferrum Custodiat!", 0, 0, 0); }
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
            SetTacticalState(TacticalUIState.SelectingAction);
        }

        private void ShowForecastForPendingTarget()
        {
            if (m_pendingSkillName != null && m_pendingSkillName.IndexOf("Ataque", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                if (m_pendingAttackPreview != null)
                {
                    m_lblForecastDetails.Text = string.Format("PREVISÃO: {0} -> {1} | Dano Estimado: {2} | Acerto: {3}% | Direção: {4}",
                        m_app.ActiveTurnUnitId, m_pendingTargetUnitId,
                        m_pendingAttackPreview.EstimatedLiquidDamage, m_pendingAttackPreview.HitChancePercent,
                        m_pendingAttackPreview.FacingRelative);
                }
            }
            else
            {
                SkillDefinition def = m_app.GetSkillDefinition(m_pendingSkillName);
                bool isSelfOnly = (m_pendingMinRange == 0 && m_pendingMaxRange == 0);
                if (isSelfOnly && m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
                {
                    BattleUnitState cu = m_app.Units[m_app.ActiveTurnUnitId];
                    string effectTag = (def != null && (def.IsBuff || def.Power <= 0)) ? "Postura / Suporte (Sem Dano)" : "Efeito Imediato";
                    m_lblForecastDetails.Text = string.Format("AUTO-ALVO: [{0}] {1} ativará {2} sobre si mesmo | {3} | Confirmar?",
                        cu.TokenCode, cu.Character.Name, m_pendingSkillName, effectTag);
                }
                else
                {
                    string targetDesc = m_pendingTargetsUnit ? ("Unidade " + m_pendingTargetUnitId) : string.Format("Painel ({0}, {1})", m_pendingTargetX, m_pendingTargetY);
                    m_lblForecastDetails.Text = string.Format("PREVISÃO: {0} conjurará {1} em {2} (AoE: {3}) | Acerto: 100%",
                        m_app.ActiveTurnUnitId, m_pendingSkillName, targetDesc, m_pendingAoERadius);
                }
            }
            SetTacticalState(TacticalUIState.ConfirmingAction);
        }

        private void OnBtnConfirmActionClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null) return;
            string actingUnitId = m_app.ActiveTurnUnitId;
            string reason = "";

            if (m_pendingSkillName != null && m_pendingSkillName.IndexOf("Ataque", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                if (m_pendingTargetUnitId != null)
                {
                    if (m_app.Units.ContainsKey(actingUnitId) && m_app.Units.ContainsKey(m_pendingTargetUnitId))
                    {
                        BattleUnitState atkU = m_app.Units[actingUnitId];
                        BattleUnitState tgtU = m_app.Units[m_pendingTargetUnitId];
                        UnitFacing8 face = ComputeFacingFromDelta(tgtU.GridX - atkU.GridX, tgtU.GridY - atkU.GridY, atkU.Facing);
                        TriggerUnitAnim(actingUnitId, "Attack", 0.78, face);
                    }
                    m_app.CommandAttack(actingUnitId, m_pendingTargetUnitId, out reason);
                }
            }
            else
            {
                m_app.CommandExecuteSkill(actingUnitId, m_pendingSkillName, m_pendingTargetX, m_pendingTargetY, m_pendingTargetsUnit, out reason);
                if (m_app.Units.ContainsKey(actingUnitId))
                {
                    BattleUnitState castU = m_app.Units[actingUnitId];
                    if (string.IsNullOrEmpty(castU.ActiveCastingSkill))
                    {
                        UnitFacing8 face = ComputeFacingFromDelta(m_pendingTargetX - castU.GridX, m_pendingTargetY - castU.GridY, castU.Facing);
                        TriggerUnitAnim(actingUnitId, "Attack", 0.68, face);
                    }
                }
            }

            m_lblStatus.Text = reason;
            m_targetingMode = TargetingMode.None;
            m_highlightedCoords.Clear();
            m_hoverAoECoords.Clear();

            if (m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
            {
                BattleUnitState activeUnit = m_app.Units[m_app.ActiveTurnUnitId];
                if (!activeUnit.CanAct && !activeUnit.CanMove)
                {
                    SetTacticalState(TacticalUIState.SelectingFacing);
                    UpdateAllViews();
                    return;
                }
            }

            SetTacticalState(TacticalUIState.WaitingForPlayerCommand);
            UpdateAllViews();
        }

        private void OnBtnCancelForecastClick(object sender, EventArgs e)
        {
            SetTacticalState(TacticalUIState.SelectingAction);
        }

        private void OnBtnTacWaitClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }
            if (m_app.ActiveTurnUnitId == null) return;

            SetTacticalState(TacticalUIState.SelectingFacing);
        }

        private void FinishTurnWithFacing(UnitFacing8? facing)
        {
            if (m_app.ActiveTurnUnitId == null) return;
            string finishedUnitId = m_app.ActiveTurnUnitId;
            CancelTargetingMode();

            string reason;
            bool ok = m_app.CommandEndTurn(finishedUnitId, facing, out reason);
            m_lblStatus.Text = reason;

            SyncActiveTurnSelection();

            SetTacticalState(TacticalUIState.WaitingForPlayerCommand);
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
            int cardH = 68;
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
                    string jobName = u.Character.CurrentSkin.ToString();
                    if (jobName.Length > 12) jobName = jobName.Substring(0, 11) + "..";
                    g.DrawString(jobName, infoFont, isDead ? Brushes.DarkGray : Brushes.LightGray, 8, cardY + 22);

                    string hpStr = string.Format("HP: {0}/{1}", u.Character.CurrentHP, u.Character.MaxHP);
                    g.DrawString(hpStr, infoFont, isDead ? Brushes.DarkGray : Brushes.LightGreen, 8, cardY + 34);

                    UnitAionAccount acc = (m_app != null && m_app.AionsEconomy != null) ? m_app.AionsEconomy.GetAccount(u.Character.Id) : null;
                    double rate = acc != null ? acc.CalculateTickAbsorptionPotential(m_app.AionsEconomy.BankINL) : 0.0;
                    string aionStr = string.Format("A:{0} I:{1} (+{2:F0}/t)", u.Character.CurrentMP, u.Character.CurrentINL, rate);
                    using (Font miniFont = new Font("Segoe UI", 6.8f, FontStyle.Bold))
                    using (SolidBrush inlBrush = new SolidBrush(Color.FromArgb(130, 220, 255)))
                    {
                        g.DrawString(aionStr, miniFont, isDead ? Brushes.DarkGray : inlBrush, 8, cardY + 46);
                    }

                    // Barra de CT
                    int barW = cardW - 16;
                    int barH = 5;
                    int fillW = (int)Math.Max(0, Math.Min(barW, (u.CT / 100.0f) * barW));

                    using (SolidBrush barBg = new SolidBrush(Color.FromArgb(10, 12, 16)))
                    using (SolidBrush barFill = new SolidBrush(isActive ? Color.Gold : (u.CT >= 100 ? Color.Cyan : Color.FromArgb(70, 160, 240))))
                    {
                        g.FillRectangle(barBg, 8, cardY + 58, barW, barH);
                        if (!isDead && fillW > 0)
                        {
                            g.FillRectangle(barFill, 8, cardY + 58, fillW, barH);
                        }
                        g.DrawRectangle(Pens.Black, 8, cardY + 58, barW, barH);
                    }

                    // Se estiver conjurando, desenhar tag de carga
                    if (u.CastingTicksRemaining > 0 && !string.IsNullOrEmpty(u.ActiveCastingSkill))
                    {
                        using (SolidBrush castBg = new SolidBrush(Color.FromArgb(110, 30, 140)))
                        using (Brush castBr = new SolidBrush(Color.Yellow))
                        {
                            g.FillRectangle(castBg, cardW - 36, cardY + 18, 32, 14);
                            g.DrawString("⏳" + u.CastingTicksRemaining + "t", infoFont, castBr, cardW - 34, cardY + 19);
                        }
                    }

                    cardY += cardH + 5;
                }
            }
        }

        private void OnAtListPanelMouseClick(object sender, MouseEventArgs e)
        {
            if (m_app == null || m_app.Units == null) return;
            int cardH = 68 + 5;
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
                if (m_logWriter == null)
                {
                    MessageBox.Show("Nenhum gravador de telemetria ativo.", "Aviso", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    return;
                }

                // Exportar snapshot de todos os 27 arquivos sem fechar os writers de telemetria
                m_logWriter.ExportSnapshot();

                string zipPath = m_logWriter.CreateCompleteZipPackage();
                string encounterDir = m_logWriter.OutputDirectory;
                string battleLogPath = Path.Combine(encounterDir, "battle.log.txt");

                // Copiar ZIP para o Desktop para acesso imediato do usuário e da auditoria
                string desktopPath = Environment.GetFolderPath(Environment.SpecialFolder.Desktop);
                string desktopZip = Path.Combine(desktopPath, m_logWriter.EncounterId + "_AUDITORIA_INTEGRAL.zip");
                if (File.Exists(zipPath))
                {
                    File.Copy(zipPath, desktopZip, true);
                }

                string msg = string.Format(
                    "Auditoria Integral SfNL V109 exportada com sucesso (SEM TRUNCAMENTO)!\r\n\r\n" +
                    "Total de Eventos Gravados: {0} eventos continuos\r\n" +
                    "Arquivos Normativos Gerados: 27 arquivos derivados (JSONL, CSV, TXT, MD)\r\n\r\n" +
                    "Pacote ZIP Oficial na Area de Trabalho:\r\n{1}\r\n\r\n" +
                    "Diretorio Completo de Auditoria:\r\n{2}\r\n\r\n" +
                    "Deseja abrir o relatorio oficial 'battle.log.txt' agora?",
                    m_logWriter.EventsInMemory.Count, desktopZip, encounterDir);

                DialogResult res = MessageBox.Show(msg, "Exportação Concluída — REV3 Integral", MessageBoxButtons.YesNo, MessageBoxIcon.Information);
                if (res == DialogResult.Yes && File.Exists(battleLogPath))
                {
                    System.Diagnostics.Process.Start("notepad.exe", battleLogPath);
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show("Erro ao exportar telemetria integral: " + ex.Message, "Erro na Exportação", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }
        private string FindTargetUnitIdAt(int x, int y)
        {
            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                if (kvp.Value.GridX == x && kvp.Value.GridY == y && kvp.Value.IsAlive)
                {
                    return kvp.Key;
                }
            }
            return null;
        }

        private BattleUnitState FindUnitAt(int x, int y)
        {
            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                if (kvp.Value.GridX == x && kvp.Value.GridY == y && kvp.Value.IsAlive)
                {
                    return kvp.Value;
                }
            }
            return null;
        }

        private BattleUnitState FindAnyUnitAt(int x, int y)
        {
            BattleUnitState deadFallback = null;
            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                if (kvp.Value.GridX == x && kvp.Value.GridY == y)
                {
                    if (kvp.Value.IsAlive) return kvp.Value;
                    if (deadFallback == null) deadFallback = kvp.Value;
                }
            }
            return deadFallback;
        }

        // ================================================================
        // RENDERIZAÇÃO DO TABULEIRO (3D ISOMÉTRICO OU 2D)
        // ================================================================
        private void OnBoardPanelPaint(object sender, PaintEventArgs e)
        {
            Graphics g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;

            if (m_is3DView)
            {
                DrawBoard3D(g);
            }
            else
            {
                DrawBoard2D(g);
            }

            DrawCinematicRecitationBanner(g);
        }

        private class DeferredUnitHud
        {
            public BattleUnitState Unit;
            public float DrawCx;
            public float DrawCy;
            public bool IsDead;
        }

        private readonly List<DeferredUnitHud> m_deferredSpriteHuds = new List<DeferredUnitHud>();

        private void DrawBoard3D(Graphics g)
        {
            m_deferredSpriteHuds.Clear();
            TacticalBoard2D board = m_app.Board;
            Font zFont = new Font("Segoe UI", 7.5f, FontStyle.Bold);
            Brush zBrush = new SolidBrush(Color.FromArgb(230, 240, 255));

            // Back-to-Front Depth Sorting: percorrer sum = rx + ry de 0 até 18
            for (int s = 0; s <= 18; s++)
            {
                for (int rx = 0; rx <= 9; rx++)
                {
                    int ry = s - rx;
                    if (ry < 0 || ry >= 10) continue;

                    int x, y;
                    UnrotateCoords(rx, ry, out x, out y);
                    TacticalGridCell cell = board.GetCell(x, y);
                    int z = cell.ElevationZ;

                    // Centro do topo do losango isométrico (com Zoom e Pan)
                    float ox = IsoOriginX;
                    float oy = IsoOriginY;
                    float hw = IsoHW;
                    float hh = IsoHH;
                    float zstep = IsoZStep;
                    float cx = ox + (rx - ry) * hw;
                    float cy = oy + (rx + ry) * hh - (z * zstep);

                    PointF pTop = new PointF(cx, cy - hh);
                    PointF pRight = new PointF(cx + hw, cy);
                    PointF pBottom = new PointF(cx, cy + hh);
                    PointF pLeft = new PointF(cx - hw, cy);

                    PointF[] topFace = new PointF[] { pTop, pRight, pBottom, pLeft };

                    // 1. Paredes Volumétricas Laterais do Bloco (Altura Z + Base)
                    float wallH = (z * zstep) + (12f * m_cameraZoom);
                    PointF[] leftWall = new PointF[] {
                        pLeft,
                        pBottom,
                        new PointF(cx, cy + hh + wallH),
                        new PointF(cx - hw, cy + wallH)
                    };

                    PointF[] rightWall = new PointF[] {
                        pBottom,
                        pRight,
                        new PointF(cx + hw, cy + wallH),
                        new PointF(cx, cy + hh + wallH)
                    };

                    Color baseColor = GetSurfaceColor(cell.Surface);
                    Color leftWallColor = Color.FromArgb(Math.Max(0, (int)(baseColor.R * 0.72f)), Math.Max(0, (int)(baseColor.G * 0.72f)), Math.Max(0, (int)(baseColor.B * 0.72f)));
                    Color rightWallColor = Color.FromArgb(Math.Max(0, (int)(baseColor.R * 0.50f)), Math.Max(0, (int)(baseColor.G * 0.50f)), Math.Max(0, (int)(baseColor.B * 0.50f)));

                    using (SolidBrush lwBrush = new SolidBrush(leftWallColor))
                    {
                        g.FillPolygon(lwBrush, leftWall);
                    }
                    using (SolidBrush rwBrush = new SolidBrush(rightWallColor))
                    {
                        g.FillPolygon(rwBrush, rightWall);
                    }
                    using (Pen wallPen = new Pen(Color.FromArgb(60, 0, 0, 0), 1f))
                    {
                        g.DrawPolygon(wallPen, leftWall);
                        g.DrawPolygon(wallPen, rightWall);
                    }

                    // 2. Face Superior do Losango Isométrico
                    string coordKey = x + "," + y;
                    bool isHighlighted = m_highlightedCoords.Contains(coordKey);

                    // Destaque de Área de Efeito AoE (Laranja Fluorescente)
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
                    else if (isHighlighted)
                    {
                        if (m_targetingMode == TargetingMode.Move)
                        {
                            // AZUL FLUORESCENTE / CYAN ELÉTRICO (FFT)
                            using (SolidBrush moveFill = new SolidBrush(Color.FromArgb(205, 0, 210, 255)))
                            {
                                g.FillPolygon(moveFill, topFace);
                            }
                            using (Pen glowPen = new Pen(Color.FromArgb(255, 230, 255, 255), 2.4f))
                            {
                                g.DrawPolygon(glowPen, topFace);
                            }
                            // Relevo interno 3D
                            PointF[] inner = new PointF[] {
                                new PointF(cx, cy - hh + 3f * m_cameraZoom),
                                new PointF(cx + hw - 5f * m_cameraZoom, cy),
                                new PointF(cx, cy + hh - 3f * m_cameraZoom),
                                new PointF(cx - hw + 5f * m_cameraZoom, cy)
                            };
                            using (Pen inPen = new Pen(Color.FromArgb(190, 255, 255, 255), 1.2f))
                            {
                                g.DrawPolygon(inPen, inner);
                            }
                        }
                        else if (m_targetingMode == TargetingMode.Attack || m_targetingMode == TargetingMode.Skill)
                        {
                            // VERMELHO FLUORESCENTE / NEON RUBY (FFT)
                            using (SolidBrush atkFill = new SolidBrush(Color.FromArgb(205, 255, 35, 55)))
                            {
                                g.FillPolygon(atkFill, topFace);
                            }
                            using (Pen glowPen = new Pen(Color.FromArgb(255, 255, 175, 185), 2.4f))
                            {
                                g.DrawPolygon(glowPen, topFace);
                            }
                        }
                    }
                    else
                    {
                        using (SolidBrush topBrush = new SolidBrush(baseColor))
                        {
                            g.FillPolygon(topBrush, topFace);
                        }
                        using (Pen gridPen = new Pen(Color.FromArgb(70, 0, 0, 0), 1f))
                        {
                            g.DrawPolygon(gridPen, topFace);
                        }
                    }

                    // Destaque de Seleção Manual Dourada ou Cursor Alvo
                    if (x == m_selectedCellX && y == m_selectedCellY && m_targetingMode == TargetingMode.None)
                    {
                        using (Pen p = new Pen(Color.Gold, 2.5f))
                        {
                            g.DrawPolygon(p, topFace);
                        }
                    }
                    else if (x == m_targetCellX && y == m_targetCellY && m_targetingMode == TargetingMode.None)
                    {
                        using (Pen p = new Pen(Color.Coral, 2.5f))
                        {
                            g.DrawPolygon(p, topFace);
                        }
                    }

                    // Hover do Mouse
                    if (x == m_hoveredCellX && y == m_hoveredCellY && !isHighlighted)
                    {
                        using (Pen hoverPen = new Pen(Color.FromArgb(180, 255, 255, 255), 1.8f))
                        {
                            g.DrawPolygon(hoverPen, topFace);
                        }
                    }

                    // Rótulo de Altura se Z > 0
                    if (z > 0)
                    {
                        g.DrawString("h" + z, zFont, zBrush, cx - 8, cy - 6);
                    }

                    // 3. Personagem (Sprite 2D Animado 8-Direções ou Cubo 3D Fallback) sobre o Bloco
                    BattleUnitState unit = FindAnyUnitAt(x, y);
                    if (unit != null)
                    {
                        DrawCharacterSpriteOrCube3D(g, unit, cx, cy);
                    }
                }
            }

            // Segunda passagem: HUD flutuante (HP, VEZ/CT, recitação) sempre legível acima dos sprites e blocos
            for (int i = 0; i < m_deferredSpriteHuds.Count; i++)
            {
                DrawSpriteUnitHudOverlay(g, m_deferredSpriteHuds[i]);
            }

            zFont.Dispose();
            zBrush.Dispose();
        }

        // ================================================================
        // MOTOR VISUAL DE SPRITES ANIMADOS 8-DIREÇÕES (V4.3 CORPO INTEIRO)
        // ================================================================
        private string ResolveSpritesDirectory()
        {
            string p1 = Path.Combine(Application.StartupPath, "Sprites");
            if (Directory.Exists(p1)) return p1;
            string p2 = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "Sprites");
            if (Directory.Exists(p2)) return p2;
            return p1;
        }

        private string ResolveSpriteCharId(BattleUnitState unit)
        {
            if (unit == null || unit.Character == null) return "Cavaleiro_Humano_Masculino";

            string id = unit.Character.Id ?? "";
            switch (id)
            {
                case "U1_HUMAN":  return "Cavaleiro_Humano_Masculino";
                case "U2_MAGE":   return "Maga_Humana_Feminina";
                case "U3_FERAL":  return "Alquimista_Humano_Masculino";
                case "U4_KNIGHT": return "Escudeiro_Humano_Masculino";
                case "U5_ALCH":   return "Alquimista_Humano_Feminino";
                case "E1_ONI":    return "Cavaleiro_Humano_Feminino";
                case "E2_ARCHER": return "Escudeira_Humano_Femino";
                case "E3_NAGA":   return "Religioso_Humano_Feminino";
                case "E4_FERAL":  return "Mago_Humano_Masculino";
                case "E5_DRAC":   return "Religioso_Humano_Masculino";
            }

            // Fallback por Ofício + Equipe para unidades customizadas criadas na Aba 5
            string job = unit.Character.CurrentOficio.ToString().ToLowerInvariant();
            bool alt = (unit.TeamId == 2);
            if (job.IndexOf("alquim") >= 0) return alt ? "Alquimista_Humano_Feminino" : "Alquimista_Humano_Masculino";
            if (job.IndexOf("mago") >= 0 || job.IndexOf("brux") >= 0 || job.IndexOf("arcan") >= 0) return alt ? "Mago_Humano_Masculino" : "Maga_Humana_Feminina";
            if (job.IndexOf("relig") >= 0 || job.IndexOf("cler") >= 0 || job.IndexOf("sacer") >= 0 || job.IndexOf("monge") >= 0) return alt ? "Religioso_Humano_Masculino" : "Religioso_Humano_Feminino";
            if (job.IndexOf("escud") >= 0 || job.IndexOf("arque") >= 0) return alt ? "Escudeira_Humano_Femino" : "Escudeiro_Humano_Masculino";
            return alt ? "Cavaleiro_Humano_Feminino" : "Cavaleiro_Humano_Masculino";
        }

        private int GetCameraRelativeSeq(UnitFacing8 facing)
        {
            // Mapeamento verificado para projeção isométrica (cam 0°):
            // SouthEast (+x,+y) = Seq 1 (Frente), East (+x) = Seq 2 (Frente-Direita),
            // NorthEast (+x,-y) = Seq 3 (Direita), North (-y) = Seq 4 (Trás-Direita),
            // NorthWest (-x,-y) = Seq 5 (Trás), West (-x) = Seq 6 (Trás-Esquerda),
            // SouthWest (-x,+y) = Seq 7 (Esquerda), South (+y) = Seq 8 (Frente-Esquerda)
            int worldIdx = 1;
            switch (facing)
            {
                case UnitFacing8.SouthEast: worldIdx = 0; break;
                case UnitFacing8.East:      worldIdx = 1; break;
                case UnitFacing8.NorthEast: worldIdx = 2; break;
                case UnitFacing8.North:     worldIdx = 3; break;
                case UnitFacing8.NorthWest: worldIdx = 4; break;
                case UnitFacing8.West:      worldIdx = 5; break;
                case UnitFacing8.SouthWest: worldIdx = 6; break;
                case UnitFacing8.South:     worldIdx = 7; break;
            }
            return ((worldIdx + (m_cameraRotation * 2)) % 8) + 1;
        }

        private UnitFacing8 ComputeFacingFromDelta(int dx, int dy, UnitFacing8 fallback)
        {
            if (dx == 0 && dy == 0) return fallback;
            int sx = dx > 0 ? 1 : (dx < 0 ? -1 : 0);
            int sy = dy > 0 ? 1 : (dy < 0 ? -1 : 0);
            if (sx > 0 && sy > 0) return UnitFacing8.SouthEast;
            if (sx > 0 && sy == 0) return UnitFacing8.East;
            if (sx > 0 && sy < 0) return UnitFacing8.NorthEast;
            if (sx == 0 && sy < 0) return UnitFacing8.North;
            if (sx < 0 && sy < 0) return UnitFacing8.NorthWest;
            if (sx < 0 && sy == 0) return UnitFacing8.West;
            if (sx < 0 && sy > 0) return UnitFacing8.SouthWest;
            return UnitFacing8.South;
        }

        private Bitmap GetSpriteStrip(string charId, string clipName, int seq)
        {
            string key = charId + "|" + clipName + "|" + seq;
            Bitmap cached;
            if (m_spriteSheetCache.TryGetValue(key, out cached))
            {
                return cached;
            }

            if (string.IsNullOrEmpty(m_spritesRootDir))
            {
                m_spritesRootDir = ResolveSpritesDirectory();
            }

            string path = Path.Combine(Path.Combine(m_spritesRootDir, charId), string.Format("{0}_Seq{1}.png", clipName, seq));
            if (!File.Exists(path))
            {
                m_spriteSheetCache[key] = null;
                return null;
            }

            try
            {
                // Carrega em memória para não bloquear o arquivo em disco
                using (FileStream fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                using (Image img = Image.FromStream(fs))
                {
                    Bitmap bmp = new Bitmap(img.Width, img.Height, System.Drawing.Imaging.PixelFormat.Format32bppPArgb);
                    using (Graphics gg = Graphics.FromImage(bmp))
                    {
                        gg.DrawImage(img, 0, 0, img.Width, img.Height);
                    }
                    m_spriteSheetCache[key] = bmp;
                    return bmp;
                }
            }
            catch
            {
                m_spriteSheetCache[key] = null;
                return null;
            }
        }

        private SpriteAnimState GetOrCreateAnimState(BattleUnitState unit)
        {
            string id = unit.Character.Id;
            SpriteAnimState st;
            if (!m_unitAnimStates.TryGetValue(id, out st))
            {
                st = new SpriteAnimState();
                st.Initialized = true;
                st.LastGridX = unit.GridX;
                st.LastGridY = unit.GridY;
                st.LastHP = unit.Character.CurrentHP;
                st.LastHasActed = unit.HasActedThisTurn;
                st.PhaseOffset = (Math.Abs(id.GetHashCode()) % 100) * 0.037;
                m_unitAnimStates[id] = st;
            }
            return st;
        }

        private void TriggerUnitAnim(string unitId, string clipName, double durationSec, UnitFacing8? facingOverride)
        {
            if (m_app == null || string.IsNullOrEmpty(unitId) || !m_app.Units.ContainsKey(unitId)) return;
            SpriteAnimState st = GetOrCreateAnimState(m_app.Units[unitId]);
            st.OverrideClip = clipName;
            st.OverrideElapsed = 0.0;
            st.OverrideDuration = durationSec;
            if (facingOverride.HasValue)
            {
                st.HasOverrideFacing = true;
                st.OverrideFacing = facingOverride.Value;
            }
            else
            {
                st.HasOverrideFacing = false;
            }
        }

        private void SyncSpriteAnimStates(double dt)
        {
            if (m_app == null || m_app.Units == null) return;

            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                BattleUnitState u = kvp.Value;
                if (u == null || u.Character == null) continue;
                SpriteAnimState st = GetOrCreateAnimState(u);

                // 1. Detectar deslocamento de tile -> iniciar corrida (Run) com interpolação suave
                if (u.GridX != st.LastGridX || u.GridY != st.LastGridY)
                {
                    st.DashFromX = st.LastGridX;
                    st.DashFromY = st.LastGridY;
                    st.DashToX = u.GridX;
                    st.DashToY = u.GridY;
                    st.DashElapsed = 0.0;
                    int manhattan = Math.Abs(u.GridX - st.LastGridX) + Math.Abs(u.GridY - st.LastGridY);
                    st.DashDuration = Math.Max(0.32, Math.Min(0.68, 0.24 + manhattan * 0.11));
                    st.DashFacing = ComputeFacingFromDelta(u.GridX - st.LastGridX, u.GridY - st.LastGridY, u.Facing);
                    st.IsDashing = true;

                    st.LastGridX = u.GridX;
                    st.LastGridY = u.GridY;
                }

                // 2. Detectar dano recebido -> reagir com HitLight
                if (u.Character.CurrentHP < st.LastHP)
                {
                    if (u.IsAlive && u.Character.CurrentHP > 0)
                    {
                        st.OverrideClip = "HitLight";
                        st.OverrideElapsed = 0.0;
                        st.OverrideDuration = 0.45;
                        st.HasOverrideFacing = false;
                    }
                    st.LastHP = u.Character.CurrentHP;
                }
                else if (u.Character.CurrentHP > st.LastHP)
                {
                    st.LastHP = u.Character.CurrentHP;
                }

                // 3. Detectar ação ofensiva executada pela IA -> tocar Attack automaticamente
                if (!st.LastHasActed && u.HasActedThisTurn)
                {
                    if (string.IsNullOrEmpty(u.ActiveCastingSkill) && st.OverrideClip == null)
                    {
                        st.OverrideClip = "Attack";
                        st.OverrideElapsed = 0.0;
                        st.OverrideDuration = 0.72;
                        st.HasOverrideFacing = false;
                    }
                }
                st.LastHasActed = u.HasActedThisTurn;

                // 4. Avançar temporizadores visuais
                if (dt > 0.0)
                {
                    if (st.IsDashing)
                    {
                        st.DashElapsed += dt;
                        if (st.DashElapsed >= st.DashDuration)
                        {
                            st.IsDashing = false;
                        }
                    }

                    if (st.OverrideClip != null)
                    {
                        st.OverrideElapsed += dt;
                        if (st.OverrideElapsed >= st.OverrideDuration)
                        {
                            st.OverrideClip = null;
                            st.HasOverrideFacing = false;
                        }
                    }
                }
            }
        }

        private void OnSpriteAnimTick(object sender, EventArgs e)
        {
            if (this.IsDisposed || m_boardPanel == null || m_boardPanel.IsDisposed) return;

            DateTime now = DateTime.UtcNow;
            double dt = (now - m_lastSpriteTickUtc).TotalSeconds;
            m_lastSpriteTickUtc = now;
            if (dt < 0.0 || dt > 0.25) dt = 0.055;

            m_spriteAnimClock += dt;
            SyncSpriteAnimStates(dt);

            if (m_is3DView && m_useAnimatedSprites)
            {
                m_boardPanel.Invalidate();
            }
        }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            try
            {
                if (m_spriteAnimTimer != null)
                {
                    m_spriteAnimTimer.Stop();
                    m_spriteAnimTimer.Dispose();
                    m_spriteAnimTimer = null;
                }
                if (m_autoPlayTimer != null)
                {
                    m_autoPlayTimer.Stop();
                    m_autoPlayTimer.Dispose();
                    m_autoPlayTimer = null;
                }
                foreach (KeyValuePair<string, Bitmap> kvp in m_spriteSheetCache)
                {
                    if (kvp.Value != null) kvp.Value.Dispose();
                }
                m_spriteSheetCache.Clear();
            }
            catch
            {
            }
            base.OnFormClosing(e);
        }

        private void DrawCharacterSpriteOrCube3D(Graphics g, BattleUnitState unit, float cx, float cy)
        {
            if (!m_useAnimatedSprites)
            {
                DrawCharacterCube3D(g, unit, cx, cy);
                return;
            }

            if (!DrawCharacterSprite3D(g, unit, cx, cy))
            {
                DrawCharacterCube3D(g, unit, cx, cy);
            }
        }

        private bool DrawCharacterSprite3D(Graphics g, BattleUnitState unit, float cx, float cy)
        {
            SpriteAnimState st = GetOrCreateAnimState(unit);
            string charId = ResolveSpriteCharId(unit);

            // Escolher clipe por prioridade visual
            bool isDead = (!unit.IsAlive || unit.Character.CurrentHP <= 0);
            string clipName;
            double clipFps;
            double clipTime;
            bool loopClip = true;
            UnitFacing8 visualFacing = unit.Facing;

            if (isDead)
            {
                clipName = "Dead";
                clipFps = 1.0;
                clipTime = 0.0;
                loopClip = false;
            }
            else if (st.IsDashing)
            {
                clipName = "Run";
                clipFps = 13.5;
                clipTime = st.DashElapsed;
                visualFacing = st.DashFacing;
            }
            else if (!string.IsNullOrEmpty(st.OverrideClip))
            {
                clipName = st.OverrideClip;
                clipFps = (clipName == "Attack") ? 11.0 : 9.5;
                clipTime = st.OverrideElapsed;
                loopClip = false;
                if (st.HasOverrideFacing) visualFacing = st.OverrideFacing;
            }
            else if (!string.IsNullOrEmpty(unit.ActiveCastingSkill))
            {
                clipName = "Casting";
                clipFps = 7.5;
                clipTime = m_spriteAnimClock + st.PhaseOffset;
            }
            else
            {
                clipName = "CombatIdle";
                clipFps = 6.5;
                clipTime = m_spriteAnimClock + st.PhaseOffset;
            }

            int seq = GetCameraRelativeSeq(visualFacing);
            Bitmap strip = GetSpriteStrip(charId, clipName, seq);
            if (strip == null && clipName != "CombatIdle")
            {
                strip = GetSpriteStrip(charId, "CombatIdle", seq);
            }
            if (strip == null)
            {
                return false;
            }

            // Calcular posição interpolada (cx, cy) durante corrida/salto de elevação
            float drawCx = cx;
            float drawCy = cy;
            if (st.IsDashing && st.DashDuration > 0.001)
            {
                float t = (float)Math.Max(0.0, Math.Min(1.0, st.DashElapsed / st.DashDuration));
                int fromRx, fromRy, toRx, toRy;
                RotateCoords(st.DashFromX, st.DashFromY, out fromRx, out fromRy);
                RotateCoords(st.DashToX, st.DashToY, out toRx, out toRy);

                int fromZ = m_app.Board.GetCell(st.DashFromX, st.DashFromY).ElevationZ;
                int toZ = m_app.Board.GetCell(st.DashToX, st.DashToY).ElevationZ;

                float ox = IsoOriginX;
                float oy = IsoOriginY;
                float hw = IsoHW;
                float hh = IsoHH;
                float zstep = IsoZStep;

                float fromCx = ox + (fromRx - fromRy) * hw;
                float fromCy = oy + (fromRx + fromRy) * hh - (fromZ * zstep);
                float toCx = ox + (toRx - toRy) * hw;
                float toCy = oy + (toRx + toRy) * hh - (toZ * zstep);

                float hopArc = (fromZ != toZ) ? (float)(Math.Sin(t * Math.PI) * 14.0 * m_cameraZoom) : (float)(Math.Sin(t * Math.PI) * 4.0 * m_cameraZoom);
                drawCx = fromCx + (toCx - fromCx) * t;
                drawCy = fromCy + (toCy - fromCy) * t - hopArc;
            }

            // 1. Halo de Equipe / Turno Ativo no piso isométrico
            bool isActiveTurn = (m_app.ActiveTurnUnitId == unit.Character.Id);
            Color teamColor = unit.TeamId == 1 ? Color.FromArgb(66, 165, 245) : Color.FromArgb(239, 83, 80);
            float zScale = m_cameraZoom;

            if (isActiveTurn)
            {
                using (SolidBrush activeFill = new SolidBrush(Color.FromArgb(65, 255, 215, 0)))
                using (Pen activePen = new Pen(Color.Gold, 2.6f))
                {
                    g.FillEllipse(activeFill, drawCx - 19f * zScale, drawCy - 9f * zScale, 38f * zScale, 18f * zScale);
                    g.DrawEllipse(activePen, drawCx - 19f * zScale, drawCy - 9f * zScale, 38f * zScale, 18f * zScale);
                }
            }
            else if (!isDead)
            {
                using (Pen teamRing = new Pen(Color.FromArgb(175, teamColor.R, teamColor.G, teamColor.B), 1.8f))
                {
                    g.DrawEllipse(teamRing, drawCx - 16f * zScale, drawCy - 7.5f * zScale, 32f * zScale, 15f * zScale);
                }
            }

            // 2. Sombra suave de contato no chão
            using (SolidBrush shadowBrush = new SolidBrush(Color.FromArgb(105, 8, 10, 16)))
            {
                g.FillEllipse(shadowBrush, drawCx - 13f * zScale, drawCy - 5.5f * zScale, 26f * zScale, 11f * zScale);
            }

            // 3. Desenhar o frame atual do spritesheet 256x256
            int frameSize = strip.Height > 0 ? strip.Height : 256;
            int totalFrames = Math.Max(1, strip.Width / frameSize);
            int frameIdx;
            if (loopClip)
            {
                frameIdx = ((int)Math.Floor(clipTime * clipFps)) % totalFrames;
                if (frameIdx < 0) frameIdx += totalFrames;
            }
            else
            {
                frameIdx = Math.Min(totalFrames - 1, Math.Max(0, (int)Math.Floor(clipTime * clipFps)));
            }

            Rectangle srcRect = new Rectangle(frameIdx * frameSize, 0, frameSize, frameSize);
            float drawSize = 76f * zScale;
            RectangleF destRect = new RectangleF(drawCx - (drawSize * 0.50f), drawCy - (drawSize * 0.87f), drawSize, drawSize);

            InterpolationMode prevInterp = g.InterpolationMode;
            PixelOffsetMode prevOffset = g.PixelOffsetMode;
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.DrawImage(strip, destRect, srcRect, GraphicsUnit.Pixel);
            g.InterpolationMode = prevInterp;
            g.PixelOffsetMode = prevOffset;

            // Agendar HUD Tático para a segunda passagem (nunca cortado por blocos à frente)
            DeferredUnitHud hud = new DeferredUnitHud();
            hud.Unit = unit;
            hud.DrawCx = drawCx;
            hud.DrawCy = drawCy;
            hud.IsDead = isDead;
            m_deferredSpriteHuds.Add(hud);

            return true;
        }

        private void DrawSpriteUnitHudOverlay(Graphics g, DeferredUnitHud hud)
        {
            BattleUnitState unit = hud.Unit;
            float drawCx = hud.DrawCx;
            float drawCy = hud.DrawCy;
            bool isDead = hud.IsDead;
            bool isActiveTurn = (m_app.ActiveTurnUnitId == unit.Character.Id);

            // 1. Mini Barra de HP Flutuante acima da cabeça (acompanha o Zoom)
            float headTopY = drawCy - (59f * m_cameraZoom);
            float hpPct = unit.Character.MaxHP > 0 ? (float)unit.Character.CurrentHP / unit.Character.MaxHP : 0f;
            hpPct = Math.Max(0f, Math.Min(1f, hpPct));
            int barW = 30;
            int barH = 4;
            float barX = drawCx - (barW / 2f);
            float barY = headTopY - 3f;

            using (SolidBrush bg = new SolidBrush(Color.FromArgb(205, 22, 16, 18)))
            using (SolidBrush fg = new SolidBrush(hpPct > 0.35f ? Color.FromArgb(76, 195, 85) : Color.FromArgb(245, 95, 70)))
            using (Pen barBorder = new Pen(Color.FromArgb(190, 0, 0, 0), 1f))
            {
                g.FillRectangle(bg, barX, barY, barW, barH);
                if (hpPct > 0f)
                {
                    g.FillRectangle(fg, barX, barY, barW * hpPct, barH);
                }
                g.DrawRectangle(barBorder, barX, barY, barW, barH);
            }

            // 2. Emblema compacto de equipe + sigla do Token (nos pés, nítido na 2ª passagem)
            string code = unit.TokenCode != null ? unit.TokenCode : unit.Character.Id.Substring(0, Math.Min(3, unit.Character.Id.Length));
            using (Font codeFont = new Font("Segoe UI", 6.3f, FontStyle.Bold))
            {
                SizeF csz = g.MeasureString(code, codeFont);
                float tx = drawCx - (csz.Width / 2f);
                float ty = drawCy + 2f;
                using (SolidBrush pillBg = new SolidBrush(Color.FromArgb(195, isDead ? 40 : (unit.TeamId == 1 ? 18 : 135), isDead ? 40 : (unit.TeamId == 1 ? 78 : 28), isDead ? 44 : (unit.TeamId == 1 ? 148 : 32))))
                using (Brush txtBr = new SolidBrush(Color.White))
                {
                    g.FillRectangle(pillBg, tx - 2.5f, ty - 1f, csz.Width + 5f, csz.Height);
                    g.DrawString(code, codeFont, txtBr, tx, ty - 1f);
                }
            }

            // 3. Tag "★ VEZ" ou Contador de CT acima da barra de HP
            if (isActiveTurn)
            {
                using (Font tagFont = new Font("Segoe UI", 7.2f, FontStyle.Bold))
                using (SolidBrush tagBg = new SolidBrush(Color.FromArgb(200, 26, 22, 10)))
                using (Brush tagBrush = new SolidBrush(Color.Gold))
                {
                    string lbl = "★ VEZ";
                    SizeF tsz = g.MeasureString(lbl, tagFont);
                    float lx = drawCx - (tsz.Width / 2f);
                    float ly = barY - 14f;
                    g.FillRectangle(tagBg, lx - 3f, ly - 1f, tsz.Width + 6f, tsz.Height);
                    g.DrawString(lbl, tagFont, tagBrush, lx, ly - 1f);
                }
            }
            else if (!isDead)
            {
                using (Font ctFont = new Font("Segoe UI", 6.3f, FontStyle.Bold))
                using (SolidBrush ctBg = new SolidBrush(Color.FromArgb(145, 12, 15, 22)))
                using (Brush ctBrush = new SolidBrush(unit.CT >= 100 ? Color.Cyan : Color.FromArgb(225, 236, 252)))
                {
                    string ctStr = "CT:" + unit.CT;
                    SizeF sz = g.MeasureString(ctStr, ctFont);
                    float lx = drawCx - (sz.Width / 2f);
                    float ly = barY - 12f;
                    g.FillRectangle(ctBg, lx - 2f, ly, sz.Width + 4f, sz.Height - 1f);
                    g.DrawString(ctStr, ctFont, ctBrush, lx, ly - 1f);
                }
            }

            // 4. Marcador de Morte (Caveira ☠)
            if (isDead)
            {
                using (Font skullFont = new Font("Segoe UI", 11f, FontStyle.Bold))
                using (Brush skullBrush = new SolidBrush(Color.Red))
                {
                    g.DrawString("☠", skullFont, skullBrush, drawCx - 8f, drawCy - 32f);
                }
            }

            // 5. Marcador de Tempo de Carga sobre a Cabeça: ⏳ [Magia] TURNO X/T (Yt restantes)
            if (!string.IsNullOrEmpty(unit.ActiveCastingSkill))
            {
                int step = Math.Max(1, unit.CastCurrentStep);
                int total = Math.Max(1, unit.CastTotalTurns);
                int rem = unit.CastRemainingTurns;
                string castText = rem > 0
                    ? string.Format("⏳ [{0}] TURNO {1}/{2} ({3}t restantes)", unit.ActiveCastingSkill, step, total, rem)
                    : string.Format("⚡ [{0}] ATIVAÇÃO IMINENTE!", unit.ActiveCastingSkill);

                using (Font castFont = new Font("Segoe UI", 7.5f, FontStyle.Bold))
                {
                    SizeF csz = g.MeasureString(castText, castFont);
                    float bx = drawCx - (csz.Width / 2f);
                    float by = barY - 33f;

                    using (SolidBrush cbBg = new SolidBrush(rem > 0 ? Color.FromArgb(155, 40, 180) : Color.FromArgb(195, 85, 20)))
                    using (Pen cbPen = new Pen(rem > 0 ? Color.FromArgb(255, 215, 0) : Color.FromArgb(255, 230, 80), 1.5f))
                    using (Brush cbTxt = new SolidBrush(Color.White))
                    {
                        g.FillRectangle(cbBg, bx - 4, by - 2, csz.Width + 8, csz.Height + 4);
                        g.DrawRectangle(cbPen, bx - 4, by - 2, csz.Width + 8, csz.Height + 4);
                        g.DrawString(castText, castFont, cbTxt, bx, by);
                    }
                }
            }
        }

        private void DrawCharacterCube3D(Graphics g, BattleUnitState unit, float cx, float cy)
        {
            float cw = 13f * m_cameraZoom;
            float ch = 7f * m_cameraZoom;
            float cubeH = 22f * m_cameraZoom;

            float topCy = cy - cubeH;

            PointF pTop = new PointF(cx, topCy - ch);
            PointF pRight = new PointF(cx + cw, topCy);
            PointF pBottom = new PointF(cx, topCy + ch);
            PointF pLeft = new PointF(cx - cw, topCy);

            PointF[] charTop = new PointF[] { pTop, pRight, pBottom, pLeft };

            PointF[] charLeftWall = new PointF[] {
                pLeft,
                pBottom,
                new PointF(cx, cy + ch),
                new PointF(cx - cw, cy)
            };

            PointF[] charRightWall = new PointF[] {
                pBottom,
                pRight,
                new PointF(cx + cw, cy),
                new PointF(cx, cy + ch)
            };

            Color teamTop = unit.TeamId == 1 ? Color.FromArgb(66, 165, 245) : Color.FromArgb(239, 83, 80);
            Color teamLeft = unit.TeamId == 1 ? Color.FromArgb(30, 136, 229) : Color.FromArgb(229, 57, 53);
            Color teamRight = unit.TeamId == 1 ? Color.FromArgb(21, 101, 192) : Color.FromArgb(198, 40, 40);

            if (!unit.IsAlive || unit.Character.CurrentHP <= 0)
            {
                teamTop = Color.FromArgb(28, 28, 30);
                teamLeft = Color.FromArgb(20, 20, 22);
                teamRight = Color.FromArgb(14, 14, 16);
            }

            // Halo Dourado no chão para unidade da VEZ
            bool isActiveTurn = (m_app.ActiveTurnUnitId == unit.Character.Id);
            if (isActiveTurn)
            {
                using (Pen ringPen = new Pen(Color.Gold, 3.2f))
                {
                    g.DrawEllipse(ringPen, cx - 18, cy - 8, 36, 16);
                }
            }

            // Desenho do Cubo 3D do Personagem
            using (SolidBrush bL = new SolidBrush(teamLeft)) { g.FillPolygon(bL, charLeftWall); }
            using (SolidBrush bR = new SolidBrush(teamRight)) { g.FillPolygon(bR, charRightWall); }
            using (SolidBrush bT = new SolidBrush(teamTop)) { g.FillPolygon(bT, charTop); }

            using (Pen borderPen = new Pen(Color.FromArgb(80, 0, 0, 0), 1f))
            {
                g.DrawPolygon(borderPen, charLeftWall);
                g.DrawPolygon(borderPen, charRightWall);
                g.DrawPolygon(borderPen, charTop);
            }

            // Sigla do Token no cubo
            string code = unit.TokenCode != null ? unit.TokenCode : unit.Character.Id.Substring(0, Math.Min(3, unit.Character.Id.Length));
            using (Font codeFont = new Font("Segoe UI", 7.5f, FontStyle.Bold))
            using (Brush textBrush = new SolidBrush(Color.White))
            {
                SizeF sz = g.MeasureString(code, codeFont);
                g.DrawString(code, codeFont, textBrush, cx - (sz.Width / 2f), topCy + 1);
            }

            // Tag "VEZ" ou Contador de CT no topo da unidade (Visível para todos)
            if (isActiveTurn)
            {
                using (Font tagFont = new Font("Segoe UI", 7.5f, FontStyle.Bold))
                using (Brush tagBrush = new SolidBrush(Color.Gold))
                {
                    g.DrawString("★ VEZ", tagFont, tagBrush, cx - 14, topCy - ch - 18);
                }
            }
            else if (unit.IsAlive && unit.Character.CurrentHP > 0)
            {
                using (Font ctFont = new Font("Segoe UI", 6.8f, FontStyle.Bold))
                using (Brush ctBrush = new SolidBrush(unit.CT >= 100 ? Color.Cyan : Color.FromArgb(200, 220, 245)))
                {
                    string ctStr = "CT:" + unit.CT;
                    SizeF sz = g.MeasureString(ctStr, ctFont);
                    g.DrawString(ctStr, ctFont, ctBrush, cx - (sz.Width / 2f), topCy - ch - 16);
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

            // Marcador de Tempo de Carga sobre a Cabeça: ⏳ [Magia] TURNO X/T (Yt restantes)
            if (!string.IsNullOrEmpty(unit.ActiveCastingSkill))
            {
                int step = Math.Max(1, unit.CastCurrentStep);
                int total = Math.Max(1, unit.CastTotalTurns);
                int rem = unit.CastRemainingTurns;
                string castText = rem > 0
                    ? string.Format("⏳ [{0}] TURNO {1}/{2} ({3}t restantes)", unit.ActiveCastingSkill, step, total, rem)
                    : string.Format("⚡ [{0}] ATIVAÇÃO IMINENTE!", unit.ActiveCastingSkill);

                using (Font castFont = new Font("Segoe UI", 7.5f, FontStyle.Bold))
                {
                    SizeF csz = g.MeasureString(castText, castFont);
                    float bx = cx - (csz.Width / 2f);
                    float by = topCy - ch - 38;

                    using (SolidBrush cbBg = new SolidBrush(rem > 0 ? Color.FromArgb(110, 30, 140) : Color.FromArgb(170, 75, 20)))
                    using (Pen cbPen = new Pen(rem > 0 ? Color.FromArgb(255, 215, 0) : Color.FromArgb(255, 230, 80), 1.5f))
                    using (Brush cbTxt = new SolidBrush(Color.White))
                    {
                        g.FillRectangle(cbBg, bx - 4, by - 2, csz.Width + 8, csz.Height + 4);
                        g.DrawRectangle(cbPen, bx - 4, by - 2, csz.Width + 8, csz.Height + 4);
                        g.DrawString(castText, castFont, cbTxt, bx, by);
                    }
                }
            }

            // Mini Barra de HP Flutuante
            float hpPct = unit.Character.MaxHP > 0 ? (float)unit.Character.CurrentHP / unit.Character.MaxHP : 0f;
            hpPct = Math.Max(0f, Math.Min(1f, hpPct));
            int barW = 28;
            int barH = 3;
            float barX = cx - (barW / 2f);
            float barY = topCy - ch - 8;

            using (Brush bg = new SolidBrush(Color.FromArgb(60, 20, 20)))
            using (Brush fg = new SolidBrush(Color.FromArgb(76, 175, 80)))
            {
                g.FillRectangle(bg, barX, barY, barW, barH);
                g.FillRectangle(fg, barX, barY, barW * hpPct, barH);
            }
        }

        private void DrawBoard2D(Graphics g)
        {
            Font headerFont = new Font("Segoe UI", 9f, FontStyle.Bold);
            Brush headerBrush = new SolidBrush(Color.FromArgb(180, 190, 205));

            // Colunas 0 a 9 (Letras A a J)
            for (int x = 0; x < 10; x++)
            {
                string colLetter = ((char)('A' + x)).ToString();
                int px = BOARD_2D_OFFSET_X + (x * CELL_SIZE_2D) + (CELL_SIZE_2D / 2) - 5;
                g.DrawString(colLetter, headerFont, headerBrush, px, 20);
            }

            // Linhas 0 a 9 (1 a 10)
            for (int y = 0; y < 10; y++)
            {
                string rowNum = (y + 1).ToString();
                int py = BOARD_2D_OFFSET_Y + (y * CELL_SIZE_2D) + (CELL_SIZE_2D / 2) - 8;
                g.DrawString(rowNum, headerFont, headerBrush, 20, py);
            }

            TacticalBoard2D board = m_app.Board;
            for (int x = 0; x < 10; x++)
            {
                for (int y = 0; y < 10; y++)
                {
                    TacticalGridCell cell = board.GetCell(x, y);
                    int rx = BOARD_2D_OFFSET_X + (x * CELL_SIZE_2D);
                    int ry = BOARD_2D_OFFSET_Y + (y * CELL_SIZE_2D);
                    Rectangle cellRect = new Rectangle(rx, ry, CELL_SIZE_2D, CELL_SIZE_2D);

                    Color surfColor = GetSurfaceColor(cell.Surface);
                    using (SolidBrush b = new SolidBrush(surfColor)) { g.FillRectangle(b, cellRect); }
                    using (Pen p = new Pen(Color.FromArgb(48, 52, 62))) { g.DrawRectangle(p, cellRect); }

                    string coordKey = x + "," + y;
                    if (m_highlightedCoords.Contains(coordKey))
                    {
                        if (m_targetingMode == TargetingMode.Move)
                        {
                            using (SolidBrush moveFill = new SolidBrush(Color.FromArgb(170, 0, 195, 255))) { g.FillRectangle(moveFill, cellRect); }
                            using (Pen glowPen = new Pen(Color.FromArgb(245, 120, 245, 255), 2.5f)) { g.DrawRectangle(glowPen, rx + 1, ry + 1, CELL_SIZE_2D - 2, CELL_SIZE_2D - 2); }
                        }
                        else
                        {
                            using (SolidBrush atkFill = new SolidBrush(Color.FromArgb(170, 255, 35, 50))) { g.FillRectangle(atkFill, cellRect); }
                            using (Pen glowPen = new Pen(Color.FromArgb(250, 255, 115, 130), 2.5f)) { g.DrawRectangle(glowPen, rx + 1, ry + 1, CELL_SIZE_2D - 2, CELL_SIZE_2D - 2); }
                        }
                    }

                    if (cell.ElevationZ > 0)
                    {
                        using (Font zFont = new Font("Segoe UI", 7f))
                        using (Brush zb = new SolidBrush(Color.FromArgb(200, 255, 255, 255)))
                        {
                            g.DrawString("h" + cell.ElevationZ, zFont, zb, rx + 2, ry + 2);
                        }
                    }
                }
            }

            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                BattleUnitState unit = kvp.Value;
                int rx = BOARD_2D_OFFSET_X + (unit.GridX * CELL_SIZE_2D);
                int ry = BOARD_2D_OFFSET_Y + (unit.GridY * CELL_SIZE_2D);
                Rectangle tokenRect = new Rectangle(rx + 4, ry + 4, CELL_SIZE_2D - 8, CELL_SIZE_2D - 8);

                Color teamColor = unit.TeamId == 1 ? Color.FromArgb(30, 136, 229) : Color.FromArgb(229, 57, 53);
                if (!unit.IsAlive) teamColor = Color.FromArgb(80, 80, 80);

                using (SolidBrush b = new SolidBrush(teamColor)) { g.FillEllipse(b, tokenRect); }
                if (m_app.ActiveTurnUnitId == unit.Character.Id)
                {
                    using (Pen activePen = new Pen(Color.Gold, 3.2f)) { g.DrawEllipse(activePen, rx + 2, ry + 2, CELL_SIZE_2D - 4, CELL_SIZE_2D - 4); }
                }

                string code = unit.TokenCode != null ? unit.TokenCode : unit.Character.Id.Substring(0, Math.Min(3, unit.Character.Id.Length));
                using (Font tokenFont = new Font("Segoe UI", 8.5f, FontStyle.Bold))
                using (Brush textBrush = new SolidBrush(Color.White))
                {
                    SizeF size = g.MeasureString(code, tokenFont);
                    g.DrawString(code, tokenFont, textBrush, rx + (CELL_SIZE_2D - size.Width) / 2, ry + 10);
                }

                // Contador de CT / Vez e Magia sobre a cabeça do token em 2D
                if (m_app.ActiveTurnUnitId == unit.Character.Id)
                {
                    using (Font tagFont = new Font("Segoe UI", 7f, FontStyle.Bold))
                    using (Brush tagBrush = new SolidBrush(Color.Gold))
                    {
                        g.DrawString("★VEZ", tagFont, tagBrush, rx + 4, ry - 13);
                    }
                }
                else if (unit.IsAlive && unit.Character.CurrentHP > 0)
                {
                    using (Font ctFont = new Font("Segoe UI", 6.8f, FontStyle.Bold))
                    using (Brush ctBrush = new SolidBrush(unit.CT >= 100 ? Color.Cyan : Color.FromArgb(200, 220, 245)))
                    {
                        g.DrawString("CT:" + unit.CT, ctFont, ctBrush, rx + 4, ry - 13);
                    }
                }

                if (!string.IsNullOrEmpty(unit.ActiveCastingSkill))
                {
                    int step = Math.Max(1, unit.CastCurrentStep);
                    int total = Math.Max(1, unit.CastTotalTurns);
                    int rem = unit.CastRemainingTurns;
                    string castText = rem > 0
                        ? string.Format("⏳ {0}/{1} ({2}t)", step, total, rem)
                        : "⚡ ATIVA";

                    using (SolidBrush castBg = new SolidBrush(rem > 0 ? Color.FromArgb(110, 30, 140) : Color.FromArgb(170, 75, 20)))
                    using (Brush castBr = new SolidBrush(Color.Yellow))
                    using (Font castFont = new Font("Segoe UI", 6.5f, FontStyle.Bold))
                    {
                        g.FillRectangle(castBg, rx, ry + CELL_SIZE_2D - 2, CELL_SIZE_2D, 11);
                        g.DrawString(castText, castFont, castBr, rx + 1, ry + CELL_SIZE_2D - 2);
                    }
                }
            }

            headerFont.Dispose();
            headerBrush.Dispose();
        }

        private Color GetSurfaceColor(SurfaceType surface)
        {
            switch (surface)
            {
                case SurfaceType.Grama:     return Color.FromArgb(76, 175, 80);
                case SurfaceType.Terra:     return Color.FromArgb(141, 110, 99);
                case SurfaceType.Pedra:     return Color.FromArgb(158, 158, 158);
                case SurfaceType.Agua:      return Color.FromArgb(33, 150, 243);
                case SurfaceType.Metal:     return Color.FromArgb(176, 190, 197);
                case SurfaceType.Madeira:   return Color.FromArgb(161, 136, 127);
                case SurfaceType.Obstaculo: return Color.FromArgb(55, 71, 79);
                default: return Color.FromArgb(100, 100, 100);
            }
        }

        // ================================================================
        // MOUSE HIT TESTING (3D ISOMÉTRICO E 2D)
        // ================================================================
        private bool TryGetCellAt3D(int mouseX, int mouseY, out int clickedX, out int clickedY)
        {
            clickedX = -1;
            clickedY = -1;

            TacticalBoard2D board = m_app.Board;

            // Percorrer da frente para trás (depth 18 até 0)
            for (int s = 18; s >= 0; s--)
            {
                for (int rx = 9; rx >= 0; rx--)
                {
                    int ry = s - rx;
                    if (ry < 0 || ry >= 10) continue;

                    int x, y;
                    UnrotateCoords(rx, ry, out x, out y);
                    TacticalGridCell cell = board.GetCell(x, y);
                    int z = cell.ElevationZ;

                    float ox = IsoOriginX;
                    float oy = IsoOriginY;
                    float hw = IsoHW;
                    float hh = IsoHH;
                    float zstep = IsoZStep;

                    float cx = ox + (rx - ry) * hw;
                    float cy = oy + (rx + ry) * hh - (z * zstep);

                    float dx = Math.Abs(mouseX - cx);
                    float dy = Math.Abs(mouseY - cy);

                    // Teste geométrico de inclusão no losango isométrico (exato em qualquer zoom/pan)
                    if ((dx / hw) + (dy / hh) <= 1.0f)
                    {
                        clickedX = x;
                        clickedY = y;
                        return true;
                    }
                }
            }
            return false;
        }

        private void OnBoardPanelMouseMove(object sender, MouseEventArgs e)
        {
            if (m_isPanningCamera && m_is3DView)
            {
                m_cameraPanX += (e.X - m_panLastMousePos.X);
                m_cameraPanY += (e.Y - m_panLastMousePos.Y);
                m_panLastMousePos = e.Location;
                ClampCameraPan();
                m_boardPanel.Invalidate();
                return;
            }

            if (m_is3DView)
            {
                int hx, hy;
                if (TryGetCellAt3D(e.X, e.Y, out hx, out hy))
                {
                    if (hx != m_hoveredCellX || hy != m_hoveredCellY)
                    {
                        m_hoveredCellX = hx;
                        m_hoveredCellY = hy;

                        // Camada 2: Prévia Dinâmica de AoE em Tempo Real ao passar o mouse (Hover)
                        if (m_tacticalState == TacticalUIState.SelectingTarget && m_app.ActiveTurnUnitId != null)
                        {
                            string coordKey = hx + "," + hy;
                            if (m_highlightedCoords.Contains(coordKey))
                            {
                                m_hoverAoECoords.Clear();
                                SkillPreviewResult preview = m_app.CalculateSkillAoEPreview(m_app.ActiveTurnUnitId, m_pendingSkillName, hx, hy, true);
                                for (int i = 0; i < preview.AffectedCells.Count; i++)
                                {
                                    m_hoverAoECoords.Add(preview.AffectedCells[i].X + "," + preview.AffectedCells[i].Y);
                                }
                                m_lblTacticalPrompt.Text = string.Format("MIRA AOE: ({0},{1}) -> {2} células | {3} inimigos, {4} aliados afetados.",
                                    hx, hy, preview.AffectedCells.Count, preview.AffectedEnemiesCount, preview.AffectedAlliesCount);
                            }
                            else
                            {
                                m_hoverAoECoords.Clear();
                            }
                        }

                        m_boardPanel.Invalidate();
                    }
                }
            }
        }

        private void OnBoardPanelMouseClick(object sender, MouseEventArgs e)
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
            }

            string coordKey = clickedX + "," + clickedY;

            // 1. Estado de Movimento: clicar no quadrado azul move e pede confirmação com Desfazer
            if (m_tacticalState == TacticalUIState.SelectingMovementDestination)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    string reason;
                    if (m_app.CommandMove(m_app.ActiveTurnUnitId, clickedX, clickedY, out reason))
                    {
                        m_lblStatus.Text = reason;
                        m_highlightedCoords.Clear();
                        SetTacticalState(TacticalUIState.MoveConfirm);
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
            if (m_tacticalState == TacticalUIState.SelectingTarget)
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
                            SetTacticalState(TacticalUIState.TargetTypePrompt);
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
        private void UpdateAllViews()
        {
            // Atualizar Relógio Digital de Horas / Clockticks
            if (m_app != null)
            {
                int ticks = m_app.Clocktick;
                int hours = ticks / 60;
                int mins = ticks % 60;
                m_lblBattleClock.Text = string.Format("⏱ TEMPO: {0:D2}h {1:D2}m · TICK T+{2} · RODADA {3}",
                    hours, mins, ticks, ((m_app.Clocktick / 100) + 1));

                if (m_app.AionsEconomy != null && m_lblAtmosphericBank != null)
                {
                    m_lblAtmosphericBank.Text = string.Format("🏛️ BANCO INL (B): {0:F1} | ARENA N: {1:F0}",
                        m_app.AionsEconomy.BankINL, m_app.AionsEconomy.NaturalConcentrationN);
                }
            }

            BattleUnitState castingUnit = GetCurrentOrActiveCastingUnit();
            if (m_pnlCastingProgressCard != null)
            {
                if (castingUnit != null)
                {
                    m_pnlCastingProgressCard.Visible = true;
                    m_pnlCastingProgressCard.Invalidate();
                    if (m_txtPreview != null)
                    {
                        m_txtPreview.Location = new Point(15, 385);
                        m_txtPreview.Size = new Size(575, 283);
                    }
                }
                else
                {
                    m_pnlCastingProgressCard.Visible = false;
                    if (m_txtPreview != null)
                    {
                        m_txtPreview.Location = new Point(15, 148);
                        m_txtPreview.Size = new Size(575, 520);
                    }
                }
            }

            SetTacticalState(m_tacticalState);

            UpdateInspectorView();
            UpdateCombatPreviewView();
            UpdateEconomyAndTimelineView();
            UpdateEventsView();
            UpdateUnitsListView();
            SyncSpriteAnimStates(0.0);

            m_atListPanel.Invalidate();
            m_boardPanel.Invalidate();
        }

        // ================================================================
        // SISTEMA DE RECITAÇÃO DINÂMICA DE ENCANTAMENTOS (REV3 / Imagem 8)
        // ================================================================
        private BattleUnitState GetCurrentOrActiveCastingUnit()
        {
            if (m_app == null || m_app.Units == null) return null;

            // 1. Unidade do Turno Ativo
            if (m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
            {
                BattleUnitState au = m_app.Units[m_app.ActiveTurnUnitId];
                if (!string.IsNullOrEmpty(au.ActiveCastingSkill)) return au;
            }

            // 2. Unidade Selecionada no Inspetor
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                BattleUnitState su = m_app.Units[m_selectedUnitId];
                if (!string.IsNullOrEmpty(su.ActiveCastingSkill)) return su;
            }

            // 3. Qualquer unidade viva em recitação
            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                if (kvp.Value.IsAlive && !string.IsNullOrEmpty(kvp.Value.ActiveCastingSkill))
                {
                    return kvp.Value;
                }
            }

            return null;
        }

        private void DrawCinematicRecitationBanner(Graphics g)
        {
            BattleUnitState u = GetCurrentOrActiveCastingUnit();
            if (u == null || string.IsNullOrEmpty(u.ActiveCastingSkill)) return;

            int w = m_boardPanel.Width - 24;
            int h = 76;
            int x = 12;
            int y = 10;

            Rectangle bannerRect = new Rectangle(x, y, w, h);

            Color glowBorder = Color.FromArgb(240, 190, 60);
            Color headerBg = Color.FromArgb(240, 20, 24, 34);

            string skill = u.ActiveCastingSkill;
            if (skill.IndexOf("Ignis", StringComparison.OrdinalIgnoreCase) >= 0)
                glowBorder = Color.FromArgb(255, 120, 40);
            else if (skill.IndexOf("Umbra", StringComparison.OrdinalIgnoreCase) >= 0)
                glowBorder = Color.FromArgb(170, 80, 220);
            else if (skill.IndexOf("Glacie", StringComparison.OrdinalIgnoreCase) >= 0)
                glowBorder = Color.FromArgb(80, 210, 255);
            else if (skill.IndexOf("Ventus", StringComparison.OrdinalIgnoreCase) >= 0)
                glowBorder = Color.FromArgb(100, 230, 160);

            using (SolidBrush bgBrush = new SolidBrush(headerBg))
            using (Pen borderPen = new Pen(glowBorder, 1.8f))
            {
                g.FillRectangle(bgBrush, bannerRect);
                g.DrawRectangle(borderPen, bannerRect);
            }

            int step = Math.Max(1, u.CastCurrentStep);
            int total = Math.Max(1, u.CastTotalTurns);
            bool isActivating = (u.CastRemainingTurns <= 0 || step >= total);

            string headerText = isActivating
                ? string.Format("⚡ ATIVAÇÃO DO ENCANTAMENTO: {0} · CLÍMAX LATINO ⚡", skill.ToUpperInvariant())
                : string.Format("✦ {0} — TURNO {1}/{2} · CANALIZANDO {3} ✦",
                    u.Character.CurrentOficio.ToString().ToUpperInvariant(), step, total, skill.ToUpperInvariant());

            using (Font headFont = new Font("Segoe UI", 8.5f, FontStyle.Bold))
            using (Brush headBrush = new SolidBrush(isActivating ? Color.FromArgb(255, 220, 80) : Color.FromArgb(200, 225, 255)))
            {
                g.DrawString(headerText, headFont, headBrush, x + 10, y + 6);
            }

            string chant = !string.IsNullOrEmpty(u.ActiveCastCurrentChant)
                ? u.ActiveCastCurrentChant
                : BattleApplication.GetChantPart(skill, step, total, u);

            string quoteText = string.Format("“{0}”", chant);
            using (Font quoteFont = new Font("Georgia", 8.5f, FontStyle.Italic))
            using (Brush quoteBrush = new SolidBrush(Color.FromArgb(255, 245, 200)))
            {
                RectangleF textRect = new RectangleF(x + 10, y + 26, w - 20, 32);
                g.DrawString(quoteText, quoteFont, quoteBrush, textRect);
            }

            UnitAionAccount acc = (m_app.AionsEconomy != null) ? m_app.AionsEconomy.GetAccount(u.Character.Id) : null;
            double pCom = acc != null ? acc.P : (double)u.CastAionCost;

            double spd = u.Character != null && u.Character.Speed > 0 ? (double)u.Character.Speed : 10.0;
            int nextTick = m_app.Clocktick + (int)Math.Ceiling(Math.Max(0, 100 - u.CT) / spd);

            string footerText = isActivating
                ? "Snapshot de Potência G_A pré-débito · Pagamento INL/Aions · Resolução de Efeito e Dano"
                : string.Format("Aions Comprometidos: P={0:F0} · Próximo Turno Previsto: T+{1} · {2}",
                    pCom, nextTick, u.ActiveCastEq6Details ?? ("T=" + total));

            using (Font footFont = new Font("Segoe UI", 7f, FontStyle.Regular))
            using (Brush footBrush = new SolidBrush(Color.FromArgb(160, 180, 200)))
            {
                g.DrawString(footerText, footFont, footBrush, x + 10, y + 58);
            }
        }

        private void OnCastingProgressCardPaint(object sender, PaintEventArgs e)
        {
            Graphics g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;

            BattleUnitState u = GetCurrentOrActiveCastingUnit();
            if (u == null || string.IsNullOrEmpty(u.ActiveCastingSkill) || m_app == null)
            {
                return;
            }

            int w = m_pnlCastingProgressCard.Width;
            int h = m_pnlCastingProgressCard.Height;

            using (SolidBrush bg = new SolidBrush(Color.FromArgb(22, 25, 34)))
            using (Pen borderPen = new Pen(Color.FromArgb(60, 68, 85), 1.2f))
            {
                g.FillRectangle(bg, 0, 0, w - 1, h - 1);
                g.DrawRectangle(borderPen, 0, 0, w - 1, h - 1);
            }

            string nameJob = string.Format("{0} — {1}", u.Character.Name, u.Character.CurrentOficio);
            using (Font titleFont = new Font("Segoe UI", 10.5f, FontStyle.Bold))
            using (Brush titleBrush = new SolidBrush(Color.White))
            {
                g.DrawString(nameJob, titleFont, titleBrush, 14, 10);
            }

            string icon = "🌙";
            string sk = u.ActiveCastingSkill;
            if (sk.IndexOf("Ignis", StringComparison.OrdinalIgnoreCase) >= 0) icon = "🔥";
            else if (sk.IndexOf("Glacie", StringComparison.OrdinalIgnoreCase) >= 0) icon = "❄️";
            else if (sk.IndexOf("Ventus", StringComparison.OrdinalIgnoreCase) >= 0) icon = "🌪️";
            else if (sk.IndexOf("Sanctus", StringComparison.OrdinalIgnoreCase) >= 0 || sk.IndexOf("Tria", StringComparison.OrdinalIgnoreCase) >= 0) icon = "✨";

            using (Font iconFont = new Font("Segoe UI", 12f))
            using (Brush iconBrush = new SolidBrush(Color.FromArgb(220, 180, 255)))
            {
                g.DrawString(icon, iconFont, iconBrush, w - 36, 8);
            }

            string subTitle = string.Format("Canalizando {0}!", u.ActiveCastingSkill);
            using (Font subFont = new Font("Segoe UI", 8.5f, FontStyle.Italic))
            using (Brush subBrush = new SolidBrush(Color.FromArgb(180, 195, 230)))
            {
                g.DrawString(subTitle, subFont, subBrush, 14, 30);
            }

            using (Pen divPen = new Pen(Color.FromArgb(45, 50, 65), 1f))
            {
                g.DrawLine(divPen, 14, 50, w - 14, 50);
            }

            int clocktick = m_app.Clocktick;
            int step = Math.Max(1, u.CastCurrentStep);
            int total = Math.Max(1, u.CastTotalTurns);
            int ct = u.CT;
            double spd = u.Character != null && u.Character.Speed > 0 ? (double)u.Character.Speed : 10.0;

            using (Font lblFont = new Font("Segoe UI", 7.5f, FontStyle.Regular))
            using (Font valFont = new Font("Segoe UI", 10f, FontStyle.Bold))
            using (Brush lblBrush = new SolidBrush(Color.FromArgb(150, 160, 175)))
            using (Brush valBrush = new SolidBrush(Color.White))
            {
                g.DrawString("Clocktick global", lblFont, lblBrush, 14, 54);
                g.DrawString("T+" + clocktick, valFont, valBrush, 14, 68);

                g.DrawString("Turno próprio", lblFont, lblBrush, 280, 54);
                g.DrawString(step + "º", valFont, valBrush, 280, 68);

                g.DrawString("CT atual", lblFont, lblBrush, 14, 88);
                g.DrawString(ct + "/100", valFont, valBrush, 14, 102);

                g.DrawString("Speed", lblFont, lblBrush, 280, 88);
                g.DrawString(spd.ToString("F0"), valFont, valBrush, 280, 102);
            }

            using (Font barLblFont = new Font("Segoe UI", 7.2f, FontStyle.Regular))
            using (Brush barLblBrush = new SolidBrush(Color.FromArgb(160, 170, 185)))
            {
                g.DrawString("Carga para o próximo turno próprio", barLblFont, barLblBrush, 14, 122);
            }

            int barX = 14;
            int barY = 136;
            int barW = w - 28;
            int barH = 6;
            float ctPct = Math.Max(0f, Math.Min(1f, ct / 100f));

            using (SolidBrush bBg = new SolidBrush(Color.FromArgb(32, 36, 48)))
            using (SolidBrush bFill = new SolidBrush(Color.FromArgb(66, 145, 235)))
            {
                g.FillRectangle(bBg, barX, barY, barW, barH);
                if (ctPct > 0f)
                {
                    g.FillRectangle(bFill, barX, barY, barW * ctPct, barH);
                }
            }

            using (Pen divPen = new Pen(Color.FromArgb(45, 50, 65), 1f))
            {
                g.DrawLine(divPen, 14, 148, w - 14, 148);
            }

            using (Font progTitleFont = new Font("Segoe UI", 8.2f, FontStyle.Bold))
            using (Brush progTitleBrush = new SolidBrush(Color.FromArgb(220, 230, 245)))
            {
                g.DrawString("Progresso da conjuração", progTitleFont, progTitleBrush, 14, 151);
            }

            int numBoxes = total;
            int boxSpacing = 8;
            int boxW = Math.Max(45, Math.Min(125, (barW - ((numBoxes - 1) * boxSpacing)) / numBoxes));
            int boxH = 22;
            int boxY = 168;

            for (int i = 1; i <= numBoxes; i++)
            {
                int bx = barX + (i - 1) * (boxW + boxSpacing);
                Rectangle bRect = new Rectangle(bx, boxY, boxW, boxH);

                bool isDone = (i < step);
                bool isCurrent = (i == step);
                bool isFinal = (i == total);

                Color boxFill = Color.FromArgb(30, 34, 44);
                Color boxBorder = Color.FromArgb(55, 62, 78);
                string symbol = "⌛";
                Color symColor = Color.FromArgb(170, 180, 195);

                if (isFinal)
                {
                    boxBorder = Color.FromArgb(240, 180, 50);
                    if (isCurrent)
                    {
                        boxFill = Color.FromArgb(160, 95, 25);
                        symbol = "⚡";
                        symColor = Color.Yellow;
                    }
                    else
                    {
                        boxFill = Color.FromArgb(48, 38, 24);
                        symbol = "⚡";
                        symColor = Color.FromArgb(245, 190, 60);
                    }
                }
                else if (isDone || isCurrent)
                {
                    boxFill = Color.FromArgb(68, 92, 126);
                    boxBorder = Color.FromArgb(90, 120, 165);
                    symbol = "✓";
                    symColor = Color.White;
                }

                using (SolidBrush sB = new SolidBrush(boxFill))
                using (Pen sP = new Pen(boxBorder, 1f))
                using (Font sF = new Font("Segoe UI", 8.5f, FontStyle.Bold))
                using (Brush symB = new SolidBrush(symColor))
                {
                    g.FillRectangle(sB, bRect);
                    g.DrawRectangle(sP, bRect);

                    SizeF sSz = g.MeasureString(symbol, sF);
                    g.DrawString(symbol, sF, symB, bx + (boxW - sSz.Width) / 2f, boxY + 2);
                }

                string stageLabel = isFinal ? "Ativação" : ("Etapa " + i);
                using (Font sLblFont = new Font("Segoe UI", 6.8f, FontStyle.Regular))
                using (Brush sLblBrush = new SolidBrush(isFinal ? Color.FromArgb(245, 200, 90) : Color.FromArgb(140, 150, 165)))
                {
                    SizeF lSz = g.MeasureString(stageLabel, sLblFont);
                    g.DrawString(stageLabel, sLblFont, sLblBrush, bx + (boxW - lSz.Width) / 2f, boxY + boxH + 2);
                }
            }

            int remTurns = Math.Max(0, total - step);
            int nextTurnTick = (m_app.ActiveTurnUnitId == u.Character.Id)
                ? (clocktick + (int)Math.Ceiling(80.0 / spd))
                : (clocktick + (int)Math.Ceiling(Math.Max(0, 100 - ct) / spd));

            int estimatedExecTick = (remTurns <= 0)
                ? clocktick
                : (nextTurnTick + Math.Max(0, remTurns - 1) * (int)Math.Ceiling(80.0 / spd));

            using (Font infoFont = new Font("Segoe UI", 7.5f, FontStyle.Regular))
            using (Font infoBoldFont = new Font("Segoe UI", 7.5f, FontStyle.Bold))
            using (Brush infoLbl = new SolidBrush(Color.FromArgb(150, 160, 175)))
            using (Brush infoVal = new SolidBrush(Color.White))
            using (Brush cyanVal = new SolidBrush(Color.Cyan))
            using (Brush lavVal = new SolidBrush(Color.FromArgb(215, 185, 255)))
            {
                int iy = boxY + boxH + 16;
                g.DrawString("Estágios concluídos: " + step + "/" + total, infoFont, infoVal, 14, iy);
                g.DrawString("Turnos próprios restantes: " + remTurns, infoFont, infoVal, 220, iy);

                g.DrawString("Próximo turno previsto: ", infoFont, infoLbl, 14, iy + 14);
                g.DrawString("T+" + nextTurnTick, infoBoldFont, cyanVal, 130, iy + 14);

                g.DrawString("Execução estimada*: ", infoFont, infoLbl, 220, iy + 14);
                g.DrawString("T+" + estimatedExecTick, infoBoldFont, lavVal, 325, iy + 14);
            }
        }

        // ================================================================
        // VIEW UPDATERS
        // ================================================================
        private void UpdateInspectorView()
        {
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                BattleUnitState unit = m_app.Units[m_selectedUnitId];
                CharacterData c = unit.Character;

                StringBuilder sb = new StringBuilder();
                sb.AppendLine("====================================================================");
                sb.AppendLine("FICHA DE COMBATE DA UNIDADE (CONTRATO MENU - SD BATALHA BD-001 A BD-073)");
                sb.AppendLine("====================================================================");
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 1: IDENTIDADE E CLASSE (BD-001 A BD-008) ---");
                sb.AppendLine("BD-001 [Token / Identificador]: " + unit.TokenCode + " (" + c.Id + ")");
                sb.AppendLine("BD-002 [Nome da Unidade]: " + c.Name);
                sb.AppendLine("BD-003 [Raça Original / Exibida]: " + c.OriginalRace + " / " + c.DisplayedRace);
                sb.AppendLine("BD-004 [Fisiologia]: " + c.Physiology);
                sb.AppendLine("BD-005 [Elemento Inato]: " + c.InnateElement);
                sb.AppendLine("BD-006 [Ofício Ativo / Skin]: " + c.CurrentOficio + " / " + c.CurrentSkin);
                sb.AppendLine("BD-007 [Grau / Domínio]: " + c.CurrentDominio);
                sb.AppendLine("BD-008 [Nível / Experiência]: " + c.Level + " (EXP: " + c.Exp + ") | Fama: " + c.Fame);
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 2: RECURSOS E VITALIDADE (BD-009 A BD-016) ---");
                sb.AppendLine(string.Format("BD-009 [HP Atual / Máximo]: {0} / {1} ({2:F1}%)", c.CurrentHP, c.MaxHP, (c.CurrentHP * 100.0 / Math.Max(1, c.MaxHP))));
                sb.AppendLine(string.Format("BD-010 [Aions Efetivos (Normal)]: {0} / {1} (A_ef)", c.CurrentMP, c.MaxMP));
                sb.AppendLine(string.Format("BD-011 [Aions Naturais (A_nat)]: {0}", c.A_nat > 0 ? c.A_nat : c.MaxMP));
                sb.AppendLine(string.Format("BD-012 [Aions Atmosféricos (INL)]: {0} / {1} (Teto INL)", c.CurrentINL, c.INL_Max));
                sb.AppendLine(string.Format("BD-013 [Saldo Livre de Aions]: {0:F1} Aions", Math.Max(0, c.CurrentMP + c.CurrentINL)));
                sb.AppendLine(string.Format("BD-014 [Compromissos Virtuais (P)]: {0}", 0));
                sb.AppendLine(string.Format("BD-015 [Estado de Vida]: {0}", unit.IsAlive ? "VIVO" : (unit.IsKO ? "MORIBUNDO (KO)" : "MORTO DEFINITIVO")));
                sb.AppendLine(string.Format("BD-016 [Fator de Sobrevivência Especial]: {0}", unit.IsKO ? "KO Countdown: " + c.KOCountdown + " turnos" : "Normal"));
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 3: TEMPORALIDADE E AÇÕES (BD-017 A BD-024) ---");
                sb.AppendLine(string.Format("BD-017 [CT Atual]: {0} / 100", unit.CT));
                sb.AppendLine(string.Format("BD-018 [Speed Base / Efetivo]: {0} / {1}", c.Speed, c.Speed));
                sb.AppendLine(string.Format("BD-019 [Atributo Move]: {0} tiles", c.Move));
                sb.AppendLine(string.Format("BD-020 [Atributo Jump]: {0} h", c.Jump));
                sb.AppendLine(string.Format("BD-021 [Permissão MOVE do Turno]: {0}", unit.CanMove ? "DISPONÍVEL" : (unit.MoveActionsUsed > 0 ? "UTILIZADO" : "BLOQUEADO")));
                sb.AppendLine(string.Format("BD-022 [Permissão ACT do Turno]: {0}", unit.CanAct ? "DISPONÍVEL" : (unit.CombatActionsUsed > 0 ? "UTILIZADO" : "BLOQUEADO")));
                sb.AppendLine(string.Format("BD-023 [Orientação Atual (Facing)]: {0}", unit.Facing));
                sb.AppendLine(string.Format("BD-024 [Conjuração Ativa]: {0}", string.IsNullOrEmpty(unit.ActiveCastingSkill) ? "Nenhuma" : unit.ActiveCastingSkill + " (" + unit.CastingTicksRemaining + " turnos próprios restantes)"));
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 4: ATRIBUTOS DE COMBATE (BD-025 A BD-034) ---");
                sb.AppendLine(string.Format("BD-025 [Poder de Ataque (PA)]: {0}", c.PA));
                sb.AppendLine(string.Format("BD-026 [Poder Mágico (MA)]: {0}", c.MA));
                sb.AppendLine(string.Format("BD-027 [Defesa Física (DEF)]: {0} pts (Eq. 111)", c.PhysicalDefensePoints));
                sb.AppendLine(string.Format("BD-028 [Evasão de Escudo (S-EV)]: {0}%", c.ShieldPhysicalEvade));
                sb.AppendLine(string.Format("BD-029 [Evasão de Classe (C-EV)]: {0}%", c.ClassEvade));
                sb.AppendLine(string.Format("BD-030 [Evasão de Armadura (A-EV)]: {0}%", c.ArmorEvade));
                sb.AppendLine(string.Format("BD-031 [Evasão de Arma (W-EV)]: {0}%", c.WeaponEvade));
                sb.AppendLine(string.Format("BD-032 [Ímpeto Efetivo (I_ef)]: {0}", c.Morale.Impeto));
                sb.AppendLine(string.Format("BD-033 [Fé Efetiva (Fé_ef)]: {0}", c.Morale.Fe));
                sb.AppendLine(string.Format("BD-034 [Fervor Efetivo (Fv_ef)]: {0}", c.Morale.Fervor));
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 5: EQUIPAMENTOS E SLOTS EQUIPADOS (BD-035 A BD-044) ---");
                sb.AppendLine(string.Format("BD-035 [Mão Direita]: {0}", c.EquippedRightHand != null ? c.EquippedRightHand.Name : "Desarmado"));
                sb.AppendLine(string.Format("BD-036 [Mão Esquerda]: {0}", c.EquippedLeftHand != null ? c.EquippedLeftHand.Name : "Livre"));
                sb.AppendLine(string.Format("BD-037 [Armadura de Cabeça]: {0}", c.EquippedHead != null ? c.EquippedHead.Name : "Nenhuma"));
                sb.AppendLine(string.Format("BD-038 [Armadura de Corpo]: {0}", c.EquippedBody != null ? c.EquippedBody.Name : "Traje Comum"));
                sb.AppendLine(string.Format("BD-039 [Acessório 1]: {0}", c.EquippedAccessory1 != null ? c.EquippedAccessory1.Name : "Nenhum"));
                sb.AppendLine(string.Format("BD-040 [Slot Movimento (Passiva)]: {0} [BLOQUEADO EM COMBATE]", string.IsNullOrEmpty(c.EquippedMovementSkillId) ? "Nenhum" : c.EquippedMovementSkillId));
                sb.AppendLine(string.Format("BD-041 [Slot Aura (Passiva)]: {0}", string.IsNullOrEmpty(c.EquippedAuraSkillId) ? "Nenhum" : c.EquippedAuraSkillId));
                sb.AppendLine(string.Format("BD-042 [Slot Reação (Passiva)]: {0}", string.IsNullOrEmpty(c.EquippedReactionSkillId) ? "Nenhum" : c.EquippedReactionSkillId));
                sb.AppendLine(string.Format("BD-043 [Slot Suporte (Passiva)]: {0}", string.IsNullOrEmpty(c.EquippedSupportSkillId) ? "Nenhum" : c.EquippedSupportSkillId));
                sb.AppendLine(string.Format("BD-044 [Favoritos Selecionados]: {0} / 8", c.FavoriteSkillIds.Count));
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 6: CONDIÇÕES DE STATUS ATIVAS (BD-045 A BD-058) ---");
                if (unit.Conditions.Count == 0)
                {
                    sb.AppendLine("BD-045 [Condições Ativas]: Nenhuma condição impeditiva ativa.");
                }
                else
                {
                    for (int i = 0; i < unit.Conditions.Count; i++)
                    {
                        var cond = unit.Conditions[i];
                        sb.AppendLine(string.Format("BD-{0:D3} [Condição]: {1} (Duração restante: {2} ticks | Origem: {3})", 45 + i, cond.Status, cond.RemainingDurationTicks, cond.Source));
                    }
                }
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 7: POSIÇÃO E TELEMETRIA DE CAMPO (BD-059 A BD-073) ---");
                sb.AppendLine(string.Format("BD-059 [Coordenada X, Y]: ({0}, {1})", unit.GridX, unit.GridY));
                sb.AppendLine(string.Format("BD-060 [Elevação Vertical Z]: {0} h", m_app.Board.GetCell(unit.GridX, unit.GridY).ElevationZ));
                sb.AppendLine(string.Format("BD-061 [Superfície do Quadrado]: {0}", m_app.Board.GetCell(unit.GridX, unit.GridY).Surface));
                sb.AppendLine(string.Format("BD-062 [Fator G Atmosférico]: {0:F1}", m_app.Board.GetCell(unit.GridX, unit.GridY).FactorG));
                sb.AppendLine(string.Format("BD-063 [Imunidade a Terreno / Água]: {0}", c.CanWalkOnWater ? "SIM" : "NÃO"));
                sb.AppendLine(string.Format("BD-064 [Elemento da Arma]: {0}", c.WeaponElement));
                sb.AppendLine(string.Format("BD-065 [Mitigação Natural]: {0:F1}%", c.NaturalDamageMitigation * 100.0));
                sb.AppendLine(string.Format("BD-066 [Status Golem]: {0}", c.IsGolem ? "SIM" : "NÃO"));
                sb.AppendLine(string.Format("BD-067 [Status Híbrido]: {0}", c.Hybrid));
                sb.AppendLine(string.Format("BD-068 [Habilidades Conhecidas no Repertório Universal]: {0} habilidades", c.LearnedSkillIds.Count));
                sb.AppendLine(string.Format("BD-069 [Oficios Desbloqueados]: {0}", string.Join(", ", new List<OficioId>(c.UnlockedJobs.Keys).ConvertAll(delegate(OficioId k) { return k.ToString(); }).ToArray())));
                sb.AppendLine(string.Format("BD-070 [Primeira Ação Realizada]: Move={0}, Act={1}", unit.MoveActionsUsed > 0, unit.CombatActionsUsed > 0));
                sb.AppendLine(string.Format("BD-071 [Alvo Atual / Em Mira]: {0}", m_pendingTargetUnitId ?? "Nenhum"));
                sb.AppendLine(string.Format("BD-072 [Habilidade em Cotação / Mira]: {0}", m_pendingSkillName ?? "Nenhuma"));
                sb.AppendLine(string.Format("BD-073 [Estado do Tabuleiro]: Sincronizado com o Core em T+{0}", m_app.Clocktick));

                m_txtInspector.Text = sb.ToString();
            }
            else if (m_selectedCellX >= 0 && m_selectedCellY >= 0)
            {
                TacticalGridCell cell = m_app.Board.GetCell(m_selectedCellX, m_selectedCellY);
                StringBuilder sb = new StringBuilder();
                sb.AppendLine("=== QUADRADO DO TABULEIRO ===");
                sb.AppendLine(string.Format("Coordenada: {0} ({1}, {2})", cell.ChessCoordinate, m_selectedCellX, m_selectedCellY));
                sb.AppendLine(string.Format("Superfície: {0}", cell.Surface));
                sb.AppendLine(string.Format("Fator G (Atmosfera): {0:F1}", cell.FactorG));
                sb.AppendLine(string.Format("Elevação Z: {0}", cell.ElevationZ));
                sb.AppendLine(string.Format("Andável: {0}", cell.IsWalkable));
                sb.AppendLine(string.Format("Ocupante: {0}", string.IsNullOrEmpty(cell.OccupantUnitId) ? "(Vazio)" : cell.OccupantUnitId));
                m_txtInspector.Text = sb.ToString();
            }
        }

        private void UpdateCombatPreviewView()
        {
            if (m_app.ActiveTurnUnitId != null && m_app.Units.ContainsKey(m_app.ActiveTurnUnitId))
            {
                BattleUnitState attacker = m_app.Units[m_app.ActiveTurnUnitId];
                string targetId = null;

                if (m_targetCellX >= 0 && m_targetCellY >= 0)
                {
                    targetId = FindTargetUnitIdAt(m_targetCellX, m_targetCellY);
                }

                if (targetId != null && m_app.Units.ContainsKey(targetId))
                {
                    BattleUnitState defender = m_app.Units[targetId];
                    AttackPreviewResult preview = m_app.PreviewAttack(attacker.Character.Id, defender.Character.Id);

                    StringBuilder sb = new StringBuilder();
                    sb.AppendLine("==============================================================");
                    sb.AppendLine("  SIMULAÇÃO DE COMBATE FÍSICO — SEÇÃO 12 / EQUAÇÃO 53 (SfNL V109)");
                    sb.AppendLine("==============================================================");
                    sb.AppendLine(string.Format("Atacante: {0} ({1})  --->  Defensor: {2} ({3})",
                        attacker.Character.Name, attacker.TokenCode, defender.Character.Name, defender.TokenCode));
                    sb.AppendLine(string.Format("Direcionalidade do Golpe: {0}", preview.FacingRelative));
                    sb.AppendLine(string.Format("Poder de Ataque Bruto (Eq. 24): {0}", preview.GrossDamage));
                    sb.AppendLine(string.Format("Defesa do Defensor: -{0} pontos", preview.DefenderDEF));
                    sb.AppendLine(string.Format("Multiplicador Elemental: {0:F2}x", preview.ElementalMultiplier));
                    sb.AppendLine("--------------------------------------------------------------");
                    sb.AppendLine(string.Format("DANO LÍQUIDO ESTIMADO (Eq. 53): {0} HP", preview.EstimatedLiquidDamage));
                    sb.AppendLine(string.Format("Taxa de Acerto Efetiva: {0}%", preview.HitChancePercent));
                    sb.AppendLine(string.Format("Evasões do Alvo: S-EV={0}%, C-EV={1}%, W-EV={2}%, A-EV={3}%",
                        preview.ShieldEvade, preview.ClassEvade, preview.WeaponEvade, preview.AccessoryEvade));
                    sb.AppendLine("--------------------------------------------------------------");
                    sb.AppendLine(string.Format("Vida Atual do Defensor: {0} / {1} HP", defender.Character.CurrentHP, defender.Character.MaxHP));
                    int hpRestante = Math.Max(0, defender.Character.CurrentHP - preview.EstimatedLiquidDamage);
                    sb.AppendLine(string.Format("Vida Após o Golpe:      {0} / {1} HP {2}", hpRestante, defender.Character.MaxHP, hpRestante == 0 ? "[GOLPE FATAL / KO]" : ""));
                    sb.AppendLine("==============================================================");
                    m_txtPreview.Text = sb.ToString();
                    return;
                }
            }

            if (m_combatActionLog.Count > 0)
            {
                StringBuilder sb = new StringBuilder();
                sb.AppendLine("=== REGISTRO TÁTICO DE COMBATE E CONJURAÇÕES (Tempo Real) ===");
                int start = Math.Max(0, m_combatActionLog.Count - 22);
                for (int i = start; i < m_combatActionLog.Count; i++)
                {
                    sb.AppendLine(m_combatActionLog[i]);
                }
                m_txtPreview.Text = sb.ToString();
                return;
            }

            m_txtPreview.Text = "Selecione a unidade ativa e clique com o botão direito no defensor para simular o ataque.";
        }

        private void UpdateEconomyAndTimelineView()
        {
            StringBuilder sb = new StringBuilder();
            sb.AppendLine("=== ECONOMIA DE AIONS ATMOSFÉRICA (SEÇÃO 8 / 16) ===");
            sb.AppendLine(string.Format("Banco Atmosférico INL (B): {0:F2}", m_app.AionsEconomy.BankINL));
            sb.AppendLine(string.Format("Concentração Natural da Arena (N): {0}", m_app.AionsEconomy.NaturalConcentrationN));
            sb.AppendLine(string.Format("Clocktick Global: {0} | Rodada Global: {1}", m_app.Clocktick, m_app.GlobalRound));
            sb.AppendLine();
            sb.AppendLine("Contas Individuais de Aions:");

            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                BattleUnitState u = kvp.Value;
                UnitAionAccount acc = m_app.AionsEconomy.GetAccount(u.Character.Id);
                if (acc != null)
                {
                    sb.AppendLine(string.Format("  [{0}] {1}: A={2:F1}/{3:F1} | I={4:F1}/{5:F1} | P={6:F1} | Fervor={7}",
                        u.TokenCode, u.Character.Name, acc.A, acc.A_ef, acc.I, acc.INL_max, acc.P, acc.Fervor_ef));
                }
            }
            m_txtEconomy.Text = sb.ToString();

            // Timeline
            m_lstTimeline.Items.Clear();
            List<BattleUnitState> sortedUnits = new List<BattleUnitState>();
            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                if (kvp.Value.IsAlive) sortedUnits.Add(kvp.Value);
            }
            sortedUnits.Sort(delegate (BattleUnitState a, BattleUnitState b) { return b.CT.CompareTo(a.CT); });

            for (int i = 0; i < sortedUnits.Count; i++)
            {
                BattleUnitState u = sortedUnits[i];
                string isCurrent = (m_app.ActiveTurnUnitId == u.Character.Id) ? " >>> [TURNO ATIVO]" : "";
                string entry = string.Format("{0}. [{1}] {2} (Time {3}) — CT: {4}/100 (Speed: {5}){6}",
                    i + 1, u.TokenCode, u.Character.Name, u.TeamId, u.CT, u.Character.Speed, isCurrent);
                m_lstTimeline.Items.Add(entry);
            }
        }

        private void UpdateEventsView()
        {
            if (m_logWriter == null) return;
            IReadOnlyList<BattleTraceEvent> events = m_logWriter.EventsInMemory;
            int startIndex = Math.Max(0, events.Count - 50);

            m_lstEvents.BeginUpdate();
            m_lstEvents.Items.Clear();
            for (int i = startIndex; i < events.Count; i++)
            {
                BattleTraceEvent ev = events[i];
                string line = string.Format("[T+{0}] {1}: {2} ({3})", ev.Clocktick, ev.EventType, ev.Reason, ev.Outcome);
                m_lstEvents.Items.Add(line);
            }
            if (m_lstEvents.Items.Count > 0)
            {
                m_lstEvents.SelectedIndex = m_lstEvents.Items.Count - 1;
            }
            m_lstEvents.EndUpdate();
        }

        // ================================================================
        // TAB 5: GERENCIADOR E COPIADOR DE FICHAS DE PERSONAGENS
        // ================================================================
        private void UpdateUnitsListView()
        {
            if (m_lstUnitsInField == null) return;

            m_lstUnitsInField.BeginUpdate();
            m_lstUnitsInField.Items.Clear();

            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                BattleUnitState u = kvp.Value;
                CharacterData c = u.Character;
                string teamTag = u.TeamId == 1 ? "[Time 1 Aliado]" : "[Time 2 Inimigo]";
                string physTag = c.Physiology == PhysiologyTag.Exalador ? "Exalador (Move 4, Jump 2)" : "Inalador (Move 3, Jump 1)";
                string line = string.Format("{0} {1} ({2}) | {3} {4} LVL {5} | {6} | Pos: ({7}, {8}, h{9})",
                    teamTag, c.Name, u.TokenCode, c.OriginalRace, c.CurrentOficio, c.Level, physTag,
                    u.GridX, u.GridY, m_app.Board.GetCell(u.GridX, u.GridY).ElevationZ);

                m_lstUnitsInField.Items.Add(new UnitListItem { UnitId = u.Character.Id, DisplayText = line });
            }

            if (m_lstUnitsInField.Items.Count > 0)
            {
                m_lstUnitsInField.SelectedIndex = 0;
            }
            m_lstUnitsInField.EndUpdate();
        }

        private class UnitListItem
        {
            public string UnitId { get; set; }
            public string DisplayText { get; set; }
            public override string ToString() { return DisplayText; }
        }

        private void OnBtnAddCustomUnitClick(object sender, EventArgs e)
        {
            int teamId = m_cmbNewTeam.SelectedIndex == 1 ? 2 : 1;
            string name = string.IsNullOrEmpty(m_txtNewName.Text) ? "Recruta" : m_txtNewName.Text.Trim();
            string token = string.IsNullOrEmpty(m_txtNewToken.Text) ? (teamId == 1 ? "U0" + (m_app.Units.Count + 1) : "E0" + (m_app.Units.Count + 1)) : m_txtNewToken.Text.Trim();

            RaceType race = (RaceType)m_cmbNewRace.SelectedItem;
            PhysiologyTag phys = (PhysiologyTag)(m_cmbNewPhys.SelectedIndex == 1 ? PhysiologyTag.Exalador : (m_cmbNewPhys.SelectedIndex == 2 ? PhysiologyTag.Desconexo : PhysiologyTag.Inalador));
            OficioId job = (OficioId)m_cmbNewJob.SelectedItem;
            int level = (int)m_numNewLevel.Value;
            int jobRank = (int)m_numNewJobRank.Value;
            int x = (int)m_numNewX.Value;
            int y = (int)m_numNewY.Value;

            if (!string.IsNullOrEmpty(m_app.Board.GetCell(x, y).OccupantUnitId))
            {
                MessageBox.Show(string.Format("O quadrado ({0}, {1}) já está ocupado por outro combatente!", x, y), "Posição Ocupada", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            string unitId = "CUSTOM_" + Guid.NewGuid().ToString("N").Substring(0, 6).ToUpper();
            CharacterData c = CharacterFactory.CreateCanonicalCharacter(unitId, name, race, job, level, phys, m_logWriter);
            c.CurrentDominio = (DominioRank)jobRank;
            c.RefreshStats();
            c.CurrentHP = c.MaxHP;
            c.CurrentMP = c.MaxMP;

            UnitFacing8 facing = teamId == 1 ? UnitFacing8.East : UnitFacing8.West;
            m_app.AddUnit(c, teamId, x, y, facing, token);

            m_lblStatus.Text = string.Format("Combatente {0} ({1}) adicionado com sucesso na posição ({2}, {3})!", name, token, x, y);
            UpdateUnitsListView();
            UpdateAllViews();
        }

        private void OnBtnCopySelectedSheetClick(object sender, EventArgs e)
        {
            if (m_lstUnitsInField.SelectedItem == null)
            {
                MessageBox.Show("Selecione um combatente na lista para copiar sua ficha.", "SfNL Ficha", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }

            UnitListItem item = (UnitListItem)m_lstUnitsInField.SelectedItem;
            if (m_app.Units.ContainsKey(item.UnitId))
            {
                BattleUnitState unit = m_app.Units[item.UnitId];
                string sheet = GenerateCharacterSheetText(unit);
                Clipboard.SetText(sheet);

                m_lblSheetCopiedFeedback.Text = string.Format("Ficha de {0} ({1}) COPIADA com sucesso para a Área de Transferência!", unit.Character.Name, unit.TokenCode);
                m_lblStatus.Text = string.Format("Ficha de {0} copiada para o Clipboard!", unit.Character.Name);
            }
        }

        private void OnBtnCopyCurrentInspectorSheet(object sender, EventArgs e)
        {
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                BattleUnitState unit = m_app.Units[m_selectedUnitId];
                string sheet = GenerateCharacterSheetText(unit);
                Clipboard.SetText(sheet);
                m_lblStatus.Text = string.Format("Ficha de {0} copiada para a Área de Transferência!", unit.Character.Name);
                MessageBox.Show(string.Format("Ficha completa de {0} copiada para o Clipboard!\nVocê já pode colar em qualquer documento.", unit.Character.Name), "Ficha Copiada", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
        }

        private void OnBtnCopyAllSheetsClick(object sender, EventArgs e)
        {
            StringBuilder sb = new StringBuilder();
            sb.AppendLine("################################################################################");
            sb.AppendLine("  SANGUE DE FERA, NOME DE LENDA (SfNL V109) — DOSSIÊ DE TODAS AS FICHAS EM CAMPO");
            sb.AppendLine(string.Format("  Gerado em: {0} | Total de Combatentes: {1}", DateTime.Now.ToString("dd/MM/yyyy HH:mm:ss"), m_app.Units.Count));
            sb.AppendLine("################################################################################");
            sb.AppendLine();

            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                sb.AppendLine(GenerateCharacterSheetText(kvp.Value));
                sb.AppendLine();
            }

            Clipboard.SetText(sb.ToString());
            m_lblSheetCopiedFeedback.Text = string.Format("TODAS as {0} fichas do cenário foram COPIADAS para o Clipboard!", m_app.Units.Count);
            m_lblStatus.Text = "Todas as fichas copiadas para a Área de Transferência!";
            MessageBox.Show(string.Format("Dossiê completo com todas as {0} fichas de personagens copiado para o Clipboard!", m_app.Units.Count), "Dossiê Copiado", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }

        private void OnBtnDuplicateUnitClick(object sender, EventArgs e)
        {
            if (m_lstUnitsInField.SelectedItem == null) return;
            UnitListItem item = (UnitListItem)m_lstUnitsInField.SelectedItem;
            if (!m_app.Units.ContainsKey(item.UnitId)) return;

            BattleUnitState orig = m_app.Units[item.UnitId];

            // Achar célula livre adjacente
            int freeX = -1, freeY = -1;
            for (int dx = -1; dx <= 1; dx++)
            {
                for (int dy = -1; dy <= 1; dy++)
                {
                    int nx = orig.GridX + dx;
                    int ny = orig.GridY + dy;
                    if (nx >= 0 && nx < 10 && ny >= 0 && ny < 10)
                    {
                        if (string.IsNullOrEmpty(m_app.Board.GetCell(nx, ny).OccupantUnitId))
                        {
                            freeX = nx;
                            freeY = ny;
                            break;
                        }
                    }
                }
                if (freeX >= 0) break;
            }

            if (freeX < 0)
            {
                MessageBox.Show("Não há quadrados livres adjacentes para posicionar a duplicata.", "Sem Espaço", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            string newId = "CLONE_" + Guid.NewGuid().ToString("N").Substring(0, 6).ToUpper();
            CharacterData cloneChar = CharacterFactory.CreateCanonicalCharacter(newId, orig.Character.Name + " (Cópia)", orig.Character.OriginalRace, orig.Character.CurrentOficio, orig.Character.Level, orig.Character.Physiology, m_logWriter);
            cloneChar.CurrentDominio = orig.Character.CurrentDominio;
            cloneChar.RefreshStats();
            cloneChar.CurrentHP = orig.Character.CurrentHP;
            cloneChar.CurrentMP = orig.Character.CurrentMP;

            string newToken = orig.TokenCode + "c";
            m_app.AddUnit(cloneChar, orig.TeamId, freeX, freeY, orig.Facing, newToken);

            m_lblStatus.Text = string.Format("Combatente {0} duplicado com sucesso na célula ({1}, {2})!", cloneChar.Name, freeX, freeY);
            UpdateUnitsListView();
            UpdateAllViews();
        }

        private void OnBtnRemoveUnitClick(object sender, EventArgs e)
        {
            if (m_lstUnitsInField.SelectedItem == null) return;
            UnitListItem item = (UnitListItem)m_lstUnitsInField.SelectedItem;

            if (m_app.Units.ContainsKey(item.UnitId))
            {
                string name = m_app.Units[item.UnitId].Character.Name;
                m_app.RemoveUnit(item.UnitId);
                m_lblStatus.Text = string.Format("Combatente {0} removido do encontro.", name);
                UpdateUnitsListView();
                UpdateAllViews();
            }
        }

        public static string GenerateCharacterSheetText(BattleUnitState unit)
        {
            if (unit == null || unit.Character == null) return "Nenhuma unidade selecionada.";

            CharacterData c = unit.Character;
            StringBuilder sb = new StringBuilder();
            sb.AppendLine("================================================================================");
            sb.AppendLine("  SANGUE DE FERA, NOME DE LENDA (SfNL V109) — FICHA TÉCNICA DE COMBATENTE");
            sb.AppendLine("================================================================================");
            sb.AppendLine("IDENTIFICAÇÃO:");
            sb.AppendLine(string.Format("  Nome: {0} ({1})", c.Name, unit.TokenCode));
            sb.AppendLine(string.Format("  Equipe: {0}", unit.TeamId == 1 ? "Equipe 1 [Aliados]" : "Equipe 2 [Inimigos]"));
            sb.AppendLine(string.Format("  Raça Original: {0}", c.OriginalRace));
            sb.AppendLine(string.Format("  Fisiologia: {0} ({1})", c.Physiology,
                c.Physiology == PhysiologyTag.Exalador ? "Exalador: Move=4, Jump=2, INL_Max=0" :
                c.Physiology == PhysiologyTag.Inalador ? "Inalador: Move=3, Jump=1, Captação INL=MaxMP" : "Desconexo: Move=3, Jump=1"));
            sb.AppendLine(string.Format("  Ofício Vigente: {0} (Grau de Domínio: {1})", c.CurrentOficio, c.CurrentDominio));
            sb.AppendLine(string.Format("  Nível da Unidade (LVL): {0}", c.Level));
            sb.AppendLine();
            sb.AppendLine("PARÂMETROS DE MOVIMENTO E NAVEGAÇÃO NO TABULEIRO (Estilo FFT):");
            sb.AppendLine(string.Format("  Move Efetivo: {0} quadrados", c.Move));
            sb.AppendLine(string.Format("  Jump Efetivo: {0} níveis de altura vertical", c.Jump));
            sb.AppendLine("  Custo de Deslocamento: Terreno Normal = 1 ponto | Água = 2 ou 3 pontos (Naga = 1)");
            sb.AppendLine(string.Format("  Transposição de Altura: Desnível vertical máximo por passo |Δh| <= {0}", c.Jump));
            sb.AppendLine("  Regras de Bloqueio: Unidades inimigas bloqueiam; Aliados permitem atravessar (pass-through).");
            sb.AppendLine();
            sb.AppendLine("ATRIBUTOS DE COMBATE EFETIVOS (Seção 11 e 12):");
            sb.AppendLine(string.Format("  Pontos de Vida (HP): {0} / {1} (Fórmula Eq. 102)", c.CurrentHP, c.MaxHP));
            sb.AppendLine(string.Format("  Aions Normais (A / MP): {0} / {1} (Fórmula Eq. 122)", c.CurrentMP, c.MaxMP));
            sb.AppendLine(string.Format("  Aions Atmosféricos INL (I): {0} / {1}", c.CurrentINL, c.INL_Max));
            sb.AppendLine(string.Format("  Poder de Ataque Físico (PA): {0}", c.PA));
            sb.AppendLine(string.Format("  Poder Mágico (MA): {0}", c.MA));
            sb.AppendLine(string.Format("  Velocidade de Turno (Speed): {0} (Cap ordinário 60)", c.Speed));
            sb.AppendLine(string.Format("  Defesa Física Natural: {0} pontos inteiros (Eq. 111)", c.PhysicalDefensePoints));
            sb.AppendLine();
            sb.AppendLine("TRÍADE MORAL (Seção 4 / Pesos Canônicos):");
            sb.AppendLine(string.Format("  Ímpeto (I): {0} | Fé: {1} | Fervor (Fv): {2}", c.Morale.Impeto, c.Morale.Fe, c.Morale.Fervor));
            sb.AppendLine();
            sb.AppendLine("DEFESAS E EVASÕES:");
            sb.AppendLine(string.Format("  C-EV (Classe): {0}% | S-EV (Escudo): {1}% | W-EV (Arma): {2}% | A-EV (Armadura): {3}%",
                c.ClassEvade, c.ShieldPhysicalEvade, c.WeaponEvade, c.ArmorEvade));
            sb.AppendLine();
            sb.AppendLine("ESTADO TÁTICO NO TABULEIRO:");
            sb.AppendLine(string.Format("  Posição no Grid: X={0}, Y={1} (Orientação: {2})", unit.GridX, unit.GridY, unit.Facing));
            sb.AppendLine(string.Format("  Charge Time (CT): {0} / 100", unit.CT));
            sb.AppendLine(string.Format("  Status Vital: {0}", unit.IsAlive ? "VIVO EM COMBATE" : "INCAPACITADO (KO)"));
            sb.AppendLine("  Condições Ativas:");
            if (unit.Conditions.Count == 0)
            {
                sb.AppendLine("    (Nenhuma)");
            }
            else
            {
                for (int i = 0; i < unit.Conditions.Count; i++)
                {
                    ConditionInstance cond = unit.Conditions[i];
                    sb.AppendLine(string.Format("    [{0}] {1} (Duração restante: {2} ticks)", cond.Id, cond.Status, cond.RemainingDurationTicks));
                }
            }
            sb.AppendLine("================================================================================");
            return sb.ToString();
        }

        // ================================================================
        // MÉTODOS DE DECOMPOSIÇÃO DE ATRIBUTOS (BREAKDOWN)
        // ================================================================
        private void OnBtnDecompHp(object sender, EventArgs e)
        {
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                AttributeBreakdown br = AttributeInspector.Inspect(m_app.Units[m_selectedUnitId].Character, "hp");
                m_txtInspector.Text = br.FormatInspectorText();
            }
        }

        private void OnBtnDecompPa(object sender, EventArgs e)
        {
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                AttributeBreakdown br = AttributeInspector.Inspect(m_app.Units[m_selectedUnitId].Character, "pa");
                m_txtInspector.Text = br.FormatInspectorText();
            }
        }

        private void OnBtnDecompMa(object sender, EventArgs e)
        {
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                AttributeBreakdown br = AttributeInspector.Inspect(m_app.Units[m_selectedUnitId].Character, "ma");
                m_txtInspector.Text = br.FormatInspectorText();
            }
        }

        private void OnBtnDecompSpeed(object sender, EventArgs e)
        {
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                AttributeBreakdown br = AttributeInspector.Inspect(m_app.Units[m_selectedUnitId].Character, "speed");
                m_txtInspector.Text = br.FormatInspectorText();
            }
        }

        private void OnBtnDecompDef(object sender, EventArgs e)
        {
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                AttributeBreakdown br = AttributeInspector.Inspect(m_app.Units[m_selectedUnitId].Character, "def");
                m_txtInspector.Text = br.FormatInspectorText();
            }
        }

        // ================================================================
        // ENTRY POINT
        // ================================================================
        [STAThread]
        public static void Main(string[] args)
        {
            try
            {
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);

                // Suporte opcional a captura de previa visual via CLI (--screenshot <arquivo.png>)
                if (args != null && args.Length >= 2 && string.Equals(args[0], "--screenshot", StringComparison.OrdinalIgnoreCase))
                {
                    string outPath = args[1];
                    using (BattleSandboxForm form = new BattleSandboxForm())
                    {
                        form.StartPosition = FormStartPosition.Manual;
                        form.Location = new Point(-2400, -2400);
                        form.Show();
                        Application.DoEvents();
                        if (args.Length >= 3 && string.Equals(args[2], "--rotate", StringComparison.OrdinalIgnoreCase))
                        {
                            form.OnBtnRotateRightClick(form, EventArgs.Empty);
                            Application.DoEvents();
                        }
                        else if (args.Length >= 4 && string.Equals(args[2], "--zoom", StringComparison.OrdinalIgnoreCase))
                        {
                            float zVal;
                            if (float.TryParse(args[3], NumberStyles.Float, CultureInfo.InvariantCulture, out zVal))
                            {
                                form.SetCameraZoom(zVal);
                                Application.DoEvents();
                            }
                        }
                        using (Bitmap shot = new Bitmap(form.Width, form.Height))
                        {
                            form.DrawToBitmap(shot, new Rectangle(0, 0, form.Width, form.Height));
                            shot.Save(outPath, System.Drawing.Imaging.ImageFormat.Png);
                        }
                        form.Close();
                    }
                    return;
                }

                Application.Run(new BattleSandboxForm());
            }
            catch (Exception ex)
            {
                File.WriteAllText("runner_startup_error.txt", ex.ToString());
            }
        }
        // ================================================================
        // REV3: REPERTORIO UNIVERSAL, OFICIOS & COTACOES PREVIAS (Secoes 7.4-7.6)
        // ================================================================
        private void OnBtnTacOficiosClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null || !m_app.Units.ContainsKey(m_app.ActiveTurnUnitId)) return;
            BattleUnitState u = m_app.Units[m_app.ActiveTurnUnitId];

            m_lstOficiosFolders.Items.Clear();
            int activeFavCount = 0;
            foreach (string sId in u.Character.FavoriteSkillIds)
            {
                var d = m_app.GetSkillDefinition(sId);
                if (d != null && !BattleApplication.IsPassiveSkill(d) && !string.Equals(sId, "Ataque Físico", StringComparison.OrdinalIgnoreCase))
                    activeFavCount++;
            }
            m_lstOficiosFolders.Items.Add(string.Format("* [FAVORITOS] ({0} encantamentos de ofício fixados)", activeFavCount));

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

            if (idx == 0) // Favoritos (apenas Encantamentos de Ofício ativos)
            {
                m_isViewingFavorites = true;
                m_selectedOficioFolder = null;
                foreach (string sId in u.Character.FavoriteSkillIds)
                {
                    var def = m_app.GetSkillDefinition(sId);
                    if (def == null || BattleApplication.IsPassiveSkill(def) || string.Equals(sId, "Ataque Físico", StringComparison.OrdinalIgnoreCase))
                        continue;

                    SkillQuoteResult q = m_app.QuoteSkill(u.Character.Id, sId);
                    if (q != null)
                    {
                        string rangeStr = (q.MinRange == 0 && q.MaxRange == 0) ? "Auto" : ("R:" + q.MaxRange);
                        string line = string.Format("{0} | Custo: {1} Aions | Tempo: {2}t | {3} AoE:{4} | {5}",
                            q.SkillName, q.QuotedCost, q.CastTurns, rangeStr, q.AoERadius, q.IsAvailable ? "DISP" : q.BlockReason);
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
                        if (string.Equals(sId, "Ataque Físico", StringComparison.OrdinalIgnoreCase)) continue;
                        var def = m_app.GetSkillDefinition(sId);
                        // Apenas Encantamentos de Ofício ativos (Passivas de Aura/Reação/Movimento/Suporte ficam em Passivas [H])
                        if (def != null && def.JobOrigin == m_selectedOficioFolder.Value && !BattleApplication.IsPassiveSkill(def))
                        {
                            SkillQuoteResult q = m_app.QuoteSkill(u.Character.Id, sId);
                            if (q != null)
                            {
                                string rangeStr = (q.MinRange == 0 && q.MaxRange == 0) ? "Auto" : ("R:" + q.MaxRange);
                                string line = string.Format("{0} | Custo: {1} Aions | Tempo: {2}t | {3} AoE:{4} | {5}",
                                    q.SkillName, q.QuotedCost, q.CastTurns, rangeStr, q.AoERadius, q.IsAvailable ? "DISP" : q.BlockReason);
                                m_lstFolderSkills.Items.Add(line);
                            }
                        }
                    }
                }
            }

            if (m_lstFolderSkills.Items.Count == 0)
            {
                m_lstFolderSkills.Items.Add("(Apenas habilidades passivas neste ofício — veja Passivas [H] ou Itens [I])");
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
            sb.AppendLine("=== PASSIVAS EQUIPADAS (ATIVAS AUTOMATICAMENTE — NÃO ACIONÁVEIS NO MENU OFÍCIOS) ===");
            string movName = string.IsNullOrEmpty(u.Character.EquippedMovementSkillId) ? "(Nenhuma)" : u.Character.EquippedMovementSkillId;
            string movDesc = (movName.IndexOf("Passus Celerior", StringComparison.OrdinalIgnoreCase) >= 0) ? "Deslocamento +1 ativo permanentemente" : "Modificador passivo de deslocamento";
            sb.AppendLine(string.Format("* [MOVIMENTO]: {0} — {1}", movName, movDesc));
            sb.AppendLine(string.Format("* [AURA]: {0} — Efeito contínuo / gatilho de área",
                string.IsNullOrEmpty(u.Character.EquippedAuraSkillId) ? "(Nenhuma)" : u.Character.EquippedAuraSkillId));
            sb.AppendLine(string.Format("* [REAÇÃO]: {0} — Disparo automático ao sofrer ataque elegível",
                string.IsNullOrEmpty(u.Character.EquippedReactionSkillId) ? "(Nenhuma)" : u.Character.EquippedReactionSkillId));
            sb.AppendLine(string.Format("* [SUPORTE]: {0} — Permissão / modificador passivo contínuo",
                string.IsNullOrEmpty(u.Character.EquippedSupportSkillId) ? "(Nenhuma)" : u.Character.EquippedSupportSkillId));
            m_lblSkillDetailQuote.Text = sb.ToString();

            SetTacticalState(TacticalUIState.EquippedSkillsPanel);
        }

        private void OnBtnTacItemsClick(object sender, EventArgs e)
        {
            SetTacticalState(TacticalUIState.ItemsMenu);
        }
        private void OnBtnCancelAimClick(object sender, EventArgs e)
        {
            CancelTargetingMode();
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
