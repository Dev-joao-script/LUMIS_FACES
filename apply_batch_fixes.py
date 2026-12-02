# -*- coding: utf-8 -*-
path_app = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path_app, 'r', encoding='utf-8') as f:
    app_code = f.read()

# 1. Update BattleUnitState.IsKO and IsAlive
old_isko = '''        public bool IsKO { get { return Character != null && (Character.IsKO || Character.CurrentHP <= 0); } }
        public bool IsAlive { get { return Character != null && Character.IsAlive && !IsKO && !HasCondition(StatusCondition.Moribundo); } }'''

new_isko = '''        public bool IsKO
        {
            get
            {
                if (Character == null) return false;
                bool hasMorsNegata = Character.IsSkillLearned("Mors Negata!") || Character.EquippedReactionSkillId == "Mors Negata!";
                if (hasMorsNegata && Character.CurrentMP > 0 && !HasCondition(StatusCondition.Moribundo))
                {
                    return false; // Sobrevive com HP=0 per Mors Negata!
                }
                return Character.IsKO || Character.CurrentHP <= 0;
            }
        }
        public bool IsAlive
        {
            get
            {
                if (Character == null) return false;
                bool hasMorsNegata = Character.IsSkillLearned("Mors Negata!") || Character.EquippedReactionSkillId == "Mors Negata!";
                if (hasMorsNegata && Character.CurrentMP > 0 && !HasCondition(StatusCondition.Moribundo))
                {
                    return true;
                }
                return Character.IsAlive && !IsKO && !HasCondition(StatusCondition.Moribundo);
            }
        }'''

if old_isko in app_code:
    app_code = app_code.replace(old_isko, new_isko)
    print("IsKO and IsAlive updated with Mors Negata support.")

# 2. Move Procella check to the top of CommandExecuteSkill
# First remove old Procella block from instant skills
old_procella_block = '''            // Exceção Homologada Encantamentos x Ofícios!H225:J225: Procella Fārum Ludibria
            if (skillName.IndexOf("Procella", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                bool hasSword = caster.Character.EquippedRightHand != null &&
                    (caster.Character.EquippedRightHand.Name.IndexOf("Espada", StringComparison.OrdinalIgnoreCase) >= 0 ||
                     caster.Character.EquippedRightHand.Category == ItemCategory.Arma);
                bool isPassistaSkin = caster.Character.CurrentOficio == OficioId.PassistaDaMorte ||
                    caster.Character.CurrentSkin == OficioId.PassistaDaMorte;
                if (!hasSword || !isPassistaSkin)
                {
                    reason = "Procella Fārum Ludibria exige estar equipado com espada e na skin de Passista da Morte.";
                    return false;
                }

                caster.IsProcellaTurn = true;
                int procellaCost = 0;
                if (caster.ProcellaConsecutiveCount == 0 || caster.ProcellaConsecutiveCount == 1)
                {
                    procellaCost = (int)Math.Ceiling(0.60 * caster.Character.CurrentMP);
                }
                else
                {
                    procellaCost = 0; // 3º uso consecutivo é gratuito!
                }

                if (procellaCost > 0)
                {
                    var acc = AionsEconomy.GetAccount(casterId);
                    if (acc != null)
                    {
                        double dI = Math.Min(acc.I, procellaCost);
                        double dA = procellaCost - dI;
                        acc.I -= dI;
                        acc.A -= dA;
                        caster.Character.CurrentMP = (int)acc.A;
                        caster.Character.CurrentINL = (int)acc.I;
                    }
                    else
                    {
                        caster.Character.CurrentMP = Math.Max(0, caster.Character.CurrentMP - procellaCost);
                    }
                }

                caster.CombatActionsUsed++;
                caster.HasActedThisTurn = true;
                reason = string.Format(CultureInfo.InvariantCulture,
                    "Procella Fārum Ludibria executada com sucesso (Uso consecutivo {0}, Custo {1} Aions).",
                    caster.ProcellaConsecutiveCount + 1, procellaCost);
                return true;
            }'''

if old_procella_block in app_code:
    app_code = app_code.replace(old_procella_block, '')
    print("Old Procella block removed from lower section.")

# Now place it right after validating CanAct
old_canact = '''            if (!caster.CanAct)
            {
                reason = "A unidade já utilizou sua permissão de Combate (ACT) neste turno.";
                return false;
            }'''

new_canact = '''            if (!caster.CanAct)
            {
                reason = "A unidade já utilizou sua permissão de Combate (ACT) neste turno.";
                return false;
            }

            // Exceção Homologada Encantamentos x Ofícios!H225:J225: Procella Fārum Ludibria
            if (skillName.IndexOf("Procella", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                bool hasSword = caster.Character.EquippedRightHand != null &&
                    (caster.Character.EquippedRightHand.Name.IndexOf("Espada", StringComparison.OrdinalIgnoreCase) >= 0 ||
                     caster.Character.EquippedRightHand.Category == ItemCategory.Arma);
                bool isPassistaSkin = caster.Character.CurrentOficio == OficioId.PassistaDaMorte ||
                    caster.Character.CurrentSkin == OficioId.PassistaDaMorte;
                if (!hasSword || !isPassistaSkin)
                {
                    reason = "Procella Fārum Ludibria exige estar equipado com espada e na skin de Passista da Morte.";
                    return false;
                }

                caster.IsProcellaTurn = true;
                int procellaCost = 0;
                if (caster.ProcellaConsecutiveCount == 0 || caster.ProcellaConsecutiveCount == 1)
                {
                    procellaCost = (int)Math.Ceiling(0.60 * caster.Character.CurrentMP);
                }
                else
                {
                    procellaCost = 0; // 3º uso consecutivo é gratuito!
                }

                if (procellaCost > 0)
                {
                    var acc = AionsEconomy.GetAccount(casterId);
                    if (acc != null)
                    {
                        double dI = Math.Min(acc.I, procellaCost);
                        double dA = procellaCost - dI;
                        acc.I -= dI;
                        acc.A -= dA;
                        caster.Character.CurrentMP = (int)acc.A;
                        caster.Character.CurrentINL = (int)acc.I;
                    }
                    else
                    {
                        caster.Character.CurrentMP = Math.Max(0, caster.Character.CurrentMP - procellaCost);
                    }
                }

                caster.CombatActionsUsed++;
                caster.HasActedThisTurn = true;
                reason = string.Format(CultureInfo.InvariantCulture,
                    "Procella Fārum Ludibria executada com sucesso (Uso consecutivo {0}, Custo {1} Aions).",
                    caster.ProcellaConsecutiveCount + 1, procellaCost);
                return true;
            }'''

if old_canact in app_code:
    app_code = app_code.replace(old_canact, new_canact)
    print("Procella placed at top of CommandExecuteSkill.")

with open(path_app, 'w', encoding='utf-8') as f:
    f.write(app_code)

# 3. Update Tests in EngineVerificationTest.cs
path_tests = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs'
with open(path_tests, 'r', encoding='utf-8') as f:
    test_code = f.read()

# Fix 29.03
old_t29_03 = '''            AssertTest(u29_3A.CurrentHP == 0 && !app29_3.GetUnit("U29_3A").IsKO && !app29_3.GetUnit("U29_3A").HasCondition(StatusCondition.Moribundo),
                "29.03: Teste 03 — Letal e prevenção de morte: Mors Negata! mantém vivo com HP=0 se Aions>0 e aliado vivo");'''

new_t29_03 = '''            AssertTest(u29_3A.CurrentHP == 0 && app29_3.GetUnit("U29_3A").IsAlive && !app29_3.GetUnit("U29_3A").HasCondition(StatusCondition.Moribundo),
                "29.03: Teste 03 — Letal e prevenção de morte: Mors Negata! mantém vivo com HP=0 se Aions>0 e aliado vivo");'''

if old_t29_03 in test_code:
    test_code = test_code.replace(old_t29_03, new_t29_03)
    print("Test 29.03 assert updated.")

# Fix 29.12
old_t29_12 = '''            app29_12.AddUnit(u29_12A, 1, 1, 1, UnitFacing8.East, "W01");
            app29_12.AddUnit(u29_12B, 2, 2, 1, UnitFacing8.West, "T01");
            app29_12.StartBattle();
            app29_12.GetUnit("U29_12A").CT = 100;
            app29_12.TryOpenTurnForReadyUnit();
            string r12_move, r12_act;
            bool movedFirst = app29_12.CommandMove("U29_12A", 1, 2, out r12_move);
            bool actSecond = app29_12.CommandAttack("U29_12A", "U29_12B", out r12_act);'''

new_t29_12 = '''            app29_12.AddUnit(u29_12A, 1, 1, 1, UnitFacing8.East, "W01");
            app29_12.AddUnit(u29_12B, 2, 1, 3, UnitFacing8.West, "T01");
            app29_12.StartBattle();
            app29_12.GetUnit("U29_12A").CT = 100;
            app29_12.TryOpenTurnForReadyUnit();
            string r12_move, r12_act;
            bool movedFirst = app29_12.CommandMove("U29_12A", 1, 2, out r12_move); // Destino (1, 2) adjacente a (1, 3)
            bool actSecond = app29_12.CommandAttack("U29_12A", "U29_12B", out r12_act);'''

if old_t29_12 in test_code:
    test_code = test_code.replace(old_t29_12, new_t29_12)
    print("Test 29.12 coordinates updated.")

# Fix 29.13
old_t29_13 = '''            app29_13.AddUnit(u29_13A, 1, 1, 1, UnitFacing8.East, "W01");
            app29_13.AddUnit(u29_13B, 2, 2, 1, UnitFacing8.West, "T01");
            app29_13.StartBattle();
            app29_13.GetUnit("U29_13A").CT = 100;
            app29_13.TryOpenTurnForReadyUnit();
            string r13_act, r13_move;
            bool actFirst = app29_13.CommandAttack("U29_13A", "U29_13B", out r13_act);
            bool moveSecond = app29_13.CommandMove("U29_13A", 1, 2, out r13_move);'''

new_t29_13 = '''            app29_13.AddUnit(u29_13A, 1, 1, 2, UnitFacing8.East, "W01");
            app29_13.AddUnit(u29_13B, 2, 1, 3, UnitFacing8.West, "T01");
            app29_13.StartBattle();
            app29_13.GetUnit("U29_13A").CT = 100;
            app29_13.TryOpenTurnForReadyUnit();
            string r13_act, r13_move;
            bool actFirst = app29_13.CommandAttack("U29_13A", "U29_13B", out r13_act); // Ataca adjacente em (1, 3)
            bool moveSecond = app29_13.CommandMove("U29_13A", 1, 1, out r13_move); // Move depois para (1, 1)'''

if old_t29_13 in test_code:
    test_code = test_code.replace(old_t29_13, new_t29_13)
    print("Test 29.13 coordinates updated.")

# Fix 29.22
old_t29_22 = '''            var acc22 = app29_22.AionsEconomy.GetAccount("U_AION22");
            double a_before22 = acc22.A;
            double i_before22 = acc22.I;
            double b_before22 = app29_22.AionsEconomy.BankINL;
            app29_22.AdvanceOneClocktick();
            double a_after22 = acc22.A;
            double i_after22 = acc22.I;
            double b_after22 = app29_22.AionsEconomy.BankINL;
            // B diminui pelo crédito, I aumenta, A normal inalterado!
            AssertTest(a_after22 == a_before22 && (b_before22 - b_after22) == (i_after22 - i_before22),
                "29.22: Teste 22 — Conciliação das três reservas: B_novo = B - crédito, I_novo = I + crédito, A_novo = A");'''

new_t29_22 = '''            var acc22 = app29_22.AionsEconomy.GetAccount("U_AION22");
            var accFoe22 = app29_22.AionsEconomy.GetAccount("U_FOE22");
            accFoe22.Physiology = PhysiologyTag.Exalador; // Exalador não absorve, apenas Inalador capta!
            double a_before22 = acc22.A;
            double i_before22 = acc22.I;
            double b_before22 = app29_22.AionsEconomy.BankINL;
            app29_22.AdvanceOneClocktick();
            double a_after22 = acc22.A;
            double i_after22 = acc22.I;
            double b_after22 = app29_22.AionsEconomy.BankINL;
            double credit = i_after22 - i_before22;
            // B diminui exatamente pelo crédito absorvido, I aumenta, A normal inalterado!
            AssertTest(a_after22 == a_before22 && (b_before22 - b_after22) == credit && credit > 0,
                "29.22: Teste 22 — Conciliação das três reservas: B_novo = B - crédito, I_novo = I + crédito, A_novo = A");'''

if old_t29_22 in test_code:
    test_code = test_code.replace(old_t29_22, new_t29_22)
    print("Test 29.22 physiology updated.")

with open(path_tests, 'w', encoding='utf-8') as f:
    f.write(test_code)

print("Batch fixes completed.")
