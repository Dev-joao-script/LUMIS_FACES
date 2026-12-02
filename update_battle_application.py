import io

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    code = f.read()

target1 = """            if (readyUnit != null)
            {
                ActiveTurnUnitId = readyUnit.Character.Id;
                readyUnit.HasMovedThisTurn = false;
                readyUnit.HasActedThisTurn = false;"""

replacement1 = """            if (readyUnit != null)
            {
                ActiveTurnUnitId = readyUnit.Character.Id;
                readyUnit.HasMovedThisTurn = false;
                readyUnit.HasActedThisTurn = false;
                readyUnit.TurnStartGridX = readyUnit.GridX;
                readyUnit.TurnStartGridY = readyUnit.GridY;"""

if target1 in code:
    code = code.replace(target1, replacement1, 1)
    print("Target 1 replaced successfully")
else:
    print("Target 1 not found")

target2 = """            // Decremento de CT: 100 pontos consumidos ao fim do turno
            unit.CT = Math.Max(0, unit.CT - 100);
            unit.Character.CurrentCT = unit.CT;
            ActiveTurnUnitId = null;

            reason = "Turno finalizado com sucesso.";
            return true;
        }
    }
}"""

replacement2 = """            // Decremento de CT: 100 pontos consumidos ao fim do turno
            unit.CT = Math.Max(0, unit.CT - 100);
            unit.Character.CurrentCT = unit.CT;
            ActiveTurnUnitId = null;

            reason = "Turno finalizado com sucesso.";
            return true;
        }

        /// <summary>
        /// Finaliza o turno permitindo ao jogador definir a orientação final do personagem (N, S, E, W).
        /// </summary>
        public bool CommandEndTurn(string unitId, UnitFacing8? newFacing, out string reason)
        {
            if (newFacing.HasValue)
            {
                BattleUnitState u;
                if (Units.TryGetValue(unitId, out u))
                {
                    u.Facing = newFacing.Value;
                }
            }
            return CommandEndTurn(unitId, out reason);
        }

        /// <summary>
        /// Desfaz o movimento do turno corrente se o jogador ainda não realizou uma ação (Estilo FFT).
        /// </summary>
        public bool CommandUndoMove(string unitId, out string reason)
        {
            if (State != BattleState.InProgress)
            {
                reason = "Batalha não está em progresso.";
                return false;
            }
            if (ActiveTurnUnitId != unitId)
            {
                reason = "Não é o turno próprio desta unidade.";
                return false;
            }
            BattleUnitState unit;
            if (!Units.TryGetValue(unitId, out unit) || !unit.IsAlive)
            {
                reason = "Unidade inexistente ou incapacitada.";
                return false;
            }
            if (!unit.HasMovedThisTurn)
            {
                reason = "A unidade ainda não se movimentou neste turno.";
                return false;
            }
            if (unit.HasActedThisTurn)
            {
                reason = "Não é possível desfazer o movimento após agir.";
                return false;
            }

            Board.ClearOccupant(unit.GridX, unit.GridY);
            unit.GridX = unit.TurnStartGridX;
            unit.GridY = unit.TurnStartGridY;
            Board.SetOccupant(unit.GridX, unit.GridY, unitId);
            unit.HasMovedThisTurn = false;
            reason = "Movimento desfeito com sucesso.";

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.MOVEMENT,
                    EventType = "UNIT_MOVE_UNDONE",
                    Clocktick = Clocktick,
                    ActorUnitId = unitId,
                    Position = Board.GetCell(unit.GridX, unit.GridY).ChessCoordinate,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = "Movimento revertido para a coordenada inicial do turno."
                };
                TraceSink.Emit(ev);
            }

            return true;
        }
    }
}"""

if target2 in code:
    code = code.replace(target2, replacement2, 1)
    print("Target 2 replaced successfully")
else:
    print("Target 2 not found")

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("BattleApplication.cs saved successfully")
