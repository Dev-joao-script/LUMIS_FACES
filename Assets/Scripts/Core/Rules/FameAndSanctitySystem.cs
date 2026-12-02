namespace SfNL.Core.Rules
{
    using System;

    public enum EncounterDangerLevel
    {
        P1, // Vitória +1 FP; Derrota -1 FP; sem Game Over
        P2, // Vitória +2 FP; Derrota -2 FP; sem Game Over
        P3, // Vitória +10 FP; Derrota -10 FP; falha na missão sem Game Over da campanha
        P4  // Vitória +30 FP; Derrota -30 FP; Game Over canônico
    }

    public struct EncounterFameResolution
    {
        public int NewFamePoints;
        public int DeltaFame;
        public bool IsGameOver;
        public bool IsMissionFailure;

        public EncounterFameResolution(int newFp, int delta, bool gameOver, bool missionFail)
        {
            NewFamePoints = newFp;
            DeltaFame = delta;
            IsGameOver = gameOver;
            IsMissionFailure = missionFail;
        }
    }

    public struct FameTier
    {
        public string Name;
        public int MinFamePoints;
        public int ImpetoBonus;

        public FameTier(string name, int fp, int impeto)
        {
            Name = name;
            MinFamePoints = fp;
            ImpetoBonus = impeto;
        }
    }

    /// <summary>
    /// Sistema de Fama e Invocações (Manual V109, aba 'Fama e Invocações' / Seção 15).
    /// </summary>
    public static class FameAndSanctitySystem
    {
        private static readonly FameTier[] s_tiers = new FameTier[10]
        {
            new FameTier("Civil", 0, 0),
            new FameTier("Aventureiro", 12, 1),
            new FameTier("Herói", 30, 2),
            new FameTier("Arauto", 120, 3),
            new FameTier("Beato", 210, 4),
            new FameTier("Santidade Local", 330, 5),
            new FameTier("Santidade Regional", 490, 6),
            new FameTier("Santidade Continental", 700, 7),
            new FameTier("Titã", 970, 8),
            new FameTier("Divindade", 1320, 9)
        };

        public static FameTier GetTierForFame(int famePoints)
        {
            for (int i = s_tiers.Length - 1; i >= 0; i--)
            {
                if (famePoints >= s_tiers[i].MinFamePoints)
                    return s_tiers[i];
            }
            return s_tiers[0];
        }

        public static int GetImpetoBonus(int famePoints)
        {
            return GetTierForFame(famePoints).ImpetoBonus;
        }

        public static EncounterFameResolution ProcessEncounterOutcome(int currentFame, EncounterDangerLevel level, bool victory)
        {
            int delta = 0;
            bool gameOver = false;
            bool missionFail = false;

            switch (level)
            {
                case EncounterDangerLevel.P1:
                    delta = victory ? 1 : -1;
                    break;
                case EncounterDangerLevel.P2:
                    delta = victory ? 2 : -2;
                    break;
                case EncounterDangerLevel.P3:
                    delta = victory ? 10 : -10;
                    if (!victory) missionFail = true;
                    break;
                case EncounterDangerLevel.P4:
                    delta = victory ? 30 : -30;
                    if (!victory) gameOver = true;
                    break;
            }

            int newFp = Math.Max(0, currentFame + delta);
            return new EncounterFameResolution(newFp, delta, gameOver, missionFail);
        }
    }
}
