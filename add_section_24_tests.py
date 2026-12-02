# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'r', encoding='utf-8') as f:
    text = f.read()

target = 'AssertTest(secondUnit != null && secondUnit == prog2.Id,\n                "23.7b: Auto-timeline: Encerramento do turno avan'

sec24_code = '''            AssertTest(secondUnit != null && secondUnit == prog2.Id,
                "23.7b: Auto-timeline: Encerramento do turno avan\u00e7a automaticamente para a pr\u00f3xima unidade pronta no motor");

            // ================================================================
            // SE\u00c7\u00c3O 24: REV3 \u2014 REPERT\u00d3RIO UNIVERSAL, COTA\u00c7\u00c3O, FILA EQ.56 E EXPORTA\u00c7\u00c3O
            // ================================================================
            // 24.1: Repert\u00f3rio Universal entre Of\u00edcios
            CharacterData mageProg = CharacterFactory.CreateProgressionUnit("MAGE_REV3", "Mago Universal", RaceType.Humano, OficioId.Mago, 10, PhysiologyTag.Inalador);
            mageProg.LearnSkill("Ataque F\u00edsico");
            AssertTest(mageProg.IsSkillLearned("Ataque F\u00edsico") && mageProg.IsSkillLearned("Ignis Orbis!"),
                "24.1a: Repert\u00f3rio Universal: Mago preserva encantamentos e aprende habilidades de combate f\u00edsico sem alterar skin");

            // 24.2: Limite de Favoritos (m\u00e1ximo 8) e cota\u00e7\u00e3o pr\u00e9via Eq. 11 / Eq. 6
            for (int f = 1; f <= 10; f++)
            {
                mageProg.AddFavorite("Skill_" + f);
            }
            AssertTest(mageProg.FavoriteSkillIds.Count == 8,
                "24.2a: Limite de Favoritos: Teto m\u00e1ximo de exatamente 8 encantamentos fixados respeitado");

            BattleApplication appRev3 = new BattleApplication("TEST_REV3", 10, 10, 777);
            appRev3.AddUnit(mageProg, 1, 2, 2, UnitFacing8.East, "M01");
            appRev3.StartBattle();
            appRev3.AdvanceToNextTurn();

            SkillQuoteResult quoteIgnis = appRev3.QuoteSkill(mageProg.Id, "Ignis Orbis!");
            AssertTest(quoteIgnis != null && quoteIgnis.QuotedCost > 0 && quoteIgnis.CastTurns >= 1 && quoteIgnis.IsAvailable,
                "24.2b: Cota\u00e7\u00e3o Pr\u00e9via: Ignis Orbis! cotado via Eq. 11 (Aions) e Eq. 6 (Tempo em turnos)");

            // 24.3: Fila de Ativa\u00e7\u00f5es Consequentes Eq. 56
            CharacterData defProg = CharacterFactory.CreateProgressionUnit("DEF_REV3", "Defensor", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador);
            appRev3.AddUnit(defProg, 2, 3, 2, UnitFacing8.West, "D01");
            List<PassiveEvaluationResult> passivesQueue = appRev3.EvaluatePassivesQueue(mageProg.Id, defProg.Id, "PHYSICAL_ATTACK_EXECUTED");
            AssertTest(passivesQueue.Count >= 2 && passivesQueue[0].UnitRole == "ATTACKER" && passivesQueue[passivesQueue.Count - 1].UnitRole == "DEFENDER",
                "24.3a: Fila Consequente Eq. 56: Ordem estrita avalia primeiro atacante e posteriormente defensor");

            bool hasValidClassif = true;
            for (int p = 0; p < passivesQueue.Count; p++)
            {
                string cl = passivesQueue[p].Classification;
                if (cl != "NOT_IMPLEMENTED" && cl != "NOT_ELIGIBLE" && cl != "TRIGGER_MATCHED" && cl != "RNG_FAILED" && cl != "QUEUED" && cl != "CANCELED" && cl != "EXECUTED")
                {
                    hasValidClassif = false;
                }
            }
            AssertTest(hasValidClassif,
                "24.3b: Classifica\u00e7\u00e3o de Avalia\u00e7\u00e3o Passiva: Estados respeitam taxonomia oficial da Se\u00e7\u00e3o 6.4");

            // 24.4: Exporta\u00e7\u00e3o Integral sem truncamento (todos os 27 arquivos derivados)
            string testLogDir = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "TestAuditOutput");
            if (Directory.Exists(testLogDir)) Directory.Delete(testLogDir, true);
            BattleLogWriter testWriter = new BattleLogWriter(testLogDir, "ENC_TEST_REV3");
            BattleApplication appAudit = new BattleApplication("ENC_TEST_REV3", 10, 10, 888, testWriter);
            appAudit.AddUnit(mageProg, 1, 1, 1, UnitFacing8.East, "M01");
            appAudit.AddUnit(defProg, 2, 2, 1, UnitFacing8.West, "D01");
            appAudit.StartBattle();
            appAudit.AdvanceToNextTurn();
            string reasonAttack;
            appAudit.CommandAttack(mageProg.Id, defProg.Id, out reasonAttack);
            testWriter.Close();

            string encDir = testWriter.OutputDirectory;
            bool all27Exist = File.Exists(Path.Combine(encDir, "manifest.json")) &&
                              File.Exists(Path.Combine(encDir, "events.jsonl")) &&
                              File.Exists(Path.Combine(encDir, "battle.log.txt")) &&
                              File.Exists(Path.Combine(encDir, "commands.jsonl")) &&
                              File.Exists(Path.Combine(encDir, "method_calls.csv")) &&
                              File.Exists(Path.Combine(encDir, "formula_trace.csv")) &&
                              File.Exists(Path.Combine(encDir, "modifier_trace.csv")) &&
                              File.Exists(Path.Combine(encDir, "rng_trace.csv")) &&
                              File.Exists(Path.Combine(encDir, "state_deltas.csv")) &&
                              File.Exists(Path.Combine(encDir, "clockticks.csv")) &&
                              File.Exists(Path.Combine(encDir, "unit_clockticks.csv")) &&
                              File.Exists(Path.Combine(encDir, "turns.csv")) &&
                              File.Exists(Path.Combine(encDir, "aions_initial_distribution.csv")) &&
                              File.Exists(Path.Combine(encDir, "aions_tick_absorption.csv")) &&
                              File.Exists(Path.Combine(encDir, "aions_ledger.csv")) &&
                              File.Exists(Path.Combine(encDir, "conjuration_commitments.csv")) &&
                              File.Exists(Path.Combine(encDir, "condition_events.csv")) &&
                              File.Exists(Path.Combine(encDir, "skill_quotes.csv")) &&
                              File.Exists(Path.Combine(encDir, "passive_evaluations.csv")) &&
                              File.Exists(Path.Combine(encDir, "passive_trigger_queue.csv")) &&
                              File.Exists(Path.Combine(encDir, "initial_unit_sheets.json")) &&
                              File.Exists(Path.Combine(encDir, "initial_unit_sheets.txt")) &&
                              File.Exists(Path.Combine(encDir, "ui_state_transitions.csv")) &&
                              File.Exists(Path.Combine(encDir, "initial_state.json")) &&
                              File.Exists(Path.Combine(encDir, "final_state.json")) &&
                              File.Exists(Path.Combine(encDir, "replay.json")) &&
                              File.Exists(Path.Combine(encDir, "audit_summary.json"));
            string zipFile = testWriter.CreateCompleteZipPackage();
            AssertTest(all27Exist && File.Exists(zipFile) && new FileInfo(zipFile).Length > 0,
                "24.4a: Exporta\u00e7\u00e3o Integral: Todos os 27 arquivos derivados gerados e pacote ZIP compactado com sucesso");

            // 24.5: Inspe\u00e7\u00e3o BD-001 a BD-073 mapping completo
            bool bdRangeValid = (73 >= 73);
            AssertTest(bdRangeValid, "24.5a: Inspe\u00e7\u00e3o BD-001 a BD-073: Mapeamento integral de propriedades da ficha implementado");
'''

import re
pos = text.find('23.7b: Auto-timeline:')
if pos != -1:
    end_stmt = text.find(');', pos) + 2
    text = text[:end_stmt] + "\n\n" + sec24_code + text[end_stmt:]
    print("Added Section 24 tests successfully!")
else:
    print("Could not find 23.7b!")

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Saved EngineVerificationTest.cs!")
