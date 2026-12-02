// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Célula Lógica do Tabuleiro Tático (X, Y, Z, Superfície, G, Ocupação)
// ============================================================================

namespace SfNL.Core.Board
{
    using System;
    using System.Globalization;

    public class TacticalGridCell
    {
        public int X { get; private set; }
        public int Y { get; private set; }
        public int ElevationZ { get; set; }
        public SurfaceType Surface { get; set; }
        public double FactorG { get { return SurfaceInfo.GetFactorG(Surface); } }
        public string OccupantUnitId { get; set; }
        public bool IsWalkable { get; set; }
        public BoardHighlightType Highlight { get; set; }

        public TacticalGridCell(int x, int y, SurfaceType surface = SurfaceType.Grama, int elevationZ = 0)
        {
            X = x;
            Y = y;
            Surface = surface;
            ElevationZ = elevationZ;
            IsWalkable = (surface != SurfaceType.Obstaculo);
            OccupantUnitId = null;
            Highlight = BoardHighlightType.None;
        }

        public string ChessCoordinate
        {
            get
            {
                // Colunas A, B, C... Linhas 1, 2, 3...
                char col = (char)('A' + X);
                int row = Y + 1;
                return col.ToString() + row.ToString(CultureInfo.InvariantCulture);
            }
        }

        public int GetMovementCost(bool isNaga = false)
        {
            if (!IsWalkable) return 999;
            return SurfaceInfo.GetMovementCost(Surface, isNaga);
        }
    }
}
