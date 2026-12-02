namespace SfNL.Core.Jobs
{
    using SfNL.Core.Rules;

    /// <summary>
    /// Os 4 Slots Passivos Canônicos (DEC-19, DEC-36):
    /// 1. Aura (Trocável em batalha)
    /// 2. Reação (Trocável em batalha)
    /// 3. Suporte (Trocável em batalha)
    /// 4. Movimento (Fixo / não trocável em combate)
    /// </summary>
    public enum PassiveSlotType
    {
        Aura = 0,
        Reacao = 1,
        Suporte = 2,
        Movimento = 3
    }

    [System.Serializable]
    public class PassiveAbility
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public PassiveSlotType Slot { get; set; }
        public ElementType Element { get; set; }
        public int OpCost { get; set; }
        public bool IsEquipped { get; set; }
        public string Description { get; set; }

        public PassiveAbility()
        {
            Id = "";
            Name = "Habilidade Passiva";
            Slot = PassiveSlotType.Suporte;
            Element = ElementType.None;
            OpCost = 100;
            IsEquipped = false;
            Description = "";
        }
    }
}
