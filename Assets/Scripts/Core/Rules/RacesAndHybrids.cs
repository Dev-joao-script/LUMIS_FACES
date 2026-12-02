namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;

    public enum RaceType
    {
        Humano = 0,
        Feral = 1,
        Elfico = 2,
        Draconiano = 3,
        Naga = 4,
        Oni = 5
    }

    public enum PhysiologyTag
    {
        Exalador = 0,
        Inalador = 1,
        Desconexo = 2
    }

    public enum PlanarPactEntity
    {
        None = 0,
        ColossoDasChamas = 1,
        EspectroDoGelo = 2,
        RainhaEscarlate = 3,
        CeifadorEntropico = 4,
        DevoradorDasSombras = 5,
        TecelaoDoTempo = 6,
        ArautoSagrado = 7,
        AndarilhoAstral = 8
    }

    public enum HybridVariant
    {
        None = 0,
        VanguardistaVulcanico = 1,
        GlacialPerene = 2,
        DevoradorSanguineo = 3,
        AvatarNecrotico = 4,
        AndarilhoUmbral = 5,
        Cronoguardiao = 6,
        SerafimSolar = 7,
        TecelaoEstelar = 8
    }

    /// <summary>
    /// Cadastro Canônico de Raças (Manual V109, aba 'Raças' B5:L11, Linhas 23 e Mecânicas Gerais 133).
    /// </summary>
    public class RaceInfo
    {
        public RaceType Race { get; private set; }
        public string Name { get; private set; }
        public string Description { get; private set; }
        public float HpMultiplier { get; private set; }
        public float AionsMultiplier { get; private set; }
        public int BonusPA { get; private set; }
        public int BonusMA { get; private set; }
        public int BonusMove { get; private set; }
        public int BonusSpeed { get; private set; }
        public int InnateDefensePoints { get; private set; } // Em pontos de Defesa Física (Draconiano +2)
        public float BonusPOGainPercent { get; private set; } // Humano +15% no PO ganho
        public float RangedHitBonusPercentagePoints { get; private set; } // Élfico +5 p.p. somados
        public bool CanWalkOnWater { get; private set; } // Naga não afunda
        public float GlobalRoundAionRegenNatPercent { get; private set; } // Naga 5% de A_nat por rodada global
        public float FireDamageReceivedMultiplier { get; private set; } // Oni 0x
        public float VitalDamageReceivedMultiplier { get; private set; } // Oni 1x
        public bool ImmuneToOil { get; private set; } // Oni imune a Óleo

        public RaceInfo(RaceType race, string name, string desc, float hpMult, float aionsMult,
            int pa, int ma, int move, int speed, int defPoints, float poGain, float rangedHitPP,
            bool waterWalk, float aionRegenNat, float fireRecMult, float vitalRecMult, bool oilImmune)
        {
            Race = race;
            Name = name;
            Description = desc;
            HpMultiplier = hpMult;
            AionsMultiplier = aionsMult;
            BonusPA = pa;
            BonusMA = ma;
            BonusMove = move;
            BonusSpeed = speed;
            InnateDefensePoints = defPoints;
            BonusPOGainPercent = poGain;
            RangedHitBonusPercentagePoints = rangedHitPP;
            CanWalkOnWater = waterWalk;
            GlobalRoundAionRegenNatPercent = aionRegenNat;
            FireDamageReceivedMultiplier = fireRecMult;
            VitalDamageReceivedMultiplier = vitalRecMult;
            ImmuneToOil = oilImmune;
        }

        private static readonly Dictionary<RaceType, RaceInfo> s_races = new Dictionary<RaceType, RaceInfo>
        {
            // Humano: sem bônus % HP/Aions, +15% PO ganho, +1 PA, +1 MA permanentes
            { RaceType.Humano, new RaceInfo(RaceType.Humano, "Humano",
                "Polivalência: +15% de PO recebido, +1 PA e +1 MA permanentes. Sem bônus % HP/Aions.",
                1.00f, 1.00f, 1, 1, 0, 0, 0, 0.15f, 0.0f, false, 0.0f, 1.0f, 1.0f, false) },

            // Feral: +25% HP, +15% Aions, +2 Move, +2 Speed (antigo +2 mitigação física removido)
            { RaceType.Feral, new RaceInfo(RaceType.Feral, "Feral",
                "Agilidade feral: +25% HP, +15% Aions, +2 Move e +2 Speed cumulativos com movimento equipado.",
                1.25f, 1.15f, 0, 0, 2, 2, 0, 0.0f, 0.0f, false, 0.0f, 1.0f, 1.0f, false) },

            // Élfico: +10% HP, +35% Aions, +5 p.p. acerto longo alcance, proibição de metal (EQP-02/03)
            { RaceType.Elfico, new RaceInfo(RaceType.Elfico, "Élfico",
                "Condutividade mística: +10% HP, +35% Aions, +5 p.p. na taxa de acerto à distância. Proibição de metal.",
                1.10f, 1.35f, 0, 0, 0, 0, 0, 0.0f, 5.0f, false, 0.0f, 1.0f, 1.0f, false) },

            // Draconiano: +22% HP bruto desenvolvido, +28% Aions brutos desenvolvidos, +2 pontos em Defesa Física
            { RaceType.Draconiano, new RaceInfo(RaceType.Draconiano, "Draconiano",
                "Escamas: +22% HP bruto e +28% Aions brutos desenvolvidos; +2 pontos no atributo Defesa Física.",
                1.22f, 1.28f, 0, 0, 0, 0, 2, 0.0f, 0.0f, false, 0.0f, 1.0f, 1.0f, false) },

            // Naga: +5% HP, +50% Aions, não afunda na água, regenera 5% de A_nat ao fim de cada rodada global
            { RaceType.Naga, new RaceInfo(RaceType.Naga, "Naga",
                "Fluidez serpentina: +5% HP, +50% Aions, não afunda na água; regenera 5% de A_nat por rodada global.",
                1.05f, 1.50f, 0, 0, 0, 0, 0, 0.0f, 0.0f, true, 0.05f, 1.0f, 1.0f, false) },

            // Oni: +10% HP bruto desenvolvido (uma vez), +0% Aions, +2 PA, Fogo recebido 0x, Vital 1x, imune a Óleo
            { RaceType.Oni, new RaceInfo(RaceType.Oni, "Oni",
                "Vigor demoníaco: +10% HP bruto desenvolvido, +0% Aions, +2 PA, Fogo recebido 0x, Vital 1x, imune a Óleo.",
                1.10f, 1.00f, 2, 0, 0, 0, 0, 0.0f, 0.0f, false, 0.0f, 0.0f, 1.0f, true) }
        };

        public static RaceInfo Get(RaceType race)
        {
            return s_races.ContainsKey(race) ? s_races[race] : s_races[RaceType.Humano];
        }

        /// <summary>
        /// Sorteio fisiológico no recrutamento / join: Desconexo com probabilidade estrita de 1/25 (4%),
        /// sem garantia artificial a cada lote.
        /// </summary>
        public static PhysiologyTag RollPhysiology(Random rng)
        {
            if (rng == null) rng = new Random();
            int roll = rng.Next(1, 26); // 1 a 25
            if (roll == 1) return PhysiologyTag.Desconexo; // 1/25 de chance

            // 50% Inalador, 50% Exalador entre os 24 restantes
            return (rng.Next(0, 2) == 0) ? PhysiologyTag.Inalador : PhysiologyTag.Exalador;
        }
    }
}
