import io
import sys

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Atualizar TryOpenTurnForReadyUnit
target_open_turn = """            if (readyUnit != null)
            {
                ActiveTurnUnitId = readyUnit.Character.Id;
                readyUnit.HasMovedThisTurn = false;
                readyUnit.HasActedThisTurn = false;
                readyUnit.TurnStartGridX = readyUnit.GridX;
                readyUnit.TurnStartGridY = readyUnit.GridY;"""

replacement_open_turn = """            if (readyUnit != null)
            {
                ActiveTurnUnitId = readyUnit.Character.Id;
                readyUnit.MoveActionsAvailable = 1;
                readyUnit.CombatActionsAvailable = 1;
                readyUnit.MoveActionsUsed = 0;
                readyUnit.CombatActionsUsed = 0;
                readyUnit.HasMovedThisTurn = false;
                readyUnit.HasActedThisTurn = false;
                readyUnit.TurnStartGridX = readyUnit.GridX;
                readyUnit.TurnStartGridY = readyUnit.GridY;"""

if target_open_turn in code:
    code = code.replace(target_open_turn, replacement_open_turn, 1)
    print("1. TryOpenTurnForReadyUnit atualizado com ações disponíveis!")
else:
    print("AVISO: target_open_turn não encontrado com precisão exata")

# 2. Atualizar CommandMove para checar unit.CanMove e incrementar MoveActionsUsed
target_cmd_move = """            if (unit.HasMovedThisTurn)
            {
                reason = "Unidade já se movimentou neste turno.";
                return false;
            }"""

replacement_cmd_move = """            if (!unit.CanMove)
            {
                reason = "A unidade não possui permissão de Movimento (MOVE) disponível neste turno (ou está impedida por condição).";
                return false;
            }"""

if target_cmd_move in code:
    code = code.replace(target_cmd_move, replacement_cmd_move, 1)
    print("2a. CommandMove validando unit.CanMove!")

target_cmd_move_success = """            unit.HasMovedThisTurn = true;
            reason = "Movimento realizado com sucesso.";"""

replacement_cmd_move_success = """            unit.HasMovedThisTurn = true;
            unit.MoveActionsUsed++;
            reason = "Movimento realizado com sucesso.";"""

if target_cmd_move_success in code:
    code = code.replace(target_cmd_move_success, replacement_cmd_move_success, 1)
    print("2b. CommandMove incrementando MoveActionsUsed!")

# 3. Atualizar CommandUndoMove para decrementar MoveActionsUsed
target_undo_move = """            unit.HasMovedThisTurn = false;
            reason = "Movimento desfeito com sucesso.";"""

replacement_undo_move = """            unit.HasMovedThisTurn = false;
            if (unit.MoveActionsUsed > 0) unit.MoveActionsUsed--;
            reason = "Movimento desfeito com sucesso.";"""

if target_undo_move in code:
    code = code.replace(target_undo_move, replacement_undo_move, 1)
    print("3. CommandUndoMove decrementando MoveActionsUsed!")

# 4. Atualizar CommandAttack para checar attacker.CanAct e incrementar CombatActionsUsed
target_cmd_atk = """            if (attacker.HasActedThisTurn)
            {
                reason = "Unidade já agiu neste turno.";
                return false;
            }"""

replacement_cmd_atk = """            if (!attacker.CanAct)
            {
                reason = "A unidade não possui permissão de Combate (ACT) disponível neste turno (ou está impedida por condição).";
                return false;
            }"""

if target_cmd_atk in code:
    code = code.replace(target_cmd_atk, replacement_cmd_atk, 1)
    print("4a. CommandAttack validando attacker.CanAct!")

target_cmd_atk_success = """            attacker.HasActedThisTurn = true;
            reason = string.Format(CultureInfo.InvariantCulture, "Ataque acertou! Dano líquido: {0}. HP Defensor: {1}->{2}", liquidDamage, hpBefore, hpAfter);"""

replacement_cmd_atk_success = """            attacker.HasActedThisTurn = true;
            attacker.CombatActionsUsed++;
            reason = string.Format(CultureInfo.InvariantCulture, "Ataque acertou! Dano líquido: {0}. HP Defensor: {1}->{2}", liquidDamage, hpBefore, hpAfter);"""

if target_cmd_atk_success in code:
    code = code.replace(target_cmd_atk_success, replacement_cmd_atk_success, 1)
    print("4b. CommandAttack incrementando CombatActionsUsed!")

# 5. Atualizar CommandEndTurn com Restituição de CT e Auto-Avanço de Turno
target_cmd_end_turn = """            // Decremento de CT: 100 pontos consumidos ao fim do turno
            unit.CT = Math.Max(0, unit.CT - 100);
            unit.Character.CurrentCT = unit.CT;
            ActiveTurnUnitId = null;

            reason = "Turno finalizado com sucesso.";
            return true;"""

replacement_cmd_end_turn = """            // Economia de Ações canônica (Manual V109 e regras clássicas):
            // - Moveu e Agiu: 100 CT consumidos (0 restituição)
            // - Moveu sem Agir: 80 CT consumidos (+20 CT restituídos por ação poupada)
            // - Agiu sem Mover: 80 CT consumidos (+20 CT restituídos por movimento poupado)
            // - Nem moveu nem agiu (Wait puro): 60 CT consumidos (+40 CT restituídos)
            int ctInitial = unit.CT;
            int ctSpent = 100;
            int ctRefund = 0;

            bool didMove = (unit.MoveActionsUsed > 0);
            bool didAct = (unit.CombatActionsUsed > 0);

            if (didMove && didAct)
            {
                ctSpent = 100;
                ctRefund = 0;
            }
            else if (didMove && !didAct)
            {
                ctSpent = 80;
                ctRefund = 20;
            }
            else if (!didMove && didAct)
            {
                ctSpent = 80;
                ctRefund = 20;
            }
            else // Esperar puro
            {
                ctSpent = 60;
                ctRefund = 40;
            }

            unit.CT = Math.Max(0, unit.CT - ctSpent);
            unit.Character.CurrentCT = unit.CT;
            ActiveTurnUnitId = null;

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.TURN,
                    EventType = "UNIT_TURN_ENDED",
                    Clocktick = Clocktick,
                    ActorUnitId = unitId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture,
                        "Turno de {0} encerrado. Ações: Move={1}, Act={2}. CT: {3}->{4} (Gasto={5}, Restituição={6}). Orientação final={7}",
                        unit.Character.Name, didMove, didAct, ctInitial, unit.CT, ctSpent, ctRefund, unit.Facing)
                };
                ev.Parameters["ct_initial"] = ctInitial.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["ct_spent"] = ctSpent.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["ct_refund"] = ctRefund.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["ct_final"] = unit.CT.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["move_used"] = didMove.ToString();
                ev.Parameters["act_used"] = didAct.ToString();
                ev.Parameters["facing_final"] = unit.Facing.ToString();
                TraceSink.Emit(ev);
            }

            // Auto-avanço da timeline para a próxima unidade pronta (Sem exigir clique manual)
            if (State == BattleState.InProgress)
            {
                AdvanceToNextTurn();
            }

            reason = "Turno finalizado com sucesso.";
            return true;"""

if target_cmd_end_turn in code:
    code = code.replace(target_cmd_end_turn, replacement_cmd_end_turn, 1)
    print("5. CommandEndTurn atualizado com Restituição de CT e Auto-Avanço!")
else:
    print("AVISO: target_cmd_end_turn não encontrado com precisão exata")

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Etapa P2 gravada no BattleApplication.cs")
