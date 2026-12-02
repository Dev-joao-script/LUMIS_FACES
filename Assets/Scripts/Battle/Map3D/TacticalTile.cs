namespace SfNL.Battle.Map3D
{
    using UnityEngine;
    using SfNL.Core.Rules;

    public class TacticalTile
    {
        public int GridX { get; set; }
        public int GridZ { get; set; }
        public int HeightH { get; set; } // Elevação vertical Z (Voxels)
        public SurfaceMaterialType Surface { get; set; }
        public bool IsOccupied { get; set; }
        public CharacterData Occupant { get; set; }

        public TacticalTile()
        {
            Surface = SurfaceMaterialType.PisoPedra;
            IsOccupied = false;
            Occupant = null;
        }

        public bool IsWater
        {
            get { return TerrainAionRules.IsWaterSurface(Surface); }
        }

        public int GetMoveCostForUnit(CharacterData unit)
        {
            if (IsOccupied) return 999; // Bloqueado
            if (IsWater)
            {
                // Se a unidade for Naga ou tiver Float, ignora penalidade de água!
                if (unit != null && unit.CanWalkOnWater) return 1;
                return 3; // Custo triplo para atravessar água
            }
            return 1;
        }
    }
}
