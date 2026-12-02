namespace SfNL.Core.Items
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Rules;

    public enum ItemCategory
    {
        Arma = 0,
        Escudo = 1,
        Elmo = 2,
        Armadura = 3,
        Acessorio = 4,
        Consumivel = 5
    }

    public enum ItemMaterialType
    {
        Metal = 0, // Ferro, Aço, Bronze, Mitril (Proibido para Elfos)
        Madeira = 1,
        Couro = 2,
        Tecido = 3,
        QuimonoMonastico = 4, // Subtipo de Tecido (EQP-14)
        BandanaTextil = 5,    // Subtipo de Tecido (EQP-04)
        Osso = 6,
        Pedra = 7,
        Cristal = 8,
        Diamante = 9,
        MateriaDaLuzNaoMetalica = 10,
        Desconhecido = 11
    }

    public enum EquipmentSlot
    {
        MaoDireita,
        MaoEsquerda,
        Cabeca,
        Corpo,
        Acessorio1,
        Acessorio2
    }

    public enum WeaponType
    {
        Desarmado,
        Adaga,
        Espada,
        GraEspada,
        Machado,
        Lanca,
        Arco,
        Besta,
        Varinha,
        Cajado,
        LivroGrimorio,
        Mangual,
        Maca,
        ArmaDeFogo,
        Katana
    }

    public class EquipmentItem
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public ItemCategory Category { get; set; }
        public WeaponType WeaponKind { get; set; }
        public ItemMaterialType Material { get; set; }
        public ElementType InnateElement { get; set; }

        // Flags de Compatibilidade EQP-01 a EQP-15
        public bool IsTwoHanded { get; set; }
        public bool IsMartialArmor { get; set; }
        public bool IsMonasticKimono { get; set; }
        public bool IsTextileBandana { get; set; }
        public bool IsVampireCollar { get; set; }

        // Armas
        public int WeaponPower { get; set; }
        public int WeaponEvade { get; set; }

        // Escudos (V109: Mantêm evasão física S-EV e mágica S-MEV; Brocquel de Madeira = 12% S-EV)
        public int ShieldPhysicalEvade { get; set; } // S-EV
        public int ShieldMagicalEvade { get; set; }  // S-MEV
        public int PhysicalMitigationPercent { get; set; }
        public int MagicalMitigationPercent { get; set; }
        public int DefensePoints { get; set; } // Defesa Física em pontos inteiros

        // Armaduras (DEC-62: Concedem Evasão e TA para Inaladores)
        public int PhysicalEvade { get; set; }
        public int MagicalEvade { get; set; }
        public float InhalerAbsorptionBonusTA { get; set; }

        // Elmos (DEC-63: Concedem bônus fixo de Aions)
        public int FlatAionsBonus { get; set; }

        // Atributos gerais
        public int HpBonus { get; set; }
        public int PaBonus { get; set; }
        public int MaBonus { get; set; }
        public int SpeedBonus { get; set; }
        public int MoveBonus { get; set; }
        public int JumpBonus { get; set; }
        public float WeightKg { get; set; }

        public EquipmentItem()
        {
            Id = Guid.NewGuid().ToString();
            Name = "Item";
            Category = ItemCategory.Arma;
            WeaponKind = WeaponType.Espada;
            Material = ItemMaterialType.Metal;
            InnateElement = ElementType.None;
            IsTwoHanded = false;
            IsMartialArmor = false;
            IsMonasticKimono = false;
            IsTextileBandana = false;
            IsVampireCollar = false;

            WeaponPower = 10;
            WeaponEvade = 5;
            ShieldPhysicalEvade = 0;
            ShieldMagicalEvade = 0;
            PhysicalMitigationPercent = 0;
            MagicalMitigationPercent = 0;
            DefensePoints = 0;
            PhysicalEvade = 0;
            MagicalEvade = 0;
            InhalerAbsorptionBonusTA = 0.0455f;
            FlatAionsBonus = 25;
            WeightKg = 1.5f;
        }

        /// <summary>
        /// Coleira do Vampiro: irremovível após equipar, mesmo fora de combate (DÚVIDA 04).
        /// </summary>
        public static EquipmentItem CreateBrocquelDeMadeira()
        {
            return new EquipmentItem
            {
                Id = "EQP_BROCQUEL_MADEIRA",
                Name = "Brocquel de Madeira",
                Category = ItemCategory.Escudo,
                Material = ItemMaterialType.Madeira,
                ShieldPhysicalEvade = 12, // 12% S-EV per V109
                ShieldMagicalEvade = 0,
                PhysicalMitigationPercent = 0,
                DefensePoints = 0,
                WeightKg = 1.8f
            };
        }

        public bool CanUnequip()
        {
            return !IsVampireCollar;
        }
    }

    /// <summary>
    /// Motor de Validação de Compatibilidade de Equipamentos (EQP-01 a EQP-15).
    /// </summary>
    public static class EquipmentValidator
    {
        public static bool ValidateEquip(CharacterData unit, EquipmentItem item, EquipmentSlot slot, out string failureReason)
        {
            failureReason = string.Empty;
            if (unit == null) { failureReason = "Unidade nula."; return false; }
            if (item == null) { failureReason = "Item nulo."; return false; }

            // 0. EQP-01: Arma de Duas Mãos
            if (slot == EquipmentSlot.MaoEsquerda && unit.EquippedRightHand != null && unit.EquippedRightHand.IsTwoHanded)
            {
                failureReason = "EQP-01: Arma de duas mãos na mão direita impede equipar item na mão esquerda.";
                return false;
            }
            if (slot == EquipmentSlot.MaoDireita && item.IsTwoHanded && unit.EquippedLeftHand != null)
            {
                failureReason = "EQP-01: Arma de duas mãos exige mão esquerda livre.";
                return false;
            }
            if (slot == EquipmentSlot.MaoEsquerda && item.IsTwoHanded)
            {
                failureReason = "EQP-01: Arma de duas mãos só pode ser empunhada como arma principal.";
                return false;
            }

            // 1. EQP-02 / EQP-03: Raça e Material
            // Élfico NÃO equipa peça com metal estrutural ou funcional
            if (unit.Race == RaceType.Elfico)
            {
                if (item.Material == ItemMaterialType.Metal)
                {
                    failureReason = "EQP-02: Élfico não equipa peça com metal estrutural ou funcional (bronze, ferro, aço, mitril).";
                    return false;
                }
                if (item.Material == ItemMaterialType.Desconhecido)
                {
                    failureReason = "EQP-03: Item com material desconhecido bloqueado para filtro racial estrito élfico.";
                    return false;
                }
            }

            // 2. EQP-04: Restrições Absolutas de Skin
            string jobName = unit.CurrentOficio.ToString();

            // MONGE: Mãos vazias, sem escudo nem armadura marcial; aceita quimono monástico e bandana têxtil
            if (jobName.IndexOf("Monge", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                if (item.Category == ItemCategory.Arma && item.WeaponKind != WeaponType.Desarmado)
                {
                    failureReason = "EQP-04: Monge deve lutar de mãos vazias; não pode equipar armas.";
                    return false;
                }
                if (item.Category == ItemCategory.Escudo)
                {
                    failureReason = "EQP-04: Monge não pode equipar escudo.";
                    return false;
                }
                if (item.Category == ItemCategory.Armadura && item.IsMartialArmor)
                {
                    failureReason = "EQP-04: Monge não pode equipar armadura marcial/metálica pesada.";
                    return false;
                }
                if (item.Category == ItemCategory.Elmo && !item.IsTextileBandana)
                {
                    failureReason = "EQP-04: Monge aceita apenas bandana têxtil na cabeça.";
                    return false;
                }
            }
            // DRUIDA: sem arma, escudo, elmo ou armadura; acessórios não metálicos
            else if (jobName.IndexOf("Druida", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                if (item.Category == ItemCategory.Arma || item.Category == ItemCategory.Escudo ||
                    item.Category == ItemCategory.Elmo || item.Category == ItemCategory.Armadura)
                {
                    failureReason = "EQP-04: Druida não equipa armas, escudos, elmos ou armaduras com atributos.";
                    return false;
                }
                if (item.Category == ItemCategory.Acessorio && item.Material == ItemMaterialType.Metal)
                {
                    failureReason = "EQP-04: Druida aceita apenas acessórios não metálicos.";
                    return false;
                }
            }
            // FEITICEIRO: sem armas, escudos, elmos ou armadura; vestes visuais; acessórios permitidos
            else if (jobName.IndexOf("Feiticeiro", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                if (item.Category == ItemCategory.Arma || item.Category == ItemCategory.Escudo ||
                    item.Category == ItemCategory.Elmo || item.Category == ItemCategory.Armadura)
                {
                    failureReason = "EQP-04: Feiticeiro não equipa armas, escudos, elmos ou armaduras.";
                    return false;
                }
            }

            // 3. EQP-05: Suporte do Artífice ▲2
            // Não supera restrições absolutas de EQP-04 nem restrições de metal para Elfos
            if (unit.HasArtificerSupport)
            {
                // Se for Monge tentando equipar arma/escudo/armadura pesada, Artífice NÃO libera!
                if (jobName.IndexOf("Monge", StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    if (item.Category == ItemCategory.Arma && item.WeaponKind != WeaponType.Desarmado)
                    {
                        failureReason = "EQP-05: Suporte de Artífice não elimina as proibições absolutas de skin EQP-04 do Monge.";
                        return false;
                    }
                    if (item.Category == ItemCategory.Escudo || (item.Category == ItemCategory.Armadura && item.IsMartialArmor))
                    {
                        failureReason = "EQP-05: Suporte de Artífice não elimina as proibições absolutas de skin EQP-04 do Monge.";
                        return false;
                    }
                }
            }

            // 4. EQP-06 / EQP-07: Mãos e Segunda Arma
            if (slot == EquipmentSlot.MaoEsquerda && item.Category == ItemCategory.Arma)
            {
                bool canDualWield = unit.HasPsionicSupport || jobName.IndexOf("Grão Lorde", StringComparison.OrdinalIgnoreCase) >= 0;
                if (!canDualWield)
                {
                    failureReason = "EQP-06: Segunda arma exige Suporte Psiônico ▲1 ou skin Grão Lorde.";
                    return false;
                }
                if (item.IsTwoHanded)
                {
                    failureReason = "EQP-06: Arma de duas mãos não pode ser equipada na mão secundária.";
                    return false;
                }
            }

            // 5. EQP-14: Quimono Monástico (subtipo Tecido)
            if (item.IsMonasticKimono)
            {
                bool kimonoAllowed = jobName.IndexOf("Monge", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                     jobName.IndexOf("Samurai", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                     jobName.IndexOf("Umbra", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                     jobName.IndexOf("Assassino", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                     jobName.IndexOf("Infame do Caos", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                     unit.HasArtificerSupport;
                if (!kimonoAllowed)
                {
                    failureReason = "EQP-14: Quimono monástico reservado a Monge, Samurai, Umbra, Assassinos e Infame do Caos.";
                    return false;
                }
            }

            return true;
        }
    }

    /// <summary>
    /// Inventário da Mula Tática do Esquadrão (Capacidade de Carga em Kg).
    /// </summary>
    public class TacticalMuleInventory
    {
        public const float DEFAULT_MAX_WEIGHT = 250.0f;
        public float MaxWeightCapacity { get; set; }
        public List<EquipmentItem> Items { get; private set; }

        public TacticalMuleInventory()
        {
            MaxWeightCapacity = DEFAULT_MAX_WEIGHT;
            Items = new List<EquipmentItem>();
        }

        public float CurrentWeight
        {
            get
            {
                float total = 0f;
                for (int i = 0; i < Items.Count; i++) total += Items[i].WeightKg;
                return total;
            }
        }

        public bool AddItem(EquipmentItem item)
        {
            if (item == null) return false;
            if (CurrentWeight + item.WeightKg > MaxWeightCapacity) return false;
            Items.Add(item);
            return true;
        }

        public bool RemoveItem(EquipmentItem item)
        {
            return Items.Remove(item);
        }
    }
}
