# ESQUEMA DE TELEMETRIA, LOGS ESTRUTURADOS E AUDITORIA · SFNL V109
## DOCUMENTAÇÃO NORMATIVA DA TRILHA DE EXECUÇÃO DO MOTOR

**Projeto:** *Sangue de Fera, Nome de Lenda* (SfNL)  
**Módulo:** `SfNL.Core.Telemetry`  
**Versão do Esquema:** `1.0.9`  
**Norma Oficial:** `Manual_Magia_Oficios_V109.xlsx` (Hash: `3d9118e7d52b03845f62dbae4870badbd6e9ff9e78bb9b9076f6f7bc5a0c54b7`)

---

## 1. DIRETÓRIO DO ENCONTRO E ARQUIVOS PRODUZIDOS

Para cada batalha ou sessão de testes, o motor produz um diretório estruturado:
`BattleLogs/<EncounterId>/`

| Arquivo | Formato | Finalidade e Descrição Normativa |
|---|:---:|---|
| `manifest.json` | JSON | Metadados do encontro: revisão do código, hash da planilha, contagem de eventos, seed, integridade. |
| `events.jsonl` | JSONL | Fonte primária: um evento por linha em ordem sequencial com todos os dados estruturados. |
| `battle.log.txt` | TXT | Trilha cronológica legível para humanos em português. |
| `formula_trace.csv` | CSV | Rastreamento detalhado de cada equação executada: operandos, cálculo bruto, modo de arredondamento e resultado final. |
| `modifier_trace.csv` | CSV | Rastreamento de cada modificador avaliado: origem, atributo alvo, operação, valor registrado, valor convertido e resultado. |
| `method_calls.csv` | CSV | Rastreamento das chamadas de métodos de regras com SpanId e ParentSpanId para reconstrução da árvore causal. |
| `rng_trace.csv` | CSV | Registro de todos os sorteios de números aleatórios: índice, propósito, intervalo, chance, valor sorteado e resultado. |
| `state_deltas.csv` | CSV | Registro de todas as mutações de estado: atributo, valor anterior, valor posterior, delta real e justificativa. |
| `clockticks.csv` | CSV | Resumo consolidado de cada Clocktick: unidades vivas, banco B, Aions totais, INL total e hash de estado. |
| `unit_clockticks.csv` | CSV | Estado de cada unidade em cada Clocktick: Speed, CT antes/depois, HP, Aions, INL, elegibilidade e crédito. |
| `aions_ledger.csv` | CSV | Razão contábil transacional de Aions e INL: tipo de transação, origem, destino, créditos, débitos e saldos antes/depois. |
| `commands.jsonl` | JSONL | Comandos emitidos e suas respostas de aceitação, rejeição ou interrupção. |
| `audit_summary.json` | JSON | Resumo analítico automatizado de contagens por categoria, equações exercitadas e status. |
| `audit_summary.md` | MD | Relatório em Markdown com métricas de execução e conformidade para apresentação e auditoria. |

---

## 2. ESTRUTURA DO ENVELOPE (`BattleTraceEvent`)

Cada linha de `events.jsonl` contém um objeto JSON com o envelope obrigatório:

1. **Metadados Globais:** `schema_version`, `encounter_id`, `session_id`, `v109_hash`, `code_revision`, `catalog_version`.
2. **Sequenciamento e Causalidade:** `seq_id` (monotônico estrito iniciando em 1), `event_id`, `parent_event_id`, `root_command_id`, `span_id`, `parent_span_id`.
3. **Temporização:** `clocktick`, `global_round`, `unit_turn_counter`, `phase`, `order_in_phase`, `timestamp_ms`.
4. **Classificação:** `category` (BATTLE, FORMULA, MODIFIER, RNG, CLOCKTICK, TURN, AIONS, CONDITION, MOVEMENT, DAMAGE, HEAL, etc.), `severity` (TRACE, INFO, WARN, ERROR), `context` (EXECUTION, PREVIEW, DEBUG, REPLAY, TEST), `event_type`, `outcome` (ACCEPTED, REJECTED, IGNORED, NO_CHANGE, FAILED, APPLIED, NOT_APPLICABLE, SUPPRESSED, EXPIRED, SUCCESS).
5. **Participantes:** `actor_unit_id`, `targets` (array de strings), `team_id`, `skill_id`, `condition_id`, `item_id`, `position`, `facing`.
6. **Código e Norma:** `class_name`, `method_name`, `equation_ids`, `normative_coordinates`.
7. **Dados Numéricos:** `parameters` (dicionário chave-valor), `raw_value`, `rounding_mode`, `final_value`.
8. **Deltas de Estado:** `deltas` (array com `unit`, `attr`, `before`, `after`, `delta`, `reason`).

---

## 3. REGRAS DE VERIFICAÇÃO INDEPENDENTE (`BattleTraceVerifier`)

O verificador independente avalia as seguintes regras e emite `AUDIT_VIOLATION` se violadas:
- `SEQ_MONOTONIC_CONTINUITY`: `seq_id` deve ser estritamente monotônico crescente ($1, 2, 3 \dots$) sem saltos ou repetições.
- `STATE_DELTA_MATH`: Para cada mutação registrada, $\text{AfterValue} - \text{BeforeValue} = \text{DeltaValue}$ (com tolerância de ponto flutuante $\le 0.001$).
- `FORMULA_NUMERICAL_VALIDITY`: O resultado de fórmulas deve ser um número real finito (não `NaN` nem `Infinity`).
- `AIONS_LEDGER_CONCILIATION`: O saldo final em cada conta deve ser igual ao saldo inicial mais créditos efetivos menos débitos efetivos.
