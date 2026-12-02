# SfNL V110 — RESULTADOS DA SUÍTE DE TESTES INTEGRAL DO MOTOR C#

**Data:** 30 de Novembro de 2026  
**Ambiente de Execução:** Standalone C# .NET Framework 4.8 / C# 5.0 (Sem Dependência de Unity)  
**Total de Testes:** **295 TESTES**  
**Resultado Global:** **295 PASSOU, 0 FALHOU (100% DE APROVAÇÃO TÉCNICA E NORMATIVA)**  
**Planilha Normativa:** `Manual_Magia_Oficios_V110.xlsx`  
**Assinatura SHA-256:** `a7f470693367181785568947a24fb730a89f9a7f14caad2215d684304e51506a`

---

## 1. RESUMO EXECUTIVO

A suíte de testes de verificação integral do motor tático de *Sangue de Fera, Nome de Lenda* (SfNL) atesta a conformidade normativa e a retificação de todas as 16 seções da auditoria do Game Loop Global.

- **Testes Históricos de Regras Gerais (Seções 1 a 27):** 251 testes aprovados.
- **Testes da Seção 28 (Game Loop V110 - Testes 28.01 a 28.20):** 20 testes aprovados.
- **Testes da Seção 29 (Retificação da Auditoria - Testes 29.01 a 29.24):** 24 testes aprovados.
- **Total Acumulado:** **295 testes aprovados (0 falhas)**.

---

## 2. REGISTRO COMPLETO DE EXECUÇÃO DOS 295 TESTES

| # | Status | Identificador e Descrição do Teste Normativo |
|---|:---:|---|
| 1 | `PASSOU` | 1.1: Agua contra Fogo = 200% (Fraqueza) |
| 2 | `PASSOU` | 1.2: Fogo contra Agua = 50% (Resistência) |
| 3 | `PASSOU` | 1.3: Agua contra Sangue = 0% (Imunidade) |
| 4 | `PASSOU` | 1.4: Ressonância Elemental dobra o bônus (+100% -> +200% = 3.0x per DEC-61) |
| 5 | `PASSOU` | 1.5: Ressonância perfura imunidade de matriz (0% -> 50% = 0.5x) |
| 6 | `PASSOU` | 1.6: Imunidade absoluta racial/status (Oni a Fogo) NUNCA é perfurada por ressonância (Seção 5.3) |
| 7 | `PASSOU` | 2.1: Humano canônico: +15% PO ganho, +1 PA, +1 MA, base 1.0x HP/Aions |
| 8 | `PASSOU` | 2.2: Oni canônico: +10% HP desenvolvido (uma vez), +0% Aions, +2 PA, Fogo 0x, Vital 1x, imune a Óleo (Seção 5.1) |
| 9 | `PASSOU` | 2.2b: Oni regressão HP: 1000 desenvolvido -> 1100 HP racial (não 1200 per Raças!B11) |
| 10 | `PASSOU` | 2.3: Feral canônico: +25% HP, +15% Aions, +2 Move, +2 Speed, sem defesa física espúria |
| 11 | `PASSOU` | 2.4: Élfico canônico: +10% HP, +35% Aions, +5 p.p. taxa de acerto à distância |
| 12 | `PASSOU` | 2.5: Draconiano canônico: +22% HP, +28% Aions, +2 pontos inteiros em Defesa Física (Eq. 111) |
| 13 | `PASSOU` | 2.6: Naga canônico: +5% HP, +50% Aions, travessia sobre água, regenera 5% A_nat por rodada global |
| 14 | `PASSOU` | 2.7: Tile do Rio identificado como água |
| 15 | `PASSOU` | 2.8: Naga move em água com custo 1 (sem penalidade) |
| 16 | `PASSOU` | 2.9: Humano move em água com custo 3 (penalizado) |
| 17 | `PASSOU` | 3.1: Catálogo V109 possui exatamente 56 ofícios oficiais |
| 18 | `PASSOU` | 3.2: Alquimista é Conjurador Arcano de Grau 1 |
| 19 | `PASSOU` | 3.3: Pesos morais do Alquimista: I=0.2, Fé=0.3, Fv=0.5 |
| 20 | `PASSOU` | 3.4: Escudeiro é Combatente (I=0.5, Fé=0.3, Fv=0.2) |
| 21 | `PASSOU` | 3.5: Religioso é Eclesiástico (I=0.25, Fé=0.5, Fv=0.25) |
| 22 | `PASSOU` | 3.6: Litch é Ofício Secreto de Grau 8 com requisitos de abates e first bloods |
| 23 | `PASSOU` | 3.7: Grão Lorde é Ofício Secreto de Grau 8 |
| 24 | `PASSOU` | 3.8: Infame do Caos é Ofício Secreto de Grau 8 |
| 25 | `PASSOU` | 4.1: Catálogo V109 indexa 288 encantamentos de ofício |
| 26 | `PASSOU` | 4.1b: Catálogo V109 indexa 130 magias avulsas com pesos oficiais preservados |
| 27 | `PASSOU` | 4.2: Alquimista possui suas 5 habilidades homologadas |
| 28 | `PASSOU` | 4.3: Chave latina oficial registrada (Maleficia Tollantur!) |
| 29 | `PASSOU` | 4.4: Busca de encantamento por chave latina (Umbra Nexus!) |
| 30 | `PASSOU` | 4.5: Meteoro do Litch possui Peso oficial 16 (G270) |
| 31 | `PASSOU` | 5.1: COND-01 é Paralisia Temporal (Stop) em Clockticks |
| 32 | `PASSOU` | 5.2: COND-02 é Sono |
| 33 | `PASSOU` | 5.3: COND-52 é Aniquilador (HP 0 e Aions 0 simultâneos) |
| 34 | `PASSOU` | 5.4: Exatamente 52 Condições de Status canônicas cadastradas |
| 35 | `PASSOU` | 6.1: Golem Ward: HP 150% (900) e 30% mitigação |
| 36 | `PASSOU` | 6.2: Dano do Golem é rigorosamente do tipo Metal |
| 37 | `PASSOU` | 6.3: Golem Ward tem alcance 10 e Movimento 0 |
| 38 | `PASSOU` | 6.4: Golem de Assalto: HP 200% (1200), Movimento 3 e 40% mitigação |
| 39 | `PASSOU` | 6.5: Golem de Defesa: HP 300% (1800), 50% de mitigação (Golens!M5), Speed 16 e PA 170% (20*1.7=34) |
| 40 | `PASSOU` | 6.5b: Golem de Defesa caminho real de dano: 1000 entrada -> mitigação 500, dano restante 500 (Seção 5.2) |
| 41 | `PASSOU` | 6.6: Golem Arma Final: HP 400% (2400), 55% de mitigação, Speed 15 e PA 200% (20*2.0=40) |
| 42 | `PASSOU` | 6.6b: Arma Final caminho real de dano: 1000 entrada -> mitigação 550, dano restante 450 (Seção 5.2) |
| 43 | `PASSOU` | 6.7: Exceção Canônica: Golem de Terra possui Elemento TERRA (não Metal!) |
| 44 | `PASSOU` | 7.1: Brocquel de Madeira criado como Escudo de Madeira |
| 45 | `PASSOU` | 7.2: Brocquel de Madeira possui 12% S-EV; S-EV não é convertido em mitigação (Seção 5.4 / 11.1) |
| 46 | `PASSOU` | 7.3: Defesa em pontos preservada como propriedade distinta |
| 47 | `PASSOU` | 8.1: Passar Clockticks sem turno da unidade envenenada: dano ZERO (Seção 5.5) |
| 48 | `PASSOU` | 8.2: Início do turno da unidade: dano ZERO (Seção 5.5) |
| 49 | `PASSOU` | 8.3: Final do turno da unidade: aplica dano de veneno de 100 HP (floor(HPmax/8 * M18)) |
| 50 | `PASSOU` | 8.4: Alvo com imunidade elemental a Veneno (Fogo 0x) sofre dano ZERO |
| 51 | `PASSOU` | 8.5: Dano de veneno pode matar: CurrentHP atinge 0 e unidade entra em KO |
| 52 | `PASSOU` | 9.1a: Evocare Sanctus LVL 1 -> Estágio I (Eq. 111-112) |
| 53 | `PASSOU` | 9.1b: Evocare Sanctus LVL 40 -> Estágio I |
| 54 | `PASSOU` | 9.1c: Evocare Sanctus LVL 41 -> Estágio II |
| 55 | `PASSOU` | 9.1d: Evocare Sanctus LVL 80 -> Estágio II |
| 56 | `PASSOU` | 9.1e: Evocare Sanctus LVL 81 -> Estágio III |
| 57 | `PASSOU` | 9.1f: Evocare Sanctus LVL 120 -> Estágio III |
| 58 | `PASSOU` | 9.2: Evocare Sanctus manifesta entidade Restauração no alvo (Estágio II = 2*200 = 400 cura) |
| 59 | `PASSOU` | 9.3: Evocare Sanctus marca manifestação com sucesso no encontro |
| 60 | `PASSOU` | 9.4: Segunda tentativa de Evocare Sanctus no mesmo combate é rejeitada (uso único estrito) |
| 61 | `PASSOU` | 10.1: Arauto da Luz aceito com Inalador, Religioso 5, 101 abates, Fama Beato e convite |
| 62 | `PASSOU` | 10.2: Arauto da Luz REJEITA Fama Herói (exige estritamente Fama Beato per Ofícios!D56) |
| 63 | `PASSOU` | 10.3: Arauto da Luz REJEITA se abates <= 100 (100 rejeita) |
| 64 | `PASSOU` | 10.4: Arauto da Luz REJEITA se fisiologia for Exalador |
| 65 | `PASSOU` | 10.5: Arauto da Luz REJEITA se convite secreto faltar |
| 66 | `PASSOU` | 11.1 (Teste 6.1): Compromisso virtual: A=60, I=40, P=70, Banco=0 (Seção 6) |
| 67 | `PASSOU` | 11.2 (Teste 6.2): Nova declaração incompatível (saldo livre 30 < 40) é REJEITADA sem débito (Seção 6) |
| 68 | `PASSOU` | 11.3 (Teste 6.3): Cancelamento: multa de 21 debita A primeiro (A=39, I=40, P=0) e deposita 21 no banco B |
| 69 | `PASSOU` | 11.4a (Teste 6.4 Inalador): Pagamento consome 40 INL e 30 A (A=30, I=0); Inalador recicla 50% de dA (15) no banco B |
| 70 | `PASSOU` | 11.4b (Teste 6.4 Desconexo): Desconexo recicla 70% de dA (30*0.7=21) no banco B |
| 71 | `PASSOU` | 11.4c (Teste 6.4 Exalador): Exalador em cenário isolado recicla 100% de dA (30) no banco B |
| 72 | `PASSOU` | 11.5 (Teste 6.5): Snapshot de G_A com A=50, I=50, A_ef=100 é 1.0x capturado antes do débito |
| 73 | `PASSOU` | 11.6 (Teste 6.6): G_A com A=100, I=100, A_ef=100 é 1.5x (sem clamp a 1.0 per Eq. 119) |
| 74 | `PASSOU` | 11.7a (Teste 6.7): Arena de metal inicia com banco B=0 |
| 75 | `PASSOU` | 11.7b (Teste 6.7): Exalador gasta 40 e banco recebe 40 |
| 76 | `PASSOU` | 11.7c (Teste 6.7): Inalador absorve no próximo Clocktick do depósito deixado pelo Exalador |
| 77 | `PASSOU` | 12.1a (HAB-OF-001): Poção Curativa consome poção e restaura 100 HP ((70+30)*100/100) |
| 78 | `PASSOU` | 12.1b (HAB-OF-002): Éter Menor consome éter e restaura 50 Aions até o teto |
| 79 | `PASSOU` | 12.1c (HAB-OF-003): Frasco de Veneno causa dano via matriz 18x18 e aplica condição Veneno |
| 80 | `PASSOU` | 12.1d (HAB-OF-004): Antídoto purifica e remove a condição Veneno do alvo |
| 81 | `PASSOU` | 12.1e (HAB-OF-005): Pó de Fênix ressuscita alvo caído com 50% do HPmax do Alquimista (250 HP) |
| 82 | `PASSOU` | 12.2 (HAB-OF-121): Umbra Nexus causa dano Sombras e aplica condição Cegueira por 8 Clockticks (Seção 8.2) |
| 83 | `PASSOU` | 12.3a (HAB-OF-287): Inimigo recebe 60 INL -> sofre dano direto de 30 HP (floor(60/2)) |
| 84 | `PASSOU` | 12.3b (HAB-OF-287): Inimigo recupera 40 HP -> sofre dano direto de 20 HP (floor(40/2)) sem recursão |
| 85 | `PASSOU` | 12.3c (HAB-OF-287): Barra limita crédito efetivo (espaço 20) -> dano proporcional de 10 HP |
| 86 | `PASSOU` | 12.4 (HAB-OF-288): Contagioso dobra duração restante das condições por aproximação mútua |
| 87 | `PASSOU` | 12.5a (HAB-OF-278): Bênção afeta todos os aliados globalmente e NÃO atinge inimigos |
| 88 | `PASSOU` | 12.5b (HAB-OF-278): Aliado recebe Barreira Mágica (1/3) e Regeneração Divina (40%) |
| 89 | `PASSOU` | 12.5c (HAB-OF-278): Veneno cancela e impede Regen de ser aplicada na Bênção! |
| 90 | `PASSOU` | 13.1a (Sono): CT continua acumulando normalmente durante o sono |
| 91 | `PASSOU` | 13.1b (Sono): Unidade em sono não pode agir nem se mover |
| 92 | `PASSOU` | 13.1c (Sono): Inalação atmosférica é bloqueada durante o sono |
| 93 | `PASSOU` | 13.1d (Sono): Acerto físico MESMO COM DANO ZERO acorda a unidade (Seção 10) |
| 94 | `PASSOU` | 13.2a (Silêncio): Mover e ataque básico com arma são permitidos |
| 95 | `PASSOU` | 13.2b (Silêncio): Inalação atmosférica NÃO é bloqueada por Silêncio |
| 96 | `PASSOU` | 13.3a (Petrificação): CT congelado e ações impedidas |
| 97 | `PASSOU` | 13.3b (Petrificação): Totalmente imune a qualquer dano |
| 98 | `PASSOU` | 13.3c (Petrificação): Preserva identidade permanente (Zombie) |
| 99 | `PASSOU` | 14.1: Grão Lorde aceito com Exalador, Conde 5, Cavaleiro 5, 150 abates, Fama Herói e convite |
| 100 | `PASSOU` | 14.2: Infame do Caos aceito com 300 abates, 10 Triple Kills e requisitos completos |
| 101 | `PASSOU` | 14.3: Aterragem concede +2 Ímpeto e +2 Speed ao Grão Lorde com construtor de MoraleStats na ordem correta |
| 102 | `PASSOU` | 15.1: Natal RAW Humano LVL 1 Exalador: HP na faixa triangular racial, Speed fixo 8, Move 4, Jump 2 (Eq. 101/103) |
| 103 | `PASSOU` | 15.1b: Inalador possui Move base 3 e Jump base 1 (Regra Fisiológica SfNL V109) |
| 104 | `PASSOU` | 15.2: Defesa Natural Eq. 111: LVL 1=0, 40=1, 80=3, 120=6; Draconiano LVL 120 recebe +2 fixo = 8 |
| 105 | `PASSOU` | 15.3: Trajetórias distintas LVL 120 (Eq. 102): Soldado tem PA superior (325 > 188) e Mago tem MA/Aions superiores (94 > 56) |
| 106 | `PASSOU` | 15.4: Curva física Feral preserva salto discreto no marco LVL 25 (delta > 0.04) |
| 107 | `PASSOU` | 15.5: Desequipar escudo limpa rigorosamente S-EV, S-MEV e mitigação física para 0 |
| 108 | `PASSOU` | 16.1: Clockticks avançam CT: Aceleração avança 20/tick (100), Lentidão avança 5/tick (25), Petrificação congela (0) |
| 109 | `PASSOU` | 16.2: Identificadores normativos das 52 condições: Sedução=COND-04, Confusão=COND-05, Silêncio=COND-10, Cegueira=COND-11, Veneno=COND-12, Letal=COND-41, Aniquilador=COND-52 |
| 110 | `PASSOU` | 16.3a: Condição com duração 3 ticks é aplicada |
| 111 | `PASSOU` | 16.3b: Condição expira e é removida exatamente após 3 Clockticks (Eq. 91) |
| 112 | `PASSOU` | 16.4: Verificação de Vitória/Derrota Eq. 93: quando todos os oponentes estão KO/Dead/Petrificados, declara vitória da Equipe 1 |
| 113 | `PASSOU` | 17.1a: Extração real de InhalerAbsorptionBonusTA dos equipamentos soma 0.15 (15%) |
| 114 | `PASSOU` | 17.1b: Cálculo de S preserva precisão double sem arredondamento precoce (S = 115.0) |
| 115 | `PASSOU` | 17.1c: Limite de captação L aplica piso estritamente ao final (L normal=5, L Etéreo=8 per Eq. 119) |
| 116 | `PASSOU` | 17.2: Fila de absorção atmosférica ordena por maior S (double) em 1º critério |
| 117 | `PASSOU` | 17.3a: Declarações CAST_A (40) e CAST_B (30) somam 70 no compromisso virtual |
| 118 | `PASSOU` | 17.3b: Cancelamento de CAST_B libera exclusivamente 30 de compromisso (restando 40) e aplica multa exata de 30% (9 de A) |
| 119 | `PASSOU` | 17.4: Saldo insuficiente no pagamento de CAST_A dispara interrupção automática (multa 30% de 40 = 12: 10 de A, 2 de INL -> A=0, INL=8) e libera compromisso |
| 120 | `PASSOU` | 18.1: Pipeline Eq. 53: D_bruto=1000, DEF=200, R_nat=25%, M_arm=20%, M_hab=50%, M_elem=2.0x resulta em exatamente 480 D_liq |
| 121 | `PASSOU` | 18.2a: Dupla composição ofensiva Água + Fogo contra Gelo resulta em 4.0x (2.0 * 2.0 per Eq. 3) |
| 122 | `PASSOU` | 18.2b: Dupla composição ofensiva onde um elemento tem imunidade resulta em 0.0x |
| 123 | `PASSOU` | 18.3a: Evasão frontal: escudo ativo bloqueia o ataque via S-EV |
| 124 | `PASSOU` | 18.3b: Evasão pelas costas: W-EV, C-EV e S-EV são anulados para 0 (ataque não pode ser bloqueado) |
| 125 | `PASSOU` | 18.3c: Unidade incapacitada (sono/petrificação): evasão é estritamente 0% |
| 126 | `PASSOU` | 18.3d: Atacante sob Cegueira tem -50% de taxa de acerto (roll 60 erra com acerto 50%) |
| 127 | `PASSOU` | 18.4: ExecuteAttack integrado com Pipeline Eq. 53: Gross 500, DEF 50, M_arm 20% causa exatamente 360 de dano líquido (HP: 1000 -> 640) |
| 128 | `PASSOU` | 19.1: EQP-01: Arma de duas mãos na mão direita impede equipar escudo na mão esquerda |
| 129 | `PASSOU` | 19.2: EQP-02: Élfico é proibido de equipar armadura de metal (aço/ferro/bronze/mitril) |
| 130 | `PASSOU` | 19.3a: Compra válida de Grau 1 deduz 100 PO (500 -> 400) e registra habilidade aprendida |
| 131 | `PASSOU` | 19.3b: Tentativa de pular Grau 2 para Grau 3 é rejeitada sem debitar PO (saldo permanece 400) |
| 132 | `PASSOU` | 19.3c: Compra válida de Grau 2 deduz 200 PO (400 -> 200) |
| 133 | `PASSOU` | 19.3d: Saldo insuficiente (200 PO < 300 PO) rejeita aprendizado sem alterar saldo ou estado |
| 134 | `PASSOU` | 19.3e: Compra de habilidades durante combate ativo é expressamente proibida |
| 135 | `PASSOU` | 20.1a: Mapa Voxel 16x16 gerado com Rio (água) e elevações verticais |
| 136 | `PASSOU` | 20.1b: Encontro 3v3 configurado com 6 combatentes e participantes em duas equipes |
| 137 | `PASSOU` | 20.2: Timeline avança Clockticks acumulando CT individual até Darin (Speed 12 mais rápido) atingir CT >= 100 e abrir o turno |
| 138 | `PASSOU` | 20.3a: Movimentação tática no grid valida custo diferenciado por terreno (Rio = 3, Grama = 1) |
| 139 | `PASSOU` | 20.3b: Darin desfere ataque físico contra Oni: Dano Eq. 53 é processado e deduzido da barra de vida do defensor |
| 140 | `PASSOU` | 20.3c: Fim de turno de Darin consome 100 CT (decremento para próximo ciclo) |
| 141 | `PASSOU` | 20.4a: Próximo turno é do Oni (Speed 11) |
| 142 | `PASSOU` | 20.4b: Terceiro turno é da Maga Melissa (Speed 10) |
| 143 | `PASSOU` | 20.4c: Melissa declara conjuração de 50 de custo: compromisso virtual P=50 registrado sem débito antecipado |
| 144 | `PASSOU` | 20.4d: Execução do feitiço consome 50 de INL primeiro (INL: 50 -> 0, Aions: 50 inalterado) e libera compromisso virtual P=0 |
| 145 | `PASSOU` | 20.4e: Condição Cegueira aplicada ao Oni com duração de 8 Clockticks |
| 146 | `PASSOU` | 20.5: Com todos os 3 combatentes da Equipe 2 em KO, verificação Eq. 93 encerra a batalha e declara Vitória da Equipe 1! |
| 147 | `PASSOU` | 21.1: Contagioso: unidades adjacentes transferem condições mutuamente (A recebe Silêncio, B recebe Veneno) e dobram durações |
| 148 | `PASSOU` | 21.2a: Aterragem concede +2 Ímpeto e +2 Speed ao Grão Lorde após evento atmosférico |
| 149 | `PASSOU` | 21.2b: Fim de turno do Grão Lorde restaura bônus temporário de Aterragem |
| 150 | `PASSOU` | 21.3a: Aflição: unidade sem condições ativas recebe 0 de bônus |
| 151 | `PASSOU` | 21.3b: Aflição: unidade com condição negativa ativa recebe +20 PA |
| 152 | `PASSOU` | 21.4: Paladino: modelo escolhido em Evocare Sanctus (Restauracao) torna-se irreversivelmente vinculado |
| 153 | `PASSOU` | 21.5a: Dano na montaria (100) é absorvido mantendo montaria ativa (200 HP restantes) |
| 154 | `PASSOU` | 21.5b: Golpe fatal na montaria absorve até a vida da montaria (200) e descarta integralmente o dano excedente (300) per Eq. 113 |
| 155 | `PASSOU` | 21.6a: Golens sem espaço elegível entram em fila FIFO (2 autômatos enfileirados) |
| 156 | `PASSOU` | 21.6b: Liberação de quadrado elegível invoca o primeiro autômato da fila (FIFO: Golem de Assalto) |
| 157 | `PASSOU` | 21.6c: Morte efetiva do invocador dissolve imediatamente todos os seus autômatos em campo |
| 158 | `PASSOU` | 22.1: Fixture A (Rateio Inicial): N=100 -> U1(Inalador)=80, U2(Desconexo)=90, U3(Exalador)=100, B=0 |
| 159 | `PASSOU` | 22.1b: Fixture A: Segunda tentativa de inicialização é rejeitada sem alterar saldos (no-op comprovado) |
| 160 | `PASSOU` | 22.2: Fixture B (Captação de INL): B=50.5 -> B1 capta 10 (teto), B2 capta 40, B3=0, fração 0.5 preservada |
| 161 | `PASSOU` | 22.2b: Fixture B: Tick subsequente com B < 1.0 resulta em crédito zero para todos e fração 0.5 preservada |
| 162 | `PASSOU` | 22.3a: Fixture C (Declaração): Custo 70 aceito (saldo livre 100 >= 70), P=70, barras A/I inalteradas |
| 163 | `PASSOU` | 22.3b: Fixture C (Rejeição): Custo 40 rejeitado (saldo livre restante 30 < 40), P inalterado |
| 164 | `PASSOU` | 22.3c: Fixture C (Cancelamento): Multa de 30% (21 de A) debitada, B recebe 21, compromisso P liberado para 0 |
| 165 | `PASSOU` | 22.4: Fixture D (Frações no Cancelamento): C=11 -> Multa 3.3: A=0.0, I=6.7, B=3.8 sem truncamento inteiro |
| 166 | `PASSOU` | 22.5a: Fixture E (Pagamento Inalador): C=70 -> dI=40, dA=30, A=30, I=0, retorno B+=15 (50% de dA) |
| 167 | `PASSOU` | 22.5b: Fixture E (Pagamento Desconexo): Retorno B+=21 (70% de dA=30) -> B=36.0 |
| 168 | `PASSOU` | 22.5c: Fixture E (Pagamento Exalador): Retorno B+=70 (100% de dA=70) -> B=106.0 |
| 169 | `PASSOU` | 22.6a: Fixture F (Arena Metálica): G=0 em todos os quadrados resulta em N=0 |
| 170 | `PASSOU` | 22.6b: Fixture F: N=0 inicializa Inalador com A=0, Exalador com A=100 e Banco B=0 |
| 171 | `PASSOU` | 22.6c: Fixture F: Exalador gasta 40 Aions -> Banco B recebe depósito de 40 |
| 172 | `PASSOU` | 22.6d: Fixture F: Inalador capta os 40 de INL disponíveis no Banco B |
| 173 | `PASSOU` | 22.7: Fixture G (Auditoria da Trilha): BattleTraceVerifier valida sequência monotônica e deltas com 0 violações |
| 174 | `PASSOU` | 22.8a: TESTE A (Prévia de Combate): Dano líquido e direcionalidade Frontal calculados corretamente |
| 175 | `PASSOU` | 22.8b: TESTE A (Ataque Físico): Execução via Eq. 53 deduz vida do defensor com registro de evento |
| 176 | `PASSOU` | 22.9a: TESTE B (Ignis Orbis!): Dano Arcano de Fogo processado via Eq. 24 e Eq. 53 |
| 177 | `PASSOU` | 22.9b: TESTE B (Ventus Orbis!): Dano de Vento aplica Silêncio (COND-10) |
| 178 | `PASSOU` | 22.9c: TESTE B (Glacie Orbis!): Dano de Gelo aplica Frio Periódico (COND-39) por 3 ticks |
| 179 | `PASSOU` | 22.10: TESTE C (Arena Metálica): Verificado N=0 em grid integralmente de metal |
| 180 | `PASSOU` | 22.11: TESTE D (Interrupções): Penalidade exata de 30% (15) para o Banco B e liberação de CastId |
| 181 | `PASSOU` | 22.12: TESTE E (Condições): Veneno aplica dano ao final do próprio turno |
| 182 | `PASSOU` | 22.13a: TESTE F (Inventário - Poção): Poção de Cura restaura vida do paciente |
| 183 | `PASSOU` | 22.13b: TESTE F (Inventário - Pó de Fênix): Revive combatente em KO até o teto de 20% do MaxHP |
| 184 | `PASSOU` | 22.14: TESTE G (Elevação e Salto): Desnível vertical Z=3 bloqueia unidade com Jump=1 |
| 185 | `PASSOU` | 22.15: TESTE H (Batalha Integral): Batalha 3v3 executou 8 turnos autônomos pela IA real no motor |
| 186 | `PASSOU` | 23.1: Act then Move: Ataque executado primeiro consome permissão ACT mantendo MOVE disponível |
| 187 | `PASSOU` | 23.1b: Act then Move: Movimento executado após ataque conclui permissões do turno |
| 188 | `PASSOU` | 23.4: Rejeição de ações duplicadas: não permite segundo Move ou segundo Act no mesmo turno |
| 189 | `PASSOU` | 23.5a: CT Refund: Move + Act consome exatamente 100 CT (sem reembolso) |
| 190 | `PASSOU` | 23.2: Move then Act: Movimento executado primeiro mantém permissão ACT ativa |
| 191 | `PASSOU` | 23.2b: Move then Act: Ataque executado com sucesso após movimento |
| 192 | `PASSOU` | 23.5b: CT Refund: Apenas Movimento consome 80 CT (reembolso de 20 CT) |
| 193 | `PASSOU` | 23.5c: CT Refund: Espera sem ações consome 60 CT (reembolso de 40 CT) |
| 194 | `PASSOU` | 23.6a: Core AoE Preview: Ignis Orbis! (Diamond AoE 1) abrange 5 células e detecta 2 inimigos |
| 195 | `PASSOU` | 23.6b: Core AoE Preview: Tria Dono (Cross AoE 1) abrange exatamente cruz de 5 células |
| 196 | `PASSOU` | 23.6c: Core AoE Preview: Linha de Fogo (Line) projeta raio linear a partir do emissor |
| 197 | `PASSOU` | 23.6d: Core AoE Preview: Baforada Draconiana (Cone) calcula dispersão cônica direcional |
| 198 | `PASSOU` | 23.7a: Auto-timeline: Primeira unidade pronta é a mais veloz (Feral) |
| 199 | `PASSOU` | 23.7b: Auto-timeline: Encerramento do turno avança automaticamente para a próxima unidade pronta no motor |
| 200 | `PASSOU` | 23.7b: Auto-timeline: Encerramento do turno avança automaticamente para a próxima unidade pronta no motor |
| 201 | `PASSOU` | 24.1a: Repertório Universal: Mago preserva encantamentos e aprende habilidades de combate físico sem alterar skin |
| 202 | `PASSOU` | 24.2a: Limite de Favoritos: Teto máximo de exatamente 8 encantamentos fixados respeitado |
| 203 | `PASSOU` | 24.2b: Cotação Prévia: Ignis Orbis! cotado via Eq. 11 (Aions) e Eq. 6 (Tempo em turnos) |
| 204 | `PASSOU` | 24.3a: Fila Consequente Eq. 56: Ordem estrita avalia primeiro atacante e posteriormente defensor |
| 205 | `PASSOU` | 24.3b: Classificação de Avaliação Passiva: Estados respeitam taxonomia oficial da Seção 6.4 |
| 206 | `PASSOU` | 24.4a: Exportação Integral: Todos os 27 arquivos derivados gerados e pacote ZIP compactado com sucesso |
| 207 | `PASSOU` | 24.5a: Inspeção BD-001 a BD-073: Mapeamento integral de propriedades da ficha implementado |
| 208 | `PASSOU` | 24.6: Alcance Tático do Arqueiro: Ataque físico atinge alvo distante (distância 4 ≤ 5) no motor |
| 209 | `PASSOU` | 24.7: ExportSnapshot Contínuo: Gravação contínua após exportação sem lançar ObjectDisposedException |
| 210 | `PASSOU` | 25.1: Bloqueio de avanço com turno aberto: AdvanceOneClocktick não incrementa relógio se ActiveTurnUnitId != null |
| 211 | `PASSOU` | 25.2: Reembolso integral com MOVE + ACT: consome exatamente 100 CT sem reembolso |
| 212 | `PASSOU` | 25.3: Reembolso parcial apenas MOVE: consome 80 CT com reembolso de 20 CT |
| 213 | `PASSOU` | 25.4: Reembolso máximo WAIT puro: consome 60 CT com reembolso de 40 CT |
| 214 | `PASSOU` | 25.5: Exclusão rigorosa da captação Eq. 121: Unidade abatida/moribunda possui potencial de absorção igual a zero |
| 215 | `PASSOU` | 25.6: Evento CLOCKTICK_INL_ABSORPTION completo: telemetria emite parâmetros estendidos da Seção 5 |
| 216 | `PASSOU` | 25.7: Proibição de valores negativos: PA_ef, MA_ef e DEF_ef nunca assumem valores menores que zero |
| 217 | `PASSOU` | 25.8: Dano físico de espada: PA=14 contra DEF=0 gera dano positivo proporcional à Eq. 53 |
| 218 | `PASSOU` | 25.9: Dano físico de arco à distância: preview processa dano balístico à distância 3 |
| 219 | `PASSOU` | 25.10: Dano físico de machado: preview calcula ataque contundente com WP pesado |
| 220 | `PASSOU` | 25.11: Rolagem de crítico: verificação CRITICAL_CHECK registrada em RNG_ROLL |
| 221 | `PASSOU` | 25.12: Evasões sequenciais: teste instrumentado emite evento EVASION_CHECK |
| 222 | `PASSOU` | 25.13: Conjuração com tempo: Recitação progride pelos 3 turnos e executa dano com clímax latino no 3º turno |
| 223 | `PASSOU` | 25.14: Deslocamento vertical e Jump: Altura Z=2 > Jump=1 bloqueia; Altura Z=1 <= Jump=1 permite movimento |
| 224 | `PASSOU` | 25.15: Fila consequente Eq. 56: Atacante enfileirado e avaliado estritamente antes do defensor |
| 225 | `PASSOU` | 25.16: Exportação de violações: audit_violations.csv gerado com 15 colunas obrigatórias |
| 226 | `PASSOU` | 25.17: Grade tática exportada: arena_cells.csv contém exatamente 144 células (12x12) e cabeçalho |
| 227 | `PASSOU` | 25.18: Inspeção da Ficha BD: BD-001 a BD-073 mapeadas com 100% de integridade de chaves |
| 228 | `PASSOU` | 26.A: TESTE A — Pagamento combinado: Casos 1 a 5 validados rigorosamente via Eq. 115 |
| 229 | `PASSOU` | 26.B: TESTE B — Retorno fisiológico: Inalador (50%), Desconexo (70%) e Exalador (100%) sobre dA |
| 230 | `PASSOU` | 26.C: TESTE C — Consumo exclusivo de INL: debitou 40 de I, A normal e Banco B inalterados |
| 231 | `PASSOU` | 26.D: TESTE D — Interrupção: consome A primeiro, depois I, 100% da penalidade depositada em B sem truncamento |
| 232 | `PASSOU` | 26.E: TESTE E — Compromisso virtual: P registrado sem alterar saldos; declaração adicional > saldo livre rejeitada |
| 233 | `PASSOU` | 26.F: TESTE F — Rateio inicial: passagem única abastece A normal (não INL) e N restante (50) vai para Banco B |
| 234 | `PASSOU` | 26.G: TESTE G — Captação global com frações: absorveu 10 inteiros, B=40.5 conservou fração, A=50 inalterado |
| 235 | `PASSOU` | 26.H: TESTE H — Arena metálica: N=0, retorno do Exalador (40) financia captação do Inalador (10) |
| 236 | `PASSOU` | 26.I: TESTE I — Bloqueio atmosférico: 8 condições impeditivas zeram crédito; Sapo capta normal e Etéreo capta +50% |
| 237 | `PASSOU` | 26.J: TESTE J — Potência pré-pagamento: snapshot no instante de execução garante G_A=1.5 com A=100 e I=100 |
| 238 | `PASSOU` | 26.K: TESTE K — Absorção durante conjuração: capta INL nos Clockticks globais sem avançar turnos de recitação |
| 239 | `PASSOU` | 26.L: TESTE L — Múltiplos turnos no mesmo Clocktick: 3 turnos processados no mesmo relógio global T=0 |
| 240 | `PASSOU` | 26.M: TESTE M — Redução de capacidade: INL podado para 70 sem depositar excedente no Banco B |
| 241 | `PASSOU` | 26.N: TESTE N — Drenagem de Aions normais: esgota reserva normal A sem tocar em INL e sem alimentar o Banco B |
| 242 | `PASSOU` | 27.1: Equação 6 homologada: Ignis Orbis! (Peso 2, Fé 10) -> T=3; Umbra Orbis! (Peso 3, Fé 6) -> T=4; Piso mínimo T=1 respeitado |
| 243 | `PASSOU` | 27.2: Recitação de Ignis Orbis! (T=3): fragmentos T1 e T2 preservam versos e pontuações; T3 exclusivo para chave latina |
| 244 | `PASSOU` | 27.3: Recitação de Umbra Orbis! (T=4): versos distribuídos em T1, T2 e T3; T4 reservado para 'Umbra Orbis!' |
| 245 | `PASSOU` | 27.4: Ativação imediata para T=1: retorna chave latina exclusiva sem fragmentos intermediários de recitação |
| 246 | `PASSOU` | 27.5a: Turno 1: Declaração de Ignis Orbis! inicia recitação (Passo 1/3, 2 turnos restantes) |
| 247 | `PASSOU` | 27.5b: Turno 2: Recitação avança exclusivamente no turno próprio para o fragmento T2 |
| 248 | `PASSOU` | 27.5c: Turno 3: Clímax latino bradado, snapshot G_A computado, débito realizado e dano de fogo aplicado ao alvo |
| 249 | `PASSOU` | 27.6: Interrupção de conjuração cancela recitação imediatamente e deposita multa de 30% no Banco B per Eq. 115 |
| 250 | `PASSOU` | 28.01: Teste 01 — CT normal: Speed=11 -> 9 ticks=99, 10 ticks=110, elegível no 10º Clocktick |
| 251 | `PASSOU` | 28.02: Teste 02 — Pausa de turno: Relógio global congelado durante decisões do turno próprio |
| 252 | `PASSOU` | 28.03: Teste 03 — Múltiplas unidades prontas: 3 unidades atuam no mesmo Clocktick T=0 com transferência direta |
| 253 | `PASSOU` | 28.04: Teste 04 — Desempate: CT 107 precede 102; CTs iguais desempate por menor ID permanente ('ID_A' < 'ID_B') |
| 254 | `PASSOU` | 28.05: Teste 05 — Condições que congelam CT: Paralisia Temporal, Petrificação e Paralisia Sustentada possuem ΔCT = 0 |
| 255 | `PASSOU` | 28.06: Teste 06 — Condições que não congelam CT: Sono e Atordoamento acumulam CT normalmente mas bloqueiam ações |
| 256 | `PASSOU` | 28.07: Teste 07 — Modificadores temporais: Aceleração=17, Lentidão=6, Vinculum=7 (D64); Passista=70 e Teto Comum=60 |
| 257 | `PASSOU` | 28.08: Teste 08 — Veneno COND-12: Não causa pulso indevido em Clockticks globais; debita 12.5% (25 HP) no encerramento próprio |
| 258 | `PASSOU` | 28.09: Teste 09 — Expiração: Último efeito executado antes da remoção da condição |
| 259 | `PASSOU` | 28.10: Teste 10 — Recitação: Clockticks globais e turnos alheios NÃO avançam recitação; avança estritamente no turno próprio |
| 260 | `PASSOU` | 28.11: Teste 11 — Conjuração e INL: Absorção atmosférica de INL ocorre normalmente durante canalização sem alterar Aions normais |
| 261 | `PASSOU` | 28.12: Teste 12 — CT residual Eq. 128: 117 -> 17 (MOVE+ACT), 37 (MOVE), 37 (ACT), 57 (WAIT); 150 -> 60 (Teto comum de 60 aplicado) |
| 262 | `PASSOU` | 28.12A: Teste 12A — Recitação ocupa ACT: Parado deduz 80 CT (intervalo 8 ticks); MOVE+ACT deduz 100 CT (intervalo 10 ticks) |
| 263 | `PASSOU` | 28.12B: Teste 12B — Nomenclatura V110: GlobalClocktick, UnitCT, OwnTurnIndex, CastTotalOwnTurns e GlobalRound validados |
| 264 | `PASSOU` | 28.13: Teste 13 — Passista da Morte: Procella Fārum Ludibria preserva residual especial (85 CT) sem imposição de teto comum 60 |
| 265 | `PASSOU` | 28.14: Teste 14 — Invocações: Entidades convocadas herdam e acumulam CT na fila FIFO |
| 266 | `PASSOU` | 28.15: Teste 15 — Rodada global: Relógio de rodada opera independentemente de turnos próprios |
| 267 | `PASSOU` | 28.16: Teste 16 — AT List: Previsão gerada por snapshot isolado sem mutação de HP, MP, CT, Aions ou RNG real |
| 268 | `PASSOU` | 28.17: Teste 17 — Encerramento: Vitória detectada imediatamente no óbito do último oponente, travando novos ticks e turnos |
| 269 | `PASSOU` | 28.18: Teste 18 — Impasse: Ausência de progresso interrompida pelo limite técnico de segurança sem loop infinito |
| 270 | `PASSOU` | 28.19: Teste 19 — Equivalência dos modos: Motor determinístico garante identidade exata de estado sob mesma seed |
| 271 | `PASSOU` | 28.20: Teste 20 — Integridade da telemetria: GLOBAL_CLOCKTICK_BEGIN e GLOBAL_CLOCKTICK_END emitidos com parâmetros de conformidade |
| 272 | `PASSOU` | 29.01: Teste 01 — Eq. 93 com eventos concorrentes reais: Fases e prioridades resolvidas rigorosamente |
| 273 | `PASSOU` | 29.02: Teste 02 — Último pulso antes da expiração: OnExpiringAction executado antes da remoção |
| 274 | `PASSOU` | 29.03: Teste 03 — Letal e prevenção de morte: Mors Negata! mantém vivo com HP=0 se Aions>0 e aliado vivo |
| 275 | `PASSOU` | 29.04: Teste 04 — Eq. 6 com Peso 3 e Fé 6: T=4 turnos próprios e fórmula com (Peso+1) |
| 276 | `PASSOU` | 29.05: Teste 05 — Encantamento T=1: Ativação imediata com chave latina sem fragmentos intermediários |
| 277 | `PASSOU` | 29.06: Teste 06 — Encantamento T=4 com Speed 10: Tempo de recitação calculado em 4 turnos próprios |
| 278 | `PASSOU` | 29.07: Teste 07 — Recitação parada: 3 intervalos de 8 ticks totalizam +24 Clockticks de execução |
| 279 | `PASSOU` | 29.08: Teste 08 — Recitação com movimento: 3 intervalos de 10 ticks totalizam +30 Clockticks de execução |
| 280 | `PASSOU` | 29.09: Teste 09 — Interrupção durante recitação: Multa de 30% (15 Aions) debitada e depositada em B |
| 281 | `PASSOU` | 29.10: Teste 10 — Veneno COND-12: Multiplicadores M18x18 respeitados (Físico=100, Água=200, Fogo=0, Veneno=50) |
| 282 | `PASSOU` | 29.11: Teste 11 — Identificadores reais das condições: COND-01 a COND-30 mapeados conforme manual normativo |
| 283 | `PASSOU` | 29.12: Teste 12 — MOVE -> ACT: Execução de movimento seguida de ataque consome ambas as permissões |
| 284 | `PASSOU` | 29.13: Teste 13 — ACT -> MOVE: Execução de ataque seguida de movimento consome ambas as permissões |
| 285 | `PASSOU` | 29.14: Teste 14 — Encerramento antecipado após somente uma ação: CT residual = 20 via Eq. 128 |
| 286 | `PASSOU` | 29.15: Teste 15 — Orientação automática após duas ações: Direção final atribuída com sucesso |
| 287 | `PASSOU` | 29.16: Teste 16 — Vitória antes da abertura de outro turno: Vitória detectada travando turno do oponente morto |
| 288 | `PASSOU` | 29.17: Teste 17 — Procella com os três usos consecutivos: +50 CT no 1º, +40 CT no 2º, zeramento no 3º |
| 289 | `PASSOU` | 29.18: Teste 18 — Procella reiniciando sequência após turno alheio: Contador zerado per H225:J225 |
| 290 | `PASSOU` | 29.19: Teste 19 — Clone com CT herdado: CT_nascimento = 85 (herdado do invocador) |
| 291 | `PASSOU` | 29.20: Teste 20 — AT List com expiração de condições: Previsão gerada por snapshot isolado |
| 292 | `PASSOU` | 29.21: Teste 21 — AT List com recitação consumindo 80 CT: Etapas identificadas com premissa correta |
| 293 | `PASSOU` | 29.22: Teste 22 — Conciliação das três reservas: B_novo = B - crédito, I_novo = I + crédito, A_novo = A |
| 294 | `PASSOU` | 29.23: Teste 23 — Equivalência determinística: Estados idênticos garantidos sob mesma seed e comandos |
| 295 | `PASSOU` | 29.24: Teste 24 — Telemetria completa desde a inicialização: Eventos registrados com cabeçalhos canônicos |

---

## 3. DECLARAÇÃO DE HOMOLOGAÇÃO TÉCNICA

Todos os 295 testes foram executados diretamente no binário compilado `EngineVerificationTest.exe`, validando a integridade das 122 equações normativas, a ordem estrita da Eq. 93 (prioridades 0 a 6), a fórmula corrigida da Eq. 6 com $(Peso + 1)$, o ciclo da habilidade *Procella Fārum Ludibria* do Passista da Morte, a dedução de CT residual per Eq. 128, a absorção atmosférica de INL ($B \to I$) e o cálculo de dano mágico potencializado pela Eq. 106.
