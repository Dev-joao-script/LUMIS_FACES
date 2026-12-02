// ----------------------------------------------------------------------------
// SANGUE DE FERA, NOME DE LENDA (SfNL) - V109
// RawProgressionSystem.cs: Sistema Canônico de Crescimento RAW por Nível (Eq. 101-103, 111)
// Fonte Normativa: Manual_Magia_Oficios_V109.xlsx (Raças!A62:P68, Crescimento Ofícios)
// ----------------------------------------------------------------------------
namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Jobs;

    public class NatalStats
    {
        public double RawHP { get; set; }
        public double RawAions { get; set; }
        public double RawPA { get; set; }
        public double RawMA { get; set; }
        public double RawSpeed { get; set; }
    }

    public class JobGrowthDeviation
    {
        public int JobId { get; private set; }
        public string Name { get; private set; }
        public int Grau { get; private set; }
        public double DeltaHpLvlPercent { get; private set; }
        public double DeltaAionsLvlPercent { get; private set; }
        public double DeltaPaLvlPercent { get; private set; }
        public double DeltaMaLvlPercent { get; private set; }
        public double DeltaSpeedLvlPercent { get; private set; }
        public double DeltaHpSkinPercent { get; private set; }
        public double DeltaAionsSkinPercent { get; private set; }
        public double DeltaPaSkinPercent { get; private set; }
        public double DeltaMaSkinPercent { get; private set; }
        public double DeltaSpeedSkinPercent { get; private set; }
        public float AI { get; private set; }
        public float AFe { get; private set; }
        public float AFv { get; private set; }
        public float ClassEvade { get; private set; }

        public JobGrowthDeviation(int id, string name, int grau,
            double dHpLvl, double dAionsLvl, double dPaLvl, double dMaLvl, double dSpdLvl,
            double dHpSkin, double dAionsSkin, double dPaSkin, double dMaSkin, double dSpdSkin,
            float ai, float afe, float afv, float cEv)
        {
            JobId = id;
            Name = name;
            Grau = grau;
            DeltaHpLvlPercent = dHpLvl;
            DeltaAionsLvlPercent = dAionsLvl;
            DeltaPaLvlPercent = dPaLvl;
            DeltaMaLvlPercent = dMaLvl;
            DeltaSpeedLvlPercent = dSpdLvl;
            DeltaHpSkinPercent = dHpSkin;
            DeltaAionsSkinPercent = dAionsSkin;
            DeltaPaSkinPercent = dPaSkin;
            DeltaMaSkinPercent = dMaSkin;
            DeltaSpeedSkinPercent = dSpdSkin;
            AI = ai;
            AFe = afe;
            AFv = afv;
            ClassEvade = cEv;
        }
    }

    public static class RawProgressionSystem
    {
        private static readonly Dictionary<int, JobGrowthDeviation> s_jobDeviations = new Dictionary<int, JobGrowthDeviation>();
        private static readonly Dictionary<string, JobGrowthDeviation> s_jobDeviationsByName = new Dictionary<string, JobGrowthDeviation>(StringComparer.OrdinalIgnoreCase);

        static RawProgressionSystem()
        {
            RegisterAllJobDeviations();
        }

        private static void AddJob(JobGrowthDeviation j)
        {
            s_jobDeviations[j.JobId] = j;
            s_jobDeviationsByName[j.Name] = j;
        }

        public static JobGrowthDeviation GetJobDeviation(int jobId)
        {
            if (s_jobDeviations.ContainsKey(jobId))
                return s_jobDeviations[jobId];
            return s_jobDeviations.ContainsKey(3) ? s_jobDeviations[3] : null; // Fallback Soldado (ID 3)
        }

        public static JobGrowthDeviation GetJobDeviationByName(string name)
        {
            if (!string.IsNullOrEmpty(name) && s_jobDeviationsByName.ContainsKey(name))
                return s_jobDeviationsByName[name];
            return null;
        }

        // Curva física racial (f_fis): HP, PA, Speed
        public static double PhysicalCurve(RaceType race, double t)
        {
            if (t <= 0.0) return 0.0;
            if (t >= 1.0) return 1.0;
            switch (race)
            {
                case RaceType.Humano:
                    return t;
                case RaceType.Feral:
                    // Preserva os 5 marcos com saltos: 0,8t + 0,2 * floor(5t)/5
                    return 0.8 * t + 0.2 * (Math.Floor(5.0 * t) / 5.0);
                case RaceType.Elfico:
                    return Math.Pow(t, 1.10);
                case RaceType.Draconiano:
                    return Math.Pow(t, 0.90);
                case RaceType.Naga:
                    return Math.Pow(t, 1.08);
                case RaceType.Oni:
                    return Math.Pow(t, 0.78);
                default:
                    return t;
            }
        }

        // Curva mística racial (f_mis): Aions, MA
        public static double MysticCurve(RaceType race, double t)
        {
            if (t <= 0.0) return 0.0;
            if (t >= 1.0) return 1.0;
            switch (race)
            {
                case RaceType.Humano:
                    return t;
                case RaceType.Feral:
                    return Math.Pow(t, 1.03);
                case RaceType.Elfico:
                    return Math.Pow(t, 0.88);
                case RaceType.Draconiano:
                    return Math.Pow(t, 1.08);
                case RaceType.Naga:
                    return Math.Pow(t, 1.24);
                case RaceType.Oni:
                    return Math.Pow(t, 1.15);
                default:
                    return t;
            }
        }

        // Escalas raciais homologadas (Raças!J63:N68)
        public static double GetRacialScaleHP(RaceType race) { return 1219.5; }
        public static double GetRacialScalePA(RaceType race) { return 247.0; }
        public static double GetRacialScaleMA(RaceType race) { return 70.0; }
        public static double GetRacialScaleAions(RaceType race)
        {
            switch (race)
            {
                case RaceType.Humano: return 484.0;
                case RaceType.Feral: return 484.0;
                case RaceType.Elfico: return 492.5;
                case RaceType.Draconiano: return 384.0;
                case RaceType.Naga: return 530.5;
                case RaceType.Oni: return 436.5;
                default: return 484.0;
            }
        }
        public static double GetRacialScaleSpeed(RaceType race)
        {
            switch (race)
            {
                case RaceType.Humano: return 8.0;
                case RaceType.Feral: return 13.0;
                case RaceType.Elfico: return 9.0;
                case RaceType.Draconiano: return 6.0;
                case RaceType.Naga: return 7.0;
                case RaceType.Oni: return 6.0;
                default: return 8.0;
            }
        }

        // Speed natal fixo (Raças!O63:O68)
        public static double GetRacialNatalSpeed(RaceType race)
        {
            switch (race)
            {
                case RaceType.Humano: return 8.0;
                case RaceType.Feral: return 9.0;
                case RaceType.Elfico: return 9.0;
                case RaceType.Draconiano: return 7.0;
                case RaceType.Naga: return 8.0;
                case RaceType.Oni: return 8.0;
                default: return 8.0;
            }
        }

        // Sorteio triangular discreto no Join (Eq. 101, Raças!B63:I68)
        public static NatalStats RollNatalStats(RaceType race, Random rng)
        {
            if (rng == null) rng = new Random();
            int hpMin, hpMax, aionsMin, aionsMax, paMin, paMax, maMin, maMax;
            switch (race)
            {
                case RaceType.Humano: hpMin = 16; hpMax = 25; aionsMin = 12; aionsMax = 20; paMin = 2; paMax = 4; maMin = 1; maMax = 2; break;
                case RaceType.Feral: hpMin = 16; hpMax = 25; aionsMin = 12; aionsMax = 20; paMin = 3; paMax = 5; maMin = 1; maMax = 2; break;
                case RaceType.Elfico: hpMin = 15; hpMax = 23; aionsMin = 14; aionsMax = 23; paMin = 2; paMax = 3; maMin = 1; maMax = 3; break;
                case RaceType.Draconiano: hpMin = 18; hpMax = 25; aionsMin = 11; aionsMax = 18; paMin = 3; paMax = 5; maMin = 1; maMax = 2; break;
                case RaceType.Naga: hpMin = 15; hpMax = 23; aionsMin = 15; aionsMax = 24; paMin = 2; paMax = 3; maMin = 1; maMax = 3; break;
                case RaceType.Oni: hpMin = 17; hpMax = 24; aionsMin = 10; aionsMax = 17; paMin = 3; paMax = 5; maMin = 1; maMax = 2; break;
                default: hpMin = 16; hpMax = 25; aionsMin = 12; aionsMax = 20; paMin = 2; paMax = 4; maMin = 1; maMax = 2; break;
            }

            int xHp = RollDiscreteTriangular(hpMin, hpMax, rng);
            int xAions = RollDiscreteTriangular(aionsMin, aionsMax, rng);
            int xPa = RollDiscreteTriangular(paMin, paMax, rng);
            int xMa = RollDiscreteTriangular(maMin, maMax, rng);

            // Sorte delta independente uniforme em [-0,02, +0,02]
            double dHp = (rng.NextDouble() * 0.04) - 0.02;
            double dAions = (rng.NextDouble() * 0.04) - 0.02;
            double dPa = (rng.NextDouble() * 0.04) - 0.02;
            double dMa = (rng.NextDouble() * 0.04) - 0.02;

            NatalStats stats = new NatalStats();
            stats.RawHP = xHp * (1.0 + dHp);
            stats.RawAions = xAions * (1.0 + dAions);
            stats.RawPA = xPa * (1.0 + dPa);
            stats.RawMA = xMa * (1.0 + dMa);
            stats.RawSpeed = GetRacialNatalSpeed(race); // Fixo, sem delta
            return stats;
        }

        private static int RollDiscreteTriangular(int a, int b, Random rng)
        {
            if (a == b) return a;
            int m = (int)Math.Round((a + b) / 2.0);
            int count = b - a + 1;
            double[] weights = new double[count];
            double totalWeight = 0.0;
            for (int i = 0; i < count; i++)
            {
                int x = a + i;
                double w = (x <= m)
                    ? ((double)(x - a + 1) / (m - a + 1))
                    : ((double)(b - x + 1) / (b - m + 1));
                weights[i] = w;
                totalWeight += w;
            }
            double roll = rng.NextDouble() * totalWeight;
            double acc = 0.0;
            for (int i = 0; i < count; i++)
            {
                acc += weights[i];
                if (roll <= acc || i == count - 1)
                    return a + i;
            }
            return m;
        }

        // Cálculo do ganho RAW no nível L (Eq. 102)
        public static void CalculateLevelGain(RaceType race, int level, int jobId,
            out double dHP, out double dAions, out double dPA, out double dMA, out double dSpeed)
        {
            if (level <= 1)
            {
                dHP = dAions = dPA = dMA = dSpeed = 0.0;
                return;
            }
            double tPrev = (level - 2) / 119.0;
            double tCurr = (level - 1) / 119.0;
            double dFis = PhysicalCurve(race, tCurr) - PhysicalCurve(race, tPrev);
            double dMis = MysticCurve(race, tCurr) - MysticCurve(race, tPrev);

            JobGrowthDeviation dev = GetJobDeviation(jobId);
            double devHp = (dev != null) ? dev.DeltaHpLvlPercent : 0.0;
            double devAions = (dev != null) ? dev.DeltaAionsLvlPercent : 0.0;
            double devPa = (dev != null) ? dev.DeltaPaLvlPercent : 0.0;
            double devMa = (dev != null) ? dev.DeltaMaLvlPercent : 0.0;
            double devSpd = (dev != null) ? dev.DeltaSpeedLvlPercent : 0.0;

            dHP = GetRacialScaleHP(race) * dFis * (1.0 + (devHp / 100.0));
            dAions = GetRacialScaleAions(race) * dMis * (1.0 + (devAions / 100.0));
            dPA = GetRacialScalePA(race) * dFis * (1.0 + (devPa / 100.0));
            dMA = GetRacialScaleMA(race) * dMis * (1.0 + (devMa / 100.0));
            dSpeed = GetRacialScaleSpeed(race) * dFis * (1.0 + (devSpd / 100.0));
        }

        // Tríade Moral (Eq. 102, Row 19): G_X(L) = sum(B_X + 32 * a_X) / 119
        public static void CalculateTriadeGain(PhysiologyTag physiology, int jobId,
            out double dImpeto, out double dFe, out double dFervor)
        {
            double bI = 10.0, bFe = 10.0, bFv = 10.0;
            switch (physiology)
            {
                case PhysiologyTag.Exalador: bI = 12.0; bFe = 10.0; bFv = 8.0; break;
                case PhysiologyTag.Inalador: bI = 8.0; bFe = 10.0; bFv = 12.0; break;
                case PhysiologyTag.Desconexo: bI = 10.0; bFe = 10.0; bFv = 10.0; break;
            }
            JobGrowthDeviation dev = GetJobDeviation(jobId);
            float aI = (dev != null) ? dev.AI : 0.33f;
            float aFe = (dev != null) ? dev.AFe : 0.33f;
            float aFv = (dev != null) ? dev.AFv : 0.33f;

            dImpeto = (bI + 32.0 * aI) / 119.0;
            dFe = (bFe + 32.0 * aFe) / 119.0;
            dFervor = (bFv + 32.0 * aFv) / 119.0;
        }

        // Defesa física natural (Eq. 111): DEF_base = floor(6 * (L - 1) / 119)
        public static int CalculateNaturalDefense(int level, RaceType race, int shieldDefPoints, int effectDefPoints)
        {
            int defBase = (int)Math.Floor(6.0 * (Math.Max(1, level) - 1) / 119.0);
            int racialBonus = (race == RaceType.Draconiano) ? 2 : 0;
            return Math.Max(0, defBase + shieldDefPoints + effectDefPoints + racialBonus);
        }

        private static void RegisterAllJobDeviations()
        {
            AddJob(new JobGrowthDeviation(1, @"Alquimista", 1, -6, 7, -8, 6, 1, -14, 16, -20, 16, 2, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(2, @"Escudeiro", 1, 8, -6, 6, -7, -1, 20, -16, 14, -17, -1, 0.5f, 0.3f, 0.2f, 0.05f));
            AddJob(new JobGrowthDeviation(3, @"Soldado", 1, 7, -7, 8, -7, -1, 17, -16, 20, -18, -3, 0.5f, 0.3f, 0.2f, 0.05f));
            AddJob(new JobGrowthDeviation(4, @"Mago", 1, -5, 5, -8, 8, 0, -14, 13, -19, 20, 0, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(5, @"Religioso", 1, -2, 7, -8, 8, -5, -4, 16, -20, 20, -12, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(6, @"Cavaleiro", 2, 6, -6, 8, -7, -1, 16, -15, 20, -18, -3, 0.5f, 0.3f, 0.2f, 0.05f));
            AddJob(new JobGrowthDeviation(7, @"Clérigo", 2, 1, 8, -8, 4, -5, 3, 20, -19, 9, -13, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(8, @"Bruxo", 2, -5, 6, -7, 8, -2, -13, 16, -18, 20, -5, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(9, @"Tharnatos", 2, 6, -4, 7, -8, -1, 16, -10, 17, -20, -3, 0.5f, 0.3f, 0.2f, 0.05f));
            AddJob(new JobGrowthDeviation(10, @"Arqueiro", 2, -2, -6, 6, -6, 8, -4, -14, 14, -16, 20, 0.5f, 0.3f, 0.2f, 0.12f));
            AddJob(new JobGrowthDeviation(11, @"Mercenário", 2, 4, -7, 8, -8, 3, 11, -17, 19, -20, 7, 0.5f, 0.3f, 0.2f, 0.12f));
            AddJob(new JobGrowthDeviation(12, @"Ladrão", 2, -3, -3, 2, -4, 8, -7, -7, 6, -12, 20, 0.5f, 0.3f, 0.2f, 0.16f));
            AddJob(new JobGrowthDeviation(13, @"Feiticeiro", 3, -5, 5, -7, 8, -1, -13, 13, -17, 20, -3, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(14, @"Profano", 3, -5, 7, -5, 8, -5, -13, 19, -14, 20, -12, 0.2f, 0.3f, 0.5f, 0.05f));
            AddJob(new JobGrowthDeviation(15, @"Corruptora", 3, -6, 7, -6, 8, -3, -14, 16, -15, 20, -7, 0.2f, 0.3f, 0.5f, 0.05f));
            AddJob(new JobGrowthDeviation(16, @"Psíonico", 3, -4, 8, -5, 5, -4, -11, 20, -11, 12, -10, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(17, @"Astro-Maga", 3, -5, 7, -8, 8, -2, -12, 16, -19, 20, -5, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(18, @"Sacerdotiza do Véu", 3, -6, 5, -8, 7, 2, -15, 13, -20, 17, 5, 0.2f, 0.3f, 0.5f, 0.12f));
            AddJob(new JobGrowthDeviation(19, @"Sacerdotiza do Fogo", 3, -5, 4, -6, 8, -1, -12, 10, -15, 20, -3, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(20, @"Sacerdotiza da Água", 3, -3, 8, -8, 6, -3, -8, 19, -20, 16, -7, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(21, @"Sacerdotiza da Terra", 3, 2, 7, -8, 5, -6, 5, 18, -20, 13, -16, 0.2f, 0.3f, 0.5f, 0.05f));
            AddJob(new JobGrowthDeviation(22, @"Sacerdotiza do Vento", 3, -6, 4, -8, 6, 4, -14, 10, -20, 14, 10, 0.2f, 0.3f, 0.5f, 0.12f));
            AddJob(new JobGrowthDeviation(23, @"Sacerdotiza das Sombras", 3, -8, 5, -6, 6, 3, -20, 13, -16, 16, 7, 0.2f, 0.3f, 0.5f, 0.12f));
            AddJob(new JobGrowthDeviation(24, @"Xamã", 3, -4, 8, -8, 7, -3, -9, 20, -20, 18, -9, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(25, @"Conde / Condessa", 4, 8, -6, 7, -7, -2, 20, -14, 18, -18, -6, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(26, @"Rei / Rainha", 4, 8, -3, 3, -2, -6, 20, -6, 8, -6, -16, 0.25f, 0.5f, 0.25f, 0.03f));
            AddJob(new JobGrowthDeviation(27, @"Hierofante", 4, -1, 7, -8, 6, -4, -3, 19, -20, 15, -11, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(28, @"Primaz", 4, 0, 8, -8, 6, -6, -1, 19, -20, 17, -15, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(29, @"Arcebispo", 4, 0, 6, -8, 6, -4, 0, 16, -20, 15, -11, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(30, @"Bispo", 4, -1, 7, -8, 7, -5, -3, 19, -20, 16, -12, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(31, @"Conde-Bispo", 5, 2, 7, -6, 5, -8, 6, 18, -16, 12, -20, 0.25f, 0.5f, 0.25f, 0.03f));
            AddJob(new JobGrowthDeviation(32, @"Comandante-Militar", 5, 8, -7, 8, -8, -1, 20, -17, 20, -19, -4, 0.5f, 0.3f, 0.2f, 0.08f));
            AddJob(new JobGrowthDeviation(33, @"Chanceler", 5, 4, 7, -8, 5, -8, 10, 18, -20, 12, -20, 0.25f, 0.5f, 0.25f, 0.03f));
            AddJob(new JobGrowthDeviation(34, @"Vanguarda", 4, 6, -6, 7, -8, 1, 15, -14, 17, -20, 2, 0.5f, 0.3f, 0.2f, 0.03f));
            AddJob(new JobGrowthDeviation(35, @"Samurai", 4, 2, -5, 7, -8, 4, 6, -12, 17, -20, 9, 0.5f, 0.3f, 0.2f, 0.16f));
            AddJob(new JobGrowthDeviation(36, @"Senhor da Guerra", 4, 7, -7, 8, -8, 0, 17, -16, 20, -20, -1, 0.5f, 0.3f, 0.2f, 0.05f));
            AddJob(new JobGrowthDeviation(37, @"Artífice", 4, 2, 6, -3, 3, -8, 4, 14, -7, 9, -20, 0.2f, 0.3f, 0.5f, 0.03f));
            AddJob(new JobGrowthDeviation(38, @"Encantador", 4, -5, 8, -8, 8, -3, -12, 20, -19, 20, -9, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(39, @"Druida", 4, 1, 8, -8, 4, -5, 2, 20, -20, 10, -12, 0.25f, 0.5f, 0.25f, 0.05f));
            AddJob(new JobGrowthDeviation(40, @"Umbra", 4, -4, -2, 2, -4, 8, -9, -5, 5, -11, 20, 0.5f, 0.3f, 0.2f, 0.2f));
            AddJob(new JobGrowthDeviation(41, @"Monge", 4, 5, -4, 7, -8, 0, 12, -11, 17, -20, 2, 0.25f, 0.5f, 0.25f, 0.12f));
            AddJob(new JobGrowthDeviation(42, @"Paladino", 5, 6, 2, 1, -1, -8, 15, 5, 3, -3, -20, 0.25f, 0.5f, 0.25f, 0.03f));
            AddJob(new JobGrowthDeviation(43, @"Campeão Arcano (Adepto da Dama)", 5, 1, 4, 2, 1, -8, 2, 9, 5, 4, -20, 0.5f, 0.3f, 0.2f, 0.08f));
            AddJob(new JobGrowthDeviation(44, @"Passista da Morte", 5, -3, -3, 0, -2, 8, -8, -7, 1, -6, 20, 0.5f, 0.3f, 0.2f, 0.2f));
            AddJob(new JobGrowthDeviation(45, @"Campeão da Forja", 5, 7, -3, 8, -8, -4, 18, -8, 20, -20, -10, 0.5f, 0.3f, 0.2f, 0.03f));
            AddJob(new JobGrowthDeviation(46, @"Campeão da Arca", 5, 4, 6, -8, 6, -8, 9, 16, -20, 14, -19, 0.2f, 0.3f, 0.5f, 0.05f));
            AddJob(new JobGrowthDeviation(47, @"Atirador Arcano", 5, -8, 3, 3, 1, 1, -20, 6, 6, 4, 4, 0.5f, 0.3f, 0.2f, 0.12f));
            AddJob(new JobGrowthDeviation(48, @"Grã-Espada", 6, 5, -4, 8, -7, -2, 12, -10, 20, -18, -4, 0.5f, 0.3f, 0.2f, 0.05f));
            AddJob(new JobGrowthDeviation(49, @"Cavaleiros de Sangue", 6, 4, 2, 8, -6, -8, 9, 6, 20, -15, -20, 0.5f, 0.3f, 0.2f, 0.08f));
            AddJob(new JobGrowthDeviation(50, @"Assassinos/Assassinas", 6, -4, -2, 3, -5, 8, -9, -6, 6, -11, 20, 0.5f, 0.3f, 0.2f, 0.2f));
            AddJob(new JobGrowthDeviation(51, @"Golemista", 6, 0, 8, -6, 6, -8, 2, 19, -16, 15, -20, 0.2f, 0.3f, 0.5f, 0.03f));
            AddJob(new JobGrowthDeviation(52, @"Campeão do Tempo", 7, -6, 8, -8, 7, -1, -14, 20, -19, 16, -3, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(53, @"Litch", 8, -8, 12, -10, 12, -6, -15, 20, -20, 20, -5, 0.2f, 0.3f, 0.5f, 0.08f));
            AddJob(new JobGrowthDeviation(54, @"Grão Lorde", 8, 8, -8, 12, -10, -2, 15, -15, 20, -20, 0, 0.5f, 0.3f, 0.2f, 0.05f));
            AddJob(new JobGrowthDeviation(55, @"Arauto da Luz", 8, 0, 8, -10, 5, -3, 0, 15, -20, 10, -5, 0.25f, 0.5f, 0.25f, 0.08f));
            AddJob(new JobGrowthDeviation(56, @"Infame do Caos", 8, -4, -6, 5, -5, 10, -10, -10, 10, -10, 20, 0.5f, 0.3f, 0.2f, 0.12f));
        }
    }
}
