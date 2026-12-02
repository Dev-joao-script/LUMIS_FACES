# DOCUMENTO DE DÚVIDAS, AMBIGUIDADES E DECISÕES PENDENTES · SFNL V109

**Projeto:** Sangue de Fera, Nome de Lenda (SfNL)  
**Data da Atualização:** 29/11/2026  
**Documento Normativo Analisado:** `Manual_Magia_Oficios_V109(2).xlsx`  
**SHA-256 Confirmado:** `3d9118e7d52b03845f62dbae4870badbd6e9ff9e78bb9b9076f6f7bc5a0c54b7`  
**Status da Auditoria:** Todas as diretrizes normativas vigentes implementadas no motor C#; todas as ambiguidades e ressalvas autorais isoladas formalmente neste documento sem invenções unilaterais.

---

## 1. HISTÓRICO DE RESOLUÇÕES HOMOLOGADAS NA V109

| ID | Tema Original | Resolução Homologada na V109 / Usuário | Implementação Técnica no SfNL |
|---|---|---|:---:|
| **RES-01** | Bênção (HAB-OF-285 / Eq. 126) | Alcance Global estrito. Atinge todos os aliados no mapa sem limite de distância ou linha de visão (LoS). Prevalece descrição global sobre célula original Área +5. Concede Barreira Mágica (1/3) e Regen Divina (40%). Veneno cancela/impede Regen. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 12.5a-c)** |
| **RES-02** | Astro-Maga e Secretos | Assimetria autorizada: Astro-Maga possui 9 habilidades catalogadas; Ofícios Secretos possuem 6; demais possuem 5. Graus 6 a 9 da Astro-Maga podem ser adquiridos em qualquer ordem após os 5 primeiros. Máximo de 5 equipadas simultaneamente. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 16.1–16.5)** |
| **RES-03** | Vampirismo e Pulso Solar | Vampiro inato Sombras exposto à luz solar direta diurna em campo aberto morre instantaneamente (CurrentHP passa a 0 e entra em KO) se não portar a Coleira do Vampiro. Shaders cosméticos ou iluminação gráfica de engine não concedem proteção lógica. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 7.5)** |
| **RES-04** | Coleira do Vampiro | Acessório funcional irremovível após equipar (`CanUnequip == false`), inclusive fora de combate e através de salvamento/carregamento. Anula dano de exposição diurna solar e elimina a restrição de conjuração de magias de Luz e Cósmico. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 7.6, 7.7, 14.9)** |
| **RES-05** | Evocare Sanctus | Estágios da evocação dependem estritamente do NÍVEL do personagem (Eq. 111-112): Estágio I (LVL 1–40), Estágio II (LVL 41–80), Estágio III (LVL 81–120), e NÃO do Job Grade. Escolha do modelo da entidade é permanente e irreversível. Máximo 1 manifestação com sucesso por combate. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 9.1a-f, 9.2–9.4)** |
| **RES-06** | Monge (EQP-04/05/14) | Monge luta rigorosamente desarmado (sem armas, sem escudos, sem armadura marcial). Aceita Quimono Monástico (Tecido) e Bandana Têxtil. Suporte do Artífice ▲2 NÃO supera as proibições absolutas de skin do Monge nem restrições de metal para Élficos. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 14.3–14.7)** |
| **RES-07** | Aions, INL e Ciclo de Vida | Ciclo de vida em 15 etapas e duas barras funcionais (CurrentMP / CurrentINL). Concentração inicial N pode ser 0 (sem piso 80, sem teto 650). Distribuição pré-tick 1 transfere excedente ao banco B. Absorção ocorre a cada Clocktick Global ordenado pelos 4 critérios. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 11.1–11.7c)** |
| **RES-08** | Oni (Raças!B11) | Bônus racial de HP bruto desenvolvido de +10% (não +20%), aplicado uma única vez sobre a capacidade desenvolvida (1000 -> 1100). Aions +0%, PA +2, Fogo recebido 0x, Família Vital recebida 1x, imune a Óleo, sem bônus racial de TA. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 2.2, 2.2b)** |
| **RES-09** | Golem de Defesa e Arma Final | Golem de Defesa mitiga 50% (Golens!M5), Speed 16, PA 170%. Arma Final mitiga 55%. Dano de entrada 1000: Golem de Defesa mitiga 500 (resta 500); Arma Final mitiga 550 (resta 450). Caminho real de dano implementado no método ReceiveDamage. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 6.5, 6.5b, 6.6, 6.6b)** |
| **RES-10** | Veneno e Temporização | Condições!F13 e Eq. 93: Dano de veneno ocorre estritamente no FINAL de cada turno próprio da unidade envenenada. Duração é calculada em Clockticks globais. Não ocorre dano no início do turno nem em Clockticks passados fora do turno da unidade. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 8.1–8.5)** |
| **RES-11** | Arauto da Luz | Ofícios!D56: Requer Fama Beato estrita (não Herói). Personagem com Fama Herói é rejeitado; Fama Beato é aceito. Rejeição individual comprovada para: Kills <= 100 (100 rejeita, 101 aceita), Fisiologia Exalador, Falta de guilda e Falta de convite secreto. | **COMPROVADO EM TESTE COMPORTAMENTAL (Test 10.1–10.5)** |

---

## 2. AMBIGUIDADES, DECISÕES AUTORAIS E PENDÊNCIAS EM ABERTO

As pendências abaixo foram rigorosamente isoladas da lógica do motor. Nenhuma regra provisória ou valor arbitrário foi inventado para supri-las.

### PENDÊNCIA 01 — Escudos: Brocquel de Madeira e Retificações da V109 (Seção 11.1)
* **Localização Documental:** `LEIA PRIMEIRO v44`, linha 10; `Mecânicas Gerais`, linha 109; `Equações Vigentes`, Eq. 37, 48, 105, 111; Aba `Equipamentos V8`, linha 92.
* **Contexto:** Em discussões preliminares (DEC-13), cogitou-se abolir a evasão de escudos em favor de mitigação direta. Contudo, a V109 homologada reestabeleceu categoricamente que:
  > *"Escudos mantêm evasão física (S-EV) e mágica (S-MEV), enquanto armaduras oferecem mitigação percentual."*
  O item **Brocquel de Madeira** está registrado com **12% de S-EV**.
* **Tratamento no Motor:** No motor gerenciado C# (`EquipmentItem.cs` e `CombatEngine.cs`), as quatro propriedades foram separadas de forma independente:
  1. `ShieldPhysicalEvade` (S-EV);
  2. `ShieldMagicalEvade` (S-MEV);
  3. `PhysicalMitigationPercent` (Mitigação Percentual);
  4. `DefensePoints` (Defesa em pontos inteiros).
* **Bloqueio Autoral:** O Brocquel de Madeira opera com 12% S-EV e 0% de mitigação. Não converter evasão de escudo em mitigação automaticamente.

---

### PENDÊNCIA 02 — Escala Decimal de Tempo de Absorção (TA) em Armaduras (Seção 11.2)
* **Localização Documental:** `HISTORICO_COMPLETO_CONVERSA.md`, linhas 8194–8204; Aba `Equipamentos V8`, armaduras leves e pesadas; Aba `Equações Vigentes`, Eq. 119 e CN08.
* **Contexto:** A fórmula matemática de potencial de captação ($S$) e fila de absorção opera com o coeficiente decimal de absorção:
  $$S = \text{Fervor} \times \text{Speed} \times (1 + TA)$$
  Onde $TA$ é um decimal pequeno (ex: $+0,0455$ ou $+4,55\%$). Em algumas tabelas descritivas de itens legados, o valor de TA era anotado como inteiro (`+250 TA` ou `+150 TA`).
* **Conversão Homologada no Histórico:**
  $$\text{TA}_{\text{decimal}} = \frac{\text{TA}_{\text{item}}}{10000}$$
  Exemplos rastreáveis:
  - $250 \to 0,0250$ ($+2,5\%$);
  - $150 \to 0,0150$ ($+1,5\%$);
  - $455 \to 0,0455$ ($+4,55\%$).
* **Bloqueio Autoral:** Caso o catálogo futuro de itens apresente outra notação explícita (como porcentagem direta $2,5\%$), registrar o conflito documental antes de reescalonar os valores existentes.

---

### PENDÊNCIA 03 — Cobertura e Proteção Solar de Vampiros (Seção 11.3)
* **Localização Documental:** `Mecânicas Gerais`, linhas 58–62; Seção 14 / `VampirismSystem.cs`.
* **Contexto:** A regra lógica estabelece que Vampiros inatos Sombras expostos ao sol sofrem letalidade instantânea caso não portem a Coleira do Vampiro. Permanece pendente de especificação autoral se existirá mecânica de "sombra projetada no mapa", cobertura por elementos do cenário (teto, caverna, marquise) ou se qualquer tile de mapa diurno conta como exposto.
* **Bloqueio Autoral:** Nenhuma regra de iluminação gráfica ou cálculo por raycast de Unity foi introduzida no motor de regras. A proteção só é ativada se a unidade estiver sob cobertura lógica explícita ou portar a Coleira do Vampiro.

---

### PENDÊNCIA 04 — Munições de Bestas e Pistolas (Seção 11.4 / EQP-10)
* **Localização Documental:** Aba `Equipamentos V8`, regras de armas de disparo; regra EQP-10.
* **Contexto:** O Manual V109 estipula que arcos utilizam aljavas de flechas. No entanto, o catálogo detalhado de virotes de bestas e cartuchos/cápsulas de pistolas (capacidade por tambor, recarga por Clocktick, consumo de pólvora) não foi formalizado nas tabelas de consumíveis.
* **Bloqueio Autoral:** É expressamente vedado presumir que pistolas ou bestas disparam flechas comuns de arco. O motor mantém o status `PENDENTE DE HOMOLOGAÇÃO AUTORAL` até a publicação do catálogo de munições de fogo e virotes.

---

### PENDÊNCIA 05 — Sprites de Ações Canônicas V e W (Seção 11.5 / DEC-01)
* **Localização Documental:** `Decisões Canônicas`, DEC-01; `HISTORICO_COMPLETO_CONVERSA.md`, Interação #27.
* **Contexto:** A instrução do autor na interação #27 padronizou as ações de sprites normais de **A até U**, renderizadas em **oito direções**:
  - `A` = Parado / Neutro;
  - ...
  - `U` = Conversando / Gesticulando.
  - Para zumbis, ações dedicadas `ZA` até `ZK` e `ZO` até `ZQ`.
* **Bloqueio Autoral:** As letras `V` e `W` encontradas em alguns diretórios de assets não possuem definição funcional homologada no Manual. Não foi criada exigência de produção de sprites para V e W, nem foram apagados arquivos existentes. O padrão canônico ativo do motor permanece estritamente `A–U`.

---

### PENDÊNCIA 06 — Sorteio de Arma Não Física pelo Suporte Psiônico ▲1 (EQP-07)
* **Localização Documental:** Aba `Equipamentos V8`, linha EQP-07; `EquipmentValidator.cs`.
* **Contexto:** O Suporte Psiônico permite equipar uma segunda arma na mão esquerda. Caso o sorteio automático ou seleção selecione uma arma mágica, psiônica ou de dano elemental puro, a regra de resolução de dano duplo (ataque físico simultâneo vs cálculo mágico separado) carece de detalhamento quando as duas armas possuem escalas de atributos diferentes (PA vs MA).
* **Bloqueio Autoral:** O motor atual exige que o segundo ataque utilize o atributo nativo correspondente à arma equipada, sem fusão híbrida não homologada.

---

### PENDÊNCIA 07 — Contagem de Escudos e Limite de Consumíveis na Mula Tática (EQP-09)
* **Localização Documental:** Aba `Equipamentos V8`, regra EQP-09; `TacticalMuleInventory.cs`.
* **Contexto:** A capacidade de carga padrão do esquadrão é de $250\text{ kg}$ (Mula Tática). Permanece pendente de decisão autoral se escudos sobressalentes ocupam slot de equipamento ou peso bruto ordinário, e qual o limite numérico máximo de frascos de poção por tipo antes de sobrecarregar a mula.
* **Bloqueio Autoral:** O motor opera com a soma estrita dos pesos em kg (`WeightKg`), bloqueando adições que superem $250\text{ kg}$, sem impor travas arbitrárias por tipo de poção.

---

### PENDÊNCIA 08 — Fichas Definitivas das Entidades Sagradas e Montarias (Eq. 112 e Eq. 113)
* **Localização Documental:** Aba `Equações Vigentes`, Eq. 112 e 113; Seções 16.1 e 16.2.
* **Contexto:** Os estágios de Evocare Sanctus foram implementados por nível de personagem (Estágio I: 1–40; Estágio II: 41–80; Estágio III: 81–120) e a absorção de dano da montaria está ativa. No entanto, as fichas com valores de atributos individuais de cada entidade sagrada (Restauração, Destruição, Purificação, Proteção, Ressurreição) e as raças de montarias (Cavalo de Guerra, Chocobo/Fera Sagrada) carecem de tabela autoral própria.
* **Bloqueio Autoral:** O motor utiliza os coeficientes canônicos escalonados por estágio ($200 \times \text{Estágio}$ para cura, $250 \times \text{Estágio}$ para dano), aguardando publicação das fichas definitivas.

---

### PENDÊNCIA 09 — Base de HP na Investida do Golem de Assalto e Autodestruição da Arma Final
* **Localização Documental:** Aba `Golens`, células C3 e C6.
* **Contexto:**
  1. No Golem de Assalto, a investida concentrada indica causar "dano igual ao seu HP". Permanece a ambiguidade se refere-se ao **HP atual** no momento do impacto ou ao **HP máximo**.
  2. Na Arma Final, a autodestruição indica causar "dano = HP / número de quadrados atingidos". Da mesma forma, deve-se confirmar se o divisor atua sobre o HP atual no momento da explosão ou o HP máximo.
* **Bloqueio Autoral:** No motor C#, implementou-se `CurrentHP` para refletir o desgaste real da unidade autômata em batalha, mantendo a pendência documentada para homologação do autor.
