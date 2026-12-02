namespace SfNL.Core.Spells
{
    using System;
    using SfNL.Core.Rules;

    public enum SpellSlotType
    {
        Oficio,
        Aura,
        Reacao,
        Suporte,
        Movimento,
        AvulsaSemSlot
    }

    public enum SpellTargetType
    {
        Single,
        Area,
        Global,
        Self
    }

    /// <summary>
    /// Classe genérica e base para todos os encantamentos e magias do Manual V109.
    /// Preserva rigorosamente todas as colunas (A até O) das abas 'Encantamentos x Ofícios' e 'Magias Avulsas'.
    /// </summary>
    public class SpellDefinition
    {
        public int Id { get; set; }
        public string Code { get; set; } // HAB-OF-001 a HAB-OF-288, HAB-AV-001 a HAB-AV-130
        public string Name { get; set; }
        public string JobOrOrigin { get; set; }
        public string CreatureOrCharacterOrigin { get; set; }
        public int RankTier { get; set; } // Grau 1 a 5 (ou até 8/9 em avulsas/secretas)
        public string LatinIncantation { get; set; } // Chave latina oficial
        public string OriginalDescription { get; set; } // Coluna C
        public string OperationalDescription { get; set; } // Coluna H (Funcionamento claro)
        public string DetailedFormula { get; set; } // Coluna I
        public string CalculationExample { get; set; } // Coluna J
        public SpellSlotType Slot { get; set; }
        public string SlotRaw { get; set; } // Coluna F original
        public int OfficialWeight { get; set; } // Coluna G (Peso oficial 1 a 16)
        public SpellTargetType Target { get; set; }
        public string TargetRaw { get; set; } // Coluna E
        public ElementType Element { get; set; }
        public string MatrixAndElementRaw { get; set; } // Coluna K
        public int PoCost { get; set; } // Coluna O
        public bool RequiresPhysicalItem { get; set; }
        public string ItemRequiredDescription { get; set; } // Coluna L
        public string UnitCreatedOrControlled { get; set; } // Coluna M
        public string ActivationAndCTRaw { get; set; } // Coluna N

        public SpellDefinition()
        {
            Code = "";
            Name = "Encantamento";
            JobOrOrigin = "";
            CreatureOrCharacterOrigin = "";
            LatinIncantation = "";
            OriginalDescription = "";
            OperationalDescription = "";
            DetailedFormula = "";
            CalculationExample = "";
            Slot = SpellSlotType.Oficio;
            SlotRaw = "";
            OfficialWeight = 0;
            Target = SpellTargetType.Single;
            TargetRaw = "single";
            Element = ElementType.None;
            MatrixAndElementRaw = "";
            PoCost = 0;
            RequiresPhysicalItem = false;
            ItemRequiredDescription = "";
            UnitCreatedOrControlled = "";
            ActivationAndCTRaw = "";
        }
    }

    public class JobSpell : SpellDefinition
    {
        public JobSpell()
        {
            Slot = SpellSlotType.Oficio;
        }
    }

    public class AvulsaSpell : SpellDefinition
    {
        public AvulsaSpell()
        {
            Slot = SpellSlotType.AvulsaSemSlot;
        }
    }

    public class SecretJobSpell : JobSpell
    {
        public string SecretJobKey { get; set; }

        public SecretJobSpell()
        {
            RankTier = 8;
            SecretJobKey = "";
        }
    }
}
