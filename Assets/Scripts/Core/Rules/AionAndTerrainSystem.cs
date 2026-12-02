namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;

    public enum SurfaceMaterialType
    {
        TerraBatida = 0x00,
        Areia = 0x01,
        Estalactite = 0x02,
        GramadoFertil = 0x03,
        MatagalAlto = 0x04,
        Neve = 0x05,
        Desfiladeiro = 0x06,
        Cascalho = 0x07,
        Ermos = 0x08,
        Pantano = 0x09,
        CharcoMangue = 0x0A,
        PantanoEnvenenado = 0x0B,
        LavaRochosa = 0x0C,
        Gelo = 0x0D,
        CanalAgua = 0x0E,
        Rio = 0x0F,
        Lago = 0x10,
        Mar = 0x11,
        Lava = 0x12,
        Estrada = 0x13,
        PisoMadeira = 0x14,
        PisoPedra = 0x15,
        Telhado = 0x16,
        ParedePedra = 0x17,
        Ceu = 0x18,
        Escuridao = 0x19,
        Sal = 0x1A,
        Livro = 0x1B,
        Obstaculo = 0x1C,
        Tapete = 0x1D,
        Arvore = 0x1E,
        Caixa = 0x1F,
        Tijolo = 0x20,
        Chamine = 0x21,
        ParedeLama = 0x22,
        Ponte = 0x23,
        PlantaAquatica = 0x24,
        Escada = 0x25,
        Movel = 0x26,
        Hera = 0x27,
        Deck = 0x28,
        Maquinario = 0x29,   // 0.0 Aions/quadro (Metal tecnológico)
        ChapaDeFerro = 0x2A, // 0.0 Aions/quadro (Asfixia Arcana)
        Musgo = 0x2B,
        Lapide = 0x2C,
        Cachoeira = 0x2D,
        Caixao = 0x2E,
        SecaoTransversal = 0x3F
    }

    public enum EcologicalGrade
    {
        ArtificialMorto = 0, // 0.0 a 0.6x Aions
        MineralSeco = 1,     // 1.0x Aions
        NaturalVivo = 2,     // 1.5x Aions
        Hidrosfera = 3,      // 2.2x Aions
        PrimordialArcano = 4 // 3.2x Aions
    }

    public static class TerrainAionRules
    {
        // Conforme V109 e Resolução DÚVIDA 07: concentração inicial de metal pode ser 0 (sem piso 80, sem teto 650)
        public const int ARENA_AIONS_MIN = 0;
        public const int ARENA_AIONS_MAX = int.MaxValue;

        public static float GetSurfaceAionRate(SurfaceMaterialType surface)
        {
            switch (surface)
            {
                case SurfaceMaterialType.ChapaDeFerro:
                case SurfaceMaterialType.Maquinario:
                    return 0.0f; // DEC-13: Chapa de metal e engrenagens fornecem EXATAMENTE 0 Aions
                case SurfaceMaterialType.PantanoEnvenenado:
                case SurfaceMaterialType.Estalactite:
                case SurfaceMaterialType.LavaRochosa:
                    return 3.2f;
                case SurfaceMaterialType.Pantano:
                case SurfaceMaterialType.CharcoMangue:
                case SurfaceMaterialType.Rio:
                case SurfaceMaterialType.Lago:
                case SurfaceMaterialType.Mar:
                case SurfaceMaterialType.CanalAgua:
                    return 2.2f;
                case SurfaceMaterialType.GramadoFertil:
                case SurfaceMaterialType.MatagalAlto:
                case SurfaceMaterialType.Neve:
                    return 1.5f;
                default:
                    return 1.0f;
            }
        }

        public static bool IsWaterSurface(SurfaceMaterialType surface)
        {
            return surface == SurfaceMaterialType.Pantano ||
                   surface == SurfaceMaterialType.CharcoMangue ||
                   surface == SurfaceMaterialType.PantanoEnvenenado ||
                   surface == SurfaceMaterialType.CanalAgua ||
                   surface == SurfaceMaterialType.Rio ||
                   surface == SurfaceMaterialType.Lago ||
                   surface == SurfaceMaterialType.Mar;
        }

        public static int CalculateArenaPool(IList<SurfaceMaterialType> tiles)
        {
            if (tiles == null || tiles.Count == 0) return ARENA_AIONS_MIN;
            float total = 0f;
            for (int i = 0; i < tiles.Count; i++)
            {
                total += GetSurfaceAionRate(tiles[i]) * 4.0f;
            }
            int pool = (int)total;
            if (pool < ARENA_AIONS_MIN) pool = ARENA_AIONS_MIN;
            if (pool > ARENA_AIONS_MAX) pool = ARENA_AIONS_MAX;
            return pool;
        }
    }
}
