# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'r', encoding='utf-8') as f:
    text = f.read()

target = 'AssertTest(bdRangeValid, "24.5a: Inspe\u00e7\u00e3o BD-001 a BD-073: Mapeamento integral de propriedades da ficha implementado");'

new_tests = '''AssertTest(bdRangeValid, "24.5a: Inspe\u00e7\u00e3o BD-001 a BD-073: Mapeamento integral de propriedades da ficha implementado");

            // 24.6: Alcance T\u00e1tico do Arqueiro (Ataque F\u00edsico com Arco 1-5 quadrados)
            CharacterData archer = CharacterFactory.CreateCanonicalCharacter("TEST_ARCHER", "Sylvana", RaceType.Elfico, OficioId.Arqueiro, 10, PhysiologyTag.Desconexo);
            CharacterData targetOnHill = CharacterFactory.CreateCanonicalCharacter("TEST_TGT", "Alvo Distante", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador);
            BattleApplication appArcher = new BattleApplication("TEST_ARCHER_BATTLE", 10, 10, 999);
            appArcher.AddUnit(archer, 1, 2, 2, UnitFacing8.East, "A01");
            appArcher.AddUnit(targetOnHill, 2, 6, 2, UnitFacing8.West, "T01"); // Distancia Manhattan = 4
            appArcher.StartBattle();
            appArcher.AdvanceToNextTurn();
            var archerRange = appArcher.CalculateSkillRange(archer.Id, "Ataque F\u00edsico");
            bool targetInArcherRange = false;
            for (int r = 0; r < archerRange.Count; r++)
            {
                if (archerRange[r].X == 6 && archerRange[r].Y == 2) targetInArcherRange = true;
            }
            string archerAtkReason;
            bool archerCanShoot = appArcher.CommandAttack(archer.Id, targetOnHill.Id, out archerAtkReason);
            AssertTest(targetInArcherRange && archerCanShoot,
                "24.6: Alcance T\u00e1tico do Arqueiro: Ataque f\u00edsico atinge alvo distante (dist\u00e2ncia 4 \u2264 5) no motor");

            // 24.7: ExportSnapshot durante a batalha n\u00e3o fecha os logs e evita ObjectDisposedException
            bool snapshotSuccessWithoutDisposal = false;
            try
            {
                string snapDir = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "TestSnapOutput");
                if (Directory.Exists(snapDir)) Directory.Delete(snapDir, true);
                BattleLogWriter snapWriter = new BattleLogWriter(snapDir, "SNAP_TEST");
                snapWriter.WriteUiStateTransitionRecord(1, "WaitingForPlayerCommand", "SelectingTarget", "ATTACK", "OnBtnActAttackClick", "Mira iniciada", "A01", "SUCCESS");
                snapWriter.ExportSnapshot(); // Deve descarregar sem fechar os writers
                snapWriter.WriteUiStateTransitionRecord(2, "SelectingTarget", "WaitingForPlayerCommand", "CANCEL", "CancelTargetingMode", "Cancelamento com Esc", "A01", "SUCCESS");
                snapWriter.Close();
                snapshotSuccessWithoutDisposal = true;
            }
            catch (ObjectDisposedException)
            {
                snapshotSuccessWithoutDisposal = false;
            }
            AssertTest(snapshotSuccessWithoutDisposal,
                "24.7: ExportSnapshot Cont\u00ednuo: Grava\u00e7\u00e3o cont\u00ednua ap\u00f3s exporta\u00e7\u00e3o sem lan\u00e7ar ObjectDisposedException");'''

if target in text:
    text = text.replace(target, new_tests)
    print("Replaced target with tests 24.6 and 24.7!")
else:
    import re
    text = re.sub(r'AssertTest\(bdRangeValid.*?\);', new_tests, text)
    print("Replaced with regex!")

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Saved EngineVerificationTest.cs with tests 24.6 and 24.7!")
