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
        'desc': 'Visão macroscópica de inicialização, loop de Clockticks, pausa para turnos próprios e encerramento.',
        'code': '''flowchart TD
    A["Início do Encontro"] --> B["Configuração do Tabuleiro e Unidades"]
    B --> C["Cálculo de N e Rateio Inicial de Aions (Eq. 117)"]
    C --> D["Captura de Snapshots Iniciais e Cabeçalho de Telemetria"]
    D --> E["Batalha em Progresso (State = InProgress)"]
    
    E --> F{"Existe Unidade com UnitCT >= 100?"}
    F -- "Sim" --> G["Abertura de Turno Próprio (Relógio Global Congelado)"]
    G --> H["Decisão do Jogador ou IA (MOVE / ACT / WAIT)"]
    H --> I["Encerramento de Turno (Eq. 128: Dedução de CT)"]
    I --> J{"Outra Unidade Pronta no Mesmo Tick?"}
    J -- "Sim" --> G
    J -- "Não" --> K{"Condição de Vitória Atingida?"}
    
    F -- "Não" --> L["Avanço de 1 Clocktick Global (Fases 0 a 8)"]
    L --> K
    
    K -- "Sim" --> M["Definição do Vencedor (State = Victory/Draw)"]
    M --> N["Exportação Integral de Telemetria e Encerramento"]
    K -- "Não" --> F'''
    },
    {
        'id': '02_Clocktick_Global_Fases_0_a_8',
        'title': 'Fluxograma 2: Fases de um Clocktick Global (Fases 0 a 8)',
        'desc': 'Estrutura formal linear das 9 fases de execução de cada Clocktick global e prioridades da Eq. 93.',
        'code': '''flowchart TD
    subgraph F0["FASE 0 — Abertura do Clocktick"]
        F0_1["Incremento Clocktick (T = T + 1)"]
        F0_2["Atualização de Rodada Global (Tick 100n + 1)"]
        F0_3["Emissão: GLOBAL_CLOCKTICK_BEGIN"]
    end

    subgraph F1_2["FASES 1 e 2 — Identificação e Resolução Concorrente (Eq. 93)"]
        P0["Prioridade 0: Confirmação Letal (HP <= 0 -> Moribundo)"]
        P1["Prioridade 1: Encantamentos Elegíveis e Gatilhos"]
        P2["Prioridade 2: Expiração de Condições Temporais (OnExpiringAction)"]
        P3["Prioridade 3: Pulsos Contínuos Globais (Habilidades de Terreno)"]
        P4["Prioridade 4: Decaimento de Buffs / Debuffs"]
        P5["Prioridade 5: Gatilhos Reativos e Modificadores"]
        P6["Prioridade 6: Verificação de Vitória / Derrota"]
    end

    subgraph F3_4["FASES 3 e 4 — Atributos Efetivos e Verificação de Término"]
        F3_1["Sincronização de Estados com Economia de Aions"]
        F4_1{"Batalha em Progresso?"}
    end

    subgraph F5_6["FASES 5 e 6 — Captação Atmosférica e Incremento de CT"]
        F5_1["Captação Atmosférica INL (Eq. 119-121) -> Banco B"]
        F6_1["Cálculo Delta CT = Speed_ef com Modificadores (D64)"]
        F6_2["Unidades com Stop/Petrificação/Paralisia Sustentada: Delta CT = 0"]
        F6_3["UnitCT += Delta CT"]
    end

    subgraph F7_8["FASES 7 e 8 — Elegibilidade e Fechamento"]
        F7_1["Identificação de Unidades com UnitCT >= 100"]
        F8_1["Emissão: GLOBAL_CLOCKTICK_END"]
        F8_2["Transferência de Controle para Maior CT (Desempate por ID)"]
    end

    F0 --> P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> F3_1 --> F4_1
    F4_1 -- "Não" --> END_TICK["Retorno Imediato"]
    F4_1 -- "Sim" --> F5_1 --> F6_1 --> F6_2 --> F6_3 --> F7_1 --> F8_1 --> F8_2'''
    },
    {
        'id': '03_Turno_Proprio_Economia_Acoes',
        'title': 'Fluxograma 3: Ciclo de Turno Próprio e Economia de Ações (MOVE/ACT)',
        'desc': 'Permissões independentes de ação, execução em qualquer ordem, congelamento global e dedução per Eq. 128.',
        'code': '''flowchart TD
    A["Início do Turno Próprio (UnitCT >= 100)"] --> B["Incrementar Índice de Turno Próprio"]
    B --> C{"Possui Sono ou Atordoamento?"}
    C -- "Sim" --> D["MOVE = 0, ACT = 0 (Ações Bloqueadas)"]
    C -- "Não" --> E["MOVE = 1, ACT = 1 (Ações Disponíveis)"]
    
    D --> F["Turno Forçado a Encerrar (Apenas Espera)"]
    E --> G{"Canalizando Encantamento Ativo?"}
    
    G -- "Sim" --> H["Processar Recitação Dinâmica (Opção A)"]
    H --> I["Consome ACT (CombatActionsUsed = 1)"]
    I --> J["Menu de Ações: MOVE Disponível, ACT Ocupado"]
    
    G -- "Não" --> K["Menu de Ações Interativo (MOVE, ACT, WAIT)"]
    
    K --> L{"Escolha do Jogador"}
    L -- "Mover Primeiro" --> M["Executar Movimento (MOVE consumido)"]
    M --> N{"ACT Ainda Disponível?"}
    N -- "Sim" --> O["Executar Combate ou Habilidade (ACT consumido)"]
    N -- "Não" --> P["Aguardar Comando de Espera"]
    
    L -- "Agir Primeiro" --> Q["Executar Combate ou Habilidade (ACT consumido)"]
    Q --> R{"MOVE Ainda Disponível?"}
    R -- "Sim" --> S["Executar Movimento (MOVE consumido)"]
    R -- "Não" --> P
    
    L -- "Esperar Imediatamente" --> P
    O --> P
    S --> P
    J --> T{"Jogador Deseja Mover?"}
    T -- "Sim" --> U["Executar Movimento (MOVE consumido)"]
    U --> P
    T -- "Não" --> P
    
    P --> V["Seleção de Orientação Final (Norte, Sul, Leste, Oeste)"]
    V --> W["Efeitos de Fim de Turno (Veneno 10% MaxHP)"]
    W --> X["Dedução de CT per Eq. 128: C_CT = 60 + 20M + 20U"]
    X --> Y{"Passista da Morte (Procella)?"}
    Y -- "Sim" --> Z["CT Residual Preservado Sem Teto (Ex: 85 CT)"]
    Y -- "Não" --> AA["CT Final = min(60, CT_antes - C_CT); Descarte Registrado"]
    Z --> AB["Emissão: UNIT_CT_DEDUCTED e UNIT_TURN_ENDED"]
    AA --> AB
    AB --> AC["Fim do Turno Próprio"]'''
    },
    {
        'id': '04_Conjuracao_Recitacao_Dinamica',
        'title': 'Fluxograma 4: Ciclo de Conjuração e Recitação Dinâmica (Eq. 6 / Opção A)',
        'desc': 'Consumo de ACT nos turnos próprios, fragmentação poética de versos e ativação com clímax latino no Turno T.',
        'code': '''flowchart TD
    A["Declaração de Encantamento no Turno Próprio"] --> B["Cálculo do Tempo T per Eq. 6"]
    B --> C["Cotação e Reserva de Aions per Eq. 11"]
    C --> D{"Tempo T é igual a 1?"}
    
    D -- "Sim" --> E["Ativação Imediata: Bradar Chave Latina, Débito e Resolução Instantânea"]
    
    D -- "Não" --> F["Divisão Dinâmica de Versos em T-1 Fragmentos mais Chave Latina no Clímax"]
    F --> G["Turno 1: Entoa 1º Fragmento de Recitação (Ocupa ACT do Turno 1)"]
    G --> H["Encerra Turno 1 (Dedução de 80 ou 100 CT)"]
    
    H --> I["Avanço de Clockticks Globais (Recitação NÃO Avança)"]
    I --> J["Captação Atmosférica de INL Alimenta Banco B e Conjurador"]
    J --> K{"Chegada do Próximo Turno Próprio do Conjurador?"}
    K -- "Não" --> I
    
    K -- "Sim" --> L{"Estágio Atual Menor que T - 1?"}
    L -- "Sim" --> M["Estágio Intermediário: Entoa Fragmento Seguinte (Ocupa ACT)"]
    M --> N["Encerra Turno Próprio"]
    N --> I
    
    L -- "Não" --> O["Turno T (Clímax Latino): Bradar Chave Latina (Ocupa ACT)"]
    O --> P["Snapshot de Potência G_A per Eq. 106"]
    P --> Q["Débito de Aions: INL Primeiro, Aions Normais Depois"]
    Q --> R["Retorno Fisiológico ao Banco B (50% / 70% / 100% de dA)"]
    R --> S["Aplicação dos Efeitos, Dano e Condições aos Alvos"]
    S --> T["Conjuração Concluída com Sucesso"]'''
    },
    {
        'id': '05_Previsao_AT_List_Snapshot',
        'title': 'Fluxograma 5: Algoritmo de Previsão AT List (Snapshot Isolado)',
        'desc': 'Simulação preditiva isolada sem mutar estado real de HP, MP, CT, Aions, condições ou telemetria.',
        'code': '''flowchart TD
    A["Solicitação da AT List (GetTimelineForecast)"] --> B["Captura de Estado Atual das Unidades Vivas"]
    B --> C["Clonagem Efêmera de Atributos: ID, CT, Speed, Casting, Passista"]
    C --> D["Criação da Linha do Tempo Simulada (simTick = GlobalClocktick)"]
    
    D --> E{"Total de Entradas Previstas Menor que Count?"}
    E -- "Não" --> F["Retorno da Lista Imutável de Projeção"]
    
    E -- "Sim" --> G{"Existe Unidade Simulada com CT >= 100?"}
    
    G -- "Sim" --> H["Seleção da Unidade Simulada com Maior CT (Desempate por ID)"]
    H --> I["Premissa Canônica: MOVE + ACT (Dedução de 100 CT) ou WAIT (60 CT)"]
    I --> J{"Unidade Simulada Está Canalizando?"}
    J -- "Sim" --> K["Avanço de Estágio Simulado (Recitação ou Ativação)"]
    J -- "Não" --> L["Turno Simulado Normal"]
    K --> M["Registro na AT List: Tick, Unidade, Estágio, Ativação"]
    L --> M
    M --> N["Dedução de CT na Unidade Simulada (Respeita Teto 60 ou Exceção)"]
    N --> E
    
    G -- "Não" --> O["Avançar Relógio Simulado simTick"]
    O --> P["Incrementar CT em Todas as Unidades Simuladas"]
    P --> E'''
    }
]

print("Iniciando processamento dos fluxogramas...")

for d in diagrams:
    file_id = d['id']
    code = d['code']
    b64 = base64.b64encode(code.encode('utf-8')).decode('ascii')
    
    # 1. Salvar .mmd
    for target_dir in [desktop_dir, docs_dir]:
        mmd_file = os.path.join(target_dir, f"{file_id}.mmd")
        with open(mmd_file, "w", encoding="utf-8") as f:
            f.write(code)
            
    print(f"Baixando imagens renderizadas de {file_id}...")
    
    # 2. Baixar SVG com retentativas
    svg_data = None
    for attempt in range(3):
        try:
            svg_url = "https://mermaid.ink/svg/" + b64
            req = urllib.request.Request(svg_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                svg_data = r.read()
                for target_dir in [desktop_dir, docs_dir]:
                    with open(os.path.join(target_dir, f"{file_id}.svg"), "wb") as f:
                        f.write(svg_data)
            print(f"  [OK] SVG salvo ({len(svg_data)} bytes)")
            break
        except Exception as e:
            time.sleep(1)
            if attempt == 2:
                print(f"  [AVISO] Erro ao baixar SVG de {file_id}: {e}")
        
    # 3. Baixar PNG com retentativas
    for attempt in range(3):
        try:
            png_url = "https://mermaid.ink/img/" + b64
            req = urllib.request.Request(png_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                png_data = r.read()
                for target_dir in [desktop_dir, docs_dir]:
                    with open(os.path.join(target_dir, f"{file_id}.png"), "wb") as f:
                        f.write(png_data)
            print(f"  [OK] PNG salvo ({len(png_data)} bytes)")
            break
        except Exception as e:
            time.sleep(1)
            if attempt == 2:
                print(f"  [AVISO] Erro ao baixar PNG de {file_id}: {e}")

# 4. Atualizar Visualizador HTML
html_content = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SfNL V110 — Visualizador Oficial de Fluxogramas do Game Loop Global</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
        :root {
            --bg-main: #0f141c;
            --bg-card: #18202c;
            --bg-sidebar: #131923;
            --accent: #2e8b57;
            --accent-hover: #3cb371;
            --text-main: #f0f4f8;
            --text-dim: #94a3b8;
            --border: #2d3748;
            --code-bg: #090d14;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg-main);
            color: var(--text-main);
            display: flex;
            height: 100vh;
            overflow: hidden;
        }
        #sidebar {
            width: 340px;
            background-color: var(--bg-sidebar);
            border-right: 1px solid var(--border);
            display: flex;
            flex-direction: column;
        }
        .sidebar-header {
            padding: 20px 16px;
            border-bottom: 1px solid var(--border);
        }
        .sidebar-header h1 {
            font-size: 16px;
            font-weight: 700;
            color: #38bdf8;
            margin-bottom: 4px;
        }
        .sidebar-header p {
            font-size: 12px;
            color: var(--text-dim);
        }
        .nav-list {
            list-style: none;
            overflow-y: auto;
            flex: 1;
            padding: 12px 8px;
        }
        .nav-item {
            padding: 12px 14px;
            margin-bottom: 6px;
            border-radius: 8px;
            cursor: pointer;
            border: 1px solid transparent;
            transition: all 0.2s;
        }
        .nav-item:hover {
            background-color: rgba(255, 255, 255, 0.05);
        }
        .nav-item.active {
            background-color: #1e293b;
            border-color: #38bdf8;
        }
        .nav-item .item-title {
            font-size: 13px;
            font-weight: 600;
            margin-bottom: 3px;
        }
        .nav-item .item-desc {
            font-size: 11px;
            color: var(--text-dim);
            line-height: 1.3;
        }
        #content {
            flex: 1;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            background-color: var(--bg-main);
        }
        .content-header {
            padding: 16px 24px;
            background-color: var(--bg-card);
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .content-header h2 {
            font-size: 18px;
            color: var(--text-main);
        }
        .btn-group {
            display: flex;
            gap: 10px;
        }
        .btn {
            background-color: #2563eb;
            color: white;
            border: none;
            padding: 8px 14px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: background 0.2s;
        }
        .btn:hover { background-color: #1d4ed8; }
        .btn-green { background-color: #16a34a; }
        .btn-green:hover { background-color: #15803d; }
        .btn-outline {
            background: transparent;
            border: 1px solid var(--border);
            color: var(--text-dim);
        }
        .btn-outline:hover {
            background: rgba(255,255,255,0.05);
            color: white;
        }
        .canvas-area {
            flex: 1;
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
            <p>Auditoria do Game Loop Global</p>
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
        const diagramsData = """ + str(diagrams) + """;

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
"""

for target_dir in [desktop_dir, docs_dir]:
    with open(os.path.join(target_dir, "Visualizador_Fluxogramas.html"), "w", encoding="utf-8") as f:
        f.write(html_content)

print("[OK] Visualizador_Fluxogramas.html atualizado!")

# 5. Atualizar o ZIP exclusivo
zip_fluxogramas = r"C:\Users\theho\OneDrive\Desktop\Fluxogramas_SfNL_V110.zip"
with zipfile.ZipFile(zip_fluxogramas, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for f in os.listdir(desktop_dir):
        full_f = os.path.join(desktop_dir, f)
        if os.path.isfile(full_f):
            zf.write(full_f, f)

print(f"[OK] ZIP exclusivo atualizado: {zip_fluxogramas} ({os.path.getsize(zip_fluxogramas)} bytes)")
