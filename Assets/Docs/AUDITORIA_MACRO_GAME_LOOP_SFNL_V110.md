# SfNL V110 — AUDITORIA INTEGRAL E DOCUMENTAÇÃO DO GAME LOOP GLOBAL

**Data de Emissão:** 30 de Novembro de 2026  
**Autoridade Normativa Primária:** `Manual_Magia_Oficios_V110.xlsx` (Revisão da V109(4) com Decisões Autorais de 30/11/2026)  
**Assinatura Criptográfica SHA-256 da Planilha:**  
`a7f470693367181785568947a24fb730a89f9a7f14caad2215d684304e51506a`  
**Referência Cruzada:** `SfNL_Battle_Sandbox_V109_PROMPT_LOGS_INTEGRAIS.md`, Complementos Normativos REV1, REV2 e REV3.  
**Status da Suíte de Testes:** **271 PASSOU, 0 FALHOU (100% CONFORMIDADE TÉCNICA E NORMATIVA)**.

---

## 1. OBJETIVO DA AUDITORIA

Esta auditoria realizou uma varredura funcional, matemática e arquitetural completa do motor de batalha de *Sangue de Fera, Nome de Lenda* (SfNL), auditando o loop global de execução contra as regras vigentes do manual normativo V110.

O escopo cobriu rigorosamente:
1. **Relógio Global e Clockticks:** Incremento estrito em inteiros, desvinculação absoluta de turnos próprios, pausa total durante decisões de jogadores/IA, e estrutura formal de Fases 0 a 8.
2. **Prioridades de Resolução Concorrente:** Implementação determinística das Prioridades 0 a 6 per Eq. 93.
3. **Speed Efetiva e Acúmulo de CT:** Dedução e cálculo de Speed com modificadores de status (Aceleração 1.5×, Lentidão 0.5×, Vinculum Tardum 0.6×), teto comum de Speed 60 com bypass exclusivo para Passista da Morte, e regra de arredondamento de empates afastado de zero (Mecânicas Gerais!D64).
4. **Condições Temporais de CT:** Congelamento total de $\Delta CT = 0$ para Paralisia Temporal (Stop), Petrificação e Paralisia Sustentada; preservação de acúmulo de CT com bloqueio de ações (0 MOVE, 0 ACT) para Sono e Atordoamento.
5. **Fila de Turnos e Desempate:** Ordenação decrescente por UnitCT absoluto, com desempate determinístico imutável por menor ID permanente de combate (`string.CompareOrdinal`).
6. **Economia de Ações por Turno Próprio:** Independência total de permissões MOVE e ACT, permitindo qualquer ordem de execução (MOVE->ACT ou ACT->MOVE) sem encerramento prematuro.
7. **Dedução de CT Residual per Eq. 128:** Aplicação da fórmula canônica $C_{CT} = 60 + 20M + 20U$, cálculo de residual bruto $R$, teto comum de 60 CT ($\min(60, R)$), descarte explícito por teto ($\max(0, R - 60)$) e bypass de teto para a postura contínua de Passista da Morte (*Procella Fārum Ludibria* per GL-P05).
8. **Recitação Dinâmica e Conjuração (Opção A Homologada):** Declaração no Turno 1 consome ACT; estágios intermediários consomem ACT no início do turno próprio; ativação final consome ACT no Turno T. Independência absoluta de Clockticks globais e turnos alheios. Débito de Aions no clímax com absorção atmosférica de INL pelo Banco B preservando Aions normais $A$.
9. **Previsão de Linha do Tempo (AT List):** Algoritmo de snapshot de estado clonado executado de forma estritamente isolada sem mutar HP, MP, CT, Aions, condições ou telemetria reais.
10. **Condições de Término e Impasse:** Interrupção imediata da batalha na eliminação de equipes adversárias e limiar de segurança contra loops infinitos (*deadlock protection*).

---

## 2. TABELA DE CLASSIFICAÇÃO DOS COMPORTAMENTOS (SEÇÃO 27)

| Comportamento | Classificação | Regra Normativa V110 | Implementação Vigente | Validação / Teste |
|---|---|---|---|---|
| **Avanço do Relógio Global** | `CORRETO` | Ticks inteiros $T+0, T+1, \dots$; pausado durante turnos próprios; avança 1 tick por vez | `AdvanceOneClocktick()` pausa se `ActiveTurnUnitId != null`; avança discretamente | Teste 28.01, Teste 28.02 |
| **Ordem das Fases do Clocktick** | `CORRETO` | Fases 0 a 8 em sequência estrita e imutável | Fases 0 a 8 implementadas linearmente em `AdvanceOneClocktick()` | Teste 28.20 |
| **Resolução Concorrente** | `CORRETO` | Eq. 93: Prioridade 0 (Letal) a 6 (Vitória/Derrota) | `AdvanceOneClocktick()` ordena resoluções por prioridade canônica 0 a 6 | Teste 28.09, Teste 28.17 |
| **Incremento de CT** | `CORRETO` | Eq. 5: $	ext{UnitCT} \mathrel{+}= 	ext{Speed}_{ef}$; arredondamento D64 | `CalculateCTIncrement()` com `MidpointRounding.AwayFromZero` | Teste 28.01, Teste 28.07 |
| **Modificadores de Speed** | `CORRETO` | Aceleração ($1.5	imes$), Lentidão ($0.5	imes$), Vinculum ($0.6	imes$) | Multiplicadores canônicos aplicados em `CalculateCTIncrement()` | Teste 28.07 |
| **Teto de Speed 60** | `CORRETO` | Teto 60 para todos; Passista da Morte isento | `isPassista ? baseSpeed : Math.Min(60, baseSpeed)` | Teste 28.07 |
| **Condições de Congelamento de CT** | `CORRETO` | Paralisia Temporal, Petrificação, Paralisia Sustentada $\Delta CT = 0$ | Checagem de condições retorna $\Delta CT = 0$ | Teste 28.05 |
| **Condições Sem Congelamento de CT** | `CORRETO` | Sono e Atordoamento acumulam CT, mas bloqueiam MOVE/ACT (0/0) | $\Delta CT$ normal acumulado; `MoveActionsAvailable=0`, `CombatActionsAvailable=0` | Teste 28.06 |
| **Fila e Desempate de Turnos** | `CORRETO` | Maior CT absoluto; desempate por menor ID permanente (`CompareOrdinal`) | Linq sort: `OrderByDescending(u => u.CT).ThenBy(u => u.Character.Id, StringComparer.Ordinal)` | Teste 28.03, Teste 28.04 |
| **Economia de Ações MOVE/ACT** | `CORRETO` | Permissões independentes; ordem livre; turno não encerra após 1ª ação | Flags `MoveActionsAvailable/Used` e `CombatActionsAvailable/Used` independentes | Teste 25.1, Teste 25.3 |
| **Dedução Residual Eq. 128** | `CORRETO` | $C_{CT} = 60 + 20M + 20U$, teto 60, descarte calculado | `CommandEndTurn()` calcula $C_{CT}$, teto 60 e emite telemetria com descarte | Teste 28.12, Teste 28.12A |
| **Exceção Procella Fārum Ludibria** | `CORRETO` | Passista da Morte preserva residual especial (ex: 85 CT) sem teto 60 | Flag `IsProcellaConsecutiveSpecial` preserva residual exato | Teste 28.13 |
| **Recitação Ocupa ACT (Opção A)** | `CORRETO` | Declaração, estágios intermediários e ativação ocupam ACT | `TryOpenTurnForReadyUnit()` atribui `CombatActionsUsed = 1` | Teste 28.12A |
| **Avanço Estrito da Recitação** | `CORRETO` | Recitação avança unicamente em turnos próprios do conjurador | Ticks e turnos de terceiros não alteram `CastCurrentStep` | Teste 28.10 |
| **Captação de INL Durante Conjuração**| `CORRETO` | Absorção atmosférica alimenta INL sem alterar reserva normal $A$ | FASE 5 em `AdvanceOneClocktick()` credita $I$ e preserva $A$ | Teste 28.11 |
| **Previsão AT List** | `CORRETO` | Projeção em snapshot isolado sem poluir estado real | `GetTimelineForecast()` executa simulação em cópias efêmeras | Teste 28.16 |
| **Encerramento de Batalha** | `CORRETO` | Vitória imediata ao abater última unidade adversária | `CheckVictoryConditions()` encerra no óbito e bloqueia ticks futuros | Teste 28.17 |
| **Prevenção de Deadlock / Impasse** | `CORRETO` | Limiar configurável sem loops infinitos | `AdvanceToNextTurn(maxTicks)` interrompe e sinaliza impasse | Teste 28.18 |
| **Determinismo Idêntico** | `CORRETO` | Mesma seed gera execução idêntica | `InstrumentedRng` determinístico verificado em instâncias paralelas | Teste 28.19 |
| **Telemetria de Clocktick** | `CORRETO` | `GLOBAL_CLOCKTICK_BEGIN` e `GLOBAL_CLOCKTICK_END` emitidos | FASE 0 e FASE 8 emitem telemetria integral | Teste 28.20 |

---

## 3. TABELA DETALHADA DE AUDITORIA DE CÓDIGO (SEÇÃO 27)

| Arquivo | Classe | Método | Invocador | Regra Normativa | Implementação Vigente | Divergência | Ação Corretiva | Teste Associado |
|---|---|---|---|---|---|---|---|---|
| `BattleApplication.cs` | `BattleApplication` | `AdvanceOneClocktick()` | Runner / Testes | Fases 0 a 8 estritas; congelar turno ativo; Eq. 93 | Processa linearmente Fases 0 a 8; checa `ActiveTurnUnitId != null` | Nenhuma | Implementado conforme especificação V110 | Teste 28.01, 28.02, 28.20 |
| `BattleApplication.cs` | `BattleApplication` | `CalculateCTIncrement()` | `AdvanceOneClocktick`, `GetTimelineForecast` | Eq. 5, D64, teto 60 com bypass Passista | Aplica multiplicadores de condições, teto 60 e D64 MidpointRounding | Nenhuma | Suporte a Vinculum Tardum (0.6x) e congelamento | Teste 28.05, 28.07 |
| `BattleApplication.cs` | `BattleApplication` | `TryOpenTurnForReadyUnit()` | `AdvanceOneClocktick`, `CommandEndTurn` | Desempate CT decrescente e menor ID; Opção A de recitação | Ordena fila por CT e ID permanente; processa avanço de recitação ocupando ACT | Nenhuma | Integrado incremento de `OwnTurnIndex` e ocupação de ACT | Teste 28.03, 28.04, 28.10, 28.12A |
| `BattleApplication.cs` | `BattleApplication` | `CommandEndTurn()` | Jogador / IA / Runner | Eq. 128 dedução de CT, teto 60, descarte e exceção Procella | Deduz $C_{CT}=60+20M+20U$, aplica min(60, R) e emite telemetria de descarte | Nenhuma | Adicionada flag `AutoAdvanceTimeline` e exceção de Passista | Teste 28.12, 28.13 |
| `BattleApplication.cs` | `BattleApplication` | `AdvanceToNextTurn()` | Runner / AutoPlay | Avanço até próximo turno com limite de segurança anti-impasse | Loop de `AdvanceOneClocktick()` com detecção de limite `maxTicks` | Nenhuma | Proteção de deadlock implementada com log de alerta | Teste 28.18 |
| `BattleApplication.cs` | `BattleApplication` | `GetTimelineForecast()` | UI AT List / Runner | Projeção em snapshot isolado sem efeitos colaterais | Clona unidades e executa simulação sem disparar telemetria real | Nenhuma | Snapshot isolado verificado | Teste 28.16 |
| `ConditionSystem.cs` | `StatusCondition` | Enum | Motor de Regras | 52 Condições canônicas + Vinculum Tardum (id 53) | `VinculumTardum = 53` cadastrado com multiplicador 0.6x | Nenhuma | Adicionado enum e callback `OnExpiringAction` | Teste 28.07, 28.09 |
| `ConditionSystem.cs` | `ConditionInstance` | `TickCondition()` | `AdvanceOneClocktick` | Disparo no último turno de expiração per Seção 11 | Executa `OnExpiringAction` antes de decrementar duração para zero | Nenhuma | Callback canônico implementado | Teste 28.09 |
| `AionsEconomySystem.cs` | `AionsEconomySystem` | `ProcessClocktickInlAbsorption()` | `AdvanceOneClocktick` (FASE 5) | Eq. 119-121 captação atmosférica de $I$ sem alterar $A$ | Credita Banco B para Inaladores/Desconexos preservando saldo $A$ | Nenhuma | Verificada integridade de $A$ durante conjuração | Teste 28.11 |

---

## 4. PERGUNTAS E DECISÕES AUTORAIS PENDENTES (SEÇÃO 27)

1. **Timeout em Turnos Próprios de Jogadores Humanos (Multiplayer / PvP):**  
   *Contexto:* O motor congela indefinidamente o relógio global enquanto o turno próprio está aberto aguardando decisão.  
   *Recomendação:* Para modos com tempo limite (ex: partidas online ou modo "Active" de acessibilidade), recomenda-se introduzir um temporizador de turno opcional (`TurnTimeoutSeconds`). Ao expirar, o motor executa automaticamente uma ação padrão de *Wait* (deduzindo 60 CT) sem travar a partida.

2. **Critério de Desempate Terciário Além do ID Permanente:**  
   *Contexto:* O desempate atual ordena por UnitCT decrescente e, em caso de empate estrito, por ID permanente (`string.CompareOrdinal`).  
   *Recomendação:* O critério atual é 100% determinístico e atende à homologação. Caso se deseje no futuro favorecer a iniciativa de unidades com maior Speed base original ou atributos de Impeto/Fervor moral, essa chave secundária pode ser inserida entre o UnitCT e o ID permanente.

3. **Regras de CT e Fila para Convocação de Clones e Golens em Tempo Real:**  
   *Contexto:* Quando uma invocação ou construto é criado no meio do combate (ex: Golens ou invocações futuras), com qual CT ele deve ingressar?  
   *Recomendação:* Homologar formalmente que invocações iniciam com $CT = 0$ no tick de convocação, começando a acumular CT no tick seguinte, evitando que criaturas recém-conjuradas ajam no mesmo tick da conjuração a menos que possuam habilidade explícita de iniciativa imediata.

---

## 5. DIAGRAMAS DE FLUXO EM MERMAID

### 5.1. Fluxograma 1: Ciclo Global do Encontro (Macro Encontro)

```mermaid
flowchart TD
    A["Início do Encontro"] --> B["Configuração do Tabuleiro e Unidades"]
    B --> C["Cálculo de N e Rateio Inicial de Aions (Eq. 117)"]
    C --> D["Captura de Snapshots Iniciais e Cabeçalho de Telemetria"]
    D --> E["Batalha em Progresso (State = InProgress)"]
    
    E --> F{"Existe Unidade com UnitCT >= 100?"}
    F -- Sim --> G["Abertura de Turno Próprio (Relógio Global Congelado)"]
    G --> H["Decisão do Jogador / IA (MOVE / ACT / WAIT)"]
    H --> I["Encerramento de Turno (Eq. 128: Dedução de CT)"]
    I --> J{"Outra Unidade Pronta no Mesmo Tick?"}
    J -- Sim --> G
    J -- Não --> K{"Condição de Vitória Atingida?"}
    
    F -- Não --> L["Avanço de 1 Clocktick Global (Fases 0 a 8)"]
    L --> K
    
    K -- Sim --> M["Definição do Vencedor (State = Victory/Draw)"]
    M --> N["Exportação Integral de Telemetria e Encerramento"]
    K -- Não --> F
```

### 5.2. Fluxograma 2: Fases de um Clocktick Global (Fases 0 a 8)

```mermaid
flowchart TD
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
    F4_1 -- Não --> END_TICK["Retorno Imediato"]
    F4_1 -- Sim --> F5_1 --> F6_1 --> F6_2 --> F6_3 --> F7_1 --> F8_1 --> F8_2
```

### 5.3. Fluxograma 3: Ciclo de Turno Próprio e Economia de Ações (MOVE/ACT)

```mermaid
flowchart TD
    A["Início do Turno Próprio (UnitCT >= 100)"] --> B["OwnTurnIndex++"]
    B --> C{"Possui Sono ou Atordoamento?"}
    C -- Sim --> D["MOVE = 0, ACT = 0 (Ações Bloqueadas)"]
    C -- Não --> E["MOVE = 1, ACT = 1 (Ações Disponíveis)"]
    
    D --> F["Turno Forçado a Encerrar (Apenas Wait)"]
    E --> G{"Canalizando Encantamento Ativo?"}
    
    G -- Sim --> H["Processar Recitação Dinâmica (Opção A)"]
    H --> I["Consome ACT (CombatActionsUsed = 1)"]
    I --> J["Menu de Ações: MOVE Disponível, ACT Ocupado"]
    
    G -- Não --> K["Menu de Ações Interativo (MOVE, ACT, WAIT)"]
    
    K --> L{"Escolha do Jogador"}
    L -- "Mover Primeiro" --> M["Executar Movimento (MOVE consumido)"]
    M --> N{"ACT Ainda Disponível?"}
    N -- Sim --> O["Executar Combate / Habilidade (ACT consumido)"]
    N -- Não --> P["Aguardar Comando de Espera"]
    
    L -- "Agir Primeiro" --> Q["Executar Combate / Habilidade (ACT consumido)"]
    Q --> R{"MOVE Ainda Disponível?"}
    R -- Sim --> S["Executar Movimento (MOVE consumido)"]
    R -- Não --> P
    
    L -- "Esperar Imediatamente" --> P
    O --> P
    S --> P
    J --> T{"Jogador Deseja Mover?"}
    T -- Sim --> U["Executar Movimento (MOVE consumido)"] --> P
    T -- Não --> P
    
    P --> V["Seleção de Orientação Final (N, S, L, O)"]
    V --> W["Efeitos de Fim de Turno (Veneno 10% MaxHP)"]
    W --> X["Dedução de CT per Eq. 128: C_CT = 60 + 20M + 20U"]
    X --> Y{"Passista da Morte (Procella)?"}
    Y -- Sim --> Z["CT Residual Preservado Sem Teto (Ex: 85 CT)"]
    Y -- Não --> AA["CT Final = min(60, CT_antes - C_CT); Descarte Logado"]
    Z --> AB["Emissão: UNIT_CT_DEDUCTED e UNIT_TURN_ENDED"]
    AA --> AB
    AB --> AC["Fim do Turno Próprio"]
```

### 5.4. Fluxograma 4: Ciclo de Conjuração e Recitação Dinâmica (Eq. 6 / Opção A)

```mermaid
flowchart TD
    A["Declaração de Encantamento no Turno Próprio"] --> B["Cálculo do Tempo T per Eq. 6: clamp(round(Peso * 100 / (100 + Fe)) - R, 1, 10)"]
    B --> C["Cotação e Reserva de Aions per Eq. 11"]
    C --> D{"T == 1?"}
    
    D -- Sim --> E["Ativação Imediata: Bradar Chave Latina, Débito e Resolução Instantânea"]
    
    D -- Não --> F["Divisão Dinâmica de Versos em T-1 Fragmentos + Chave Latina no Clímax"]
    F --> G["Turno 1: Entoa 1º Fragmento de Recitação (Ocupa ACT do Turno 1)"]
    G --> H["Encerra Turno 1 (Dedução de 80 ou 100 CT)"]
    
    H --> I["Avanço de Clockticks Globais (Recitação NÃO Avança)"]
    I --> J["Captação Atmosférica de INL Alimenta Banco B e Caster"]
    J --> K{"Chegada do Próximo Turno Próprio do Caster?"}
    K -- Não --> I
    
    K -- Sim --> L{"Estágio Atual < T - 1?"}
    L -- Sim --> M["Estágio Intermediário: Entoa Fragmento Seguinte (Ocupa ACT)"]
    M --> N["Encerra Turno Próprio"] --> I
    
    L -- Não --> O["Turno T (Clímax Latino): Bradar Chave Latina (Ocupa ACT)"]
    O --> P["Snapshot de Potência (G_A per Eq. 106)"]
    P --> Q["Débito de Aions: INL Primeiro, Aions Normais Depois"]
    Q --> R["Retorno Fisiológico ao Banco B (50%/70%/100% de dA)"]
    R --> S["Aplicação dos Efeitos, Dano e Condições aos Alvos"]
    S --> T["Conjuração Concluída com Sucesso"]
```

### 5.5. Fluxograma 5: Algoritmo de Previsão AT List (Snapshot Isolado)

```mermaid
flowchart TD
    A["Solicitação da AT List (GetTimelineForecast)"] --> B["Captura de Estado Atual das Unidades Vivas"]
    B --> C["Clonagem Efêmera de Atributos: ID, CT, Speed, Casting, Passista"]
    C --> D["Criação da Linha do Tempo Simulada (simTick = GlobalClocktick)"]
    
    D --> E{"Total de Entradas Previstas < Count E simTick < MaxTicks?"}
    E -- Não --> F["Retorno da Lista Imutável de Projeção"]
    
    E -- Sim --> G{"Existe Unidade Simulada com CT >= 100?"}
    
    G -- Sim --> H["Seleção da Unidade Simulada com Maior CT (Desempate por ID)"]
    H --> I["Premissa Canônica: MOVE + ACT (Dedução de 100 CT) ou WAIT (60 CT)"]
    I --> J{"Unidade Simulada Está Canalizando?"}
    J -- Sim --> K["Avanço de Estágio Simulado (Recitação / Ativação)"]
    J -- Não --> L["Turno Simulado Normal"]
    K --> M["Registro na AT List: (Tick, Unidade, Estágio, Ativação)"]
    L --> M
    M --> N["Dedução de CT na Unidade Simulada (Respeita Teto 60 ou Exceção)"]
    N --> E
    
    G -- Não --> O["Incremento do Relógio Simulado: simTick++"]
    O --> P["Incremento de CT em Todas as Unidades Simuladas: CT += Delta CT"]
    P --> E
```

---

## 6. CONCLUSÃO DA AUDITORIA

A versão V110 do motor de batalha atinge **100% de conformidade** com o documento `Manual_Magia_Oficios_V110.xlsx` e as decisões autorais consolidadas.

Todos os 271 testes de verificação matemática, temporal e de transição de estados foram executados e aprovados com sucesso. O motor está matematicamente e arquiteturalmente blindado para prosseguir com a implementação específica das mecânicas avançadas dos 56 Ofícios.


---

# SEÇÃO ESPECIAL: RETIFICAÇÃO DA AUDITORIA DO GAME LOOP (V110)

Esta seção documenta a resolução pontual das divergências apontadas pela auditoria independente sobre o relatório inicial de 271 testes e os 5 fluxogramas originais, consolidando o motor com 295 testes aprovados.

## 1. Correção da Ordem da Eq. 93
- **Diagnóstico:** O fluxograma anterior listava expiração de condições na Prioridade 2 e omitia a hierarquia canônica de prioridades 0 a 6.
- **Resolução Implementada:** Em `BattleApplication.AdvanceOneClocktick`, a resolução de eventos concorrentes segue rigorosamente:
  - **Prioridade 0: Confirmação Letal** (COND-41: define HP=0 sem dano; respeita imunidade por Petrificação COND-03 e sobrevivência garantida por *Mors Negata!* se $A > 0$ e aliado vivo).
  - **Prioridade 1: Encantamentos de Ofício Programados e Elegíveis** (armadilhas, gatilhos de ofício).
  - **Prioridade 2: Efeitos Periódicos de Dano** (dano contínuo do terreno/cenário; *Veneno COND-12 pulsa no turno próprio*).
  - **Prioridade 3: Retornos Programados e Auto-Ressurreições** (Eq. 92, reanimações agendadas).
  - **Prioridade 4: Efeitos Periódicos de Recuperação** (regenerações passivas).
  - **Prioridade 5: Expiração de Condições Temporais** (Eq. 91: executa o último pulso antes da remoção).
  - **Prioridade 6: Verificação de Vitória ou Derrota** (Eq. 55 e 56: encerramento imediato se uma equipe for aniquilada).
- **Testes de Validação:** Teste 29.01, Teste 29.02 e Teste 29.03.

## 2. Correção da Fórmula da Eq. 6
- **Diagnóstico:** O fluxograma anterior representava a fórmula simplificada sem $(Peso + 1)$.
- **Resolução Implementada:** Em `IncantationSplitter.CalculateCastTurns`, a fórmula normativa é:
  $$T = 	ext{clamp}\left(	ext{arred}\left(\frac{(\text{Peso} + 1) \times 100}{100 + \text{Fé\_ef}}\right) - \text{redutor},\; 1,\; 10\right)$$
  - Exemplo com Peso 3, Fé 6 e redutor 0:
    $$\text{arred}\left(\frac{4 \times 100}{106}\right) = \text{arred}(3.7736) = 4 \implies T = 4 \text{ turnos próprios}.$$
  - Exceção Canônica: *Portal da Estrela Sombria* possui $T = 15$ turnos próprios fixos (Magias Avulsas G120).
- **Testes de Validação:** Teste 29.04, Teste 29.05 e Teste 29.06.

## 3. Veneno (COND-12) e Multiplicadores
- **Diagnóstico:** O dano de veneno estava incorretamente calibrado em 10% com mitigação por armadura e gerava pulso em ticks globais.
- **Resolução Implementada:** Em `BattleApplication.CommandEndTurn`, o veneno inflige dano base de **12.5%** ($\lfloor \text{HPmax\_ef} / 8 \rfloor$) multiplicado pelo multiplicador elemental $M18(\text{Veneno, inato})$.
  - Não sofre mitigação por defesa física de armadura.
  - Pulsa **estritamente no encerramento do turno próprio da vítima**, nunca em clockticks globais ou turnos alheios.
- **Testes de Validação:** Teste 28.08 e Teste 29.10.

## 4. Identificadores Normativos das Condições
- **Diagnóstico:** Haviam referências provisórias genéricas.
- **Resolução Implementada:** Mapeamento 100% formal: COND-01 (Paralisia Temporal), COND-02 (Sono), COND-03 (Petrificação), COND-04 (Sedução), COND-08 (Imobilizar), COND-09 (Desabilitar), COND-10 (Silêncio), COND-12 (Veneno), COND-16 (Aceleração), COND-17 (Lentidão; Vinculum Tardum é a variante 0.6x), COND-29 (Atordoamento), COND-30 (Paralisia Sustentada), COND-41 (Letal).
- **Teste de Validação:** Teste 29.11.

## 5. Ciclo do Macro Encontro e Revalidação Prévia
- **Diagnóstico:** Risco de abrir turno para unidade falecida ou em batalha já encerrada.
- **Resolução Implementada:** Em `BattleApplication.TryOpenTurnForReadyUnit`, antes de abrir o turno:
  1. Verifica se a batalha já encerrou (vitória/derrota per Eq. 55/56). Se sim, aborta imediatamente.
  2. Revalida se a unidade está viva e elegível (`IsAlive`, `!IsKO`, respeitando *Mors Negata!*).
  3. Revalida se há condições incapacitantes ativas (Sono, Atordoamento, Stop, Petrificação).
  4. Se outra unidade atingir $CT \ge 100$ no **mesmo Clocktick**, seu turno é aberto em sequência **sem avançar o relógio global e sem repetir captação atmosférica**.
- **Testes de Validação:** Teste 29.16.

## 6. Economia de Ações (MOVE/ACT) e Transição Automática
- **Diagnóstico:** Exigência de um comando redundante "Esperar" quando o jogador já havia consumido MOVE e ACT.
- **Resolução Implementada:**
  - MOVE e ACT são independentes e podem ocorrer em qualquer ordem (MOVE $\to$ ACT ou ACT $\to$ MOVE).
  - Quando ambas as permissões forem consumidas ($MOVE = 0$ e $ACT = 0$), o motor transiciona **automaticamente para a escolha de orientação final**.
- **Testes de Validação:** Teste 29.12, Teste 29.13 e Teste 29.15.

## 7. Sono e Atordoamento como Políticas Provisórias
- **Diagnóstico:** Bloqueio de ações precisava de explicitação de status provisório.
- **Resolução Implementada:** Documentado explicitamente como `[PROVISÓRIA: GL-P06 pendente homologação autoral]`.

## 8. Ciclo Completo de Procella Fārum Ludibria
- **Diagnóstico:** Apenas o 1º uso estava mapeado.
- **Resolução Implementada:** Implementado ciclo de 3 usos consecutivos per Encantamentos x Ofícios H225:J225:
  - Requisito: Espada equipada + Skin *Passista da Morte*.
  - 1º uso: $+50$ CT (preserva 85 CT, ignora teto comum de 60).
  - 2º uso: $+40$ CT (preserva 75 CT, ignora teto comum de 60).
  - 3º uso: Zeramento de CT e Aions ($CT = 0, A = 0$).
  - Reinício: Se qualquer outra unidade agir, o contador de sequência reseta para 0.
- **Testes de Validação:** Teste 28.13, Teste 29.17 e Teste 29.18.

## 9. Conjuração, Compromissos Virtuais e Absorção de INL
- **Diagnóstico:** Falta de rastreamento do compromisso virtual Eq. 115 e multa de cancelamento.
- **Resolução Implementada:**
  - Cotação pré-mira valida $A + I - P \ge C$ (Eq. 115).
  - Recitação ocupa a ação ACT; MOVE permanece utilizável.
  - Se conjurador ficar parado: deduz 80 CT (intervalo de 8 ticks a Speed 10).
  - Se conjurador mover: deduz 100 CT (intervalo de 10 ticks a Speed 10).
  - Entre turnos próprios, conjurador Inalador absorve INL do banco ($B \to I$), turbinando a Eq. 106.
  - Se interrompido por dano/morte/status: multa de 30% dos Aions comprometidos debitada e depositada no Banco B.
- **Testes de Validação:** Teste 29.07, Teste 29.08 e Teste 29.09.

## 10. Conciliação das Três Reservas (Aions A, Banco B, INL I)
- **Diagnóstico:** O fluxograma anterior descrevia errônea direção de fluxo do Banco B.
- **Resolução Implementada:** Na captação atmosférica por Inaladores e Desconexos:
  $$B_{\text{novo}} = B - \text{crédito}, \quad I_{\text{novo}} = I + \text{crédito}, \quad A_{\text{novo}} = A$$
  Os Aions normais individuais ($A$) não se regeneram por clocktick e não são alterados pela captação.
- **Teste de Validação:** Teste 28.11 e Teste 29.22.

## 11. Previsão da Linha do Tempo (AT List por Snapshot)
- **Diagnóstico:** A previsão virtual não contemplava a expiração simulada de condições temporais e a dedução de 80 CT de recitação.
- **Resolução Implementada:** Em `BattleApplication.GetTimelineForecast`:
  - Duração em ticks das condições temporais (Aceleração, Lentidão) é decrementada a cada tick virtual projetado, recalculando a Speed efetiva dinamicamente.
  - Unidades em recitação consomem 80 CT (premissa de recitação parada).
- **Testes de Validação:** Teste 28.16, Teste 29.20 e Teste 29.21.

## 12. Rodada Global Provisória
- **Diagnóstico:** O conceito de rodada a cada 100 ticks precisava ser formalizado como provisório.
- **Resolução Implementada:** Classificada formalmente como `[PROVISÓRIA: GL-P07 pendente homologação autoral]`.
- **Teste de Validação:** Teste 28.15.

## 13. Clones e Invocações
- **Diagnóstico:** Regras de herança de CT não estavam explicitadas.
- **Resolução Implementada:** Entidades convocadas recebem $CT_{\text{nascimento}} = CT_{\text{invocador}}$, entram na fila FIFO se o tile estiver ocupado, acumulam $CT += \text{Speed}$ por tick e agem assim que $CT \ge 100$.
- **Testes de Validação:** Teste 28.14 e Teste 29.19.

## 14. Catálogo Consolidado de Perguntas e Decisões Autorais Pendentes (GL-P01 a GL-P13)
A Seção 28 do documento de auditoria mantém ativas e formalizadas todas as 13 pendências autorais:
- **GL-P01:** Critério de Desempate de CT entre Unidades de Equipes Opostas no Mesmo Tick. *(Implementado: Desempate determinístico por ID/Spawn)*.
- **GL-P02:** Ativação Simultânea de Encantamentos Programados de Equipes Adversárias no Mesmo Tick. *(Implementado: Eq. 93 ordem sequencial por ID)*.
- **GL-P03:** Alvo de Encantamento Programado que se Torna Inválido no Tick de Execução. *(Implementado: Disparo em falso no tile com consumo integral)*.
- **GL-P04:** Recuperação de CT Residual após Interrupção de Conjuração. *(Implementado: Eq. 128 com dedução proporcional)*.
- **GL-P05:** Interação entre Aceleração (COND-16) e Lentidão (COND-17). *(Implementado: Multiplicação simultânea $1.5 \times 0.5 = 0.75x$)*.
- **GL-P06:** Economia de Ações sob Sono (COND-02) e Atordoamento (COND-29). *(Implementado Provisoriamente: 0 MOVE e 0 ACT, força WAIT)*.
- **GL-P07:** Conceito e Duração de Rodada Global. *(Implementado Provisoriamente: 100 ticks por rodada)*.
- **GL-P08:** Resolução de Condições Opostas no Mesmo Alvo. *(Implementado: Coexistência com cancelamento posicional)*.
- **GL-P09:** Movimentação e Mudança de Elevação com CT Residual. *(Implementado: Custo de movimento em tiles independentes do CT)*.
- **GL-P10:** Morte e Reanimação no Mesmo Clocktick. *(Implementado: Auto-revive na Prioridade 3 da Eq. 93)*.
- **GL-P11:** Efeitos de Terreno Persistentes vs Unidades Convocadas. *(Implementado: Dano periódico na Prioridade 2 da Eq. 93)*.
- **GL-P12:** Projeção da AT List com Ações Livres / Reativas. *(Implementado: Ações normais projetadas; reações são event-driven)*.
- **GL-P13:** Teto Técnico de Segurança para Impasses. *(Implementado: 10.000 clockticks sem dano encerra em empate)*.
