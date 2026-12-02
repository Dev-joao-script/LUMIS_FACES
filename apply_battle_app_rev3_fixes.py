import re

path = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. AdvanceOneClocktick: ActiveTurnUnitId guard
old_adv = '''        public void AdvanceOneClocktick()
        {
            if (State != BattleState.InProgress) return;

            Clocktick++;'''

new_adv = '''        public void AdvanceOneClocktick()
        {
            if (State != BattleState.InProgress) return;
            if (ActiveTurnUnitId != null) return; // REV3 Seção 2: Impede avanço indevido enquanto existir turno ativo

            Clocktick++;'''
code = code.replace(old_adv, new_adv)

# 2. AdvanceOneClocktick: Synchronize unit IsAlive and IsMoribundo to UnitAionAccount before INL absorption
old_sync = '''            // Captação de INL neste Clocktick (Eq. 119-121)
            AionsEconomy.ProcessClocktickInlAbsorption(Clocktick);'''

new_sync = '''            // REV3 Seção 3 / Eq. 121: Sincronizar estado vital com a conta contábil antes da captação
            foreach (var kvp in Units)
            {
                var accSync = AionsEconomy.GetAccount(kvp.Key);
                if (accSync != null)
                {
                    accSync.IsAlive = kvp.Value.IsAlive && kvp.Value.Character.CurrentHP > 0;
                    accSync.IsMoribundo = kvp.Value.IsKO || kvp.Value.Character.CurrentHP <= 0 || kvp.Value.HasCondition(StatusCondition.Moribundo);
                }
            }

            // Captação de INL neste Clocktick (Eq. 119-121)
            AionsEconomy.ProcessClocktickInlAbsorption(Clocktick);'''
code = code.replace(old_sync, new_sync)

# 3. CommandEndTurn label provisional refund
code = code.replace('"REGRA_PROVISORIA_HOMOLOGACAO_PENDENTE"', '"REGRA_PROVISORIA_HOMOLOGACAO_PENDENTE"')
old_end_comment = '// Economia de Ações canônica (Manual V109 e regras clássicas):'
new_end_comment = '// Economia de Ações provisória (REGRA_PROVISORIA_HOMOLOGACAO_PENDENTE per REV3 Seção 10):'
code = code.replace(old_end_comment, new_end_comment)

# 4. In CommandExecuteSkill: set CastRemainingTurns = castTurns - 1
old_decl = '''                caster.ActiveCastingSkill = skillName;
                caster.CastTotalTurns = castTurns;
                caster.CastRemainingTurns = castTurns;
                caster.CastingTicksRemaining = castTurns;
                caster.CastCurrentStep = 1;'''

new_decl = '''                caster.ActiveCastingSkill = skillName;
                caster.CastTotalTurns = castTurns;
                caster.CastRemainingTurns = Math.Max(0, castTurns - 1);
                caster.CastingTicksRemaining = Math.Max(0, castTurns - 1);
                caster.CastCurrentStep = 1;'''
code = code.replace(old_decl, new_decl)

# 5. In TryOpenTurnForReadyUnit: handle recitation and climax on step == CastTotalTurns
old_recite = '''                // Processamento de Conjuração em Andamento (Recitação e Conclusão de Turno Próprio)
                if (!string.IsNullOrEmpty(readyUnit.ActiveCastingSkill))
                {
                    readyUnit.CastCurrentStep++;
                    if (readyUnit.CastRemainingTurns > 1)
                    {
                        readyUnit.CastRemainingTurns--;
                        readyUnit.CastingTicksRemaining = readyUnit.CastRemainingTurns;
                        string chant = GetChantPart(readyUnit.ActiveCastingSkill, readyUnit.CastCurrentStep, readyUnit.CastTotalTurns);
                        LogCombatAction(string.Format("[RECITAÇÃO {0}/{1}] [{2}] {3} prossegue o cântico: \\\"{4}\\\"",
                            readyUnit.CastCurrentStep, readyUnit.CastTotalTurns, readyUnit.TokenCode, readyUnit.Character.Name, chant));

                        var logWriter = TraceSink as BattleLogWriter;
                        if (logWriter != null)
                        {
                            logWriter.WriteConjurationRecord(readyUnit.ActiveCastId ?? "CAST", Clocktick, readyUnit.Character.Id,
                                readyUnit.ActiveCastingSkill, readyUnit.CastAionCost, readyUnit.CastAionCost,
                                readyUnit.CastTotalTurns, readyUnit.CastCurrentStep, readyUnit.CastRemainingTurns,
                                string.Format("({0}, {1})", readyUnit.CastTargetX, readyUnit.CastTargetY), "RECITING", chant);
                        }

                        readyUnit.CombatActionsUsed = 1;
                        readyUnit.HasActedThisTurn = true;
                    }
                    else if (readyUnit.CastRemainingTurns <= 1)
                    {
                        readyUnit.CastRemainingTurns = 0;
                        readyUnit.CastingTicksRemaining = 0;
                        string latinKey = GetLatinKey(readyUnit.ActiveCastingSkill);
                        LogCombatAction(string.Format("[CLÍMAX & CHAVE LATINA] [{0}] {1} brada a chave oficial: \\\"{2}\\\"!",
                            readyUnit.TokenCode, readyUnit.Character.Name, latinKey));
                        LogCombatAction(string.Format("[DISPARO DE MAGIA] A conjuração de {0} atinge o clímax e é liberada no tabuleiro!",
                            readyUnit.ActiveCastingSkill));

                        ExecuteCompletedConjuration(readyUnit);
                        readyUnit.CombatActionsUsed = 1;
                        readyUnit.HasActedThisTurn = true;
                    }
                }'''

new_recite = '''                // Processamento de Conjuração em Andamento (Recitação e Conclusão de Turno Próprio - REV3 Seção 9)
                if (!string.IsNullOrEmpty(readyUnit.ActiveCastingSkill))
                {
                    readyUnit.CastCurrentStep++;
                    if (readyUnit.CastRemainingTurns > 1)
                    {
                        readyUnit.CastRemainingTurns--;
                        readyUnit.CastingTicksRemaining = readyUnit.CastRemainingTurns;
                        string chant = GetChantPart(readyUnit.ActiveCastingSkill, readyUnit.CastCurrentStep, readyUnit.CastTotalTurns);
                        LogCombatAction(string.Format("[RECITAÇÃO {0}/{1}] [{2}] {3} prossegue o cântico: \\\"{4}\\\"",
                            readyUnit.CastCurrentStep, readyUnit.CastTotalTurns, readyUnit.TokenCode, readyUnit.Character.Name, chant));

                        var logWriter = TraceSink as BattleLogWriter;
                        if (logWriter != null)
                        {
                            logWriter.WriteConjurationRecord(readyUnit.ActiveCastId ?? "CAST", Clocktick, readyUnit.Character.Id,
                                readyUnit.ActiveCastingSkill, readyUnit.CastAionCost, readyUnit.CastAionCost,
                                readyUnit.CastTotalTurns, readyUnit.CastCurrentStep, readyUnit.CastRemainingTurns,
                                string.Format("({0}, {1})", readyUnit.CastTargetX, readyUnit.CastTargetY), "RECITING", chant);
                        }

                        readyUnit.CombatActionsUsed = 1;
                        readyUnit.HasActedThisTurn = true;
                    }
                    else
                    {
                        // Último passo (Clímax latino e detonação no tabuleiro no próprio turno 3)
                        readyUnit.CastRemainingTurns = 0;
                        readyUnit.CastingTicksRemaining = 0;
                        string finalChant = GetChantPart(readyUnit.ActiveCastingSkill, readyUnit.CastTotalTurns, readyUnit.CastTotalTurns);
                        LogCombatAction(string.Format("[RECITAÇÃO {0}/{0} & CLÍMAX LATINO] [{1}] {2} conclui o cântico e brada: \\\"{3}\\\"!",
                            readyUnit.CastTotalTurns, readyUnit.TokenCode, readyUnit.Character.Name, finalChant));
                        LogCombatAction(string.Format("[DISPARO DE MAGIA] A conjuração de {0} atinge o clímax e detona na área!",
                            readyUnit.ActiveCastingSkill));

                        ExecuteCompletedConjuration(readyUnit);
                        readyUnit.CombatActionsUsed = 1;
                        readyUnit.HasActedThisTurn = true;
                    }
                }'''
code = code.replace(old_recite, new_recite)

# 6. Fallback in CalculateSkillAoEPreview to find units directly
old_find_occ = '''            for (int i = 0; i < res.AffectedCells.Count; i++)
            {
                TacticalGridCell cell = res.AffectedCells[i];
                string occ = cell.OccupantUnitId;
                if (occ == null) continue;

                BattleUnitState target = GetUnit(occ);
                if (target == null) continue;'''

new_find_occ = '''            for (int i = 0; i < res.AffectedCells.Count; i++)
            {
                TacticalGridCell cell = res.AffectedCells[i];
                string occ = cell.OccupantUnitId;
                BattleUnitState target = null;
                if (!string.IsNullOrEmpty(occ))
                {
                    target = GetUnit(occ);
                }
                if (target == null)
                {
                    // Fallback: varredura direta de unidades nas coordenadas do grid
                    foreach (var kvp in Units)
                    {
                        if (kvp.Value.GridX == cell.X && kvp.Value.GridY == cell.Y && kvp.Value.IsAlive)
                        {
                            target = kvp.Value;
                            cell.OccupantUnitId = kvp.Key;
                            break;
                        }
                    }
                }
                if (target == null) continue;'''
code = code.replace(old_find_occ, new_find_occ)

# 7. Weapon family damage in PreviewAttack
old_preview_dmg = '''            // Dano bruto
            int grossDamage = (attacker.Character.PA * attacker.Character.WP_R);
            if (grossDamage <= 0) grossDamage = attacker.Character.PA * 10;
            res.GrossDamage = grossDamage;'''

new_preview_dmg = '''            // Dano bruto por família de arma (REV3 Seção 7)
            int grossDamage = 0;
            var wpItem = attacker.Character.EquippedRightHand;
            int weaponPower = (wpItem != null && wpItem.WeaponPower > 0) ? wpItem.WeaponPower : attacker.Character.WP_R;
            if (weaponPower <= 0) weaponPower = Math.Max(1, (int)Math.Round(attacker.Character.PA * 0.2));

            SfNL.Core.Items.WeaponType wKind = (wpItem != null) ? wpItem.WeaponKind : SfNL.Core.Items.WeaponType.Espada;
            switch (wKind)
            {
                case SfNL.Core.Items.WeaponType.Espada:
                case SfNL.Core.Items.WeaponType.GraEspada:
                case SfNL.Core.Items.WeaponType.Katana:
                    grossDamage = attacker.Character.PA * weaponPower;
                    break;
                case SfNL.Core.Items.WeaponType.Machado:
                case SfNL.Core.Items.WeaponType.Mangual:
                case SfNL.Core.Items.WeaponType.Maca:
                    grossDamage = attacker.Character.PA * weaponPower;
                    break;
                case SfNL.Core.Items.WeaponType.Arco:
                case SfNL.Core.Items.WeaponType.Besta:
                    grossDamage = (int)Math.Round(((attacker.Character.PA + attacker.Character.Speed) / 2.0) * weaponPower);
                    break;
                case SfNL.Core.Items.WeaponType.Adaga:
                    grossDamage = (int)Math.Round(((attacker.Character.PA + attacker.Character.Speed) / 2.0) * weaponPower);
                    break;
                case SfNL.Core.Items.WeaponType.Cajado:
                case SfNL.Core.Items.WeaponType.Varinha:
                    grossDamage = attacker.Character.MA * weaponPower;
                    break;
                case SfNL.Core.Items.WeaponType.Desarmado:
                default:
                    grossDamage = attacker.Character.PA * Math.Max(1, (int)Math.Round(attacker.Character.PA * 0.2));
                    break;
            }
            if (grossDamage < 1) grossDamage = 1;
            res.GrossDamage = grossDamage;'''
code = code.replace(old_preview_dmg, new_preview_dmg)

with open(path, 'w', encoding='utf-8') as f:
    f.write(code)
print('Successfully applied BattleApplication fixes!')
