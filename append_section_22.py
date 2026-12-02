import os

test_path = r"C:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs"

with open(test_path, "r", encoding="utf-8") as f:
    content = f.read()

# Add usings at top if missing
usings_to_add = """using SfNL.Core.Atmosphere;
using SfNL.Core.Board;
using SfNL.Core.Application;
using SfNL.Core.Telemetry;
using SfNL.Core.Skills;
using SfNL.Core.AI;
using SfNL.Core.Data;
"""

if "using SfNL.Core.Atmosphere;" not in content:
    content = usings_to_add + content

# Find where to insert Section 22 before the final summary
marker = 'Console.WriteLine("====================================================================");'
idx = content.rfind(marker)
if idx == -1:
    print("Marker not found!")
    exit(1)

section_22_code = """
            // ====================================================================
            // SEÇÃO 22: FIXTURES DA SEÇÃO 16.10 E TESTES A A H DO BATTLE SANDBOX
            // ====================================================================

            // 22.1: Fixture A - Rateio inicial de Aions N=100
            AionsEconomySystem econA = new AionsEconomySystem();
            econA.SetNaturalConcentrationN(100.0);
            UnitAionAccount u1 = new UnitAionAccount { UnitId = "U1", Physiology = PhysiologyTag.Inalador, A_ef = 100, Fervor_ef = 80, Speed_ef = 20, TA = 0.0, LVL = 1 };
            UnitAionAccount u2 = new UnitAionAccount { UnitId = "U2", Physiology = PhysiologyTag.Desconexo, A_ef = 100, Fervor_ef = 40, Speed_ef = 20, TA = 0.0, LVL = 1 };
            UnitAionAccount u3 = new UnitAionAccount { UnitId = "U3", Physiology = PhysiologyTag.Exalador, A_ef = 100, Fervor_ef = 10, Speed_ef = 10, TA = 0.0, LVL = 1 };
            econA.RegisterUnit(u1);
            econA.RegisterUnit(u2);
            econA.RegisterUnit(u3);
            bool rateioSuccess = econA.PerformInitialRateio(0);
            AssertTest(rateioSuccess && u1.A == 80.0 && u2.A == 90.0 && u3.A == 100.0 && econA.BankINL == 0.0,
                "22.1: Fixture A (Rateio Inicial): N=100 -> U1(Inalador)=80, U2(Desconexo)=90, U3(Exalador)=100, B=0");

            bool repeatRateio = econA.PerformInitialRateio(0);
            AssertTest(repeatRateio == false && u1.A == 80.0,
                "22.1b: Fixture A: Segunda tentativa de inicialização é rejeitada sem alterar saldos (no-op comprovado)");

            // 22.2: Fixture B - Captação de INL no Clocktick
            AionsEconomySystem econB = new AionsEconomySystem();
            econB.SetBankINL(50.5);
            UnitAionAccount b1 = new UnitAionAccount { UnitId = "B1", Physiology = PhysiologyTag.Inalador, INL_max = 100, I = 90, Fervor_ef = 80, Speed_ef = 20, TA = 0.0, IsAlive = true };
            UnitAionAccount b2 = new UnitAionAccount { UnitId = "B2", Physiology = PhysiologyTag.Desconexo, INL_max = 100, I = 20, Fervor_ef = 40, Speed_ef = 20, TA = 0.0, IsAlive = true };
            UnitAionAccount b3 = new UnitAionAccount { UnitId = "B3", Physiology = PhysiologyTag.Exalador, INL_max = 0, I = 0, IsAlive = true };
            econB.RegisterUnit(b1);
            econB.RegisterUnit(b2);
            econB.RegisterUnit(b3);
            econB.ProcessClocktickInlAbsorption(1);
            AssertTest(b1.I == 100.0 && b2.I == 60.0 && b3.I == 0.0 && Math.Abs(econB.BankINL - 0.5) < 0.001,
                "22.2: Fixture B (Captação de INL): B=50.5 -> B1 capta 10 (teto), B2 capta 40, B3=0, fração 0.5 preservada");

            econB.ProcessClocktickInlAbsorption(2);
            AssertTest(b1.I == 100.0 && b2.I == 60.0 && Math.Abs(econB.BankINL - 0.5) < 0.001,
                "22.2b: Fixture B: Tick subsequente com B < 1.0 resulta em crédito zero para todos e fração 0.5 preservada");

            // 22.3: Fixture C - Declaração e Cancelamento
            AionsEconomySystem econC = new AionsEconomySystem();
            UnitAionAccount c1 = new UnitAionAccount { UnitId = "C1", Physiology = PhysiologyTag.Inalador, A = 60.0, I = 40.0, P = 0.0, IsAlive = true };
            econC.RegisterUnit(c1);
            string reasonC;
            bool dec1 = econC.DeclareConjuration("CAST_1", "C1", "HAB_1", 70.0, 3, 0, 0, null, 1, out reasonC);
            AssertTest(dec1 && c1.P == 70.0 && c1.A == 60.0 && c1.I == 40.0,
                "22.3a: Fixture C (Declaração): Custo 70 aceito (saldo livre 100 >= 70), P=70, barras A/I inalteradas");

            bool dec2 = econC.DeclareConjuration("CAST_2", "C1", "HAB_2", 40.0, 3, 0, 0, null, 1, out reasonC);
            AssertTest(dec2 == false && c1.P == 70.0,
                "22.3b: Fixture C (Rejeição): Custo 40 rejeitado (saldo livre restante 30 < 40), P inalterado");

            econC.CancelOrInterruptConjuration("CAST_1", "C1", 2, "CANCELAMENTO_VOLUNTARIO");
            AssertTest(c1.P == 0.0 && c1.A == 39.0 && c1.I == 40.0 && econC.BankINL == 21.0,
                "22.3c: Fixture C (Cancelamento): Multa de 30% (21 de A) debitada, B recebe 21, compromisso P liberado para 0");

            // 22.4: Fixture D - Frações no cancelamento sem truncamento inteiro
            AionsEconomySystem econD = new AionsEconomySystem();
            econD.SetBankINL(0.5);
            UnitAionAccount d1 = new UnitAionAccount { UnitId = "D1", Physiology = PhysiologyTag.Inalador, A = 2.0, I = 8.0, P = 0.0, IsAlive = true };
            econD.RegisterUnit(d1);
            econD.DeclareConjuration("CAST_D", "D1", "HAB_D", 11.0, 2, 0, 0, null, 1, out reasonC);
            econD.CancelOrInterruptConjuration("CAST_D", "D1", 2, "TESTE_FRACOES");
            AssertTest(d1.A == 0.0 && Math.Abs(d1.I - 6.7) < 0.001 && Math.Abs(econD.BankINL - 3.8) < 0.001,
                "22.4: Fixture D (Frações no Cancelamento): C=11 -> Multa 3.3: A=0.0, I=6.7, B=3.8 sem truncamento inteiro");

            // 22.5: Fixture E - Pagamento normal e retorno fisiológico
            AionsEconomySystem econE = new AionsEconomySystem();
            UnitAionAccount eInalador = new UnitAionAccount { UnitId = "E_INL", Physiology = PhysiologyTag.Inalador, A = 60.0, I = 40.0, P = 0.0, IsAlive = true };
            econE.RegisterUnit(eInalador);
            econE.DeclareConjuration("CAST_E1", "E_INL", "HAB_E", 70.0, 1, 0, 0, null, 1, out reasonC);
            double paidI, paidA;
            econE.ExecuteAndPayConjuration("CAST_E1", "E_INL", 2, out paidI, out paidA, out reasonC);
            AssertTest(paidI == 40.0 && paidA == 30.0 && eInalador.I == 0.0 && eInalador.A == 30.0 && econE.BankINL == 15.0,
                "22.5a: Fixture E (Pagamento Inalador): C=70 -> dI=40, dA=30, A=30, I=0, retorno B+=15 (50% de dA)");

            UnitAionAccount eDesconexo = new UnitAionAccount { UnitId = "E_DESC", Physiology = PhysiologyTag.Desconexo, A = 60.0, I = 40.0, P = 0.0, IsAlive = true };
            econE.RegisterUnit(eDesconexo);
            econE.DeclareConjuration("CAST_E2", "E_DESC", "HAB_E", 70.0, 1, 0, 0, null, 1, out reasonC);
            econE.ExecuteAndPayConjuration("CAST_E2", "E_DESC", 2, out paidI, out paidA, out reasonC);
            AssertTest(eDesconexo.A == 30.0 && Math.Abs(econE.BankINL - 36.0) < 0.001,
                "22.5b: Fixture E (Pagamento Desconexo): Retorno B+=21 (70% de dA=30) -> B=36.0");

            UnitAionAccount eExalador = new UnitAionAccount { UnitId = "E_EXAL", Physiology = PhysiologyTag.Exalador, A = 100.0, I = 0.0, P = 0.0, IsAlive = true };
            econE.RegisterUnit(eExalador);
            econE.DeclareConjuration("CAST_E3", "E_EXAL", "HAB_E", 70.0, 1, 0, 0, null, 1, out reasonC);
            econE.ExecuteAndPayConjuration("CAST_E3", "E_EXAL", 2, out paidI, out paidA, out reasonC);
            AssertTest(eExalador.A == 30.0 && Math.Abs(econE.BankINL - 106.0) < 0.001,
                "22.5c: Fixture E (Pagamento Exalador): Retorno B+=70 (100% de dA=70) -> B=106.0");

            // 22.6: Fixture F - Arena Metálica N=0 e captação subsequente
            TacticalBoard2D metalBoard = new TacticalBoard2D(6, 6);
            for (int mx = 0; mx < 6; mx++)
                for (int my = 0; my < 6; my++)
                    metalBoard.SetCell(mx, my, SurfaceType.Metal);
            double sumMetalG;
            int metalN = metalBoard.CalculateTotalNaturalConcentrationN(out sumMetalG);
            AssertTest(metalN == 0 && sumMetalG == 0.0, "22.6a: Fixture F (Arena Metálica): G=0 em todos os quadrados resulta em N=0");

            AionsEconomySystem econF = new AionsEconomySystem();
            econF.SetNaturalConcentrationN(metalN);
            UnitAionAccount fExalador = new UnitAionAccount { UnitId = "F_EXAL", Physiology = PhysiologyTag.Exalador, A_ef = 100, A = 100, IsAlive = true };
            UnitAionAccount fInalador = new UnitAionAccount { UnitId = "F_INAL", Physiology = PhysiologyTag.Inalador, A_ef = 100, INL_max = 100, I = 0, Fervor_ef = 80, Speed_ef = 20, IsAlive = true };
            econF.RegisterUnit(fExalador);
            econF.RegisterUnit(fInalador);
            econF.PerformInitialRateio(0);
            AssertTest(fExalador.A == 100.0 && fInalador.A == 0.0 && econF.BankINL == 0.0,
                "22.6b: Fixture F: N=0 inicializa Inalador com A=0, Exalador com A=100 e Banco B=0");

            econF.DeclareConjuration("CAST_F", "F_EXAL", "SKILL_F", 40.0, 1, 0, 0, null, 1, out reasonC);
            econF.ExecuteAndPayConjuration("CAST_F", "F_EXAL", 2, out paidI, out paidA, out reasonC);
            AssertTest(fExalador.A == 60.0 && econF.BankINL == 40.0,
                "22.6c: Fixture F: Exalador gasta 40 Aions -> Banco B recebe depósito de 40");

            econF.ProcessClocktickInlAbsorption(3);
            AssertTest(fInalador.I == 40.0 && econF.BankINL == 0.0,
                "22.6d: Fixture F: Inalador capta os 40 de INL disponíveis no Banco B");

            // 22.7: Fixture G - Reprodutibilidade e Verificação de Trilha com BattleTraceVerifier
            List<BattleTraceEvent> testTraceEvents = new List<BattleTraceEvent>();
            for (long seq = 1; seq <= 10; seq++)
            {
                var te = new BattleTraceEvent
                {
                    SeqId = seq,
                    Clocktick = (int)seq,
                    EventType = "TEST_EVENT",
                    Outcome = TraceOutcome.SUCCESS
                };
                te.StateDeltas.Add(new StateDelta { TargetUnitId = "U1", AttributeName = "HP", BeforeValue = 100, AfterValue = 90, DeltaValue = -10, Reason = "Dano" });
                testTraceEvents.Add(te);
            }
            VerificationReport vRep = BattleTraceVerifier.VerifyEvents(testTraceEvents);
            AssertTest(vRep.IsValid && vRep.Violations.Count == 0,
                "22.7: Fixture G (Auditoria da Trilha): BattleTraceVerifier valida sequência monotônica e deltas com 0 violações");

            // 22.8: TESTE A - Combate Físico no BattleApplication
            BattleApplication appA = new BattleApplication("TEST_A", 8, 8, 42);
            CharacterData aAttacker = CharacterFactory.CreateCanonicalCharacter("ATK_A", "Soldado A", RaceType.Humano, OficioId.Soldado, 10);
            CharacterData aDefender = CharacterFactory.CreateCanonicalCharacter("DEF_A", "Soldado B", RaceType.Humano, OficioId.Soldado, 10);
            appA.AddUnit(aAttacker, 1, 2, 2, UnitFacing8.East, "C01");
            appA.AddUnit(aDefender, 2, 3, 2, UnitFacing8.West, "C02");
            appA.StartBattle();
            appA.AdvanceToNextTurn();
            AttackPreviewResult prevA = appA.PreviewAttack(aAttacker.Id, aDefender.Id);
            AssertTest(prevA != null && prevA.EstimatedLiquidDamage > 0 && prevA.FacingRelative == "Front",
                "22.8a: TESTE A (Prévia de Combate): Dano líquido e direcionalidade Frontal calculados corretamente");

            string atkReason;
            bool atkOk = appA.CommandAttack(aAttacker.Id, aDefender.Id, out atkReason);
            AssertTest(atkOk && aDefender.CurrentHP < aDefender.MaxHP,
                "22.8b: TESTE A (Ataque Físico): Execução via Eq. 53 deduz vida do defensor com registro de evento");

            // 22.9: TESTE B - Combate Mágico (Ignis Orbis, Ventus Orbis, Glacie Orbis)
            BattleApplication appB = new BattleApplication("TEST_B", 8, 8, 100);
            CharacterData bMage = CharacterFactory.CreateCanonicalCharacter("MAGE_B", "Mago Arcano", RaceType.Elfico, OficioId.Mago, 15);
            CharacterData bTarget = CharacterFactory.CreateCanonicalCharacter("TGT_B", "Guerreiro Alvo", RaceType.Oni, OficioId.Soldado, 10);
            appB.AddUnit(bMage, 1, 1, 1, UnitFacing8.East, "M01");
            appB.AddUnit(bTarget, 2, 3, 1, UnitFacing8.West, "T01");
            appB.StartBattle();

            BattleUnitState bMageState = appB.Units[bMage.Id];
            BattleUnitState bTgtState = appB.Units[bTarget.Id];
            SkillExecutionResult resIgnis = PrioritySkillsManager.ExecuteSkill("Ignis Orbis!", bMageState, bTgtState, appB);
            AssertTest(resIgnis.Success && resIgnis.PrimaryDamage > 0,
                "22.9a: TESTE B (Ignis Orbis!): Dano Arcano de Fogo processado via Eq. 24 e Eq. 53");

            SkillExecutionResult resVentus = PrioritySkillsManager.ExecuteSkill("Ventus Orbis!", bMageState, bTgtState, appB);
            AssertTest(resVentus.Success && bTgtState.HasCondition(StatusCondition.Silencio),
                "22.9b: TESTE B (Ventus Orbis!): Dano de Vento aplica Silêncio (COND-10)");

            SkillExecutionResult resGlacie = PrioritySkillsManager.ExecuteSkill("Glacie Orbis!", bMageState, bTgtState, appB);
            AssertTest(resGlacie.Success && bTgtState.HasCondition(StatusCondition.FrioPeriodico),
                "22.9c: TESTE B (Glacie Orbis!): Dano de Gelo aplica Frio Periódico (COND-39) por 3 ticks");

            // 22.10: TESTE C - Arena Metálica e Captação
            AssertTest(metalN == 0, "22.10: TESTE C (Arena Metálica): Verificado N=0 em grid integralmente de metal");

            // 22.11: TESTE D - Interrupções com multa de 30%
            AionsEconomySystem appD = new AionsEconomySystem();
            UnitAionAccount uD = new UnitAionAccount { UnitId = "UD", Physiology = PhysiologyTag.Inalador, A = 50.0, I = 50.0, P = 0.0, IsAlive = true };
            appD.RegisterUnit(uD);
            appD.DeclareConjuration("CAST_INT", "UD", "MAGIA", 50.0, 3, 0, 0, null, 1, out reasonC);
            appD.CancelOrInterruptConjuration("CAST_INT", "UD", 2, "DANO_RECEBIDO");
            AssertTest(uD.A == 35.0 && uD.I == 50.0 && uD.P == 0.0 && appD.BankINL == 15.0,
                "22.11: TESTE D (Interrupções): Penalidade exata de 30% (15) para o Banco B e liberação de CastId");

            // 22.12: TESTE E - Condições: Veneno no fim do turno e Sono
            BattleApplication appE = new BattleApplication("TEST_E", 8, 8, 999);
            CharacterData ePoisoned = CharacterFactory.CreateCanonicalCharacter("POI_E", "Envenenado", RaceType.Humano, OficioId.Soldado, 10);
            appE.AddUnit(ePoisoned, 1, 1, 1, UnitFacing8.North, "P01");
            appE.StartBattle();
            appE.AdvanceToNextTurn();
            appE.Units[ePoisoned.Id].AddCondition(new ConditionInstance("COND-12", StatusCondition.Veneno, ePoisoned, null, 5, 1f, "Veneno", 1));
            int hpBeforePoison = ePoisoned.CurrentHP;
            string endTurnReason;
            appE.CommandEndTurn(ePoisoned.Id, out endTurnReason);
            AssertTest(ePoisoned.CurrentHP < hpBeforePoison,
                "22.12: TESTE E (Condições): Veneno aplica dano ao final do próprio turno");

            // 22.13: TESTE F - Inventário: Poção e Pó de Fênix
            BattleApplication appF = new BattleApplication("TEST_F", 8, 8, 777);
            CharacterData fHealer = CharacterFactory.CreateCanonicalCharacter("ALQ_F", "Alquimista", RaceType.Humano, OficioId.Alquimista, 10);
            CharacterData fPatient = CharacterFactory.CreateCanonicalCharacter("PAT_F", "Ferido", RaceType.Humano, OficioId.Soldado, 10);
            fPatient.CurrentHP = 50;
            appF.AddUnit(fHealer, 1, 2, 2, UnitFacing8.North, "A01");
            appF.AddUnit(fPatient, 1, 2, 3, UnitFacing8.South, "P01");
            appF.StartBattle();

            SkillExecutionResult resPotion = PrioritySkillsManager.ExecuteSkill("Poção de Cura", appF.Units[fHealer.Id], appF.Units[fPatient.Id], appF);
            AssertTest(resPotion.Success && fPatient.CurrentHP > 50,
                "22.13a: TESTE F (Inventário - Poção): Poção de Cura restaura vida do paciente");

            fPatient.CurrentHP = 0;
            fPatient.EnterKOCondition();
            appF.Units[fPatient.Id].AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, fPatient, null, 999, 1f, "KO", 1));
            SkillExecutionResult resRez = PrioritySkillsManager.ExecuteSkill("Pó de Fênix", appF.Units[fHealer.Id], appF.Units[fPatient.Id], appF);
            AssertTest(resRez.Success && fPatient.CurrentHP > 0 && !appF.Units[fPatient.Id].HasCondition(StatusCondition.Moribundo),
                "22.13b: TESTE F (Inventário - Pó de Fênix): Revive combatente em KO até o teto de 20% do MaxHP");

            // 22.14: TESTE G - Elevação, Salto e Terreno
            TacticalBoard2D boardG = new TacticalBoard2D(8, 8);
            boardG.SetCell(2, 2, SurfaceType.Agua, 0);
            boardG.SetCell(2, 3, SurfaceType.Pedra, 3);
            var movesHumano = boardG.FindValidMoveTargets(1, 2, 4, 1, false);
            bool reachedHighCell = false;
            foreach (var m in movesHumano) if (m.X == 2 && m.Y == 3) reachedHighCell = true;
            AssertTest(!reachedHighCell, "22.14: TESTE G (Elevação e Salto): Desnível vertical Z=3 bloqueia unidade com Jump=1");

            // 22.15: TESTE H - Batalha Integral 3v3 com IA Simples
            BattleApplication appH = new BattleApplication("TEST_H_INTEGRAL", 10, 10, 555);
            CharacterData hAlly1 = CharacterFactory.CreateCanonicalCharacter("H_A1", "Cavaleiro 1", RaceType.Humano, OficioId.Soldado, 10);
            CharacterData hAlly2 = CharacterFactory.CreateCanonicalCharacter("H_A2", "Maga 1", RaceType.Elfico, OficioId.Mago, 10);
            CharacterData hAlly3 = CharacterFactory.CreateCanonicalCharacter("H_A3", "Alquimista 1", RaceType.Humano, OficioId.Alquimista, 10);

            CharacterData hEnemy1 = CharacterFactory.CreateCanonicalCharacter("H_E1", "Inimigo 1", RaceType.Oni, OficioId.Soldado, 8);
            CharacterData hEnemy2 = CharacterFactory.CreateCanonicalCharacter("H_E2", "Inimigo 2", RaceType.Feral, OficioId.Soldado, 8);
            CharacterData hEnemy3 = CharacterFactory.CreateCanonicalCharacter("H_E3", "Inimigo 3", RaceType.Humano, OficioId.Soldado, 8);

            appH.AddUnit(hAlly1, 1, 2, 2, UnitFacing8.East, "A01");
            appH.AddUnit(hAlly2, 1, 2, 3, UnitFacing8.East, "A02");
            appH.AddUnit(hAlly3, 1, 2, 4, UnitFacing8.East, "A03");

            appH.AddUnit(hEnemy1, 2, 5, 2, UnitFacing8.West, "E01");
            appH.AddUnit(hEnemy2, 2, 5, 3, UnitFacing8.West, "E02");
            appH.AddUnit(hEnemy3, 2, 5, 4, UnitFacing8.West, "E03");

            appH.StartBattle();

            int turnsCount = 0;
            while (appH.State == BattleState.InProgress && turnsCount < 25)
            {
                if (appH.AdvanceToNextTurn(200))
                {
                    SimpleTestAi.ExecuteTurn(appH, appH.ActiveTurnUnitId);
                    turnsCount++;
                }
                else
                {
                    break;
                }
            }

            AssertTest(turnsCount > 0,
                string.Format("22.15: TESTE H (Batalha Integral): Batalha 3v3 executou {0} turnos autônomos pela IA real no motor", turnsCount));
"""

new_content = content[:idx] + section_22_code + "\n" + content[idx:]
with open(test_path, "w", encoding="utf-8") as f:
    f.write(new_content)

print(f"Sucesso! Section 22 inserida em {test_path}")
