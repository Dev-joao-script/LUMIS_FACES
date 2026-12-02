# -*- coding: utf-8 -*-
import os, sys, base64, urllib.request, zipfile, time

desktop_dir = r"C:\Users\theho\OneDrive\Desktop\Fluxogramas_SfNL_V110"
docs_dir = r"C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\Fluxogramas"

os.makedirs(desktop_dir, exist_ok=True)
os.makedirs(docs_dir, exist_ok=True)

diagrams = [
    {
        'id': '01_Macro_Encontro',
        'title': 'Fluxograma 1: Ciclo Global do Encontro (Macro Encontro)',
        'desc': 'Ciclo macroscópico de inicialização, loop de Clockticks, pausa para turnos próprios com revalidação prévia obrigatória e encerramento.',
        'code': '''flowchart TD
    A["Início do Encontro"] --> B["Configuração do Tabuleiro, Grid e Unidades"]
    B --> C["Inserção de Invocações / Clones na Fila FIFO (herdam CT do Invocador)"]
    C --> D["Cálculo de N e Rateio Inicial de Aions (Eq. 117): Reserva A vs Banco B"]
    D --> E["Captura de Snapshots Iniciais e Cabeçalho Canônico de Telemetria"]
    E --> F["Batalha em Progresso (State = InProgress)"]

    F --> G{"Existe Unidade com UnitCT >= 100?"}

    G -- "Não" --> H["Avanço de 1 Clocktick Global (Fases 0 a 8 da Eq. 93)"]
    H --> I{"Condição de Vitória / Derrota Atendida? (Eq. 55 e 56)"}
    I -- "Não" --> G
    I -- "Sim" --> END_BATTLE["Encerramento de Batalha (State = Victory / Draw)"]

    G -- "Sim" --> J["Ordenação por Maior CT (Desempate FIFO / ID Spawn)"]
    J --> REVAL{"REVALIDAÇÃO PRÉVIA OBRIGATÓRIA ANTES DE ABRIR TURNO"}

    REVAL --> R1{"1. Encontro já encerrou?"}
    R1 -- "Sim" --> END_BATTLE
    R1 -- "Não" --> R2{"2. Unidade está viva e elegível? (IsAlive / Mors Negata!)"}

    R2 -- "Não" --> G
    R2 -- "Sim" --> R3{"3. Possui condição incapacitante ativa?\\n(Sono, Atordoamento, Stop, Petrificação)"}

    R3 -- "Sim [PROVISÓRIA: GL-P06]" --> R3_SKIP["Turno bloqueado: 0 ações disponíveis, força Esperar"]
    R3_SKIP --> CLOSE_TURN["Encerramento de Turno e Dedução de CT (Eq. 128)"]

    R3 -- "Não" --> OPEN_TURN["Abertura de Turno Próprio (Relógio Global Congelado)"]
    OPEN_TURN --> ACTIONS["Execução de Comandos (MOVE e ACT Independentes em Qualquer Ordem)"]
    ACTIONS --> CLOSE_TURN

    CLOSE_TURN --> CHECK_SAME{"Existe OUTRA Unidade com CT >= 100 no MESMO Clocktick?"}
    CHECK_SAME -- "Sim (Sem avançar relógio e sem nova captação)" --> J
    CHECK_SAME -- "Não" --> H

    END_BATTLE --> EXP["Emissão de Telemetria Final, Auditoria Matemática e Exportação"]'''
    },
    {
        'id': '02_Clocktick_Global_Fases_0_a_8',
        'title': 'Fluxograma 2: Fases de um Clocktick Global e Ordem da Eq. 93',
        'desc': 'Estrutura formal linear das fases de execução de cada Clocktick global e ordem estrita de prioridades da Eq. 93.',
        'code': '''flowchart TD
    subgraph F0["FASE 0 — Abertura do Clocktick"]
        F0_1["Incremento de Clocktick: T = T + 1"]
        F0_2["Atualização de Rodada Global [PROVISÓRIA: GL-P07 pendente homologação]"]
        F0_3["Emissão de Telemetria: GLOBAL_CLOCKTICK_BEGIN"]
    end

    subgraph F1_2["FASES 1 e 2 — Identificação e Resolução Concorrente (Ordem Normativa da Eq. 93)"]
        P0["Prioridade 0: Confirmação Letal (COND-41: HP=0 sem dano; respeita Petrificação e Mors Negata!)"]
        P1["Prioridade 1: Encantamentos de Ofício Programados e Elegíveis"]
        P2["Prioridade 2: Efeitos Periódicos de Dano (Dano contínuo programado do cenário)"]
        P3["Prioridade 3: Retornos Programados e Auto-Ressurreições (Eq. 92)"]
        P4["Prioridade 4: Efeitos Periódicos de Recuperação (Regeneração passiva de HP/Aions)"]
        P5["Prioridade 5: Expiração de Condições Temporais (Eq. 91: último pulso antes da remoção)"]
        P6["Prioridade 6: Verificação de Vitória ou Derrota (Eq. 55 e 56: encerramento imediato)"]
    end

    subgraph F3_4["FASES 3 e 4 — Sincronização e Verificação de Término"]
        F3_1["Sincronização de Estados com Economia de Aions / INL"]
        F4_1{"Batalha em Progresso?"}
    end

    subgraph F5_6["FASES 5 e 6 — Captação Atmosférica e Incremento de CT"]
        F5_1["Captação Atmosférica INL (Eq. 119-122):\\nB_novo = B - crédito\\nI_novo = I + crédito\\nA_novo = A (Aions normais inalterados)"]
        F6_1["Cálculo de Delta CT = Speed_ef com Modificadores Temporais (D64)"]
        F6_2["Unidades com Stop COND-01 / Petrificação COND-03 / Paralisia COND-30: Delta CT = 0"]
        F6_3["Acumulação: UnitCT += Delta CT"]
    end

    subgraph F7_8["FASES 7 e 8 — Elegibilidade e Fechamento"]
        F7_1["Identificação de Unidades com UnitCT >= 100"]
        F8_1["Emissão de Telemetria: GLOBAL_CLOCKTICK_END"]
        F8_2["Transferência de Controle para Maior CT (Abre Turno com Relógio Congelado)"]
    end

    F0 --> P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> F3_1 --> F4_1
    F4_1 -- "Não (Encontro Encerrado)" --> END_TICK["Retorno Imediato sem Avançar Fases 5 a 8"]
    F4_1 -- "Sim" --> F5_1 --> F6_1 --> F6_2 --> F6_3 --> F7_1 --> F8_1 --> F8_2'''
    },
    {
        'id': '03_Turno_Proprio_Economia_Acoes',
        'title': 'Fluxograma 3: Ciclo de Turno Próprio e Economia de Ações (MOVE/ACT)',
        'desc': 'Permissões independentes de ação em qualquer ordem, transição automática para orientação, pulso de Veneno e dedução per Eq. 128 / Procella.',
        'code': '''flowchart TD
    A["Início do Turno Próprio (UnitCT >= 100)"] --> B["Incrementar Índice de Turno Próprio (OwnTurnIndex)"]
    B --> C{"Possui Sono COND-02 ou Atordoamento COND-29?\\n[PROVISÓRIA: GL-P06]"}

    C -- "Sim" --> D["MOVE = 0, ACT = 0 (Ações Bloqueadas)\\nForçado a Esperar (WAIT)"]
    C -- "Não" --> E["MOVE = 1, ACT = 1 (Ações Disponíveis Independentes)"]

    E --> G{"Canalizando Encantamento Ativo?"}
    G -- "Sim" --> H["Executa Recitação Dinâmica do Fragmento Atual\\nConsome ACT (ACT = 0)\\nPermissão de MOVE permanece DISPONÍVEL!"]
    H --> MENU_REC["Menu: Mover Disponível, Esperar, Trocar Habilidade"]

    G -- "Não" --> MENU["Menu de Turno: Mover [M], Atacar [1], Ofícios [O], Itens [I], Esperar [W]"]

    MENU --> ORD{"Escolha de Execução pelo Jogador / IA"}

    ORD -- "Mover Primeiro (MOVE -> ACT)" --> M_FIRST["Executa Movimento: consome MOVE (MOVE = 0)"]
    M_FIRST --> ACT_AFTER{"ACT Ainda Disponível?"}
    ACT_AFTER -- "Sim" --> DO_ACT["Executa Ação / Ataque / Ofício: consome ACT (ACT = 0)"]
    ACT_AFTER -- "Não / Deseja Concluir" --> ORIENT

    ORD -- "Agir Primeiro (ACT -> MOVE)" --> A_FIRST["Executa Ação / Ataque / Ofício: consome ACT (ACT = 0)"]
    A_FIRST --> MOVE_AFTER{"MOVE Ainda Disponível?"}
    MOVE_AFTER -- "Sim" --> DO_MOVE["Executa Movimento: consome MOVE (MOVE = 0)"]
    MOVE_AFTER -- "Não / Deseja Concluir" --> ORIENT

    ORD -- "Esperar Imediato (WAIT puro)" --> WAIT_PURE["Nenhuma ação realizada (MOVE=1, ACT=1 intocados)"]
    WAIT_PURE --> ORIENT

    DO_ACT --> AUTO_CHECK{"MOVE e ACT foram ambos consumidos?\\n(MOVE = 0 e ACT = 0)"}
    DO_MOVE --> AUTO_CHECK

    AUTO_CHECK -- "Sim" --> ORIENT["TRANSIÇÃO AUTOMÁTICA PARA SELEÇÃO DE ORIENTAÇÃO FINAL\\n(Sem exigir comando Esperar redundante)"]
    AUTO_CHECK -- "Não" --> ORD

    D --> ORIENT

    ORIENT --> DIR["Confirmação da Direção Final (8 Direções: N, NE, L, SE, S, SO, O, NO)"]
    DIR --> POISON["Resolução de Veneno COND-12:\\nDano base 12.5% = floor(HPmax/8) * M18(Veneno, inato)\\nSem mitigação por armadura. Pulsa EXCLUSIVAMENTE aqui!"]

    POISON --> CALC_CT{"Verificação de Tipo de Encerramento e Regra de CT"}

    CALC_CT -- "Passista da Morte (Procella Fārum Ludibria - H225:J225)" --> PROC["1º uso: +50 CT (preserva 85 CT)\\n2º uso: +40 CT (preserva 75 CT)\\n3º uso: Zeramento de CT e Aions (CT=0, A=0)\\nIgnora teto comum de 60 CT"]

    CALC_CT -- "Encerramento Normal per Eq. 128" --> NORM_CT["MOVE + ACT: CT_residual = min(CT - 100, 60)\\nSomente MOVE ou Somente ACT: CT_residual = min(CT - 80, 60)\\nWAIT puro (sem ações): CT_residual = min(CT - 60, 60)"]

    PROC --> END_TURN["Finalização do Turno Próprio, Sincronização e Liberação"]
    NORM_CT --> END_TURN'''
    },
    {
        'id': '04_Conjuracao_Recitacao_Dinamica',
        'title': 'Fluxograma 4: Conjuração, Recitação Dinâmica e Absorção de INL',
        'desc': 'Cálculo de T per Eq. 6 corrigida, compromisso virtual Eq. 115, recitação dinâmica, absorção atmosférica entre turnos e ativação clímax.',
        'code': '''flowchart TD
    A["Declaração de Encantamento no Turno Próprio"] --> B["Cotação Pré-Mira:\\nCusto oficial per Eq. 11\\nCompromisso virtual per Eq. 115: A + I - P >= C"]
    B --> C["Cálculo de T per Eq. 6 Corrigida:\\nT = clamp( arred( ((Peso + 1) * 100) / (100 + Fé_ef) ) - redutor, 1, 10 )\\n(Exceção canônica: Portal da Estrela Sombria = 15 turnos próprios)"]

    C --> D{"Tempo T é igual a 1?"}

    D -- "Sim (T = 1)" --> E["Ativação Imediata: Bradar Chave Latina, Débito e Resolução Instantânea"]

    D -- "Não (T > 1)" --> F["Divisão Dinâmica: T-1 Fragmentos de Versos + Chave Latina no Clímax"]
    F --> G["Turno 1: Entoa 1º Fragmento (Consome ACT, MOVE permanece utilizável)"]
    G --> H["Encerramento de Turno: Deduz 80 CT se parado (8 ticks) ou 100 CT se moveu (10 ticks)"]

    H --> I["INTERVALO GLOBAL ENTRE TURNOS PRÓPRIOS\\nRelógio global avança normalmente (Fases 0 a 8)\\nRecitação NÃO avança por ticks globais nem turnos alheios!"]

    I --> INL["Captação Atmosférica a cada Clocktick:\\nConjurador Inalador elegível absorve INL do Banco B:\\nB_novo = B - crédito\\nI_novo = I + crédito\\nPotencializa dano mágico futuro per Eq. 106!"]

    INL --> RISK{"Conjurador sofre Dano, Efeito Incapacitante ou Morte?"}
    RISK -- "Sim" --> CANCEL["Interrupção da Conjuração:\\nMulta de 30% dos Aions comprometidos é debitada e depositada no Banco B"]
    RISK -- "Não" --> NEXT{"Novo Turno Próprio do Conjurador Atingido?"}

    NEXT -- "Sim, Estágio Intermediário (< T)" --> FRAG["Entoa Próximo Fragmento (Consome ACT, MOVE livre)"]
    FRAG --> H

    NEXT -- "Sim, Estágio Final (= T)" --> CLIMAX["CLÍMAX: Bradar Chave Final em Latim"]
    CLIMAX --> PAY["Pagamento Efetivo:\\nDébito prioritário de INL acumulado (I)\\nSaldo restante debitado de Aions normais (A)\\nDepósito da taxa de retorno no Banco B (50%/70%/100%)"]
    PAY --> RESOLVE["Resolução do Efeito: Dano Mágico (com bônus Eq. 106), Cura ou Status"]'''
    },
    {
        'id': '05_Previsao_AT_List_Snapshot',
        'title': 'Fluxograma 5: Previsão da Linha do Tempo (AT List por Snapshot)',
        'desc': 'Previsão determinística e profunda da timeline sem mutação de estado real, com decaimento simulado de condições e deduções normativas de CT.',
        'code': '''flowchart TD
    A["Solicitação da AT List (GetTimelineForecast(count))"] --> B["Snapshot Isolado Profundo de Todas as Unidades Vivas"]
    B --> C["Clonagem de ID, Equipe, CT atual, Speed base, Modificadores,\\nStatus de Recitação e Duração em Ticks das Condições Ativas"]
    C --> D["Criação da Linha do Tempo Virtual (simTick = GlobalClocktick)"]

    D --> E{"Total de Entradas Projetadas < count?"}
    E -- "Não" --> RET["Retorno da Lista Imutável de Eventos Projetados"]

    E -- "Sim" --> F{"Existe Unidade Simulada com CT >= 100?"}

    F -- "Não" --> G["Avanço de 1 Tick Virtual (simTick++)"]
    G --> H["Decaimento Simulado: Duração em ticks das Condições Ativas decrementa"]
    H --> I["Recálculo Dinâmico de Speed efetiva ao expirar Aceleração/Lentidão"]
    I --> J["Incremento: CT += Speed_ef virtual para todas as unidades vivas"]
    J --> E

    F -- "Sim" --> K["Seleção de Unidade com Maior CT (Desempate FIFO / ID Spawn)"]
    K --> L["Registro de Entrada Projetada: UnitID, simTick, Próximo Turno Próprio"]
    L --> M{"Unidade Simulada está em Recitação Ativa?"}

    M -- "Sim" --> N["Dedução Simulada de 80 CT\\n(Premissa normativa de recitação parada per Seção 11)"]
    M -- "Não" --> O{"Unidade Simulada é Passista da Morte em Procella?\"}

    O -- "Sim" --> P["Aplica Ciclo Especial de Procella (+50 CT, +40 CT, 0 CT)"]
    O -- "Não" --> Q["Dedução Padrão de 100 CT (Premissa MOVE + ACT)"]

    N --> E
    P --> E
    Q --> E'''
    }
]

# 1. Salvar .mmd em ambos os diretórios
for d in diagrams:
    for target_dir in [desktop_dir, docs_dir]:
        p = os.path.join(target_dir, d['id'] + '.mmd')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(d['code'])
    print(f"[OK] MMD salvo: {d['id']}")

# 2. Gerar SVG e PNG via mermaid.ink
for d in diagrams:
    print(f"Renderizando {d['id']}...")
    code = d['code']
    b64 = base64.urlsafe_b64encode(code.encode('utf-8')).decode('ascii').rstrip('=')
    
    # SVG
    svg_url = "https://mermaid.ink/svg/" + b64
    try:
        req = urllib.request.Request(svg_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            svg_data = r.read()
        for target_dir in [desktop_dir, docs_dir]:
            with open(os.path.join(target_dir, d['id'] + '.svg'), 'wb') as f:
                f.write(svg_data)
        print(f"  [OK] SVG: {len(svg_data)} bytes")
    except Exception as e:
        print(f"  [ERRO SVG] {e}")
        
    # PNG
    png_url = "https://mermaid.ink/img/" + b64
    try:
        req = urllib.request.Request(png_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            png_data = r.read()
        for target_dir in [desktop_dir, docs_dir]:
            with open(os.path.join(target_dir, d['id'] + '.png'), 'wb') as f:
                f.write(png_data)
        print(f"  [OK] PNG: {len(png_data)} bytes")
    except Exception as e:
        print(f"  [ERRO PNG] {e}")
    time.sleep(0.5)

# 3. Gerar Visualizador HTML
html_content = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>SfNL V110 — Visualizador Oficial de Fluxogramas Normativos</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
        :root {
            --bg-main: #0f172a;
            --bg-card: #1e293b;
            --border: #334155;
            --text-main: #f8fafc;
            --text-dim: #94a3b8;
            --accent: #38bdf8;
            --accent-green: #22c55e;
            --code-bg: #090d16;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: var(--bg-main);
            color: var(--text-main);
            display: flex;
            height: 100vh;
            overflow: hidden;
        }
        #sidebar {
            width: 340px;
            background-color: var(--bg-card);
            border-right: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            flex-shrink: 0;
        }
        .sidebar-header {
            padding: 20px;
            border-bottom: 1px solid var(--border);
        }
        .sidebar-header h1 {
            font-size: 16px;
            color: var(--accent);
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .sidebar-header p {
            font-size: 11px;
            color: var(--text-dim);
            margin-top: 4px;
        }
        .nav-list {
            list-style: none;
            overflow-y: auto;
            flex-grow: 1;
        }
        .nav-item {
            padding: 16px 20px;
            border-bottom: 1px solid rgba(255,255,255,0.05);
            cursor: pointer;
            transition: all 0.2s;
        }
        .nav-item:hover {
            background-color: rgba(56, 189, 248, 0.1);
        }
        .nav-item.active {
            background-color: rgba(56, 189, 248, 0.15);
            border-left: 4px solid var(--accent);
        }
        .nav-item .item-title {
            font-size: 13px;
            font-weight: 600;
            color: #fff;
        }
        .nav-item .item-desc {
            font-size: 11px;
            color: var(--text-dim);
            margin-top: 4px;
            line-height: 1.3;
        }
        #content {
            flex-grow: 1;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .content-header {
            padding: 16px 24px;
            background-color: var(--bg-card);
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .btn-group {
            display: flex;
            gap: 10px;
        }
        .btn {
            background-color: #2563eb;
            color: #fff;
            padding: 8px 14px;
            border-radius: 6px;
            text-decoration: none;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            border: none;
            transition: 0.2s;
        }
        .btn:hover { background-color: #1d4ed8; }
        .btn-green { background-color: #16a34a; }
        .btn-green:hover { background-color: #15803d; }
        .btn-outline { background-color: transparent; border: 1px solid var(--border); color: var(--text-dim); }
        .btn-outline:hover { background-color: rgba(255,255,255,0.05); color: #fff; }
        .canvas-area {
            flex-grow: 1;
            overflow: auto;
            padding: 30px;
            display: flex;
            justify-content: center;
            align-items: flex-start;
        }
        .diagram-container {
            background-color: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 30px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
            max-width: 100%;
            overflow: auto;
        }
        .source-box {
            margin-top: 20px;
            background-color: var(--code-bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 16px;
            font-family: monospace;
            font-size: 12px;
            color: #38bdf8;
            white-space: pre-wrap;
            max-height: 200px;
            overflow-y: auto;
        }
    </style>
</head>
<body>
    <div id="sidebar">
        <div class="sidebar-header">
            <h1>SfNL V110 — FLUXOGRAMAS</h1>
            <p>Auditoria do Game Loop Global — Retificação</p>
        </div>
        <ul class="nav-list" id="navList"></ul>
    </div>
    <div id="content">
        <div class="content-header">
            <div>
                <h2 id="diagTitle">Carregando...</h2>
                <p id="diagDesc" style="font-size:12px; color:var(--text-dim); margin-top:2px;"></p>
            </div>
            <div class="btn-group">
                <a id="btnPng" class="btn btn-green" download>Baixar Imagem (PNG)</a>
                <a id="btnSvg" class="btn" download>Baixar Vetor (SVG)</a>
                <a id="btnMmd" class="btn btn-outline" download>Baixar Fonte (.MMD)</a>
            </div>
        </div>
        <div class="canvas-area">
            <div class="diagram-container">
                <div id="mermaidOutput"></div>
                <div class="source-box" id="mermaidCode"></div>
            </div>
        </div>
    </div>

    <script>
        const diagramsData = ''' + str(diagrams) + ''';

        mermaid.initialize({
            startOnLoad: false,
            theme: 'dark',
            themeVariables: {
                darkMode: true,
                background: '#18202c',
                primaryColor: '#2563eb',
                primaryTextColor: '#f8fafc',
                lineColor: '#64748b',
                fontFamily: 'Segoe UI, sans-serif'
            }
        });

        let currentIndex = 0;

        function renderSidebar() {
            const list = document.getElementById('navList');
            list.innerHTML = '';
            diagramsData.forEach((d, idx) => {
                const li = document.createElement('li');
                li.className = 'nav-item ' + (idx === currentIndex ? 'active' : '');
                li.onclick = () => selectDiagram(idx);
                li.innerHTML = `
                    <div class="item-title">${d.title}</div>
                    <div class="item-desc">${d.desc}</div>
                `;
                list.appendChild(li);
            });
        }

        async function selectDiagram(index) {
            currentIndex = index;
            renderSidebar();
            const d = diagramsData[index];
            document.getElementById('diagTitle').innerText = d.title;
            document.getElementById('diagDesc').innerText = d.desc;
            
            document.getElementById('btnPng').href = d.id + '.png';
            document.getElementById('btnPng').download = d.id + '.png';
            
            document.getElementById('btnSvg').href = d.id + '.svg';
            document.getElementById('btnSvg').download = d.id + '.svg';
            
            document.getElementById('btnMmd').href = d.id + '.mmd';
            document.getElementById('btnMmd').download = d.id + '.mmd';

            document.getElementById('mermaidCode').innerText = d.code;

            const container = document.getElementById('mermaidOutput');
            container.innerHTML = '<div class="mermaid">' + d.code + '</div>';
            await mermaid.run();
        }

        window.onload = () => {
            selectDiagram(0);
        };
    </script>
</body>
</html>
'''

for target_dir in [desktop_dir, docs_dir]:
    with open(os.path.join(target_dir, "Visualizador_Fluxogramas.html"), "w", encoding="utf-8") as f:
        f.write(html_content)

print("[OK] Visualizador_Fluxogramas.html atualizado!")

# 4. Atualizar o ZIP exclusivo dos fluxogramas
zip_fluxogramas = r"C:\Users\theho\OneDrive\Desktop\Fluxogramas_SfNL_V110.zip"
with zipfile.ZipFile(zip_fluxogramas, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for f in os.listdir(desktop_dir):
        full_f = os.path.join(desktop_dir, f)
        if os.path.isfile(full_f):
            zf.write(full_f, f)

print(f"[OK] ZIP exclusivo atualizado: {zip_fluxogramas} ({os.path.getsize(zip_fluxogramas)} bytes)")
