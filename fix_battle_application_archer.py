# -*- coding: utf-8 -*-
with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update CalculateSkillRange for Archer
old_calc_range = '''            TacticalGridCell casterCell = Board.GetCell(caster.GridX, caster.GridY);
            int cz = casterCell != null ? casterCell.ElevationZ : 0;

            for (int x = 0; x < Board.Width; x++)
            {
                for (int y = 0; y < Board.Height; y++)
                {
                    int dist = Math.Abs(x - caster.GridX) + Math.Abs(y - caster.GridY);
                    if (dist >= def.MinRange && dist <= def.MaxRange)
                    {
                        TacticalGridCell cell = Board.GetCell(x, y);
                        if (cell == null) continue;

                        // TolerÃ¢ncia de elevaÃ§Ã£o vertical
                        if (Math.Abs(cell.ElevationZ - cz) > def.VerticalTolerance) continue;
                        validCells.Add(cell);
                    }
                }
            }'''

new_calc_range = '''            TacticalGridCell casterCell = Board.GetCell(caster.GridX, caster.GridY);
            int cz = casterCell != null ? casterCell.ElevationZ : 0;

            int minR = def.MinRange;
            int maxR = def.MaxRange;
            int vertTol = def.VerticalTolerance;
            if (skillName == "Ataque FÃ­sico" && caster.Character.CurrentOficio == OficioId.Arqueiro)
            {
                minR = 1;
                maxR = 5;
                vertTol = 3;
            }

            for (int x = 0; x < Board.Width; x++)
            {
                for (int y = 0; y < Board.Height; y++)
                {
                    int dist = Math.Abs(x - caster.GridX) + Math.Abs(y - caster.GridY);
                    if (dist >= minR && dist <= maxR)
                    {
                        TacticalGridCell cell = Board.GetCell(x, y);
                        if (cell == null) continue;

                        // TolerÃ¢ncia de elevaÃ§Ã£o vertical
                        if (Math.Abs(cell.ElevationZ - cz) > vertTol) continue;
                        validCells.Add(cell);
                    }
                }
            }'''

if old_calc_range in text:
    text = text.replace(old_calc_range, new_calc_range)
    print("Replaced CalculateSkillRange for Archer!")
else:
    import re
    text = re.sub(r'TacticalGridCell casterCell = Board\.GetCell\(caster\.GridX, caster\.GridY\);.*?validCells\.Add\(cell\);\s*\}\s*\}\s*\}', new_calc_range, text, flags=re.DOTALL)
    print("Replaced CalculateSkillRange with regex!")

# 2. Update CommandAttack range for Archer
old_cmd_atk = '''            // DistÃ¢ncia
            int dist = Math.Abs(attacker.GridX - defender.GridX) + Math.Abs(attacker.GridY - defender.GridY);
            int range = 1; // Ataque corpo a corpo
            if (dist > range)
            {
                reason = "Alvo fora de alcance para ataque corpo a corpo.";
                return false;
            }'''

new_cmd_atk = '''            // Distancia (Arqueiro alcanca ate 5 quadrados)
            int dist = Math.Abs(attacker.GridX - defender.GridX) + Math.Abs(attacker.GridY - defender.GridY);
            int range = (attacker.Character.CurrentOficio == OficioId.Arqueiro) ? 5 : 1;
            if (dist > range)
            {
                reason = "Alvo fora de alcance para o ataque da unidade.";
                return false;
            }'''

if old_cmd_atk in text:
    text = text.replace(old_cmd_atk, new_cmd_atk)
    print("Replaced CommandAttack range for Archer!")
else:
    import re
    text = re.sub(r'// Dist.*?int dist = Math\.Abs\(attacker\.GridX.*?return false;\s*\}', new_cmd_atk, text, flags=re.DOTALL)
    print("Replaced CommandAttack range with regex!")

with open(r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs', 'w', encoding='utf-8') as f:
    f.write(text)

print("Saved BattleApplication.cs!")
