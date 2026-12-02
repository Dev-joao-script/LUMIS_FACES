// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Superfícies e Tipos de Destaque do Tabuleiro Tático
// ============================================================================

namespace SfNL.Core.Board
{
    public enum SurfaceType
    {
        Grama,      // G = 1.5, Move = 1
        Terra,      // G = 1.0, Move = 1
        Pedra,      // G = 0.6, Move = 1
        Agua,       // G = 2.2, Move = 3 (Naga = 1)
        Metal,      // G = 0.0, Move = 1
        Madeira,    // G = 1.0, Move = 1
        Obstaculo,  // G = 0.0, Bloqueado
        Primordial  // G = 3.2, Move = 1 (Eq. 117 / CN03)
    }

    public enum BoardHighlightType
    {
        None,
        Move,           // Azul: Destinos válidos de movimento
        AttackTarget,   // Vermelho: Alvos válidos de ataque
        CastRange,      // Roxo: Alcance de conjuração
        AoEPreview,     // Amarelo: Área de efeito prevista
        Selected,       // Branco: Unidade selecionada
        Blocked         // Cinza: Quadrados bloqueados
    }

    public static class SurfaceInfo
    {
        public static double GetFactorG(SurfaceType surface)
        {
            switch (surface)
            {
                case SurfaceType.Grama:     return 1.5;
                case SurfaceType.Terra:     return 1.0;
                case SurfaceType.Pedra:     return 0.6;
                case SurfaceType.Agua:      return 2.2;
                case SurfaceType.Metal:     return 0.0;
                case SurfaceType.Madeira:   return 1.0;
                case SurfaceType.Obstaculo: return 0.0;
                case SurfaceType.Primordial: return 3.2;
                default: return 1.0;
            }
        }

        public static int GetMovementCost(SurfaceType surface, bool isNaga = false)
        {
            switch (surface)
            {
                case SurfaceType.Agua:
                    return isNaga ? 1 : 3;
                case SurfaceType.Obstaculo:
                    return 999;
                default:
                    return 1;
            }
        }

        public static Rules.ElementType GetSurfaceElement(SurfaceType surface)
        {
            switch (surface)
            {
                case SurfaceType.Agua: return Rules.ElementType.Agua;
                case SurfaceType.Grama: return Rules.ElementType.Natureza;
                case SurfaceType.Terra: return Rules.ElementType.Terra;
                case SurfaceType.Pedra: return Rules.ElementType.Terra;
                case SurfaceType.Metal: return Rules.ElementType.Metal;
                case SurfaceType.Madeira: return Rules.ElementType.Natureza;
                case SurfaceType.Primordial: return Rules.ElementType.Cosmico;
                default: return Rules.ElementType.None;
            }
        }
    }
}
