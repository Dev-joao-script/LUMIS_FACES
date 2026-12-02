# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'r', encoding='utf-8') as f:
    text = f.read()

old_sec24 = '''            // ================================================================
            // SEÇÃO 24: REV3 — REPERTÓRIO UNIVERSAL, COTAÇÃO, FILA EQ.56 E EXPORTAÇÃO
            // ================================================================
            // 24.1: Repertório Universal entre Ofícios
            CharacterData mageProg = CharacterFactory.CreateProgressionUnit("MAGE_REV3", "Mago Universal", RaceType.Humano, OficioId.Mago, 10, PhysiologyTag.Inalador);
            mageProg.LearnSkill("Ataque Físico");
            AssertTest(mageProg.IsSkillLearned("Ataque Físico") && mageProg.IsSkillLearned("Ignis Orbis!"),
                "24.1a: Repertório Universal: Mago preserva encantamentos e aprende habilidades de combate físico sem alterar skin");

            // 24.2: Limite de Favoritos (máximo 8) e cotação prévia Eq. 11 / Eq. 6
            for (int f = 1; f <= 10; f++)
            {
                mageProg.AddFavorite("Skill_" + f);
            }
            AssertTest(mageProg.FavoriteSkillIds.Count == 8,
                "24.2a: Limite de Favoritos: Teto máximo de exatamente 8 encantamentos fixados respeitado");

            BattleApplication appRev3 = new BattleApplication("TEST_REV3", 10, 10, 777);
            appRev3.AddUnit(mageProg, 1, 2, 2, UnitFacing8.East, "M01");
            appRev3.StartBattle();
            appRev3.AdvanceToNextTurn();

            SkillQuoteResult quoteIgnis = appRev3.QuoteSkill(mageProg.Id, "Ignis Orbis!");
            AssertTest(quoteIgnis != null && quoteIgnis.QuotedCost > 0 && quoteIgnis.CastTurns >= 1 && quoteIgnis.IsAvailable,
                "24.2b: Cotação Prévia: Ignis Orbis! cotado via Eq. 11 (Aions) e Eq. 6 (Tempo em turnos)");

            // 24.3: Fila de Ativações Consequentes Eq. 56
            CharacterData defProg = CharacterFactory.CreateProgressionUnit("DEF_REV3", "Defensor", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador);
            appRev3.AddUnit(defProg, 2, 3, 2, UnitFacing8.West, "D01");
            List<PassiveEvaluationResult> passivesQueue = appRev3.EvaluatePassivesQueue(mageProg.Id, defProg.Id, "PHYSICAL_ATTACK_EXECUTED");
            AssertTest(passivesQueue.Count >= 2 && passivesQueue[0].UnitRole == "ATTACKER" && passivesQueue[passivesQueue.Count - 1].UnitRole == "DEFENDER",
                "24.3a: Fila Consequente Eq. 56: Ordem estrita avalia primeiro atacante e posteriormente defensor");'''

new_sec24 = '''            // ================================================================
            // SEÇÃO 24: REV3 — REPERTÓRIO UNIVERSAL, COTAÇÃO, FILA EQ.56 E EXPORTAÇÃO
            // ================================================================
            // 24.1: Repertório Universal entre Ofícios
            CharacterData mageProg = CharacterFactory.CreateCanonicalCharacter("MAGE_REV3", "Mago Universal", RaceType.Humano, OficioId.Mago, 10, PhysiologyTag.Inalador);
            mageProg.LearnSkill("Ataque Físico");
            AssertTest(mageProg.IsSkillLearned("Ataque Físico") && mageProg.IsSkillLearned("Ignis Orbis!"),
                "24.1a: Repertório Universal: Mago preserva encantamentos e aprende habilidades de combate físico sem alterar skin");

            // 24.2: Limite de Favoritos (máximo 8) e cotação prévia Eq. 11 / Eq. 6
            for (int f = 1; f <= 10; f++)
            {
                mageProg.AddFavorite("Skill_" + f);
            }
            AssertTest(mageProg.FavoriteSkillIds.Count == 8,
                "24.2a: Limite de Favoritos: Teto máximo de exatamente 8 encantamentos fixados respeitado");

            BattleApplication appRev3 = new BattleApplication("TEST_REV3", 10, 10, 777);
            appRev3.AddUnit(mageProg, 1, 2, 2, UnitFacing8.East, "M01");
            appRev3.StartBattle();
            appRev3.AdvanceToNextTurn();

            SkillQuoteResult quoteIgnis = appRev3.QuoteSkill(mageProg.Id, "Ignis Orbis!");
            AssertTest(quoteIgnis != null && quoteIgnis.QuotedCost > 0 && quoteIgnis.CastTurns >= 1 && quoteIgnis.IsAvailable,
                "24.2b: Cotação Prévia: Ignis Orbis! cotado via Eq. 11 (Aions) e Eq. 6 (Tempo em turnos)");

            // 24.3: Fila de Ativações Consequentes Eq. 56
            CharacterData defProg = CharacterFactory.CreateCanonicalCharacter("DEF_REV3", "Defensor", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador);
            appRev3.AddUnit(defProg, 2, 3, 2, UnitFacing8.West, "D01");
            BattleUnitState uAttacker = appRev3.Units[mageProg.Id];
            BattleUnitState uDefender = appRev3.Units[defProg.Id];
            List<PassiveEvaluationResult> passivesQueue = appRev3.EvaluatePassivesQueue("PHYSICAL_ATTACK_EXECUTED", uAttacker, uDefender);
            AssertTest(passivesQueue.Count >= 2 && passivesQueue[0].OwnerUnitId == mageProg.Id && passivesQueue[passivesQueue.Count - 1].OwnerUnitId == defProg.Id,
                "24.3a: Fila Consequente Eq. 56: Ordem estrita avalia primeiro atacante e posteriormente defensor");'''

import re
text = re.sub(r'// SEÇÃO 24: REV3.*?AssertTest\(passivesQueue\.Count >= 2 && passivesQueue\[0\]\.UnitRole == "ATTACKER".*?\);', 
              new_sec24, text, flags=re.DOTALL)

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated Section 24 calls in EngineVerificationTest.cs!")
