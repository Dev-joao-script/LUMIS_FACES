# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'r', encoding='utf-8') as f:
    text = f.read()

old_block = '''            // 24.2: Limite de Favoritos (máximo 8) e cotação prévia Eq. 11 / Eq. 6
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
            appRev3.AddUnit(defProg, 2, 3, 2, UnitFacing8.West, "D01");'''

new_block = '''            // 24.2: Limite de Favoritos (máximo 8) e cotação prévia Eq. 11 / Eq. 6
            for (int f = 1; f <= 10; f++)
            {
                string sName = "Skill_" + f;
                mageProg.LearnSkill(sName);
                mageProg.AddFavorite(sName);
            }
            AssertTest(mageProg.FavoriteSkillIds.Count == 8,
                "24.2a: Limite de Favoritos: Teto máximo de exatamente 8 encantamentos fixados respeitado");

            CharacterData defProg = CharacterFactory.CreateCanonicalCharacter("DEF_REV3", "Defensor", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador);
            BattleApplication appRev3 = new BattleApplication("TEST_REV3", 10, 10, 777);
            appRev3.AddUnit(mageProg, 1, 2, 2, UnitFacing8.East, "M01");
            appRev3.AddUnit(defProg, 2, 3, 2, UnitFacing8.West, "D01");
            appRev3.StartBattle();
            appRev3.AdvanceToNextTurn();

            SkillQuoteResult quoteIgnis = appRev3.QuoteSkill(mageProg.Id, "Ignis Orbis!");
            AssertTest(quoteIgnis != null && quoteIgnis.QuotedCost > 0 && quoteIgnis.CastTurns >= 1 && quoteIgnis.IsAvailable,
                "24.2b: Cotação Prévia: Ignis Orbis! cotado via Eq. 11 (Aions) e Eq. 6 (Tempo em turnos)");

            // 24.3: Fila de Ativações Consequentes Eq. 56'''

import re
text = re.sub(r'// 24\.2: Limite de Favoritos.*?// 24\.3: Fila de Ativações Consequentes Eq\. 56\s*CharacterData defProg.*?;', 
              new_block, text, flags=re.DOTALL)

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated Section 24 test setup in EngineVerificationTest.cs!")
