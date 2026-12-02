namespace SfNL.Core.Rules
{
    using System;

    public struct CeleritasResult
    {
        public int NewMove;
        public int NewSpeed;

        public CeleritasResult(int m, int s)
        {
            NewMove = m;
            NewSpeed = s;
        }
    }

    /// <summary>
    /// As Três Dádivas Místicas (Manual V109, aba 'Tria Dono' / Seção 10).
    /// - Vis: Ímpeto x 1.25. Duração = 1 + floor(Fé / 50).
    /// - Celeritas: Move +1 e Speed x 1.10 (arredondamento ao inteiro mais próximo). Duração = 1 + floor(Fé / 50).
    /// - Aiones: +25% dos Aions atuais * M18(inato_emissor, inato_alvo). Pode ultrapassar a reserva máxima!
    ///   Duração = 1 + floor(Fé / 50).
    /// </summary>
    public static class TriaDonoSystem
    {
        public static int CalculateVisImpeto(int currentImpeto)
        {
            return (int)Math.Floor(currentImpeto * 1.25f);
        }

        public static int CalculateDonoDuration(int casterFe)
        {
            return 1 + (int)Math.Floor(casterFe / 50.0f);
        }

        public static CeleritasResult ApplyCeleritas(int currentMove, int currentSpeed)
        {
            int newM = currentMove + 1;
            int newS = (int)Math.Round(currentSpeed * 1.10f); // Arredondamento ao inteiro mais próximo
            return new CeleritasResult(newM, Math.Min(60, newS));
        }

        public static int CalculateAionesAionGain(int currentAions, ElementType casterElem, ElementType targetElem)
        {
            float m18 = ElementalMatrix.GetMultiplier(casterElem, targetElem);
            float baseGain = currentAions * 0.25f;
            return (int)Math.Round(baseGain * m18);
        }

        /// <summary>
        /// Aiones pode ultrapassar a reserva máxima de Aions normais por exceção expressa (Manual V109 / Seção 10.3).
        /// </summary>
        public static int ApplyAionesGain(CharacterData target, int gain)
        {
            if (target == null || gain <= 0) return 0;
            target.CurrentMP += gain; // Sem clamp contra MaxMP!
            return target.CurrentMP;
        }
    }
}
