# MANUAL DE OPERAÇÃO · SFNL BATTLE SANDBOX V109
## Laboratório de Batalhas Táticas, Economia de Aions e Telemetria Estruturada

---

### 1. Visão Geral e Propósito

O **SfNL — Battle Sandbox V109** é o ambiente de testes e validação visual de combate tático de *Sangue de Fera, Nome de Lenda*. Ele foi concebido para expor, inspecionar e comprovar individualmente cada regra de negócio homologada na planilha normativa `Manual_Magia_Oficios_V109.xlsx` (SHA-256: `3d9118e7d52b03845f62dbae4870badbd6e9ff9e78bb9b9076f6f7bc5a0c54b7`), sem depender de assets artísticos pesados ou do Unity Editor instalado na máquina do usuário.

A arquitetura adota um desacoplamento estrito em 3 camadas:
1. **Camada 1 (Núcleo de Regras e Domínio):** `SfNL.Core.Rules`, `SfNL.Core.Atmosphere`, `SfNL.Core.Board`, `SfNL.Core.Data`, `SfNL.Core.Telemetry`. Executa todas as fórmulas canônicas (Eq. 53, 93, 101, 102, 105, 111, 117-122).
2. **Camada 2 (Aplicação e Orquestração):** `SfNL.Core.Application.BattleApplication`, `SimpleTestAi`, `PrioritySkillsManager`. Gerencia a máquina de estados, o relógio global (clockticks), a fila de turnos (CT) e comandos.
3. **Camada 3 (Apresentação Visual e Telemetria):**
   - **Unity MonoBehaviour:** `Assets/Scripts/UI/Sandbox/SfNL_BattleSandbox.cs` na cena `Assets/Scenes/SfNL_BattleSandbox.unity`.
   - **Standalone GUI Executable:** `Runner/SfNL_BattleSandbox_Runner.cs` compilado em `bin/SfNL_BattleSandbox_Runner.exe` para execução imediata em qualquer PC com Windows via `run_battle_sandbox.bat`.

---

### 2. Como Executar o Laboratório

#### Opção A: Execução Imediata no PC (Sem Unity Editor)
1. Dê um duplo-clique no arquivo `run_battle_sandbox.bat` na raiz do projeto (`fft_unity/run_battle_sandbox.bat`) ou no atalho criado em sua Área de Trabalho (`Desktop/run_battle_sandbox.bat`).
2. O script compilará automaticamente os binários caso não existam e iniciará a janela gráfica do **Battle Sandbox Runner** (1280x820).

#### Opção B: Execução no Unity Editor
1. Abra o projeto `fft_unity` no Unity Editor (versão 2021.3 LTS ou 2022.3 LTS recomendada).
2. Abra a cena `Assets/Scenes/SfNL_BattleSandbox.unity`.
3. Pressione o botão **Play**. A interface experimental OnGUI desenhará o tabuleiro tático e os painéis de telemetria diretamente na Game View.

---

### 3. Anatomia do Tabuleiro e Controles

O tabuleiro é exibido como uma grade xadrez tática de 12×12 células com coordenadas algébricas:
- **Colunas:** Letras `A` a `L` (0 a 11).
- **Linhas:** Números `1` a `12` (0 a 11).
- **Cores dos Terrenos (Superfícies):**
  - **Verde:** Grama ($G = 1.5$)
  - **Castanho:** Terra ($G = 1.0$)
  - **Cinza:** Pedra ($G = 0.6$)
  - **Azul:** Água / Rio ($G = 2.2$) — Custo de movimento 1 para Naga, 3 para demais raças.
  - **Metálico Claro:** Metal ($G = 0.0$) — Não contribui para a concentração de Aions.
  - **Marrom Claro:** Madeira ($G = 1.0$)
  - **Cinza Escuro:** Obstáculo intransponível.
- **Tokens das Unidades:**
  - **Círculo Azul:** Equipe 1 (Aliados: Darin [Soldado], Melissa [Maga], Kael [Soldado Feral]).
  - **Círculo Vermelho:** Equipe 2 (Inimigos: Gorgoroth [Soldado Oni], Sylvana [Arqueira], Sariha [Maga Naga]).
  - **Texto do Token:** Sigla canônica (ex: `C01`, `M01`, `K01`, `A01`, `N01`).
  - **Anel Dourado:** Indica a unidade que possui o turno ativo.
  - **Barras de Status:**
    - Barra Verde/Vermelha: HP atual / HP Máximo.
    - Barra Amarela: Carga de Turno (CT atual / 100).

#### Ações do Mouse:
- **Botão Esquerdo no Tabuleiro:** Seleciona a célula ou a unidade clicada. Atualiza instantaneamente a aba de inspeção e marca a célula com borda dourada.
- **Botão Direito no Tabuleiro:** Marca a célula ou unidade como alvo defensivo para a prévia de combate (marcada com borda salmão).

#### Teclas de Atalho:
- `[Espaço]`: Avança exatamente 1 Clocktick no relógio global.
- `[Enter]`: Avança o relógio global até o início do próximo turno apto.
- `[A]`: Alterna o modo **Auto-Play** (executa turnos automaticamente a cada 400ms).
- `[I]`: Executa 1 passo da IA autônoma para a unidade ativa.
- `[R]`: Reinicia o encontro com instâncias e telemetria limpas.
- `[M]`: Executa comando de Movimento para a célula selecionada.
- `[1]`: Executa Ataque Físico contra o alvo marcado.
- `[2]`: Executa conjuração de *Ignis Orbis!*.
- `[E]`: Finaliza o turno da unidade ativa (deduz 100 CT).

---

### 4. Painéis de Inspeção e Auditoria

#### Aba 1: Controle da Simulação e Prévia de Combate (Eq. 53)
- Apresenta os botões de controle de tempo e execução.
- Exibe o painel de **Prévia de Combate**, detalhando a projeção do ataque físico:
  - Orientação relativa do defensor (Frontal, Flanco, Costas).
  - Dano bruto projetado.
  - Chance de acerto base e camadas de evasão ativas (W-EV, C-EV, S-EV, A-EV).
  - Defesa física em pontos inteiros (-DEF) e mitigações percentuais (Natural, Armadura).
  - Dano líquido final projetado.

#### Aba 2: Inspeção & Atributos (Decomposição Canônica)
- Exibe a ficha completa da unidade selecionada.
- Permite abrir a decomposição individual de atributos (`AttributeBreakdown`):
  - **Decompor HP:** Base natal, crescimento por nível, multiplicador racial, bônus de pele e equipamentos.
  - **Decompor PA / MA:** Progressão por ofício, bônus racial e modificadores ativos.
  - **Decompor Speed:** Base, progressão, bônus racial e teto ordinário de 60.
  - **Decompor Defesa:** Pontos inteiros canônicos (Eq. 111).

#### Aba 3: Economia de Aions & Timeline (Eq. 117–121)
- Mostra o saldo em tempo real do **Banco Atmosférico de Aions ($B$)** e a **Concentração Natural ($N$)** calculada pela integral das superfícies do mapa.
- Tabela individual com Aions próprios ($A$), INL captado ($I$), compromisso virtual de conjurações ($P$) e saldo livre.
- **Timeline de Batalha:** Projeção determinística dos próximos 8 turnos com o clocktick previsto de chegada de cada combatente.

#### Aba 4: Telemetria & Eventos Estruturados
- Monitor em tempo real do fluxo de eventos gerados pelo `BattleTraceSink`.
- Exibe Sequence ID monotônico (`seq_id`), Clocktick, Tipo de Evento e Motivo/Desfecho.

---

### 5. Estrutura dos Arquivos de Telemetria (`BattleLogs/`)

Ao final de cada batalha (ou ao clicar em "Abrir Pasta de Logs"), o motor gera um pacote de telemetria completo dentro de `BattleLogs/<EncounterId>/`:

1. `events.jsonl`: Linha a linha com todos os envelopes JSON canônicos dos eventos.
2. `battle.log.txt`: Registro legível em texto puro de toda a narrativa do combate.
3. `formula_trace.csv`: Todas as equações normativas avaliadas (Eq. 53, Eq. 117, Eq. 118, etc.).
4. `modifier_trace.csv`: Trilha de modificadores, passivas e condições de status.
5. `method_calls.csv`: Registro de métodos críticos e parâmetros de chamada.
6. `rng_trace.csv`: Todas as rolagens pseudo-aleatórias (sementes, dados, limiares e desfechos).
7. `state_deltas.csv`: Todas as modificações em barras vitais (HP, MP, Aions, CT).
8. `clockticks.csv`: Histórico do relógio global por tick.
9. `unit_clockticks.csv`: Snapshot de Speed, CT e status de cada unidade por tick.
10. `aions_ledger.csv`: Livro-razão contábil com cada débito, crédito e devolução de Aions/INL.
11. `commands.jsonl`: Registro cronológico de inputs emitidos por jogadores ou IA.
12. `manifest.json`: Metadados do encontro e hashes SHA-256 de cada arquivo gerado.
13. `audit_summary.json` e `audit_summary.md`: Parecer emitido pelo `BattleTraceVerifier` validando que a trilha possui 0 violações normativas e 100% de integridade matemática.
