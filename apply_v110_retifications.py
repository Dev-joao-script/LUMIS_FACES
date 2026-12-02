# -*- coding: utf-8 -*-
import os, sys, re

# ==============================================================================
# 1. Update IncantationSplitter.cs
# ==============================================================================
path_inc = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Spells\IncantationSplitter.cs'
with open(path_inc, 'r', encoding='utf-8') as f:
    inc_code = f.read()

old_inc = '''            formulaBreakdown = string.Format(CultureInfo.InvariantCulture,
                "T = clamp( arred( ({0} * 100) / (100 + {1:F0}) ) - {2}, 1, 10 ) = {3}",
                tBase, fe, redutor, clamped);'''

new_inc = '''            formulaBreakdown = string.Format(CultureInfo.InvariantCulture,
                "T = clamp( arred( (({0} + 1) * 100) / (100 + {1:F0}) ) - {2}, 1, 10 ) = {3}",
                officialWeight, fe, redutor, clamped);'''

if old_inc in inc_code:
    inc_code = inc_code.replace(old_inc, new_inc)
    with open(path_inc, 'w', encoding='utf-8') as f:
        f.write(inc_code)
    print("IncantationSplitter.cs updated successfully.")
else:
    print("IncantationSplitter.cs: target pattern not found or already updated.")

# ==============================================================================
# 2. Check and Update BattleApplication.cs
# ==============================================================================
path_app = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path_app, 'r', encoding='utf-8') as f:
    app_code = f.read()

# 2.1 Update Portal da Estrela Sombria in QuoteSkill
old_quote_t = '''            // 2. Tempo de Conjuração em Turnos Próprios (Eq. 6 / Eq. 115)
            if (def.Weight == 0 || def.SlotType != "Ação" || def.ChargeTicks == 0)
            {
                res.CastTurns = 0; // Ação imediata
                res.FormulaDetails = "T = 0 (Ação imediata sem carga)";
            }
            else
            {
                string formulaBreakdown;
                int finalT = IncantationSplitter.CalculateCastTurns(def.Weight, u.Character.Morale.Fe, 0, out formulaBreakdown);
                res.CastTurns = finalT;
                res.FormulaDetails = formulaBreakdown;
            }'''

new_quote_t = '''            // 2. Tempo de Conjuração em Turnos Próprios (Eq. 6 / Eq. 115)
            if (def.Name != null && def.Name.IndexOf("Portal da estrela sombria", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                res.CastTurns = 15;
                res.FormulaDetails = "T = 15 turnos próprios fixos (Exceção Homologada Encantamentos x Ofícios linha 6813)";
            }
            else if (def.Weight == 0 || def.SlotType != "Ação" || def.ChargeTicks == 0)
            {
                res.CastTurns = 0; // Ação imediata
                res.FormulaDetails = "T = 0 (Ação imediata sem carga)";
            }
            else
            {
                string formulaBreakdown;
                int finalT = IncantationSplitter.CalculateCastTurns(def.Weight, u.Character.Morale.Fe, 0, out formulaBreakdown);
                res.CastTurns = finalT;
                res.FormulaDetails = formulaBreakdown;
            }'''

if old_quote_t in app_code:
    app_code = app_code.replace(old_quote_t, new_quote_t)
    print("Portal da Estrela Sombria exception added to QuoteSkill.")

# 2.2 Update Veneno in CommandEndTurn
old_poison = '''            // Processar efeitos de fim de turno próprio: Veneno (COND-12)
            if (unit.HasCondition(StatusCondition.Veneno))
            {
                int poisonDmg = Math.Max(1, (int)Math.Floor(unit.Character.MaxHP * 0.10));
                unit.Character.CurrentHP = Math.Max(0, unit.Character.CurrentHP - poisonDmg);

                if (TraceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.DAMAGE,
                        EventType = "TURN_END_POISON_DAMAGE",
                        Clocktick = Clocktick,
                        ActorUnitId = unitId,
                        FinalValue = poisonDmg,
                        Reason = "Dano de Veneno ao final do turno próprio"
                    };
                    TraceSink.Emit(ev);
                }

                if (unit.Character.CurrentHP <= 0)
                {
                    unit.Character.EnterKOCondition();
                }
            }'''

new_poison = '''            // Processar efeitos de fim de turno próprio: Veneno (COND-12)
            if (unit.HasCondition(StatusCondition.Veneno))
            {
                // COND-12: D_veneno = floor(HPmax_ef / 8 * M18(Veneno, inato_alvo) * produto(1 - redução_específica))
                // Dano-base de 12,5% (HPmax_ef / 8) antes de modificadores da Matriz 18x18
                double basePoison = Math.Floor((double)unit.Character.MaxHP / 8.0);
                float m18 = ElementalMatrix.GetMultiplier(ElementType.Veneno, unit.Character.InnateElement);
                int poisonDmg = (int)Math.Floor(basePoison * m18);

                if (poisonDmg > 0)
                {
                    unit.Character.CurrentHP = Math.Max(0, unit.Character.CurrentHP - poisonDmg);
                    if (unit.Character.CurrentHP <= 0)
                    {
                        unit.Character.EnterKOCondition();
                    }
                }
                else if (poisonDmg < 0)
                {
                    // Absorção de Veneno (cura HP)
                    unit.Character.CurrentHP = Math.Min(unit.Character.MaxHP, unit.Character.CurrentHP - poisonDmg);
                }

                if (TraceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.DAMAGE,
                        EventType = "TURN_END_POISON_DAMAGE",
                        Clocktick = Clocktick,
                        ActorUnitId = unitId,
                        FinalValue = poisonDmg,
                        Reason = string.Format(CultureInfo.InvariantCulture,
                            "Dano de Veneno COND-12: base={0:F0} (12.5% MaxHP={1}), M18(Veneno, {2})={3:F1}, DanoFinal={4}",
                            basePoison, unit.Character.MaxHP, unit.Character.InnateElement, m18, poisonDmg)
                    };
                    TraceSink.Emit(ev);
                }
            }'''

if old_poison in app_code:
    app_code = app_code.replace(old_poison, new_poison)
    print("Veneno updated to COND-12 with 12.5% base and M18x18.")
else:
    print("Veneno pattern not found or already updated.")

with open(path_app, 'w', encoding='utf-8') as f:
    f.write(app_code)

print("Batch 1 completed.")
