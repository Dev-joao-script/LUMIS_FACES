# RELATÓRIO TÉCNICO DE CORREÇÕES DO MOTOR E ESTRUTURAS · SFNL V109

**Projeto:** Sangue de Fera, Nome de Lenda (SfNL)  
**Data da Auditoria:** 29/11/2026  
**Documento Normativo Analisado:** `Manual_Magia_Oficios_V109(2).xlsx`  
**Hash SHA-256 Confirmado:** `3d9118e7d52b03845f62dbae4870badbd6e9ff9e78bb9b9076f6f7bc5a0c54b7`

---

## 1. ESCOPO E JUSTIFICATIVA DAS CORREÇÕES

A Segunda Auditoria Independente identificou divergências entre relatórios anteriores e a real execução do motor. Foi rejeitada qualquer homologação baseada em declarações genéricas ou testes que utilizavam premissas incorretas.

Nesta etapa, foram realizadas intervenções diretas no código C# gerenciado, nos scripts de extração automatizada de dados, nas suítes de testes de regressão e nas matrizes de rastreabilidade.

---

## 2. DETALHAMENTO DAS ALTERAÇÕES TÉCNICAS

### 2.1. Correção Crítica do Catálogo de Magias Avulsas (Seção 3)
* **Problema Anterior:** As 130 magias avulsas recebiam Peso padrão 3 e descrição operacional vazia devido a fallback no construtor e leitura incorreta das colunas na aba `Magias Avulsas`.
* **Causa Raiz Identificada:** A coluna G da aba continha os pesos oficiais da planilha (pesos 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12; zero com peso 3). A coluna H continha o `Funcionamento claro`.
* **Correção Realizada:** O script `extract_v109_perfect.py` foi reescrito para mapear diretamente as colunas A até N da planilha. O gerador C# `generate_spells_catalog_csharp.py` reescreveu `SpellsCatalogV109.cs` com todos os 130 registros contendo seus pesos oficiais exatos (distribuição: Peso 1: 1; Peso 2: 29; Peso 3: 0; Peso 4: 12; Peso 5: 43; Peso 6: 6; Peso 7: 14; Peso 8: 3; Peso 9: 11; Peso 10: 3; Peso 11: 5; Peso 12: 3; Total: 130).

### 2.2. Correção dos Encantamentos de Ofício (Seção 4)
* **Problema Anterior:** A propriedade `Descricao_Operacional` estava preenchida com a Coluna C (`Nome original do arquivo`) em vez da Coluna H (`Funcionamento claro`). Fórmulas detalhadas e exemplos estavam ausentes ou incompletos.
* **Correção Realizada:** A classe `SpellDefinition.cs` foi expandida com as propriedades `OriginalDescription` (Col C), `OperationalDescription` (Col H), `DetailedFormula` (Col I), `CalculationExample` (Col J), `MatrixAndElementRaw` (Col K), `RequiredItems` (Col L), `UnitCreatedOrControlled` (Col M) e `ActivationAndCTRaw` (Col N/O). Todos os 288 encantamentos foram regenerados preservando integralmente ambas as descrições.

### 2.3. Correção da Raça Oni (Seção 5.1 / Raças!B11)
* **Problema Anterior:** Relatórios anteriores declaravam Oni com $+20\%$ de HP.
* **Norma Vigente:** A aba `Raças`, célula B11, define expressamente $+10\%$ de HP bruto desenvolvido, aplicado uma única vez sobre a capacidade desenvolvida (1000 $\to$ 1100, não 1200). Aions $+0\%$, PA $+2$, Fogo recebido $0\times$, Família Vital $1\times$, imune a Óleo, sem bônus de TA.
* **Alteração no Código:**
  - `RacesAndHybrids.cs`: `RaceInfo` de Oni configurado com `HpMultiplier = 1.10f` (anteriormente 1.20f), `BonusPA = 2`, `ImmuneToOil = true`, `FireDamageReceivedMultiplier = 0.0f`.
  - `CharacterData.cs`: `RefreshStats` aplica `baseHp = (int)Math.Floor(baseHp * raceInfo.HpMultiplier)` uma única vez.
  - Teste de regressão implementado e aprovado: 1000 desenvolvido $\to$ 1100 HP.

### 2.4. Correção dos Golens e Caminho Real de Mitigação (Seção 5.2 / Golens!M5)
* **Problema Anterior:** Relatórios citavam Golem de Defesa com 40% de mitigação e não executavam o caminho real de dano.
* **Norma Vigente:** `Golens!M5` define 50% de mitigação para Golem de Defesa, Speed 16, PA 170%. Arma Final possui 55% de mitigação.
* **Alteração no Código:**
  - `GolemSystem.cs`: Adicionado método `ReceiveDamage(int incomingDamage, out int mitigatedAmount)` em `GolemEntity`.
  - Golem de Defesa calcula $1000 \times 0,50 = 500$ mitigados, 500 restantes descontados de `CurrentHP`.
  - Arma Final calcula $1000 \times 0,55 = 550$ mitigados, 450 restantes descontados de `CurrentHP`.
  - Testes reais de dano executados e aprovados.

### 2.5. Ressonância Elemental e Imunidade Absoluta (Seção 5.3)
* **Problema Anterior:** Exigia-se coincidência tripla universal e a ressonância perfurava imunidades absolutas raciais.
* **Norma Vigente:** Correspondência entre arma e elemento inato do usuário (Mecânicas Gerais, linha 7). Imunidade de matriz é perfurada para 50%, mas imunidade absoluta racial/status NUNCA é perfurada.
* **Alteração no Código:**
  - `ElementalMatrix.cs`: Método `CalculateCombatMultiplier` corrigido para verificar `targetImmuneMask` antes da ressonância, retornando `0.0f` absoluto quando houver imunidade racial (ex: Oni a Fogo).
  - Teste comparativo entre perfuração de matriz (0% $\to$ 50%) e bloqueio absoluto de Oni (0% $\to$ 0%) aprovado.

### 2.6. Escudos e Brocquel de Madeira (Seção 5.4 / 11.1)
* **Problema Anterior:** Aplicação indevida da DEC-13 histórica que convertia evasão de escudos em mitigação.
* **Norma Vigente:** `LEIA PRIMEIRO v44`, linha 10, restabeleceu que escudos mantêm evasão física (S-EV) e mágica (S-MEV), enquanto armaduras oferecem mitigação percentual. Brocquel de Madeira possui 12% S-EV confirmado.
* **Alteração no Código:**
  - `EquipmentSystem.cs`: `EquipmentItem` atualizado com as propriedades separadas `ShieldPhysicalEvade`, `ShieldMagicalEvade`, `PhysicalMitigationPercent` e `DefensePoints`.
  - Criada fábrica `CreateBrocquelDeMadeira()` com `ShieldPhysicalEvade = 12`.
  - `CharacterData.cs` preserva S-EV e mitigação como atributos distintos.

### 2.7. Temporização de Veneno (Seção 5.5 / Condições!F13)
* **Problema Anterior:** Veneno era executado no início do turno ou a cada Clocktick global.
* **Norma Vigente:** `Condições!F13` e Eq. 93 definem que o dano de veneno ocorre estritamente no FINAL de cada turno próprio da unidade envenenada.
* **Alteração no Código:**
  - `CombatEngine.cs`: Criados métodos `ProcessTurnStart` (que não aplica veneno) e `ProcessTurnEnd` (que aplica dano per Eq. 93: $\lfloor \text{HP}_{\max}/8 \times M_{18} \times (1 - r) \rfloor$).
  - Método `AdvanceClockticks` avança durações sem aplicar dano de veneno fora do turno da unidade.
  - Testes comprovam: Clockticks fora do turno = 0 dano; início do turno = 0 dano; final do turno = aplica dano; letalidade confirmada se HP zerar.

### 2.8. Estágios de Evocare Sanctus por Nível (Seção 5.6 / Eq. 111-112)
* **Problema Anterior:** Estágios eram vinculados ao grau de ofício (Job Grade).
* **Norma Vigente:** Eq. 111 e Eq. 112 vinculam os estágios diretamente ao NÍVEL do personagem: Estágio I (LVL 1–40), Estágio II (LVL 41–80), Estágio III (LVL 81–120).
* **Alteração no Código:**
  - `PaladinEvocareSystem.cs`: `PaladinEvocareSanctusState` implementa `GetStageForLevel(int level)` e `ExecuteEvocareSanctus(CharacterData paladin, CharacterData target, PaladinEntityModel model, out int effectValue)`.
  - Efeito de cura/dano escala com o estágio do nível ($2 \times 200 = 400$ no Estágio II).
  - Alvo afetado e manifestação única por combate comprovadas.

### 2.9. Arauto da Luz e Rejeição de Fama Herói (Seção 5.7 / Ofícios!D56)
* **Problema Anterior:** O código aceitava Fama Herói ou utilizava a comparação invertida de enums.
* **Norma Vigente:** `Ofícios!D56` exige expressamente Fama Beato.
* **Alteração no Código:**
  - `CombatEngine.cs`: Enum `FameRank` atualizado para conter a progressão oficial canônica: `Civil (0), Aventureiro (1), Heroi (2), Arauto (3), Beato (4), SantidadeLocal (5)...`
  - `JobClassification.cs`: Para Arauto da Luz, `CanUnlock` verifica estritamente `character.Fame < FameRank.Beato` (Herói tem valor 2, Beato tem 4; portanto Herói é rejeitado!).
  - Testes individuais comprovam rejeição para: Fama Herói, Kills <= 100, Fisiologia Exalador, Falta de guilda e Falta de convite secreto.

### 2.10. Auditoria Completa dos Compromissos de Conjuração (Seção 6)
* **Problema Anterior:** O motor verificava apenas $A + I \ge C$ tanto na declaração quanto na execução, ignorando compromissos virtuais concorrentes.
* **Norma Vigente:** Eq. 115 estipula que a declaração só é permitida quando $A + I - P \ge C$ (onde $P$ é a soma dos compromissos ativos). Na execução, consome-se $A + I \ge C$.
* **Alteração no Código:**
  - `AtmosphereAionInlSystem.cs`: `DeclareSpellCast` calcula `GetFreeBalance(unit) = max(0, A + I - P)` e rejeita novas declarações que superem o saldo livre.
  - `ExecutePayment` consome INL primeiro, depois Aions normais, libera $P$ e recicla $dA$ no banco B.
  - `ProcessCancellationOrInterruption` aplica multa estrita de 30% debitando Aions normais primeiro e alimentando o banco B.
  - Todos os 7 testes da Seção 6 implementados e aprovados.

### 2.11. Execução Funcional de Habilidades e Condições (Seções 8 e 10)
* **Alquimista:** Implementados métodos funcionais em `AlchemyPotionSystem.cs` para Poção Curativa (cura calculada), Éter Menor (restaura Aions), Frasco de Veneno (dano via matriz e aplica status), Antídoto (remove veneno) e Pó de Fênix (ressuscita alvo KO; falha em Zumbi).
* **Umbra Nexus:** Implementado `ExecuteUmbraNexus` em `CombatEngine.cs` (gasto de Aions, dano Sombras, Cegueira 8 ticks).
* **Aions Radioativos:** Implementado `ApplyRadioactiveAionsDamage` em `SecretJobSkillsSystem.cs` (50% de ganho de INL/cura como dano direto, teto por barra, sem recursão).
* **Contagioso:** Implementado `PropagateContagiousDebuffs` em `SecretJobSkillsSystem.cs` (dobra duração por aproximação mútua sem loop infinito).
* **Bênção:** Implementado `ExecuteBencao` em `CombatEngine.cs` (alcance global sem LoS, Barreira Mágica 1/3, Regen Divina 40%, Veneno impede Regen).
* **Condições Comportamentais:** Sono (CT avança, sem ação, inalação bloqueada, acerto dano 0 acorda), Silêncio (mover/atacar permitidos, inalação não bloqueada), Petrificação (dano 0 imune, CT congelado, preserva zumbi).
* **MoraleStats no Grão Lorde:** Corrigida ordem dos parâmetros no construtor de `MoraleStats` em `SecretJobSkillsSystem.ApplyGraoLordeAterragemBonus` (`Fe, Fervor, Impeto`).

---

## 3. ARQUIVOS MODIFICADOS E CRIADOS

| Arquivo | Localização | Natureza da Modificação |
|---|---|---|
| `CombatEngine.cs` | `Assets/Scripts/Core/Rules/` | Enum `FameRank`, temporização de Veneno, Sono, Petrificação, Umbra Nexus, Bênção |
| `EquipmentSystem.cs` | `Assets/Scripts/Core/Items/` | Evasão S-EV e S-MEV de escudos, fábrica Brocquel de Madeira |
| `CharacterData.cs` | `Assets/Scripts/Core/Rules/` | Propriedades S-EV e S-MEV, atualização em `RefreshStats` |
| `GolemSystem.cs` | `Assets/Scripts/Core/Entities/` | Método `ReceiveDamage` e mitigação real de dano |
| `JobClassification.cs` | `Assets/Scripts/Core/Jobs/` | Requisitos de Arauto da Luz e verificação de Fama Beato |
| `PaladinEvocareSystem.cs` | `Assets/Scripts/Core/Rules/` | `ExecuteEvocareSanctus` e vinculação de estágios ao nível |
| `ElementalMatrix.cs` | `Assets/Scripts/Core/Rules/` | Bloqueio de perfuração de imunidade absoluta racial/status |
| `AtmosphereAionInlSystem.cs` | `Assets/Scripts/Core/Rules/` | Verificação $A+I-P \ge C$ e os 7 testes da Seção 6 |
| `AlchemyPotionSystem.cs` | `Assets/Scripts/Core/Rules/` | Métodos funcionais das 5 habilidades do Alquimista |
| `SecretJobSkillsSystem.cs` | `Assets/Scripts/Core/Jobs/` | Correção construtor `MoraleStats` e habilidades secretas |
| `SpellsCatalogV109.cs` | `Assets/Scripts/Core/Spells/` | Catálogo completo (288 ofício + 130 avulsas com pesos 1–16) |
| `EngineVerificationTest.cs` | `Tests/` | Suíte integral de 101 testes comportamentais e de regressão |
| `COBERTURA_HABILIDADES_V109.csv` | `Assets/Docs/` | Matriz de 418 habilidades com status real e comprovação |
| `COMPARACAO_CATALOGOS_EXCEL_CS_V109.csv` | `Assets/Docs/` | Comparação individual de 418 itens Excel vs C# |
| `COBERTURA_CONDICOES_V109.csv` | `Assets/Docs/` | Matriz das 52 condições com testes específicos |
| `COBERTURA_EQUACOES_V109.csv` | `Assets/Docs/` | Matriz das 126 equações vigentes |
| `MATRIZ_RASTREABILIDADE_SFNL_V109.csv` | `Assets/Docs/` | Matriz completa com 21 colunas obrigatórias |
| `DUVIDAS_E_AMBIGUIDADES_V109.md` | `Assets/Docs/` | Relatório formal de ambiguidades e pendências autorais |
| `RESULTADOS_TESTES_V109.md` | `Assets/Docs/` | Relatório detalhado dos 101 testes executados |
| `LOG_TESTES_STANDALONE_V109.txt` | `Assets/Docs/` | Saída bruta de compilação e execução de testes |
