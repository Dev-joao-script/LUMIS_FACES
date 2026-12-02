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
        private BattleApplication m_app;
        private BattleLogWriter m_logWriter;
        private Timer m_autoPlayTimer;
        private bool m_isAutoPlaying;

        private string m_selectedUnitId;
        private int m_selectedCellX = -1;
        private int m_selectedCellY = -1;
        private int m_targetCellX = -1;
        private int m_targetCellY = -1;

        // Modo de mira e sinalização de quadrados (Estilo FFT)
        private TargetingMode m_targetingMode = TargetingMode.None;
        private string m_pendingSkillName = null;
        private List<TacticalGridCell> m_highlightedCells = new List<TacticalGridCell>();
        private HashSet<string> m_highlightedCoords = new HashSet<string>();

        // Visualização 3D Isométrica e Rotação de Câmera
        private bool m_is3DView = true;
        private int m_cameraRotation = 0; // 0=0° (Sul), 1=90° (Leste), 2=180° (Norte), 3=270° (Oeste)
        private int m_hoveredCellX = -1;
        private int m_hoveredCellY = -1;

        // UI Controls Principais
        private Panel m_boardPanel;
        private Label m_lblHeader;
        private Label m_lblStatus;
        private Label m_lblCameraAngle;
        private Button m_btnRotateLeft;
        private Button m_btnRotateRight;
        private Button m_btnToggleView;

        private TabControl m_tabControl;
        private TextBox m_txtInspector;
        private TextBox m_txtPreview;
        private TextBox m_txtEconomy;
        private ListBox m_lstEvents;
        private ListBox m_lstTimeline;

        // Command Buttons da Unidade Ativa
        private Button m_btnMove;
        private Button m_btnAttack;
        private Button m_btnIgnis;
        private Button m_btnVentus;
        private Button m_btnGlacie;
        private Button m_btnTriaDono;
        private Button m_btnPassus;
        private Button m_btnPotion;
        private Button m_btnPhoenix;
        private Button m_btnEndTurn;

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

        // Constantes da Projeção 3D Isométrica (10x10)
        private const float ISO_OX = 290f;
        private const float ISO_OY = 165f;
        private const float ISO_HW = 25f;
        private const float ISO_HH = 13f;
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
            this.Text = "Sangue de Fera, Nome de Lenda (SfNL) — Battle Sandbox V109 · Tabuleiro 3D Isométrico";
            this.Size = new Size(1300, 840);
            this.StartPosition = FormStartPosition.CenterScreen;
            this.BackColor = Color.FromArgb(20, 22, 28);
            this.ForeColor = Color.White;
            this.Font = new Font("Segoe UI", 9f);
            this.KeyPreview = true;
            this.KeyDown += new KeyEventHandler(OnFormKeyDown);

            // ================================================================
            // TOP HEADER PANEL COM CONTROLES DE CÂMERA 3D (Estilo FFT)
            // ================================================================
            Panel topPanel = new Panel();
            topPanel.Dock = DockStyle.Top;
            topPanel.Height = 72;
            topPanel.BackColor = Color.FromArgb(16, 18, 22);
            this.Controls.Add(topPanel);

            m_lblHeader = new Label();
            m_lblHeader.Text = "SfNL — BATTLE SANDBOX V109 · TABULEIRO 3D ISOMÉTRICO (10x10)";
            m_lblHeader.Font = new Font("Segoe UI", 12f, FontStyle.Bold);
            m_lblHeader.ForeColor = Color.FromArgb(235, 205, 115);
            m_lblHeader.Location = new Point(15, 8);
            m_lblHeader.AutoSize = true;
            topPanel.Controls.Add(m_lblHeader);

            m_lblStatus = new Label();
            m_lblStatus.Text = "Inicializando encontro de batalha...";
            m_lblStatus.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            m_lblStatus.ForeColor = Color.FromArgb(120, 225, 255);
            m_lblStatus.Location = new Point(16, 40);
            m_lblStatus.AutoSize = true;
            topPanel.Controls.Add(m_lblStatus);

            // Controles de Rotação de Câmera 3D (Estilo L1 / R1 do FFT)
            m_btnRotateLeft = CreateButton("◄ Girar [Q]", 760, 18, 95, 34, topPanel, OnBtnRotateLeftClick);
            m_btnRotateLeft.BackColor = Color.FromArgb(35, 55, 85);
            m_btnRotateLeft.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_lblCameraAngle = new Label();
            m_lblCameraAngle.Text = "Ângulo: 0° [Sul]";
            m_lblCameraAngle.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            m_lblCameraAngle.ForeColor = Color.FromArgb(240, 230, 170);
            m_lblCameraAngle.TextAlign = ContentAlignment.MiddleCenter;
            m_lblCameraAngle.Location = new Point(860, 24);
            m_lblCameraAngle.Size = new Size(130, 24);
            topPanel.Controls.Add(m_lblCameraAngle);

            m_btnRotateRight = CreateButton("Girar [W] ►", 995, 18, 95, 34, topPanel, OnBtnRotateRightClick);
            m_btnRotateRight.BackColor = Color.FromArgb(35, 55, 85);
            m_btnRotateRight.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_btnToggleView = CreateButton("Modo: 3D [V]", 1100, 18, 115, 34, topPanel, OnBtnToggleViewClick);
            m_btnToggleView.BackColor = Color.FromArgb(65, 45, 95);
            m_btnToggleView.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            // ================================================================
            // BOARD CANVAS PANEL (Double Buffered)
            // ================================================================
            m_boardPanel = new DoubleBufferedPanel();
            m_boardPanel.Location = new Point(15, 80);
            m_boardPanel.Size = new Size(580, 580);
            m_boardPanel.BackColor = Color.FromArgb(24, 26, 34);
            m_boardPanel.Paint += new PaintEventHandler(OnBoardPanelPaint);
            m_boardPanel.MouseClick += new MouseEventHandler(OnBoardPanelMouseClick);
            m_boardPanel.MouseMove += new MouseEventHandler(OnBoardPanelMouseMove);
            this.Controls.Add(m_boardPanel);

            // ================================================================
            // BOTTOM ACTIONS PANEL UNDER BOARD
            // ================================================================
            Panel actionsPanel = new Panel();
            actionsPanel.Location = new Point(15, 670);
            actionsPanel.Size = new Size(580, 120);
            actionsPanel.BackColor = Color.FromArgb(24, 26, 32);
            this.Controls.Add(actionsPanel);

            Label lblCmdTitle = new Label();
            lblCmdTitle.Text = "COMANDOS DA UNIDADE ATIVA (Estilo FFT):";
            lblCmdTitle.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            lblCmdTitle.ForeColor = Color.FromArgb(210, 220, 230);
            lblCmdTitle.Location = new Point(8, 6);
            lblCmdTitle.AutoSize = true;
            actionsPanel.Controls.Add(lblCmdTitle);

            m_btnMove = CreateButton("Mover [M]", 8, 28, 100, 32, actionsPanel, OnBtnMoveClick);
            m_btnMove.BackColor = Color.FromArgb(20, 90, 160);
            m_btnMove.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_btnAttack = CreateButton("Ataque Físico [1]", 115, 28, 115, 32, actionsPanel, OnBtnAttackClick);
            m_btnAttack.BackColor = Color.FromArgb(150, 40, 40);
            m_btnAttack.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            m_btnIgnis = CreateButton("Ignis Orbis! [2]", 238, 28, 105, 32, actionsPanel, OnBtnIgnisClick);
            m_btnVentus = CreateButton("Ventus Orbis!", 350, 28, 105, 32, actionsPanel, OnBtnVentusClick);
            m_btnGlacie = CreateButton("Glacie Orbis!", 462, 28, 105, 32, actionsPanel, OnBtnGlacieClick);

            m_btnTriaDono = CreateButton("Tria Dono", 8, 68, 100, 32, actionsPanel, OnBtnTriaDonoClick);
            m_btnPassus = CreateButton("Passus Celerior", 115, 68, 115, 32, actionsPanel, OnBtnPassusClick);
            m_btnPotion = CreateButton("Poção Cura", 238, 68, 105, 32, actionsPanel, OnBtnPotionClick);
            m_btnPhoenix = CreateButton("Pó de Fênix", 350, 68, 105, 32, actionsPanel, OnBtnPhoenixClick);

            m_btnEndTurn = CreateButton("Fim Turno [E]", 462, 68, 105, 32, actionsPanel, OnBtnEndTurnClick);
            m_btnEndTurn.BackColor = Color.FromArgb(90, 55, 35);
            m_btnEndTurn.Font = new Font("Segoe UI", 9f, FontStyle.Bold);

            // ================================================================
            // RIGHT TAB CONTROL (Com 5 Abas)
            // ================================================================
            m_tabControl = new TabControl();
            m_tabControl.Location = new Point(605, 80);
            m_tabControl.Size = new Size(665, 710);
            m_tabControl.Font = new Font("Segoe UI", 9.5f);
            this.Controls.Add(m_tabControl);

            TabPage tabControlTime = new TabPage("Controle da Simulação");
            tabControlTime.BackColor = Color.FromArgb(28, 30, 36);
            m_tabControl.TabPages.Add(tabControlTime);

            TabPage tabInspector = new TabPage("Inspeção & Atributos");
            tabInspector.BackColor = Color.FromArgb(28, 30, 36);
            m_tabControl.TabPages.Add(tabInspector);

            TabPage tabEconomy = new TabPage("Economia Aions & Timeline");
            tabEconomy.BackColor = Color.FromArgb(28, 30, 36);
            m_tabControl.TabPages.Add(tabEconomy);

            TabPage tabLogs = new TabPage("Telemetria & Eventos");
            tabLogs.BackColor = Color.FromArgb(28, 30, 36);
            m_tabControl.TabPages.Add(tabLogs);

            TabPage tabTeams = new TabPage("Equipes & Fichas");
            tabTeams.BackColor = Color.FromArgb(28, 30, 36);
            m_tabControl.TabPages.Add(tabTeams);

            // --- TAB 1: CONTROLE DA SIMULAÇÃO ---
            Label lblSimTitle = new Label();
            lblSimTitle.Text = "CONTROLE DE CLOCKTICKS E EXECUÇÃO:";
            lblSimTitle.Font = new Font("Segoe UI", 10f, FontStyle.Bold);
            lblSimTitle.ForeColor = Color.FromArgb(230, 200, 110);
            lblSimTitle.Location = new Point(15, 15);
            lblSimTitle.AutoSize = true;
            tabControlTime.Controls.Add(lblSimTitle);

            m_btnStart = CreateButton("Iniciar Batalha", 15, 45, 140, 36, tabControlTime, OnBtnStartClick);
            m_btnStart.BackColor = Color.FromArgb(30, 110, 55);
            m_btnStart.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);

            m_btnStepTick = CreateButton("Avançar 1 Tick [Espaço]", 165, 45, 170, 36, tabControlTime, OnBtnStepTickClick);
            m_btnNextTurn = CreateButton("Próximo Turno [Enter]", 345, 45, 160, 36, tabControlTime, OnBtnNextTurnClick);
            m_btnNextTurn.BackColor = Color.FromArgb(35, 75, 120);

            m_btnAutoPlay = CreateButton("Auto-Play [A]", 515, 45, 130, 36, tabControlTime, OnBtnAutoPlayClick);

            m_btnAiStep = CreateButton("Passo IA [I]", 15, 90, 140, 34, tabControlTime, OnBtnAiStepClick);
            m_btnReset = CreateButton("Reiniciar Encontro [R]", 165, 90, 170, 34, tabControlTime, OnBtnResetClick);
            m_btnOpenLogs = CreateButton("Abrir Pasta de Logs", 345, 90, 160, 34, tabControlTime, OnBtnOpenLogsClick);

            Label lblPreviewTitle = new Label();
            lblPreviewTitle.Text = "PRÉVIA DE COMBATE DETALHADA (Seção 12 / Eq. 53):";
            lblPreviewTitle.Font = new Font("Segoe UI", 10f, FontStyle.Bold);
            lblPreviewTitle.ForeColor = Color.FromArgb(200, 215, 230);
            lblPreviewTitle.Location = new Point(15, 140);
            lblPreviewTitle.AutoSize = true;
            tabControlTime.Controls.Add(lblPreviewTitle);

            m_txtPreview = new TextBox();
            m_txtPreview.Multiline = true;
            m_txtPreview.ReadOnly = true;
            m_txtPreview.ScrollBars = ScrollBars.Vertical;
            m_txtPreview.Location = new Point(15, 168);
            m_txtPreview.Size = new Size(630, 490);
            m_txtPreview.BackColor = Color.FromArgb(16, 18, 22);
            m_txtPreview.ForeColor = Color.FromArgb(160, 225, 185);
            m_txtPreview.Font = new Font("Consolas", 9.5f);
            m_txtPreview.Text = "Selecione a unidade ativa e clique com o botão direito no defensor para simular o ataque.";
            tabControlTime.Controls.Add(m_txtPreview);

            // --- TAB 2: INSPEÇÃO & ATRIBUTOS ---
            m_txtInspector = new TextBox();
            m_txtInspector.Multiline = true;
            m_txtInspector.ReadOnly = true;
            m_txtInspector.ScrollBars = ScrollBars.Vertical;
            m_txtInspector.Location = new Point(15, 15);
            m_txtInspector.Size = new Size(630, 595);
            m_txtInspector.BackColor = Color.FromArgb(16, 18, 22);
            m_txtInspector.ForeColor = Color.FromArgb(220, 225, 235);
            m_txtInspector.Font = new Font("Consolas", 9.5f);
            tabInspector.Controls.Add(m_txtInspector);

            Panel inspBtnPanel = new Panel();
            inspBtnPanel.Location = new Point(15, 620);
            inspBtnPanel.Size = new Size(630, 38);
            tabInspector.Controls.Add(inspBtnPanel);

            CreateButton("Decompor HP", 0, 0, 100, 32, inspBtnPanel, OnBtnDecompHp);
            CreateButton("Decompor PA", 105, 0, 100, 32, inspBtnPanel, OnBtnDecompPa);
            CreateButton("Decompor MA", 210, 0, 100, 32, inspBtnPanel, OnBtnDecompMa);
            CreateButton("Decompor Speed", 315, 0, 115, 32, inspBtnPanel, OnBtnDecompSpeed);
            CreateButton("Decompor DEF", 435, 0, 95, 32, inspBtnPanel, OnBtnDecompDef);

            Button btnCopyInsp = CreateButton("📋 Copiar Ficha", 535, 0, 95, 32, inspBtnPanel, OnBtnCopyCurrentInspectorSheet);
            btnCopyInsp.BackColor = Color.FromArgb(35, 110, 65);
            btnCopyInsp.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);

            // --- TAB 3: ECONOMIA AIONS & TIMELINE ---
            Label lblEconTitle = new Label();
            lblEconTitle.Text = "BANCO DE AIONS ATMOSFÉRICO E CAPTAÇÃO DE INL (Eq. 117-121):";
            lblEconTitle.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            lblEconTitle.ForeColor = Color.FromArgb(230, 200, 110);
            lblEconTitle.Location = new Point(15, 12);
            lblEconTitle.AutoSize = true;
            tabEconomy.Controls.Add(lblEconTitle);

            m_txtEconomy = new TextBox();
            m_txtEconomy.Multiline = true;
            m_txtEconomy.ReadOnly = true;
            m_txtEconomy.ScrollBars = ScrollBars.Vertical;
            m_txtEconomy.Location = new Point(15, 36);
            m_txtEconomy.Size = new Size(630, 300);
            m_txtEconomy.BackColor = Color.FromArgb(16, 18, 22);
            m_txtEconomy.ForeColor = Color.FromArgb(130, 210, 240);
            m_txtEconomy.Font = new Font("Consolas", 9.5f);
            tabEconomy.Controls.Add(m_txtEconomy);

            Label lblTimeTitle = new Label();
            lblTimeTitle.Text = "TIMELINE DA BATALHA (Próximos Turnos Previstos):";
            lblTimeTitle.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            lblTimeTitle.ForeColor = Color.FromArgb(200, 215, 230);
            lblTimeTitle.Location = new Point(15, 345);
            lblTimeTitle.AutoSize = true;
            tabEconomy.Controls.Add(lblTimeTitle);

            m_lstTimeline = new ListBox();
            m_lstTimeline.Location = new Point(15, 370);
            m_lstTimeline.Size = new Size(630, 290);
            m_lstTimeline.BackColor = Color.FromArgb(16, 18, 22);
            m_lstTimeline.ForeColor = Color.FromArgb(240, 230, 180);
            m_lstTimeline.Font = new Font("Consolas", 9.5f);
            tabEconomy.Controls.Add(m_lstTimeline);

            // --- TAB 4: TELEMETRIA & EVENTOS ---
            Label lblLogTitle = new Label();
            lblLogTitle.Text = "FLUXO DE EVENTOS ESTRUTURADOS (BattleTraceSink):";
            lblLogTitle.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            lblLogTitle.ForeColor = Color.FromArgb(200, 215, 230);
            lblLogTitle.Location = new Point(15, 12);
            lblLogTitle.AutoSize = true;
            tabLogs.Controls.Add(lblLogTitle);

            m_lstEvents = new ListBox();
            m_lstEvents.Location = new Point(15, 36);
            m_lstEvents.Size = new Size(630, 620);
            m_lstEvents.BackColor = Color.FromArgb(16, 18, 22);
            m_lstEvents.ForeColor = Color.FromArgb(180, 220, 200);
            m_lstEvents.Font = new Font("Consolas", 9f);
            tabLogs.Controls.Add(m_lstEvents);

            // ================================================================
            // --- TAB 5: EQUIPES & FICHAS (Criador e Copiador de Fichas) ---
            // ================================================================
            InitializeTeamsConfigTab(tabTeams);

            // Timer para Auto-play
            m_autoPlayTimer = new Timer();
            m_autoPlayTimer.Interval = 400;
            m_autoPlayTimer.Tick += new EventHandler(OnAutoPlayTick);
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
        private void InitializeBattleEncounter(int presetUnitsPerTeam = 3)
        {
            string encId = "SANDBOX_" + DateTime.UtcNow.ToString("yyyyMMdd_HHmmss");
            string logBaseDir = Application.StartupPath;
            m_logWriter = new BattleLogWriter(logBaseDir, encId);

            // Cenário rigorosamente 10x10 quadrados
            m_app = new BattleApplication(encId, 10, 10, 12345, m_logWriter);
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
                OnBtnMoveClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.D1)
            {
                OnBtnAttackClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.D2)
            {
                OnBtnIgnisClick(this, EventArgs.Empty);
                e.Handled = true;
            }
            else if (e.KeyCode == Keys.E)
            {
                OnBtnEndTurnClick(this, EventArgs.Empty);
                e.Handled = true;
            }
        }

        private void CancelTargetingMode()
        {
            m_targetingMode = TargetingMode.None;
            m_highlightedCells.Clear();
            m_highlightedCoords.Clear();
            m_pendingSkillName = null;
            m_lblStatus.Text = "Ação cancelada. Modo de seleção normal.";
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
            InitializeBattleEncounter(3);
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
        private void OnBtnMoveClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }

            if (m_app.ActiveTurnUnitId == null)
            {
                m_lblStatus.Text = "Nenhuma unidade possui o turno ativo.";
                return;
            }

            BattleUnitState activeUnit = m_app.Units[m_app.ActiveTurnUnitId];
            if (activeUnit.HasMovedThisTurn)
            {
                m_lblStatus.Text = string.Format("{0} já se movimentou neste turno! Escolha Atacar ou Finalizar Turno [E].", activeUnit.Character.Name);
                return;
            }

            // Calcular quadrados válidos de alcance (Move e Jump) com bloqueio de inimigos e pass-through de aliados
            bool isNaga = (activeUnit.Character.OriginalRace == RaceType.Naga);
            HashSet<string> enemyCoords = new HashSet<string>();
            foreach (KeyValuePair<string, BattleUnitState> kvp in m_app.Units)
            {
                if (kvp.Value.IsAlive && kvp.Value.TeamId != activeUnit.TeamId)
                {
                    enemyCoords.Add(kvp.Value.GridX + "," + kvp.Value.GridY);
                }
            }

            m_highlightedCells = m_app.Board.FindValidMoveTargets(activeUnit.GridX, activeUnit.GridY, activeUnit.Character.Move, activeUnit.Character.Jump, isNaga, enemyCoords);
            m_highlightedCoords.Clear();
            for (int i = 0; i < m_highlightedCells.Count; i++)
            {
                m_highlightedCoords.Add(m_highlightedCells[i].X + "," + m_highlightedCells[i].Y);
            }

            m_targetingMode = TargetingMode.Move;
            m_selectedUnitId = activeUnit.Character.Id;
            m_lblStatus.Text = string.Format("MOVIMENTO: Clique em um dos {0} quadrados em AZUL FLUORESCENTE para mover {1} (Move={2}, Jump={3}).",
                m_highlightedCells.Count, activeUnit.Character.Name, activeUnit.Character.Move, activeUnit.Character.Jump);
            m_boardPanel.Invalidate();
        }

        private void OnBtnAttackClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }

            if (m_app.ActiveTurnUnitId == null)
            {
                m_lblStatus.Text = "Nenhuma unidade possui o turno ativo.";
                return;
            }

            BattleUnitState activeUnit = m_app.Units[m_app.ActiveTurnUnitId];
            if (activeUnit.HasActedThisTurn)
            {
                m_lblStatus.Text = string.Format("{0} já executou uma ação neste turno! Finalize o Turno [E].", activeUnit.Character.Name);
                return;
            }

            // Alcance físico 1 (adjacente)
            m_highlightedCells = m_app.Board.FindValidAttackTargets(activeUnit.GridX, activeUnit.GridY, 1, 1);
            m_highlightedCoords.Clear();
            for (int i = 0; i < m_highlightedCells.Count; i++)
            {
                m_highlightedCoords.Add(m_highlightedCells[i].X + "," + m_highlightedCells[i].Y);
            }

            m_targetingMode = TargetingMode.Attack;
            m_selectedUnitId = activeUnit.Character.Id;
            m_lblStatus.Text = "ATAQUE FÍSICO: Clique em um dos quadrados em VERMELHO FLUORESCENTE com alvo inimigo.";
            m_boardPanel.Invalidate();
        }

        private void StartSkillTargeting(string skillName, int minRange, int maxRange)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }

            if (m_app.ActiveTurnUnitId == null)
            {
                m_lblStatus.Text = "Nenhuma unidade possui o turno ativo.";
                return;
            }

            BattleUnitState activeUnit = m_app.Units[m_app.ActiveTurnUnitId];
            if (activeUnit.HasActedThisTurn)
            {
                m_lblStatus.Text = string.Format("{0} já executou uma ação neste turno! Finalize o Turno [E].", activeUnit.Character.Name);
                return;
            }

            m_pendingSkillName = skillName;
            m_highlightedCells = m_app.Board.FindValidAttackTargets(activeUnit.GridX, activeUnit.GridY, minRange, maxRange);
            m_highlightedCoords.Clear();
            for (int i = 0; i < m_highlightedCells.Count; i++)
            {
                m_highlightedCoords.Add(m_highlightedCells[i].X + "," + m_highlightedCells[i].Y);
            }

            m_targetingMode = TargetingMode.Skill;
            m_selectedUnitId = activeUnit.Character.Id;
            m_lblStatus.Text = string.Format("HABILIDADE [{0}]: Clique em um dos quadrados em VERMELHO para conjurar.", skillName);
            m_boardPanel.Invalidate();
        }

        private void OnBtnIgnisClick(object sender, EventArgs e) { StartSkillTargeting("Ignis Orbis!", 1, 4); }
        private void OnBtnVentusClick(object sender, EventArgs e) { StartSkillTargeting("Ventus Orbis!", 1, 4); }
        private void OnBtnGlacieClick(object sender, EventArgs e) { StartSkillTargeting("Glacie Orbis!", 1, 4); }
        private void OnBtnTriaDonoClick(object sender, EventArgs e) { StartSkillTargeting("Tria Dono", 0, 3); }
        private void OnBtnPassusClick(object sender, EventArgs e) { StartSkillTargeting("Passus Celerior", 0, 0); }
        private void OnBtnPotionClick(object sender, EventArgs e) { StartSkillTargeting("Poção de Cura", 0, 1); }
        private void OnBtnPhoenixClick(object sender, EventArgs e) { StartSkillTargeting("Pó de Fênix", 1, 1); }

        private void OnBtnEndTurnClick(object sender, EventArgs e)
        {
            if (m_app.ActiveTurnUnitId == null)
            {
                m_lblStatus.Text = "Nenhuma unidade possui o turno ativo.";
                return;
            }

            string finishedUnitId = m_app.ActiveTurnUnitId;
            CancelTargetingMode();

            string reason;
            bool ok = m_app.CommandEndTurn(finishedUnitId, out reason);

            if (ok)
            {
                // Avançar automaticamente para o próximo combatente (CT >= 100)!
                m_app.AdvanceToNextTurn();
                SyncActiveTurnSelection();
            }
            else
            {
                m_lblStatus.Text = "Erro ao finalizar turno: " + reason;
            }

            UpdateAllViews();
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
        }

        private void DrawBoard3D(Graphics g)
        {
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

                    // Centro do topo do losango isométrico
                    float cx = ISO_OX + (rx - ry) * ISO_HW;
                    float cy = ISO_OY + (rx + ry) * ISO_HH - (z * ISO_ZSTEP);

                    PointF pTop = new PointF(cx, cy - ISO_HH);
                    PointF pRight = new PointF(cx + ISO_HW, cy);
                    PointF pBottom = new PointF(cx, cy + ISO_HH);
                    PointF pLeft = new PointF(cx - ISO_HW, cy);

                    PointF[] topFace = new PointF[] { pTop, pRight, pBottom, pLeft };

                    // 1. Paredes Volumétricas Laterais do Bloco (Altura Z + Base)
                    float wallH = (z * ISO_ZSTEP) + 12f;
                    PointF[] leftWall = new PointF[] {
                        pLeft,
                        pBottom,
                        new PointF(cx, cy + ISO_HH + wallH),
                        new PointF(cx - ISO_HW, cy + wallH)
                    };

                    PointF[] rightWall = new PointF[] {
                        pBottom,
                        pRight,
                        new PointF(cx + ISO_HW, cy + wallH),
                        new PointF(cx, cy + ISO_HH + wallH)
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

                    if (isHighlighted)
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
                                new PointF(cx, cy - ISO_HH + 3),
                                new PointF(cx + ISO_HW - 5, cy),
                                new PointF(cx, cy + ISO_HH - 3),
                                new PointF(cx - ISO_HW + 5, cy)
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

                    // 3. Personagem / Token em Cubo 3D sobre o Bloco
                    BattleUnitState unit = FindUnitAt(x, y);
                    if (unit != null)
                    {
                        DrawCharacterCube3D(g, unit, cx, cy);
                    }
                }
            }

            zFont.Dispose();
            zBrush.Dispose();
        }

        private void DrawCharacterCube3D(Graphics g, BattleUnitState unit, float cx, float cy)
        {
            float cw = 13f;
            float ch = 7f;
            float cubeH = 22f;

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

            if (!unit.IsAlive)
            {
                teamTop = Color.FromArgb(90, 90, 90);
                teamLeft = Color.FromArgb(70, 70, 70);
                teamRight = Color.FromArgb(50, 50, 50);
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

            // Tag "VEZ" no topo
            if (isActiveTurn)
            {
                using (Font tagFont = new Font("Segoe UI", 6.8f, FontStyle.Bold))
                using (Brush tagBrush = new SolidBrush(Color.Gold))
                {
                    g.DrawString("★ VEZ", tagFont, tagBrush, cx - 14, topCy - ch - 16);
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

                    float cx = ISO_OX + (rx - ry) * ISO_HW;
                    float cy = ISO_OY + (rx + ry) * ISO_HH - (z * ISO_ZSTEP);

                    float dx = Math.Abs(mouseX - cx);
                    float dy = Math.Abs(mouseY - cy);

                    // Teste geométrico de inclusão no losango isométrico
                    if ((dx / ISO_HW) + (dy / ISO_HH) <= 1.0f)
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
            if (m_is3DView)
            {
                int hx, hy;
                if (TryGetCellAt3D(e.X, e.Y, out hx, out hy))
                {
                    if (hx != m_hoveredCellX || hy != m_hoveredCellY)
                    {
                        m_hoveredCellX = hx;
                        m_hoveredCellY = hy;
                        m_boardPanel.Invalidate();
                    }
                }
            }
        }

        private void OnBoardPanelMouseClick(object sender, MouseEventArgs e)
        {
            int cx = -1, cy = -1;
            if (m_is3DView)
            {
                if (!TryGetCellAt3D(e.X, e.Y, out cx, out cy))
                    return;
            }
            else
            {
                cx = (e.X - BOARD_2D_OFFSET_X) / CELL_SIZE_2D;
                cy = (e.Y - BOARD_2D_OFFSET_Y) / CELL_SIZE_2D;
                if (cx < 0 || cx >= 10 || cy < 0 || cy >= 10)
                    return;
            }

            string coordKey = cx + "," + cy;

            // 1. MODO DE MOVIMENTO (Quadrados Azuis Fluorescentes)
            if (m_targetingMode == TargetingMode.Move)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    string activeId = m_app.ActiveTurnUnitId;
                    string reason;
                    bool ok = m_app.CommandMove(activeId, cx, cy, out reason);
                    if (ok)
                    {
                        m_lblStatus.Text = string.Format("Movimento concluído para ({0}, {1})! Agora escolha Atacar [1], Habilidade ou Finalizar Turno [E].", cx, cy);
                    }
                    else
                    {
                        m_lblStatus.Text = "Movimento rejeitado: " + reason;
                    }
                    CancelTargetingMode();
                    m_selectedCellX = cx;
                    m_selectedCellY = cy;
                    UpdateAllViews();
                }
                else
                {
                    m_lblStatus.Text = "Quadrado fora do alcance de movimento! Clique em um dos quadrados em AZUL FLUORESCENTE ou [Esc].";
                }
                return;
            }

            // 2. MODO DE ATAQUE (Quadrados Vermelhos Fluorescentes)
            if (m_targetingMode == TargetingMode.Attack)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    string targetId = FindTargetUnitIdAt(cx, cy);
                    if (targetId != null)
                    {
                        string activeId = m_app.ActiveTurnUnitId;
                        string reason;
                        bool ok = m_app.CommandAttack(activeId, targetId, out reason);
                        m_lblStatus.Text = ok ? "Ataque físico realizado com sucesso!" : "Ataque rejeitado: " + reason;
                        CancelTargetingMode();
                        UpdateAllViews();
                    }
                    else
                    {
                        m_lblStatus.Text = "Nenhum combatente no quadrado vermelho selecionado.";
                    }
                }
                else
                {
                    m_lblStatus.Text = "Quadrado fora do alcance de ataque! Clique em um quadrado em VERMELHO FLUORESCENTE ou [Esc].";
                }
                return;
            }

            // 3. MODO DE HABILIDADE (Quadrados Vermelhos)
            if (m_targetingMode == TargetingMode.Skill)
            {
                if (m_highlightedCoords.Contains(coordKey))
                {
                    string activeId = m_app.ActiveTurnUnitId;
                    BattleUnitState caster = m_app.Units[activeId];
                    string targetId = FindTargetUnitIdAt(cx, cy);
                    BattleUnitState target = (targetId != null && m_app.Units.ContainsKey(targetId)) ? m_app.Units[targetId] : caster;

                    SkillExecutionResult res = PrioritySkillsManager.ExecuteSkill(m_pendingSkillName, caster, target, m_app);
                    m_lblStatus.Text = res.Message;
                    CancelTargetingMode();
                    UpdateAllViews();
                }
                else
                {
                    m_lblStatus.Text = "Quadrado fora do alcance da habilidade! Clique em um quadrado VERMELHO ou [Esc].";
                }
                return;
            }

            // 4. MODO NORMAL (Seleção e Inspeção)
            if (e.Button == MouseButtons.Left)
            {
                m_selectedCellX = cx;
                m_selectedCellY = cy;

                string clickedUnitId = FindTargetUnitIdAt(cx, cy);
                if (clickedUnitId != null)
                {
                    m_selectedUnitId = clickedUnitId;
                }
                else
                {
                    m_targetCellX = cx;
                    m_targetCellY = cy;
                }
            }
            else if (e.Button == MouseButtons.Right)
            {
                m_targetCellX = cx;
                m_targetCellY = cy;
            }

            UpdateAllViews();
        }

        private void UpdateAllViews()
        {
            m_boardPanel.Invalidate();

            UpdateInspectorView();
            UpdateCombatPreviewView();
            UpdateEconomyAndTimelineView();
            UpdateEventsView();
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
                sb.AppendLine("=== UNIDADE SELECIONADA ===");
                sb.AppendLine(string.Format("Nome: {0} ({1}) | Time: {2}", c.Name, unit.TokenCode, unit.TeamId == 1 ? "Equipe 1 [Aliado]" : "Equipe 2 [Inimigo]"));
                sb.AppendLine(string.Format("Raça: {0} | Ofício: {1} | LVL: {2} (Rank: {3})", c.OriginalRace, c.CurrentOficio, c.Level, c.CurrentDominio));
                sb.AppendLine(string.Format("Fisiologia: {0} | CT: {1}/100 | Speed: {2}", c.Physiology, unit.CT, c.Speed));
                sb.AppendLine(string.Format("HP: {0} / {1} | Aions (MP): {2} / {3} | INL: {4} / {5}", c.CurrentHP, c.MaxHP, c.CurrentMP, c.MaxMP, c.CurrentINL, c.INL_Max));
                sb.AppendLine(string.Format("PA: {0} | MA: {1} | DEF: {2} | Move: {3} | Jump: {4}", c.PA, c.MA, c.PhysicalDefensePoints, c.Move, c.Jump));
                sb.AppendLine(string.Format("Moral: Ímpeto={0}, Fé={1}, Fervor={2}", c.Morale.Impeto, c.Morale.Fe, c.Morale.Fervor));
                sb.AppendLine(string.Format("Evasão: C-EV={0}%, S-EV={1}%, W-EV={2}%, A-EV={3}%", c.ClassEvade, c.ShieldPhysicalEvade, c.WeaponEvade, c.ArmorEvade));
                sb.AppendLine(string.Format("Posição: ({0}, {1}) Altura Z: {2} | Orientação: {3}", unit.GridX, unit.GridY, m_app.Board.GetCell(unit.GridX, unit.GridY).ElevationZ, unit.Facing));

                sb.AppendLine("Condições Ativas:");
                if (unit.Conditions.Count == 0)
                {
                    sb.AppendLine("  (Nenhuma)");
                }
                else
                {
                    for (int i = 0; i < unit.Conditions.Count; i++)
                    {
                        ConditionInstance cond = unit.Conditions[i];
                        sb.AppendLine(string.Format("  [{0}] {1} (Duração restante: {2} ticks)", cond.Id, cond.Status, cond.RemainingDurationTicks));
                    }
                }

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
        public static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new BattleSandboxForm());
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
