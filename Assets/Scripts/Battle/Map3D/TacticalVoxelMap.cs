namespace SfNL.Battle.Map3D
{
    using System.Collections.Generic;
    using UnityEngine;
    using SfNL.Core.Rules;

    public class TacticalVoxelMap : MonoBehaviour
    {
        public const int WIDTH = 16;
        public const int DEPTH = 16;

        private readonly TacticalTile[,] m_tiles = new TacticalTile[WIDTH, DEPTH];

        public void GenerateMap()
        {
            for (int x = 0; x < WIDTH; x++)
            {
                for (int z = 0; z < DEPTH; z++)
                {
                    int h = (x >= 4 && x <= 10 && z >= 4 && z <= 10) ? 3 : (x <= 2 ? 0 : 1);
                    SurfaceMaterialType surf = (h == 0) ? SurfaceMaterialType.Rio :
                                               (h == 3) ? SurfaceMaterialType.PisoPedra : SurfaceMaterialType.GramadoFertil;

                    TacticalTile tile = new TacticalTile();
                    tile.GridX = x;
                    tile.GridZ = z;
                    tile.HeightH = h;
                    tile.Surface = surf;

                    m_tiles[x, z] = tile;
                }
            }
            Debug.Log(string.Format("[TacticalVoxelMap] Mapa 3D de Voxels gerado com {0}x{1} quadros.", WIDTH, DEPTH));
        }

        public TacticalTile GetTile(int x, int z)
        {
            if (x >= 0 && x < WIDTH && z >= 0 && z < DEPTH) return m_tiles[x, z];
            return null;
        }

        public List<SurfaceMaterialType> GetAllSurfaces()
        {
            List<SurfaceMaterialType> list = new List<SurfaceMaterialType>(WIDTH * DEPTH);
            for (int x = 0; x < WIDTH; x++)
                for (int z = 0; z < DEPTH; z++)
                    list.Add(m_tiles[x, z].Surface);
            return list;
        }
    }
}
