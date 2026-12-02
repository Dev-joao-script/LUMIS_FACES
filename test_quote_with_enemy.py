# -*- coding: utf-8 -*-
import subprocess

code = '''
using System;
using SfNL.Core.Data;
using SfNL.Core.Rules;
using SfNL.Core.Jobs;
using SfNL.Core.Application;

public class TestDebugQuote
{
    public static void Main()
    {
        CharacterData mage = CharacterFactory.CreateCanonicalCharacter("MAGE", "Mago", RaceType.Humano, OficioId.Mago, 10, PhysiologyTag.Inalador);
        CharacterData enemy = CharacterFactory.CreateCanonicalCharacter("ENEMY", "Inimigo", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador);
        BattleApplication app = new BattleApplication("TEST_Q", 10, 10, 777);
        app.AddUnit(mage, 1, 2, 2, UnitFacing8.East, "M01");
        app.AddUnit(enemy, 2, 5, 5, UnitFacing8.West, "E01");
        app.StartBattle();
        app.AdvanceToNextTurn();

        SkillQuoteResult q = app.QuoteSkill(app.ActiveTurnUnitId, "Ignis Orbis!");
        Console.WriteLine("ActiveTurnUnitId: " + app.ActiveTurnUnitId);
        Console.WriteLine("Skill: " + q.SkillName);
        Console.WriteLine("QuotedCost: " + q.QuotedCost);
        Console.WriteLine("CastTurns: " + q.CastTurns);
        Console.WriteLine("FreeAions: " + q.FreeAions);
        Console.WriteLine("IsAvailable: " + q.IsAvailable);
        Console.WriteLine("BlockReason: " + q.BlockReason);
    }
}
'''

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\TestDebugQuote.cs', 'w', encoding='utf-8') as f:
    f.write(code)

compile_res = subprocess.run([
    r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe',
    '/target:exe',
    r'/out:c:\Users\theho\OneDrive\Desktop\fft_unity\bin\TestDebugQuote.exe',
    r'/reference:c:\Users\theho\OneDrive\Desktop\fft_unity\bin\SfNL_Engine.dll',
    r'c:\Users\theho\OneDrive\Desktop\fft_unity\TestDebugQuote.cs'
], capture_output=True)

if compile_res.returncode == 0:
    run_res = subprocess.run([r'c:\Users\theho\OneDrive\Desktop\fft_unity\bin\TestDebugQuote.exe'], capture_output=True)
    print(run_res.stdout.decode('latin1', errors='replace'))
