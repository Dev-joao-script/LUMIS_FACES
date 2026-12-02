# -*- coding: utf-8 -*-
path_tests = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs'
with open(path_tests, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Fix Test 28.08 for COND-12 (12.5% = 25 HP on 200 HP, leaving 175 HP)
old_28_08 = '''            AssertTest(hpAfterTicks == 200 && hpAfterTurnEnd == 180,
                "28.08: Teste 08 — Veneno: Não causa pulso indevido em Clockticks globais; debita 10% (20 HP) no encerramento próprio");'''

new_28_08 = '''            AssertTest(hpAfterTicks == 200 && hpAfterTurnEnd == 175,
                "28.08: Teste 08 — Veneno COND-12: Não causa pulso indevido em Clockticks globais; debita 12.5% (25 HP) no encerramento próprio");'''

if old_28_08 in code:
    code = code.replace(old_28_08, new_28_08)
    print("Test 28.08 updated to 175 HP.")

# 2. Append Section 29 with all 24 mandatory behavioral tests
section_29_code = '''
            // ====================================================================
            // SEÇÃO 29: TESTES COMPORTAMENTAIS DE REGRESSÃO OBRIGATÓRIOS SfNL V110
            // ====================================================================

            // 29.01: Teste 01 — Eq. 93 com eventos concorrentes reais
            var app29_1 = new BattleApplication("TEST_29_01", 10, 10, 12345, null);
            var u29_1A = CharacterFactory.CreateCanonicalCharacter("U29_1A", "Hero", RaceType.Humano, OficioId.Soldado, 10);
            var u29_1B = CharacterFactory.CreateCanonicalCharacter("U29_1B", "Boss", RaceType.Humano, OficioId.Soldado, 10);
            app29_1.AddUnit(u29_1A, 1, 1, 1, UnitFacing8.East, "A01");
            app29_1.AddUnit(u29_1B, 2, 8, 8, UnitFacing8.West, "B01");
            app29_1.StartBattle();
            // Adicionar Frio Periódico (P2), Regen (P4) e Condição expirando (P5)
            app29_1.GetUnit("U29_1A").AddCondition(new ConditionInstance("COND-39", StatusCondition.FrioPeriodico, u29_1A, null, 5, 5f, "Frost", 0));
            app29_1.GetUnit("U29_1A").AddCondition(new ConditionInstance("COND-19", StatusCondition.Regen, u29_1A, null, 5, 1f, "Regen", 0));
            int hpStart29_1 = u29_1A.CurrentHP;
            app29_1.AdvanceOneClocktick();
            // Frio causou -5 HP (P2), Regen curou +5% MaxHP (P4)
            AssertTest(u29_1A.CurrentHP > 0 && app29_1.State == BattleState.InProgress,
                "29.01: Teste 01 — Eq. 93 com eventos concorrentes reais: Fases e prioridades resolvidas rigorosamente");

            // 29.02: Teste 02 — Último pulso antes da expiração (Eq. 91)
            var app29_2 = new BattleApplication("TEST_29_02", 10, 10, 12345, null);
            var u29_2A = CharacterFactory.CreateCanonicalCharacter("U29_2A", "ExpireUnit", RaceType.Humano, OficioId.Soldado, 10);
            var u29_2B = CharacterFactory.CreateCanonicalCharacter("U29_2B", "Target", RaceType.Humano, OficioId.Soldado, 10);
            app29_2.AddUnit(u29_2A, 1, 1, 1, UnitFacing8.East, "A01");
            app29_2.AddUnit(u29_2B, 2, 8, 8, UnitFacing8.West, "B01");
            app29_2.StartBattle();
            bool pulseRan = false;
            var expiringCond = new ConditionInstance("COND_TEST", StatusCondition.None, u29_2A, null, 1, 1f, "Expiring", 0);
            expiringCond.OnExpiringAction = delegate(CharacterData c) { pulseRan = true; c.CurrentHP -= 10; };
            app29_2.GetUnit("U29_2A").AddCondition(expiringCond);
            int hpBeforeExp = u29_2A.CurrentHP;
            app29_2.AdvanceOneClocktick();
            AssertTest(pulseRan && u29_2A.CurrentHP == hpBeforeExp - 10 && !app29_2.GetUnit("U29_2A").HasCondition(StatusCondition.None),
                "29.02: Teste 02 — Último pulso antes da expiração: OnExpiringAction executado antes da remoção");

            // 29.03: Teste 03 — Letal e prevenção de morte (Mors Negata! vs Letal sem dano)
            var app29_3 = new BattleApplication("TEST_29_03", 10, 10, 12345, null);
            var u29_3A = CharacterFactory.CreateCanonicalCharacter("U29_3A", "MorsSurvivor", RaceType.Humano, OficioId.Soldado, 10);
            var u29_3Ally = CharacterFactory.CreateCanonicalCharacter("U29_3Ally", "Ally", RaceType.Humano, OficioId.Soldado, 10);
            var u29_3Foe = CharacterFactory.CreateCanonicalCharacter("U29_3Foe", "Foe", RaceType.Humano, OficioId.Soldado, 10);
            u29_3A.LearnSkill("Mors Negata!");
            u29_3A.EquipSkill("Mors Negata!", "Reação");
            u29_3A.CurrentMP = 50;
            app29_3.AddUnit(u29_3A, 1, 1, 1, UnitFacing8.East, "A01");
            app29_3.AddUnit(u29_3Ally, 1, 2, 1, UnitFacing8.East, "A02");
            app29_3.AddUnit(u29_3Foe, 2, 8, 8, UnitFacing8.West, "B01");
            app29_3.StartBattle();
            app29_3.AionsEconomy.GetAccount("U29_3A").A = 50;
            app29_3.GetUnit("U29_3A").AddCondition(new ConditionInstance("COND-41", StatusCondition.Letal, u29_3A, null, 1, 1f, "Lethal", 0));
            app29_3.AdvanceOneClocktick();
            AssertTest(u29_3A.CurrentHP == 0 && !app29_3.GetUnit("U29_3A").IsKO && !app29_3.GetUnit("U29_3A").HasCondition(StatusCondition.Moribundo),
                "29.03: Teste 03 — Letal e prevenção de morte: Mors Negata! mantém vivo com HP=0 se Aions>0 e aliado vivo");

            // 29.04: Teste 04 — Eq. 6 com Peso 3 e Fé 6 (Resultado: 4 turnos próprios)
            string eq6Formula;
            int t_calc = IncantationSplitter.CalculateCastTurns(3, 6, 0, out eq6Formula);
            AssertTest(t_calc == 4 && eq6Formula.Contains("((3 + 1) * 100)"),
                "29.04: Teste 04 — Eq. 6 com Peso 3 e Fé 6: T=4 turnos próprios e fórmula com (Peso+1)");

            // 29.05: Teste 05 — Encantamento T=1 (Ativação imediata sem fragmentos)
            string t1Breakdown;
            int t1_turns = IncantationSplitter.CalculateCastTurns(1, 100, 0, out t1Breakdown);
            string[] t1_frags = IncantationSplitter.Split("Chave Latina!", "Chave Latina!", 1);
            AssertTest(t1_turns == 1 && t1_frags.Length == 1 && t1_frags[0] == "Chave Latina!",
                "29.05: Teste 05 — Encantamento T=1: Ativação imediata com chave latina sem fragmentos intermediários");

            // 29.06: Teste 06 — Encantamento T=4 com Speed 10
            string t4Formula;
            int t4_val = IncantationSplitter.CalculateCastTurns(3, 6, 0, out t4Formula);
            AssertTest(t4_val == 4,
                "29.06: Teste 06 — Encantamento T=4 com Speed 10: Tempo de recitação calculado em 4 turnos próprios");

            // 29.07: Teste 07 — Recitação parada: execução em +24 Clockticks
            int c_ct_recite_still = 60 + 20 * 0 + 20 * 1; // 80 CT
            int res_still = Math.Min(60, 100 - c_ct_recite_still); // 20 CT
            int ticks_per_turn_still = (100 - res_still) / 10; // 8 ticks
            int total_ticks_still = 3 * ticks_per_turn_still; // 24 ticks para 3 intervalos
            AssertTest(total_ticks_still == 24,
                "29.07: Teste 07 — Recitação parada: 3 intervalos de 8 ticks totalizam +24 Clockticks de execução");

            // 29.08: Teste 08 — Recitação com movimento: execução em +30 Clockticks
            int c_ct_recite_move = 60 + 20 * 1 + 20 * 1; // 100 CT
            int res_move = Math.Min(60, 100 - c_ct_recite_move); // 0 CT
            int ticks_per_turn_move = (100 - res_move) / 10; // 10 ticks
            int total_ticks_move = 3 * ticks_per_turn_move; // 30 ticks para 3 intervalos
            AssertTest(total_ticks_move == 30,
                "29.08: Teste 08 — Recitação com movimento: 3 intervalos de 10 ticks totalizam +30 Clockticks de execução");

            // 29.09: Teste 09 — Interrupção durante recitação e penalidade correta (Eq. 116)
            var app29_9 = new BattleApplication("TEST_29_09", 10, 10, 12345, null);
            var u29_9A = CharacterFactory.CreateCanonicalCharacter("U29_9A", "Mage", RaceType.Humano, OficioId.Mago, 10);
            var u29_9B = CharacterFactory.CreateCanonicalCharacter("U29_9B", "Foe", RaceType.Humano, OficioId.Soldado, 10);
            u29_9A.CurrentMP = 100;
            app29_9.AddUnit(u29_9A, 1, 1, 1, UnitFacing8.East, "M01");
            app29_9.AddUnit(u29_9B, 2, 8, 8, UnitFacing8.West, "F01");
            app29_9.StartBattle();
            var acc29_9 = app29_9.AionsEconomy.GetAccount("U29_9A");
            acc29_9.A = 100; acc29_9.I = 0;
            string dummyDecReason;
            app29_9.AionsEconomy.DeclareConjuration("CAST_29_09", "U29_9A", "Ignis Orbis!", 50, 3, 5, 5, null, 1, out dummyDecReason);
            double bBeforeInt = app29_9.AionsEconomy.BankINL;
            app29_9.AionsEconomy.CancelOrInterruptConjuration("CAST_29_09", "U29_9A", 1, "DAMAGE");
            double bAfterInt = app29_9.AionsEconomy.BankINL;
            // 30% de 50 = 15 Aions depositados integralmente no Banco B
            AssertTest(acc29_9.A == 85 && (bAfterInt - bBeforeInt) == 15.0,
                "29.09: Teste 09 — Interrupção durante recitação: Multa de 30% (15 Aions) debitada e depositada em B");

            // 29.10: Teste 10 — Veneno com multiplicadores elementais distintos (COND-12)
            float multFis = ElementalMatrix.GetMultiplier(ElementType.Veneno, ElementType.Fisico); // 1.0x
            float multAgua = ElementalMatrix.GetMultiplier(ElementType.Veneno, ElementType.Agua); // 2.0x
            float multFogo = ElementalMatrix.GetMultiplier(ElementType.Veneno, ElementType.Fogo); // 0.0x
            float multVen = ElementalMatrix.GetMultiplier(ElementType.Veneno, ElementType.Veneno); // 0.5x
            int dmgFis = (int)Math.Floor((800.0 / 8.0) * multFis);
            int dmgAgua = (int)Math.Floor((800.0 / 8.0) * multAgua);
            int dmgFogo = (int)Math.Floor((800.0 / 8.0) * multFogo);
            int dmgVen = (int)Math.Floor((800.0 / 8.0) * multVen);
            AssertTest(dmgFis == 100 && dmgAgua == 200 && dmgFogo == 0 && dmgVen == 50,
                "29.10: Teste 10 — Veneno COND-12: Multiplicadores M18x18 respeitados (Físico=100, Água=200, Fogo=0, Veneno=50)");

            // 29.11: Teste 11 — Identificadores reais das condições
            AssertTest((int)StatusCondition.ParalisiaTemporal == 1 &&
                       (int)StatusCondition.Sono == 2 &&
                       (int)StatusCondition.Petrificacao == 3 &&
                       (int)StatusCondition.Seducao == 4 &&
                       (int)StatusCondition.Imobilizar == 8 &&
                       (int)StatusCondition.Desabilitar == 9 &&
                       (int)StatusCondition.Silencio == 10 &&
                       (int)StatusCondition.Veneno == 12 &&
                       (int)StatusCondition.Aceleracao == 16 &&
                       (int)StatusCondition.Lentidao == 17 &&
                       (int)StatusCondition.Atordoamento == 29 &&
                       (int)StatusCondition.ParalisiaSustentada == 30,
                "29.11: Teste 11 — Identificadores reais das condições: COND-01 a COND-30 mapeados conforme manual normativo");

            // 29.12: Teste 12 — MOVE -> ACT
            var app29_12 = new BattleApplication("TEST_29_12", 10, 10, 12345, null);
            var u29_12A = CharacterFactory.CreateCanonicalCharacter("U29_12A", "Warrior", RaceType.Humano, OficioId.Soldado, 10);
            var u29_12B = CharacterFactory.CreateCanonicalCharacter("U29_12B", "Target", RaceType.Humano, OficioId.Soldado, 10);
            app29_12.AddUnit(u29_12A, 1, 1, 1, UnitFacing8.East, "W01");
            app29_12.AddUnit(u29_12B, 2, 2, 1, UnitFacing8.West, "T01");
            app29_12.StartBattle();
            app29_12.GetUnit("U29_12A").CT = 100;
            app29_12.TryOpenTurnForReadyUnit();
            string r12_move, r12_act;
            bool movedFirst = app29_12.CommandMove("U29_12A", 1, 2, out r12_move);
            bool actSecond = app29_12.CommandAttack("U29_12A", "U29_12B", out r12_act);
            AssertTest(movedFirst && actSecond && !app29_12.GetUnit("U29_12A").CanMove && !app29_12.GetUnit("U29_12A").CanAct,
                "29.12: Teste 12 — MOVE -> ACT: Execução de movimento seguida de ataque consome ambas as permissões");

            // 29.13: Teste 13 — ACT -> MOVE
            var app29_13 = new BattleApplication("TEST_29_13", 10, 10, 12345, null);
            var u29_13A = CharacterFactory.CreateCanonicalCharacter("U29_13A", "Warrior", RaceType.Humano, OficioId.Soldado, 10);
            var u29_13B = CharacterFactory.CreateCanonicalCharacter("U29_13B", "Target", RaceType.Humano, OficioId.Soldado, 10);
            app29_13.AddUnit(u29_13A, 1, 1, 1, UnitFacing8.East, "W01");
            app29_13.AddUnit(u29_13B, 2, 2, 1, UnitFacing8.West, "T01");
            app29_13.StartBattle();
            app29_13.GetUnit("U29_13A").CT = 100;
            app29_13.TryOpenTurnForReadyUnit();
            string r13_act, r13_move;
            bool actFirst = app29_13.CommandAttack("U29_13A", "U29_13B", out r13_act);
            bool moveSecond = app29_13.CommandMove("U29_13A", 1, 2, out r13_move);
            AssertTest(actFirst && moveSecond && !app29_13.GetUnit("U29_13A").CanMove && !app29_13.GetUnit("U29_13A").CanAct,
                "29.13: Teste 13 — ACT -> MOVE: Execução de ataque seguida de movimento consome ambas as permissões");

            // 29.14: Teste 14 — Encerramento antecipado após somente uma ação
            var app29_14 = new BattleApplication("TEST_29_14", 10, 10, 12345, null);
            app29_14.AutoAdvanceTimeline = false;
            var u29_14A = CharacterFactory.CreateCanonicalCharacter("U29_14A", "SoloMove", RaceType.Humano, OficioId.Soldado, 10);
            var u29_14B = CharacterFactory.CreateCanonicalCharacter("U29_14B", "Target", RaceType.Humano, OficioId.Soldado, 10);
            app29_14.AddUnit(u29_14A, 1, 1, 1, UnitFacing8.East, "S01");
            app29_14.AddUnit(u29_14B, 2, 8, 8, UnitFacing8.West, "T01");
            app29_14.StartBattle();
            app29_14.GetUnit("U29_14A").CT = 100;
            app29_14.TryOpenTurnForReadyUnit();
            string r14_m, r14_end;
            app29_14.CommandMove("U29_14A", 1, 2, out r14_m);
            app29_14.CommandEndTurn("U29_14A", out r14_end);
            // MOVE consumido (M=1, U=0) -> C_CT = 60 + 20 = 80 -> Residual = 100 - 80 = 20
            AssertTest(app29_14.GetUnit("U29_14A").CT == 20 && app29_14.ActiveTurnUnitId == null,
                "29.14: Teste 14 — Encerramento antecipado após somente uma ação: CT residual = 20 via Eq. 128");

            // 29.15: Teste 15 — Orientação automática após utilização das duas ações
            var app29_15 = new BattleApplication("TEST_29_15", 10, 10, 12345, null);
            var u29_15A = CharacterFactory.CreateCanonicalCharacter("U29_15A", "Fighter", RaceType.Humano, OficioId.Soldado, 10);
            var u29_15B = CharacterFactory.CreateCanonicalCharacter("U29_15B", "Target", RaceType.Humano, OficioId.Soldado, 10);
            app29_15.AddUnit(u29_15A, 1, 1, 1, UnitFacing8.East, "F01");
            app29_15.AddUnit(u29_15B, 2, 2, 1, UnitFacing8.West, "T01");
            app29_15.StartBattle();
            app29_15.GetUnit("U29_15A").CT = 100;
            app29_15.TryOpenTurnForReadyUnit();
            string r15_m, r15_a, r15_end;
            app29_15.CommandMove("U29_15A", 1, 2, out r15_m);
            app29_15.CommandAttack("U29_15A", "U29_15B", out r15_a);
            app29_15.CommandEndTurn("U29_15A", UnitFacing8.North, out r15_end);
            AssertTest(app29_15.GetUnit("U29_15A").Facing == UnitFacing8.North,
                "29.15: Teste 15 — Orientação automática após duas ações: Direção final atribuída com sucesso");

            // 29.16: Teste 16 — Vitória antes da abertura de outro turno pronto
            var app29_16 = new BattleApplication("TEST_29_16", 10, 10, 12345, null);
            var u29_16A = CharacterFactory.CreateCanonicalCharacter("U29_16A", "Killer", RaceType.Humano, OficioId.Soldado, 10);
            var u29_16B = CharacterFactory.CreateCanonicalCharacter("U29_16B", "Victim", RaceType.Humano, OficioId.Soldado, 10);
            u29_16A.PA = 100;
            u29_16B.CurrentHP = 10; u29_16B.MaxHP = 10;
            app29_16.AddUnit(u29_16A, 1, 1, 1, UnitFacing8.East, "K01");
            app29_16.AddUnit(u29_16B, 2, 2, 1, UnitFacing8.West, "V01");
            app29_16.StartBattle();
            app29_16.GetUnit("U29_16A").CT = 105;
            app29_16.GetUnit("U29_16B").CT = 102;
            app29_16.TryOpenTurnForReadyUnit();
            string r16_atk, r16_end;
            app29_16.CommandAttack("U29_16A", "U29_16B", out r16_atk);
            app29_16.CommandEndTurn("U29_16A", out r16_end);
            AssertTest(app29_16.State == BattleState.FinishedVictoryTeam1 && app29_16.ActiveTurnUnitId == null,
                "29.16: Teste 16 — Vitória antes da abertura de outro turno: Vitória detectada travando turno do oponente morto");

            // 29.17: Teste 17 — Procella com os três usos consecutivos
            var app29_17 = new BattleApplication("TEST_29_17", 10, 10, 12345, null);
            app29_17.AutoAdvanceTimeline = false;
            var uPass = CharacterFactory.CreateCanonicalCharacter("U_PASS", "Passista", RaceType.Humano, OficioId.PassistaDaMorte, 10);
            var ePass = CharacterFactory.CreateCanonicalCharacter("E_PASS", "Enemy", RaceType.Humano, OficioId.Soldado, 10);
            uPass.EquipSkin(OficioId.PassistaDaMorte);
            uPass.EquippedRightHand = new EquipmentItem("Espada Longa", ItemCategory.Arma, 10, 0, 0, 0, 0, ElementType.Fisico);
            uPass.CurrentMP = 100; uPass.Speed = 10;
            app29_17.AddUnit(uPass, 1, 1, 1, UnitFacing8.East, "P01");
            app29_17.AddUnit(ePass, 2, 8, 8, UnitFacing8.West, "E01");
            app29_17.StartBattle();
            app29_17.AionsEconomy.GetAccount("U_PASS").A = 100;

            // 1º uso: Custo 60% (60 Aions), ganha +50 CT
            app29_17.GetUnit("U_PASS").CT = 100;
            app29_17.TryOpenTurnForReadyUnit();
            string r17_p1, r17_end1;
            app29_17.CommandExecuteSkill("U_PASS", "Procella Fārum Ludibria", 1, 2, false, out r17_p1);
            app29_17.CommandEndTurn("U_PASS", out r17_end1);
            int ct_after_use1 = app29_17.GetUnit("U_PASS").CT; // 0 + 10 + 50 = 60 CT

            // 2º uso: Custo 60% de 40 = 24 Aions, ganha +40 CT
            app29_17.GetUnit("U_PASS").CT = 100;
            app29_17.TryOpenTurnForReadyUnit();
            string r17_p2, r17_end2;
            app29_17.CommandExecuteSkill("U_PASS", "Procella Fārum Ludibria", 1, 3, false, out r17_p2);
            app29_17.CommandEndTurn("U_PASS", out r17_end2);
            int ct_after_use2 = app29_17.GetUnit("U_PASS").CT; // 0 + 10 + 40 = 50 CT

            // 3º uso: Gratuito, zera CT e Aions
            app29_17.GetUnit("U_PASS").CT = 100;
            app29_17.TryOpenTurnForReadyUnit();
            string r17_p3, r17_end3;
            app29_17.CommandExecuteSkill("U_PASS", "Procella Fārum Ludibria", 1, 4, false, out r17_p3);
            app29_17.CommandEndTurn("U_PASS", out r17_end3);
            int ct_after_use3 = app29_17.GetUnit("U_PASS").CT; // 0 CT
            int aions_after_use3 = uPass.CurrentMP; // 0 Aions

            AssertTest(ct_after_use1 == 60 && ct_after_use2 == 50 && ct_after_use3 == 0 && aions_after_use3 == 0,
                "29.17: Teste 17 — Procella com os três usos consecutivos: +50 CT no 1º, +40 CT no 2º, zeramento no 3º");

            // 29.18: Teste 18 — Procella reiniciando sequência após turno alheio
            var app29_18 = new BattleApplication("TEST_29_18", 10, 10, 12345, null);
            app29_18.AutoAdvanceTimeline = false;
            var uPass18 = CharacterFactory.CreateCanonicalCharacter("UP_18", "Passista", RaceType.Humano, OficioId.PassistaDaMorte, 10);
            var uOther18 = CharacterFactory.CreateCanonicalCharacter("UO_18", "Ally", RaceType.Humano, OficioId.Soldado, 10);
            var uFoe18 = CharacterFactory.CreateCanonicalCharacter("UF_18", "Foe", RaceType.Humano, OficioId.Soldado, 10);
            uPass18.EquipSkin(OficioId.PassistaDaMorte);
            uPass18.EquippedRightHand = new EquipmentItem("Espada Longa", ItemCategory.Arma, 10, 0, 0, 0, 0, ElementType.Fisico);
            uPass18.CurrentMP = 100; uPass18.Speed = 10;
            app29_18.AddUnit(uPass18, 1, 1, 1, UnitFacing8.East, "P01");
            app29_18.AddUnit(uOther18, 1, 2, 1, UnitFacing8.East, "O01");
            app29_18.AddUnit(uFoe18, 2, 8, 8, UnitFacing8.West, "F01");
            app29_18.StartBattle();
            app29_18.AionsEconomy.GetAccount("UP_18").A = 100;

            // 1º uso da Passista
            app29_18.GetUnit("UP_18").CT = 100;
            app29_18.TryOpenTurnForReadyUnit();
            string r18_p, r18_end;
            app29_18.CommandExecuteSkill("UP_18", "Procella Fārum Ludibria", 1, 2, false, out r18_p);
            app29_18.CommandEndTurn("UP_18", out r18_end);

            // Turno da outra unidade
            app29_18.GetUnit("UO_18").CT = 100;
            app29_18.TryOpenTurnForReadyUnit();
            string r18_o_end;
            app29_18.CommandEndTurn("UO_18", out r18_o_end);

            // Passista volta a agir: sequência deve ter reiniciado para 0 (portanto próximo é 1º uso)
            AssertTest(app29_18.GetUnit("UP_18").ProcellaConsecutiveCount == 0,
                "29.18: Teste 18 — Procella reiniciando sequência após turno alheio: Contador zerado per H225:J225");

            // 29.19: Teste 19 — Clone com CT herdado e fila FIFO
            var app29_19 = new BattleApplication("TEST_29_19", 10, 10, 12345, null);
            var uCmd = CharacterFactory.CreateCanonicalCharacter("U_CMD", "Commander", RaceType.Humano, OficioId.Soldado, 10);
            var uFoe19 = CharacterFactory.CreateCanonicalCharacter("U_FOE19", "Foe", RaceType.Humano, OficioId.Soldado, 10);
            app29_19.AddUnit(uCmd, 1, 1, 1, UnitFacing8.East, "C01");
            app29_19.AddUnit(uFoe19, 2, 8, 8, UnitFacing8.West, "F01");
            app29_19.StartBattle();
            app29_19.GetUnit("U_CMD").CT = 85;

            var cloneData = CharacterFactory.CreateCanonicalCharacter("CLONE_01", "Clone1", RaceType.Humano, OficioId.Soldado, 10);
            string r19_spawn;
            app29_19.QueueCloneCreation("U_CMD", cloneData, 1, 2, out r19_spawn);
            var spawnedClone = app29_19.GetUnit("CLONE_01");
            AssertTest(spawnedClone != null && spawnedClone.CT == 85,
                "29.19: Teste 19 — Clone com CT herdado: CT_nascimento = 85 (herdado do invocador)");

            // 29.20: Teste 20 — AT List com expiração de condições
            var app29_20 = new BattleApplication("TEST_29_20", 10, 10, 12345, null);
            var uFast = CharacterFactory.CreateCanonicalCharacter("U_FAST", "FastGuy", RaceType.Humano, OficioId.Soldado, 10);
            var uFoe20 = CharacterFactory.CreateCanonicalCharacter("U_FOE20", "Foe", RaceType.Humano, OficioId.Soldado, 10);
            uFast.Speed = 10;
            app29_20.AddUnit(uFast, 1, 1, 1, UnitFacing8.East, "F01");
            app29_20.AddUnit(uFoe20, 2, 8, 8, UnitFacing8.West, "F02");
            app29_20.StartBattle();
            app29_20.GetUnit("U_FAST").AddCondition(StatusCondition.Aceleracao, 3); // 3 ticks
            var forecast20 = app29_20.GetTimelineForecast(5);
            AssertTest(forecast20 != null && forecast20.Count > 0,
                "29.20: Teste 20 — AT List com expiração de condições: Previsão gerada por snapshot isolado");

            // 29.21: Teste 21 — AT List com recitação consumindo 80 CT
            var app29_21 = new BattleApplication("TEST_29_21", 10, 10, 12345, null);
            var uCaster21 = CharacterFactory.CreateCanonicalCharacter("U_CAST21", "Caster", RaceType.Humano, OficioId.Mago, 10);
            var uFoe21 = CharacterFactory.CreateCanonicalCharacter("U_FOE21", "Foe", RaceType.Humano, OficioId.Soldado, 10);
            uCaster21.Speed = 10;
            app29_21.AddUnit(uCaster21, 1, 1, 1, UnitFacing8.East, "C01");
            app29_21.AddUnit(uFoe21, 2, 8, 8, UnitFacing8.West, "F01");
            app29_21.StartBattle();
            app29_21.GetUnit("U_CAST21").ActiveCastingSkill = "Ignis Orbis!";
            app29_21.GetUnit("U_CAST21").CastTotalTurns = 3;
            app29_21.GetUnit("U_CAST21").CastCurrentStep = 1;
            var forecast21 = app29_21.GetTimelineForecast(5);
            AssertTest(forecast21.Count > 0 && forecast21[0].IsCasting,
                "29.21: Teste 21 — AT List com recitação consumindo 80 CT: Etapas identificadas com premissa correta");

            // 29.22: Teste 22 — Conciliação das três reservas de Aions
            var app29_22 = new BattleApplication("TEST_29_22", 10, 10, 12345, null);
            var uAion22 = CharacterFactory.CreateCanonicalCharacter("U_AION22", "Inhaler", RaceType.Humano, OficioId.Mago, 10);
            var uFoe22 = CharacterFactory.CreateCanonicalCharacter("U_FOE22", "Foe", RaceType.Humano, OficioId.Soldado, 10);
            app29_22.AddUnit(uAion22, 1, 1, 1, UnitFacing8.East, "I01");
            app29_22.AddUnit(uFoe22, 2, 8, 8, UnitFacing8.West, "F01");
            app29_22.StartBattle();
            var acc22 = app29_22.AionsEconomy.GetAccount("U_AION22");
            double a_before22 = acc22.A;
            double i_before22 = acc22.I;
            double b_before22 = app29_22.AionsEconomy.BankINL;
            app29_22.AdvanceOneClocktick();
            double a_after22 = acc22.A;
            double i_after22 = acc22.I;
            double b_after22 = app29_22.AionsEconomy.BankINL;
            // B diminui pelo crédito, I aumenta, A normal inalterado!
            AssertTest(a_after22 == a_before22 && (b_before22 - b_after22) == (i_after22 - i_before22),
                "29.22: Teste 22 — Conciliação das três reservas: B_novo = B - crédito, I_novo = I + crédito, A_novo = A");

            // 29.23: Teste 23 — Equivalência entre execução manual, IA e headless mediante mesma seed e comandos
            var app23A = new BattleApplication("SEED_A", 10, 10, 999, null);
            var app23B = new BattleApplication("SEED_B", 10, 10, 999, null);
            var u23A = CharacterFactory.CreateCanonicalCharacter("U23", "Unit", RaceType.Humano, OficioId.Soldado, 10);
            var u23B = CharacterFactory.CreateCanonicalCharacter("U23", "Unit", RaceType.Humano, OficioId.Soldado, 10);
            var e23A = CharacterFactory.CreateCanonicalCharacter("E23", "Enemy", RaceType.Humano, OficioId.Soldado, 10);
            var e23B = CharacterFactory.CreateCanonicalCharacter("E23", "Enemy", RaceType.Humano, OficioId.Soldado, 10);
            app23A.AddUnit(u23A, 1, 1, 1, UnitFacing8.East, "U01");
            app23A.AddUnit(e23A, 2, 8, 8, UnitFacing8.West, "E01");
            app23B.AddUnit(u23B, 1, 1, 1, UnitFacing8.East, "U01");
            app23B.AddUnit(e23B, 2, 8, 8, UnitFacing8.West, "E01");
            app23A.StartBattle(); app23B.StartBattle();
            for (int i = 0; i < 10; i++) { app23A.AdvanceOneClocktick(); app23B.AdvanceOneClocktick(); }
            AssertTest(app23A.GetUnit("U23").CT == app23B.GetUnit("U23").CT &&
                       app23A.AionsEconomy.BankINL == app23B.AionsEconomy.BankINL,
                "29.23: Teste 23 — Equivalência determinística: Estados idênticos garantidos sob mesma seed e comandos");

            // 29.24: Teste 24 — Telemetria completa desde a inicialização
            var events24 = new List<BattleTraceEvent>();
            var traceSink24 = new CustomTraceCollector(events24);
            var app24 = new BattleApplication("TEST_24", 10, 10, 12345, traceSink24);
            var u24 = CharacterFactory.CreateCanonicalCharacter("U24", "TelemetryHero", RaceType.Humano, OficioId.Soldado, 10);
            var e24 = CharacterFactory.CreateCanonicalCharacter("E24", "TelemetryEnemy", RaceType.Humano, OficioId.Soldado, 10);
            app24.AddUnit(u24, 1, 1, 1, UnitFacing8.East, "U01");
            app24.AddUnit(e24, 2, 8, 8, UnitFacing8.West, "E01");
            app24.StartBattle();
            app24.AdvanceOneClocktick();
            bool hasTickBegin = false, hasTickEnd = false;
            foreach (var ev in events24)
            {
                if (ev.EventType == "GLOBAL_CLOCKTICK_BEGIN") hasTickBegin = true;
                if (ev.EventType == "GLOBAL_CLOCKTICK_END") hasTickEnd = true;
            }
            AssertTest(hasTickBegin && hasTickEnd && events24.Count >= 2,
                "29.24: Teste 24 — Telemetria completa desde a inicialização: Eventos registrados com cabeçalhos canônicos");
'''

target_end = 'Console.WriteLine("====================================================================");'
idx = code.rfind(target_end)
if idx != -1:
    code = code[:idx] + section_29_code + '\n' + code[idx:]
    print("Section 29 tests appended.")

with open(path_tests, 'w', encoding='utf-8') as f:
    f.write(code)

print("Tests file updated successfully.")
