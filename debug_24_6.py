# -*- coding: utf-8 -*-
import subprocess

code = '''
using System;
using SfNL.Core.Data;
using SfNL.Core.Rules;
using SfNL.Core.Jobs;
using SfNL.Core.Application;

public class TestDebug246
{
    public static void Main()
    {
        CharacterData archer = CharacterFactory.CreateCanonicalCharacter("TEST_ARCHER", "Sylvana", RaceType.Elfico, OficioId.Arqueiro, 10, PhysiologyTag.Desconexo);
        CharacterData targetOnHill = CharacterFactory.CreateCanonicalCharacter("TEST_TGT", "Alvo Distante", RaceType.Humano, OficioId.Soldado, 10, PhysiologyTag.Inalador);
        BattleApplication appArcher = new BattleApplication("TEST_ARCHER_BATTLE", 10, 10, 999);
        appArcher.AddUnit(archer, 1, 2, 2, UnitFacing8.East, "A01");
        appArcher.AddUnit(targetOnHill, 2, 6, 2, UnitFacing8.West, "T01");
        appArcher.StartBattle();
        appArcher.AdvanceToNextTurn();

        Console.WriteLine("ActiveTurnUnitId: " + appArcher.ActiveTurnUnitId);
        var archerRange = appArcher.CalculateSkillRange(archer.Id, "Ataque Físico");
        Console.WriteLine("Archer range count: " + archerRange.Count);
        bool inRange = false;
        foreach (var c in archerRange)
        {
            if (c.X == 6 && c.Y == 2) inRange = true;
        }
        Console.WriteLine("Target (6,2) in range: " + inRange);

        string reason;
        bool canShoot = appArcher.CommandAttack(appArcher.ActiveTurnUnitId, targetOnHill.Id, out reason);
        Console.WriteLine("CanShoot: " + canShoot + " | Reason: " + reason);
    }
}
'''

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\TestDebug246.cs', 'w', encoding='utf-8') as f:
    f.write(code)

compile_res = subprocess.run([
    r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe',
    '/target:exe',
    r'/out:c:\Users\theho\OneDrive\Desktop\fft_unity\bin\TestDebug246.exe',
    r'/reference:c:\Users\theho\OneDrive\Desktop\fft_unity\bin\SfNL_Engine.dll',
    r'c:\Users\theho\OneDrive\Desktop\fft_unity\TestDebug246.cs'
], capture_output=True)

if compile_res.returncode == 0:
    run_res = subprocess.run([r'c:\Users\theho\OneDrive\Desktop\fft_unity\bin\TestDebug246.exe'], capture_output=True)
    print(run_res.stdout.decode('latin1', errors='replace'))
else:
    print("Compile error:", compile_res.stderr.decode('latin1', errors='replace'))
