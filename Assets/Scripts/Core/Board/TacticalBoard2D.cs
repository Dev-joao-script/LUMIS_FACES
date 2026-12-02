// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Tabuleiro Tático Lógico (Grid 2D/3D com Relevo, Superfícies, G e Eq. 117)
// ============================================================================

namespace SfNL.Core.Board
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;

    public class TacticalBoard2D
    {
        private readonly int m_width;
        private readonly int m_height;
        private readonly TacticalGridCell[,] m_cells;

        public int Width { get { return m_width; } }
        public int Height { get { return m_height; } }

        public TacticalBoard2D(int width = 12, int height = 12)
        {
            m_width = Math.Max(4, width);
            m_height = Math.Max(4, height);
            m_cells = new TacticalGridCell[m_width, m_height];

            InitializeDefaultGrid();
        }

        private void InitializeDefaultGrid()
        {
            for (int x = 0; x < m_width; x++)
            {
                for (int y = 0; y < m_height; y++)
                {
                    m_cells[x, y] = new TacticalGridCell(x, y, SurfaceType.Grama, 0);
                }
            }
        }

        public bool IsWithinBounds(int x, int y)
        {
            return x >= 0 && x < m_width && y >= 0 && y < m_height;
        }

        public TacticalGridCell GetCell(int x, int y)
        {
            if (!IsWithinBounds(x, y)) return null;
            return m_cells[x, y];
        }

        public TacticalGridCell GetCellByChessCoordinate(string coord)
        {
            if (string.IsNullOrEmpty(coord) || coord.Length < 2) return null;
            char colChar = char.ToUpperInvariant(coord[0]);
            int x = colChar - 'A';
            int y;
            if (int.TryParse(coord.Substring(1), out y))
            {
                return GetCell(x, y - 1);
            }
            return null;
        }

        public void SetCell(int x, int y, SurfaceType surface, int elevationZ = 0)
        {
            if (!IsWithinBounds(x, y)) return;
            m_cells[x, y].Surface = surface;
            m_cells[x, y].ElevationZ = elevationZ;
            m_cells[x, y].IsWalkable = (surface != SurfaceType.Obstaculo);
        }

        public void SetOccupant(int x, int y, string unitId)
        {
            if (!IsWithinBounds(x, y)) return;
            m_cells[x, y].OccupantUnitId = unitId;
        }

        public void ClearOccupant(int x, int y)
        {
            if (!IsWithinBounds(x, y)) return;
            m_cells[x, y].OccupantUnitId = null;
        }

        public void ClearHighlights()
        {
            for (int x = 0; x < m_width; x++)
            {
                for (int y = 0; y < m_height; y++)
                {
                    m_cells[x, y].Highlight = BoardHighlightType.None;
                }
            }
        }

        public void SetHighlight(int x, int y, BoardHighlightType highlight)
        {
            if (!IsWithinBounds(x, y)) return;
            m_cells[x, y].Highlight = highlight;
        }

        /// <summary>
        /// Equação 117: Concentração Natural Atmosférica
        /// N = floor(5.625 * sum(G))
        /// Metal G = 0.0, Fatores normativos: 0; 0.6; 1; 1.5; 2.2; 3.2
        /// </summary>
        public int CalculateTotalNaturalConcentrationN(out double rawSumG)
        {
            double sumG = 0.0;
            for (int x = 0; x < m_width; x++)
            {
                for (int y = 0; y < m_height; y++)
                {
                    var cell = m_cells[x, y];
                    sumG += cell.FactorG;
                }
            }

            rawSumG = sumG;
            double rawN = 5.625 * sumG;
            return (int)Math.Floor(rawN);
        }

        public List<TacticalGridCell> FindValidMoveTargets(int startX, int startY, int movePoints, int jumpHeight, bool isNaga = false, HashSet<string> impassableCoords = null)
        {
            var validCells = new List<TacticalGridCell>();
            var costSoFar = new Dictionary<string, int>();
            var queue = new Queue<TacticalGridCell>();

            var startCell = GetCell(startX, startY);
            if (startCell == null) return validCells;

            string startKey = startX + "," + startY;
            costSoFar[startKey] = 0;
            queue.Enqueue(startCell);

            int[] dx = { 0, 1, 0, -1 };
            int[] dy = { 1, 0, -1, 0 };

            while (queue.Count > 0)
            {
                var current = queue.Dequeue();
                string currentKey = current.X + "," + current.Y;
                int currentCost = costSoFar[currentKey];

                for (int i = 0; i < 4; i++)
                {
                    int nx = current.X + dx[i];
                    int ny = current.Y + dy[i];

                    if (!IsWithinBounds(nx, ny)) continue;
                    var neighbor = m_cells[nx, ny];

                    if (!neighbor.IsWalkable) continue;

                    // Regra FFT: Unidades inimigas bloqueiam a passagem
                    string coordKey = nx + "," + ny;
                    if (impassableCoords != null && impassableCoords.Contains(coordKey)) continue;

                    // Checagem de Jump (desnível vertical |h_dest - h_orig| <= jump)
                    int deltaZ = Math.Abs(neighbor.ElevationZ - current.ElevationZ);
                    if (deltaZ > jumpHeight) continue;

                    int stepCost = neighbor.GetMovementCost(isNaga);
                    int newCost = currentCost + stepCost;

                    if (newCost <= movePoints)
                    {
                        string neighborKey = coordKey;
                        if (!costSoFar.ContainsKey(neighborKey) || newCost < costSoFar[neighborKey])
                        {
                            costSoFar[neighborKey] = newCost;
                            queue.Enqueue(neighbor);

                            // O quadrado de destino só é válido se desocupado (ou ocupado pelo próprio)
                            // Aliados permitem passar (pass-through), mas não é permitido terminar o turno sobre eles!
                            if (string.IsNullOrEmpty(neighbor.OccupantUnitId) || (nx == startX && ny == startY))
                            {
                                if (!validCells.Contains(neighbor) && !(nx == startX && ny == startY))
                                {
                                    validCells.Add(neighbor);
                                }
                            }
                        }
                    }
                }
            }

            return validCells;
        }

        public List<TacticalGridCell> FindValidAttackTargets(int startX, int startY, int minRange, int maxRange)
        {
            var targets = new List<TacticalGridCell>();
            for (int x = 0; x < m_width; x++)
            {
                for (int y = 0; y < m_height; y++)
                {
                    int dist = Math.Abs(x - startX) + Math.Abs(y - startY);
                    if (dist >= minRange && dist <= maxRange)
                    {
                        targets.Add(m_cells[x, y]);
                    }
                }
            }
            return targets;
        }
    }
}
