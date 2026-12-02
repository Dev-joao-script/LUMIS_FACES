// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109 REV3
// Inteligência Artificial Canônica de Testes e Batalha Autônoma (Seção 11 / 21)
// ============================================================================

namespace SfNL.Core.AI
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Application;
    using SfNL.Core.Board;
    using SfNL.Core.Rules;
    using SfNL.Core.Jobs;
    using SfNL.Core.Telemetry;

    public class SimpleTestAi
    {
        public static bool ExecuteTurn(BattleApplication app, string aiUnitId)
        {
            if (app == null || string.IsNullOrEmpty(aiUnitId)) return false;
            if (app.ActiveTurnUnitId != aiUnitId) return false;

            BattleUnitState aiUnit;
            if (!app.Units.TryGetValue(aiUnitId, out aiUnit) || !aiUnit.IsAlive) return false;

            // Se a unidade já estiver recitando um feitiço ativo, apenas conclui a recitação
            if (!string.IsNullOrEmpty(aiUnit.ActiveCastingSkill) && aiUnit.CastingTicksRemaining > 0)
            {
                string rEnd;
                app.CommandEndTurn(aiUnitId, out rEnd);
                return true;
            }

            // 1. Identificar inimigos vivos
            BattleUnitState nearestEnemy = null;
            int shortestDist = int.MaxValue;

            foreach (var u in app.Units.Values)
            {
                if (u.IsAlive && u.TeamId != aiUnit.TeamId)
                {
                    int dist = Math.Abs(u.GridX - aiUnit.GridX) + Math.Abs(u.GridY - aiUnit.GridY);
                    if (dist < shortestDist)
                    {
                        shortestDist = dist;
                        nearestEnemy = u;
                    }
                }
            }

            if (nearestEnemy == null)
            {
                // Nenhum inimigo vivo restante: vitória iminente
                string r;
                app.CommandEndTurn(aiUnitId, out r);
                return true;
            }

            // Determinar alcance de ataque
            bool isArcher = (aiUnit.Character.CurrentOficio == OficioId.Arqueiro);
            bool isMage = (aiUnit.Character.CurrentOficio == OficioId.Mago);
            int attackRange = isArcher ? 5 : 1;

            // 2. Se já puder atingir sem mover (Atacar antes de mover - Economia de Ações)
            bool acted = false;
            if (shortestDist <= attackRange && !aiUnit.HasActedThisTurn)
            {
                string r;
                if (app.CommandAttack(aiUnitId, nearestEnemy.Character.Id, out r))
                {
                    acted = true;
                }
            }
            else if (isMage && shortestDist <= 4 && !aiUnit.HasActedThisTurn)
            {
                // Tenta lançar magia Ignis Orbis! ou Ventus Orbis!
                string r;
                if (app.CommandExecuteSkill(aiUnitId, "Ignis Orbis!", nearestEnemy.GridX, nearestEnemy.GridY, true, out r))
                {
                    acted = true;
                }
            }

            // 3. Movimentar em direção ao inimigo se não estiver no alcance
            if (!aiUnit.HasMovedThisTurn)
            {
                bool isNaga = (aiUnit.Character.OriginalRace == RaceType.Naga);
                HashSet<string> enemyCoords = new HashSet<string>();
                foreach (var kvp in app.Units)
                {
                    if (kvp.Value.IsAlive && kvp.Value.TeamId != aiUnit.TeamId)
                    {
                        enemyCoords.Add(kvp.Value.GridX + "," + kvp.Value.GridY);
                    }
                }

                var validMoves = app.Board.FindValidMoveTargets(aiUnit.GridX, aiUnit.GridY, aiUnit.Character.Move, aiUnit.Character.Jump, isNaga, enemyCoords);
                TacticalGridCell bestCell = null;
                int bestDistToEnemy = shortestDist;

                for (int i = 0; i < validMoves.Count; i++)
                {
                    var cell = validMoves[i];
                    int d = Math.Abs(cell.X - nearestEnemy.GridX) + Math.Abs(cell.Y - nearestEnemy.GridY);
                    if (d < bestDistToEnemy)
                    {
                        bestDistToEnemy = d;
                        bestCell = cell;
                    }
                }

                if (bestCell != null)
                {
                    string r;
                    app.CommandMove(aiUnitId, bestCell.X, bestCell.Y, out r);
                }
            }

            // 4. Se moveu e ainda não agiu, tentar atacar da nova posição
            int newDist = Math.Abs(aiUnit.GridX - nearestEnemy.GridX) + Math.Abs(aiUnit.GridY - nearestEnemy.GridY);
            if (!aiUnit.HasActedThisTurn)
            {
                if (newDist <= attackRange)
                {
                    string r;
                    app.CommandAttack(aiUnitId, nearestEnemy.Character.Id, out r);
                }
                else if (isMage && newDist <= 4)
                {
                    string r;
                    app.CommandExecuteSkill(aiUnitId, "Ignis Orbis!", nearestEnemy.GridX, nearestEnemy.GridY, true, out r);
                }
            }

            // 5. Finalizar turno com registro de motivo se encerrou sem ação (Seção 11)
            string reasonEnd;
            UnitFacing8 finalFacing = aiUnit.Facing;
            if (nearestEnemy != null)
            {
                // Orientar de frente para o inimigo mais próximo
                int dx = nearestEnemy.GridX - aiUnit.GridX;
                int dy = nearestEnemy.GridY - aiUnit.GridY;
                if (Math.Abs(dx) >= Math.Abs(dy))
                {
                    finalFacing = dx >= 0 ? UnitFacing8.East : UnitFacing8.West;
                }
                else
                {
                    finalFacing = dy >= 0 ? UnitFacing8.North : UnitFacing8.South;
                }
            }

            app.CommandEndTurn(aiUnitId, finalFacing, out reasonEnd);
            return true;
        }
    }
}
