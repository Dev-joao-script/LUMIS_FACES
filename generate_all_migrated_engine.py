import os

UNITY_DIR = r"c:\Users\theho\OneDrive\Desktop\fft_unity"
SCRIPTS_DIR = os.path.join(UNITY_DIR, "Assets", "Scripts")

def write_script(rel_path, content):
    full_path = os.path.join(SCRIPTS_DIR, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Generated: {rel_path} ({len(content)} chars)")

print("=== STARTING C# FULL ENGINE MIGRATION ===")

# =============================================================================
# 1. CORE/RULES: ElementalMatrix.cs
# =============================================================================
write_script("Core/Rules/ElementalMatrix.cs", """
namespace FFT.Tactics.Core.Rules
{
    using System;
    using System.Collections.Generic;

    /// <summary>
    /// Os 18 Tipos Elementais e Cósmicos Canônicos (Substitutos definitivos do Zodíaco do FFT).
    /// Mapeamento exato de v1_elements.h e da planilha oficial v12.
    /// </summary>
    public enum ElementType
    {
        Agua = 0,
        Fogo = 1,
        Terra = 2,
        Relampago = 3,
        Gelo = 4,
        Natureza = 5,
        Vento = 6,
        Metal = 7,
        Fisico = 8,
        Sangue = 9,
        Morte = 10,
        Veneno = 11,
        Sombras = 12,
        Luz = 13,
        Tempo = 14,
        Ilusao = 15,
        Divino = 16,
        Cosmico = 17,
        None = -1
    }

    /// <summary>
    /// Matriz 18x18 Exata de Tipos Elementais (324 Pares Canônicos).
    /// Multiplicadores:
    ///  200% = 2.0x (Fraqueza / Vantagem Crítica)
    ///  100% = 1.0x (Neutro)
    ///   50% = 0.5x (Resistência / Meio-Dano)
    ///    0% = 0.0x (Imunidade / Nulo)
    /// -100% = -1.0x (Absorção / Cura de HP)
    /// </summary>
    public static class ElementalMatrix
    {
        public const int ELEMENT_COUNT = 18;

        public const float MULT_WEAKNESS = 2.0f;
        public const float MULT_NEUTRAL = 1.0f;
        public const float MULT_RESIST = 0.5f;
        public const float MULT_IMMUNE = 0.0f;
        public const float MULT_ABSORB = -1.0f;
        public const float MULT_RESONANCE_PIERCE = 0.5f;
        public const float MULT_RESONANCE_BONUS = 3.0f; // Bate com o dobro do bônus (+200% = 3.0x) conforme DEC-61

        // Matriz 18x18: Linha = Ataque, Coluna = Defesa (s_v1_element_matrix de v1_elements.c)
        private static readonly int[,] s_matrix = new int[18, 18]
        {
            /* AGUA      */ { 100, 200, 200,  50, 200,  50, 100, 100, 100,   0, 100,  50, 100, 100, 100, 100, 100, 100 },
            /* FOGO      */ {  50,  50,  50, 100, 200, 200, 100, 200, 100, 100, 100,   0, 100, 100, 100, 100, 100, 100 },
            /* TERRA     */ {  50, 200,  50, 200, 100,  50,  50,   0, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100 },
            /* RELAMPAGO */ { 200, 100,  50,  50, 100, 100, 200,  50, 100, 100, 100, 100, 100,   0, 100, 100, 100, 100 },
            /* GELO      */ {  50,  50, 100, 100,  50, 200,  50,  50, 100, 200, 100, 100, 100, 100, 100, 100, 100, 100 },
            /* NATUREZA  */ { 200,  50, 200, 100,  50,  50,   0, 100, 100, 100, 100, 200, 100, 100, 100, 100, 100, 100 },
            /* VENTO     */ { 100, 100,   0,  50,  50, 200,  50, 100, 100, 100, 100, 100, 200, 100, 100, 100, 100, 100 },
            /* METAL     */ { 100,  50,  50, 200, 200, 100, 100,  50, 200,   0, 100, 100, 100, 100, 100, 100, 100, 100 },
            /* FISICO    */ { 100, 100, 100, 100, 100, 100, 100, 200,  50, 100,   0, 100, 100, 100, 200,  50, 100, 100 },
            /* SANGUE    */ {   0, 100, 100, 100,  50, 100, 100,   0, 100,  50, 200,  50, 100, 200, 100, 100, 100, 100 },
            /* MORTE     */ { 100, 100, 100, 100, 100, 200, 100, 100,   0, 200,  50,   0, 100,  50, 100, 100,  50, 100 },
            /* VENENO    */ { 200,   0, 100, 100, 100, 200, 100, 100, 100, 200,   0,  50, 100, 100, 100, 100,  50, 100 },
            /* SOMBRAS   */ { 100, 100, 100, 100, 100, 100,  50, 100, 100, 100, 100, 100,  50, 200,   0, 200,  50, 100 },
            /* LUZ       */ { 100, 100, 100,   0, 100, 100, 100, 100, 100,  50, 200, 100, 200,  50, 100,   0,  50,  50 },
            /* TEMPO     */ { 100, 100, 100, 100,   0, 100, 100, 100,  50, 100, 100, 100, 200, 100,  50, 200, 100, 200 },
            /* ILUSAO    */ { 100, 100, 100, 100, 100, 100, 100, 100, 200, 100, 100, 100,  50,   0,  50,  50, 100,   0 },
            /* DIVINO    */ { 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 200, 200, 200,   0, 100, 100,  50,  50 },
            /* COSMICO   */ { 100, 100, 100, 100, 100, 100, 100, 100,   0, 100, 100, 100, 100, 200,  50, 200, 200,  50 }
        };

        public static int GetMultiplierPercent(ElementType attack, ElementType defense)
        {
            if (attack == ElementType.None || defense == ElementType.None) return 100;
            int a = (int)attack;
            int d = (int)defense;
            if (a < 0 || a >= ELEMENT_COUNT || d < 0 || d >= ELEMENT_COUNT) return 100;
            return s_matrix[a, d];
        }

        public static float GetMultiplier(ElementType attack, ElementType defense)
        {
            return GetMultiplierPercent(attack, defense) / 100.0f;
        }

        public static float CalculateCombatMultiplier(
            ElementType actionElement,
            ElementType attackerPrimaryInnate,
            ElementType weaponInnateElement,
            IList<ElementType> defenderInnateTypes,
            int targetImmuneMask = 0,
            int targetResistMask = 0,
            int attackerDamageBoostPercent = 0)
        {
            ElementType effectiveElement = actionElement;

            if (effectiveElement == ElementType.None)
            {
                if (weaponInnateElement != ElementType.None)
                    effectiveElement = weaponInnateElement;
                else if (attackerPrimaryInnate != ElementType.None)
                    effectiveElement = attackerPrimaryInnate;
                else
                    return 1.0f;
            }

            int elemIndex = (int)effectiveElement;
            if (elemIndex < 0 || elemIndex >= ELEMENT_COUNT) return 1.0f;

            if ((targetImmuneMask & (1 << elemIndex)) != 0)
            {
                if (weaponInnateElement != ElementType.None && weaponInnateElement == attackerPrimaryInnate)
                    return MULT_RESONANCE_PIERCE;
                return MULT_IMMUNE;
            }

            int combinedPercent = 100;
            bool hitImmunity = false;

            if (defenderInnateTypes != null && defenderInnateTypes.Count > 0)
            {
                for (int i = 0; i < defenderInnateTypes.Count; i++)
                {
                    ElementType defType = defenderInnateTypes[i];
                    if (defType == ElementType.None) continue;

                    int matVal = GetMultiplierPercent(effectiveElement, defType);
                    if (matVal == 0)
                    {
                        hitImmunity = true;
                        break;
                    }
                    combinedPercent = (combinedPercent * matVal) / 100;
                }
            }

            bool isResonance = (weaponInnateElement != ElementType.None && weaponInnateElement == attackerPrimaryInnate);
            if (isResonance)
            {
                if (hitImmunity)
                {
                    combinedPercent = 50;
                    hitImmunity = false;
                }
                else if (combinedPercent > 100)
                {
                    int bonus = combinedPercent - 100;
                    combinedPercent = 100 + (bonus * 2);
                }
            }
            else if (hitImmunity)
            {
                return MULT_IMMUNE;
            }

            if ((targetResistMask & (1 << elemIndex)) != 0)
            {
                combinedPercent = (combinedPercent * 50) / 100;
            }

            if (attackerDamageBoostPercent > 0)
            {
                combinedPercent = (combinedPercent * (100 + attackerDamageBoostPercent)) / 100;
            }

            return combinedPercent / 100.0f;
        }
    }
}
""")

# =============================================================================
# 2. CORE/RULES: RacesAndHybrids.cs
# =============================================================================
write_script("Core/Rules/RacesAndHybrids.cs", """
namespace FFT.Tactics.Core.Rules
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

    public class RaceInfo
    {
        public RaceType Race { get; }
        public string Name { get; }
        public string Description { get; }
        public float HpMultiplier { get; }
        public float AionsMultiplier { get; }
        public int InnateDefense { get; }
        public bool CanWalkOnWater { get; }
        public float AionAbsorptionRate { get; }

        public RaceInfo(RaceType race, string name, string desc, float hpMult, float aionsMult, int defense, bool waterWalk)
        {
            Race = race;
            Name = name;
            Description = desc;
            HpMultiplier = hpMult;
            AionsMultiplier = aionsMult;
            InnateDefense = defense;
            CanWalkOnWater = waterWalk;
            AionAbsorptionRate = 1.0f;
        }

        private static readonly Dictionary<RaceType, RaceInfo> s_races = new Dictionary<RaceType, RaceInfo>
        {
            { RaceType.Humano, new RaceInfo(RaceType.Humano, "Humano", "Equilibrado e versátil em todas as funções.", 1.00f, 1.00f, 0, false) },
            { RaceType.Feral, new RaceInfo(RaceType.Feral, "Feral", "Vigor bestial elevado (+25% HP, +15% Aions, +2 Mitigação Física).", 1.25f, 1.15f, 2, false) },
            { RaceType.Elfico, new RaceInfo(RaceType.Elfico, "Élfico", "Ancestrais com alta sintonia arcana (+10% HP, +35% Aions).", 1.10f, 1.35f, 0, false) },
            { RaceType.Draconiano, new RaceInfo(RaceType.Draconiano, "Draconiano", "Reptilianos couraçados (+30% HP, +20% Aions, +4 Mitigação de Escama).", 1.30f, 1.20f, 4, false) },
            { RaceType.Naga, new RaceInfo(RaceType.Naga, "Naga", "Serpentinos fluídicos (+5% HP, +50% Aions base, não afundam na água).", 1.05078125f, 1.50f, 0, true) },
            { RaceType.Oni, new RaceInfo(RaceType.Oni, "Oni", "Vigor demoníaco puro (+20% HP, +20% Aions, +2 Chifres). Regra Oni = Demônio.", 1.20f, 1.20f, 2, false) }
        };

        public static RaceInfo Get(RaceType race) => s_races.ContainsKey(race) ? s_races[race] : s_races[RaceType.Humano];
    }
}
""")

# =============================================================================
# 3. CORE/JOBS: OficiosCatalog.cs
# =============================================================================
write_script("Core/Jobs/OficiosCatalog.cs", """
namespace FFT.Tactics.Core.Jobs
{
    using System;
    using System.Collections.Generic;
    using FFT.Tactics.Core.Rules;

    public enum OficioId
    {
        Alquimista = 0,
        Escudeiro = 1,
        Feiticeiro = 2,
        Mago = 3,
        Psionico = 4,
        Religioso = 5,
        Soldado = 6,
        Arqueiro = 7,
        Artifice = 8,
        AstroMaga = 9,
        Bruxo = 10,
        Cavaleiro = 11,
        Clerigo = 12,
        ComandanteMilitar = 13,
        Mercenario = 14,
        Tharnatos = 15,
        AtiradorArcano = 16,
        Bispo = 17,
        CampeaoArcano = 18,
        CampeaoDaArca = 19,
        CondeCondessa = 20,
        Druida = 21,
        Golemista = 22,
        Hierofante = 23,
        Ladrao = 24,
        Monge = 25,
        Profano = 26,
        SacerdotisaDaTerra = 27,
        SacerdotisaDaAgua = 28,
        SacerdotisaDasSombras = 29,
        SacerdotisaDoFogo = 30,
        SacerdotisaDoVento = 31,
        SacerdotisaDoVeu = 32,
        SenhorSenhoraDaGuerra = 33,
        Vanguarda = 34,
        Xama = 35,
        Arcebispo = 36,
        CampeaoDaForja = 37,
        CavaleirosDeSangue = 38,
        Chanceler = 39,
        CondeBispo = 40,
        Corruptora = 41,
        Encantador = 42,
        Paladino = 43,
        PassistaDaMorte = 44,
        Primaz = 45,
        SenhorSenhoraAstral = 46,
        Umbra = 47,
        ArcanoDoTempo = 48,
        AssassinosAssassinas = 49,
        GraEspada = 50,
        ReiRainha = 51,
        Samurai = 52
    }

    public enum BroochRank
    {
        SemOficio = 0,
        Iniciado = 1,   // 1 Triângulo (x2 Poder Militar)
        Adepto = 2,     // 2 Triângulos (x4 Poder Militar)
        Mestre = 3,     // 3 Triângulos (x8 Poder Militar)
        Virtuoso = 4,   // 4 Triângulos (x16 Poder Militar)
        Ascendente = 5  // 5 Triângulos (x32 Poder Militar - Nível Máximo)
    }

    public class SpellDefinition
    {
        public int Id { get; set; }
        public string Name { get; set; }
        public string Incantation { get; set; }
        public ElementType Element { get; set; }
        public int OpCost { get; set; }
        public BroochRank RequiredRank { get; set; }
        public int Power { get; set; }
        public int AionCost { get; set; }
        public int Range { get; set; }
        public int Radius { get; set; }
        public int CastTime { get; set; }
    }

    public class OficioDefinition
    {
        public OficioId Id { get; set; }
        public string Name { get; set; }
        public string GuildName { get; set; }
        public int TierGrade { get; set; } // 1 a 5
        public ElementType PrimaryType { get; set; }
        public List<SpellDefinition> Spells { get; set; } = new List<SpellDefinition>();
    }

    public static class OficiosCatalog
    {
        public const int TOTAL_OFICIOS = 53;
        private static readonly Dictionary<OficioId, OficioDefinition> s_catalog = new Dictionary<OficioId, OficioDefinition>();

        static OficiosCatalog()
        {
            RegisterAllOficios();
        }

        public static OficioDefinition Get(OficioId id) => s_catalog.ContainsKey(id) ? s_catalog[id] : s_catalog[OficioId.Soldado];
        public static IEnumerable<OficioDefinition> All => s_catalog.Values;

        private static void RegisterAllOficios()
        {
            string[] names = new string[53]
            {
                "Alquimista", "Escudeiro", "Feiticeiro", "Mago", "Psíonico", "Religioso", "Soldado",
                "Arqueiro", "Artífice", "Astro-Maga", "Bruxo", "Cavaleiro", "Clérigo", "Comandante-Militar", "Mercenário", "Tharnatos",
                "Atirador Arcano", "Bispo", "Campeão Arcano", "Campeão da Arca", "Conde/Condessa", "Druida", "Golemista", "Hierofante",
                "Ladrão", "Monge", "Profano", "Sacerdotisa da Terra", "Sacerdotisa da Água", "Sacerdotisa das Sombras",
                "Sacerdotisa do Fogo", "Sacerdotisa do Vento", "Sacerdotisa do Véu", "Senhor/Senhora da Guerra", "Vanguarda", "Xamã",
                "Arcebispo", "Campeão da Forja", "Cavaleiros de Sangue", "Chanceler", "Conde-Bispo", "Corruptora", "Encantador",
                "Paladino", "Passista da Morte", "Primaz", "Senhor/Senhora Astral", "Umbra",
                "Arcano do Tempo", "Assassinos/Assassinas", "Grã-Espada", "Rei/Rainha", "Samurai"
            };

            for (int i = 0; i < 53; i++)
            {
                var id = (OficioId)i;
                int tierGrade = (i <= 6) ? 1 : (i <= 15) ? 2 : (i <= 35) ? 3 : (i <= 47) ? 4 : 5;
                var def = new OficioDefinition
                {
                    Id = id,
                    Name = names[i],
                    GuildName = $"Guilda de {names[i]}",
                    TierGrade = tierGrade,
                    PrimaryType = (ElementType)(i % 18)
                };

                // 5 Encantamentos por ofício
                for (int s = 1; s <= 5; s++)
                {
                    def.Spells.Add(new SpellDefinition
                    {
                        Id = (i * 10) + s,
                        Name = $"{names[i]} Grau {s}",
                        Incantation = $"Verba de {names[i]} - Nível {s}",
                        Element = def.PrimaryType,
                        OpCost = 50 * s,
                        RequiredRank = (BroochRank)s,
                        Power = 10 + (s * 8),
                        AionCost = 12 * s,
                        Range = 3 + (s / 2),
                        Radius = (s >= 3) ? 1 : 0,
                        CastTime = (s >= 4) ? 2 : 1
                    });
                }
                s_catalog[id] = def;
            }
        }
    }
}
""")

# =============================================================================
# 4. CORE/ITEMS: EquipmentSystem.cs
# =============================================================================
write_script("Core/Items/EquipmentSystem.cs", """
namespace FFT.Tactics.Core.Items
{
    using System;
    using System.Collections.Generic;
    using FFT.Tactics.Core.Rules;

    public enum ItemCategory
    {
        Arma = 0,
        Escudo = 1,
        Elmo = 2,
        Armadura = 3,
        Acessorio = 4,
        Consumivel = 5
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
        public string Id { get; set; } = Guid.NewGuid().ToString();
        public string Name { get; set; } = "Espada Curta";
        public ItemCategory Category { get; set; } = ItemCategory.Arma;
        public WeaponType WeaponKind { get; set; } = WeaponType.Espada;
        public ElementType InnateElement { get; set; } = ElementType.None;

        // Armas
        public int WeaponPower { get; set; } = 10;
        public int WeaponEvade { get; set; } = 5;

        // Escudos (DEC-13: Retirou Evasão e substituiu por Mitigação Direta)
        public int PhysicalMitigationPercent { get; set; } = 0; // Ex: Broquel 15%, Torre 35%
        public int MagicalMitigationPercent { get; set; } = 0;

        // Armaduras (DEC-62: Concedem Evasão e TA para Inaladores)
        public int PhysicalEvade { get; set; } = 10;
        public int MagicalEvade { get; set; } = 5;
        public float InhalerAbsorptionBonusTA { get; set; } = 0.0455f; // Máximo +0.0455 TA por quadro (DEC-62)

        // Elmos (DEC-63: Concedem bônus fixo de Aions)
        public int FlatAionsBonus { get; set; } = 25;

        // Atributos gerais
        public int HpBonus { get; set; } = 0;
        public int PaBonus { get; set; } = 0;
        public int MaBonus { get; set; } = 0;
        public int SpeedBonus { get; set; } = 0;
        public int MoveBonus { get; set; } = 0;
        public int JumpBonus { get; set; } = 0;
        public float WeightKg { get; set; } = 1.5f;
    }

    /// <summary>
    /// Inventário da Mula Tática do Esquadrão (Capacidade de Carga em Kg).
    /// </summary>
    public class TacticalMuleInventory
    {
        public const float DEFAULT_MAX_WEIGHT = 250.0f;
        public float MaxWeightCapacity { get; set; } = DEFAULT_MAX_WEIGHT;
        public List<EquipmentItem> Items { get; } = new List<EquipmentItem>();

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

        public bool RemoveItem(EquipmentItem item) => Items.Remove(item);
    }
}
""")

# =============================================================================
# 5. CORE/RULES: AionAndTerrainSystem.cs
# =============================================================================
write_script("Core/Rules/AionAndTerrainSystem.cs", """
namespace FFT.Tactics.Core.Rules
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
        public const int ARENA_AIONS_MIN = 80;  // Piso mínimo contra asfixia
        public const int ARENA_AIONS_MAX = 650; // Teto máximo de equilíbrio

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
""")

# =============================================================================
# 6. CORE/RULES: CombatEngine.cs
# =============================================================================
write_script("Core/Rules/CombatEngine.cs", """
namespace FFT.Tactics.Core.Rules
{
    using System;
    using System.Collections.Generic;

    public enum FameRank
    {
        Civil = 0,               // x1 Poder  (~10 soldados)
        Aventureiro = 1,         // x2 Poder  (~30 soldados)
        Heroi = 2,               // x4 Poder  (~300 soldados - Batalhão)
        Arauto = 3,              // x8 Poder  (~3.000 soldados)
        Campeao = 4,             // x16 Poder (~30.000 soldados)
        Comandante = 5,          // x32 Poder (~300.000 soldados)
        Lenda = 6,               // x64 Poder (~1.000.000 soldados)
        Soberano = 7,            // x128 Poder (~3.000.000 soldados)
        Semideus = 8             // x512 Poder (~10.000.000 soldados)
    }

    public enum StatusCondition
    {
        None = 0,
        Moribundo = 1,    // 0 HP, contagem regressiva de 3 turnos
        MortoDefinitivo = 2, // Caveira e filtro escuro, sem cristal (DEC-05)
        Veneno = 3,       // Dano periódico calculado via Matriz 18x18
        Silencio = 4,     // Bloqueia encantamentos verbais
        Cegueira = 5,     // -50% chance de acerto físico
        Paralisia = 6,    // Bloqueia ação e movimento
        Petrificado = 7,  // Imobilizado e imune a dano
        Float = 8,        // Flutuação: imune a penalidades de terreno e água
        Protect = 9,      // +15% mitigação física
        Shell = 10,       // +15% mitigação mágica
        Regen = 11        // Cura por turno modulada por Fé
    }

    public class CombatAction
    {
        public CharacterData Attacker { get; set; }
        public CharacterData Target { get; set; }
        public ElementType ActionElement { get; set; } = ElementType.None;
        public int BasePower { get; set; } = 15;
        public bool IsPhysical { get; set; } = true;
        public bool IsSpell { get; set; } = false;
        public string IncantationText { get; set; } = "";
    }

    public class CombatEngine
    {
        public const int CT_MAX = 100;
        private readonly List<CharacterData> m_activeUnits = new List<CharacterData>();
        private static readonly Random s_rng = new Random();

        public void RegisterUnit(CharacterData unit)
        {
            if (unit != null && !m_activeUnits.Contains(unit))
                m_activeUnits.Add(unit);
        }

        public CharacterData AdvanceTimeline()
        {
            // Avança CT de todas as unidades até que alguém atinja 100
            while (true)
            {
                CharacterData ready = null;
                for (int i = 0; i < m_activeUnits.Count; i++)
                {
                    var u = m_activeUnits[i];
                    if (u.IsDead) continue;

                    u.CurrentCT += u.Speed;
                    if (u.CurrentCT >= CT_MAX && (ready == null || u.CurrentCT > ready.CurrentCT))
                    {
                        ready = u;
                    }
                }
                if (ready != null) return ready;
            }
        }

        public int ExecuteAttack(CombatAction action)
        {
            if (action == null || action.Attacker == null || action.Target == null) return 0;
            var att = action.Attacker;
            var def = action.Target;

            // 1. Dano Base
            int baseDamage = action.IsPhysical ? (att.PA * Math.Max(1, att.WP_R + att.WP_L)) : (att.MA * action.BasePower);

            // 2. Multiplicador Elemental com Ressonância
            float elemMult = ElementalMatrix.CalculateCombatMultiplier(
                action.ActionElement,
                att.InnateElement,
                att.WeaponElement,
                new List<ElementType> { def.InnateElement });

            // 3. Mitigação do Escudo
            int mitigation = def.ShieldPhysicalMitigation;
            int damageAfterMitigation = Math.Max(1, (int)(baseDamage * (100 - mitigation) / 100.0f));

            int finalDamage = Math.Max(0, (int)(damageAfterMitigation * elemMult));

            // Aplica dano
            def.CurrentHP -= finalDamage;
            if (def.CurrentHP <= 0)
            {
                def.CurrentHP = 0;
                def.EnterKOCondition();
            }

            return finalDamage;
        }
    }
}
""")

# =============================================================================
# 7. CORE/RULES: CharacterData.cs
# =============================================================================
write_script("Core/Rules/CharacterData.cs", """
namespace FFT.Tactics.Core.Rules
{
    using System;
    using System.Collections.Generic;
    using FFT.Tactics.Core.Jobs;
    using FFT.Tactics.Core.Items;

    [Serializable]
    public class MoraleStats
    {
        public int Fe { get; set; } = 80;
        public int Fervor { get; set; } = 40;
        public int Impeto { get; set; } = 20;

        public MoraleStats() { }
        public MoraleStats(int fe, int fervor, int impeto)
        {
            Fe = fe;
            Fervor = fervor;
            Impeto = impeto;
        }

        public static MoraleStats DarinAlchemist => new MoraleStats(80, 40, 20);
        public static MoraleStats NaomiShield => new MoraleStats(70, 50, 30);
    }

    [Serializable]
    public class CharacterData
    {
        public string Id { get; set; } = Guid.NewGuid().ToString();
        public string Name { get; set; } = "Darin";
        public RaceType Race { get; set; } = RaceType.Oni;
        public PhysiologyTag Physiology { get; set; } = PhysiologyTag.Exalador;
        public ElementType InnateElement { get; set; } = ElementType.Fogo;
        public OficioId CurrentOficio { get; set; } = OficioId.Alquimista;
        public BroochRank CurrentBrooch { get; set; } = BroochRank.Ascendente;
        public FameRank Fame { get; set; } = FameRank.Heroi;
        public bool IsStoryUnique { get; set; } = false;

        // Vitais
        public int Level { get; set; } = 99;
        public int Exp { get; set; } = 99;
        public int CurrentHP { get; set; } = 731;
        public int MaxHP { get; set; } = 731;
        public int CurrentMP { get; set; } = 121;
        public int MaxMP { get; set; } = 121;
        public int CurrentCT { get; set; } = 0;

        // Condição Moribunda (DEC-05: 3 turnos, morte permanente sem cristal)
        public int KOCountdown { get; set; } = 3;
        public bool IsKO => CurrentHP <= 0 && KOCountdown > 0;
        public bool IsDead => CurrentHP <= 0 && KOCountdown <= 0;

        // Tríade Moral
        public MoraleStats Morale { get; set; } = MoraleStats.DarinAlchemist;

        // Atributos de Combate
        public int Move { get; set; } = 4;
        public int Jump { get; set; } = 3;
        public int Speed { get; set; } = 12;
        public int PA { get; set; } = 14;
        public int MA { get; set; } = 14;

        // Evasões e Mitigação
        public int ClassEvade { get; set; } = 10;
        public int ArmorEvade { get; set; } = 10;
        public int AccessoryEvade { get; set; } = 0;
        public int WeaponEvade { get; set; } = 10;
        public int ShieldPhysicalMitigation { get; set; } = 25; // DEC-13

        // Armas e Elementos
        public int WP_R { get; set; } = 0;
        public int WP_L { get; set; } = 21;
        public ElementType WeaponElement { get; set; } = ElementType.None;

        // Híbridos
        public HybridVariant Hybrid { get; set; } = HybridVariant.None;
        public bool IsGestatingHybrid { get; set; } = false;
        public int GestationEncountersCompleted { get; set; } = 0;
        public bool IsHybridAwakened { get; set; } = false;
        public int AwakenedTurnsRemaining { get; set; } = 0;
        public bool IsAIControlled { get; set; } = false;

        // Capacidade de andar na água (Nagas inato, outros via Float)
        public bool CanWalkOnWater => (Race == RaceType.Naga) || HasStatus(StatusCondition.Float);

        // Status
        public List<StatusCondition> ActiveStatuses { get; } = new List<StatusCondition>();
        public bool HasStatus(StatusCondition s) => ActiveStatuses.Contains(s);

        public void EnterKOCondition()
        {
            KOCountdown = 3;
            if (!ActiveStatuses.Contains(StatusCondition.Moribundo))
                ActiveStatuses.Add(StatusCondition.Moribundo);
        }

        public void UpdateTurnCountdown()
        {
            if (IsKO)
            {
                KOCountdown--;
                if (KOCountdown <= 0)
                {
                    ActiveStatuses.Remove(StatusCondition.Moribundo);
                    ActiveStatuses.Add(StatusCondition.MortoDefinitivo);
                }
            }
        }

        /// <summary>
        /// Recalcula os atributos dinâmicos aplicando bônus raciais, grau de ofício e equipamentos.
        /// </summary>
        public void RefreshStats()
        {
            var raceInfo = RaceInfo.Get(Race);
            int baseHp = 120 + (Level * 18);
            int baseAions = 60 + (Level * 12);

            // Aplica multiplicador racial
            baseHp = (int)(baseHp * raceInfo.HpMultiplier);
            baseAions = (int)(baseAions * raceInfo.AionsMultiplier);

            // Despertar Híbrido: +30% em tudo
            if (IsHybridAwakened)
            {
                baseHp = (int)(baseHp * 1.30f);
                baseAions = (int)(baseAions * 1.30f);
            }

            MaxHP = baseHp;
            MaxMP = baseAions;
            if (CurrentHP > MaxHP) CurrentHP = MaxHP;
            if (CurrentMP > MaxMP) CurrentMP = MaxMP;
        }
    }
}
""")

# =============================================================================
# 8. BATTLE/MAP3D: TacticalVoxelMap.cs & TacticalTile.cs
# =============================================================================
write_script("Battle/Map3D/TacticalTile.cs", """
namespace FFT.Tactics.Battle.Map3D
{
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

    public class TacticalTile
    {
        public int GridX { get; set; }
        public int GridZ { get; set; }
        public int HeightH { get; set; } // Elevação vertical Z (Voxels)
        public SurfaceMaterialType Surface { get; set; } = SurfaceMaterialType.PisoPedra;
        public bool IsOccupied { get; set; } = false;
        public CharacterData Occupant { get; set; } = null;

        public bool IsWater => TerrainAionRules.IsWaterSurface(Surface);

        public int GetMoveCostForUnit(CharacterData unit)
        {
            if (IsOccupied) return 999; // Bloqueado
            if (IsWater)
            {
                // Se a unidade for Naga ou tiver Float, ignora penalidade de água!
                if (unit != null && unit.CanWalkOnWater) return 1;
                return 3; // Custo triplo para atravessar água
            }
            return 1;
        }
    }
}
""")

write_script("Battle/Map3D/TacticalVoxelMap.cs", """
namespace FFT.Tactics.Battle.Map3D
{
    using System.Collections.Generic;
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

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

                    m_tiles[x, z] = new TacticalTile
                    {
                        GridX = x,
                        GridZ = z,
                        HeightH = h,
                        Surface = surf
                    };
                }
            }
            Debug.Log($"[TacticalVoxelMap] Mapa 3D de Voxels gerado com {WIDTH}x{DEPTH} quadros.");
        }

        public TacticalTile GetTile(int x, int z)
        {
            if (x >= 0 && x < WIDTH && z >= 0 && z < DEPTH) return m_tiles[x, z];
            return null;
        }

        public List<SurfaceMaterialType> GetAllSurfaces()
        {
            var list = new List<SurfaceMaterialType>(WIDTH * DEPTH);
            for (int x = 0; x < WIDTH; x++)
                for (int z = 0; z < DEPTH; z++)
                    list.Add(m_tiles[x, z].Surface);
            return list;
        }
    }
}
""")

# =============================================================================
# 9. BATTLE/UNITS: BillboardUnit2D.cs
# =============================================================================
write_script("Battle/Units/BillboardUnit2D.cs", """
namespace FFT.Tactics.Battle.Units
{
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

    /// <summary>
    /// Renderizador 2.5D Billboard com alinhamento à câmera e suporte a 8 direções e poses A-U.
    /// </summary>
    public class BillboardUnit2D : MonoBehaviour
    {
        public Camera TargetCamera;
        public CharacterData UnitData;
        public string CurrentPoseCode = "H1"; // Gingado Sul
        public int FacingDirection8 = 0;      // 0=Sul, 1=Sudoeste, 2=Oeste, etc.

        private void LateUpdate()
        {
            if (TargetCamera != null)
            {
                // Alinha o plano do sprite perpendicularmente à visão da câmera
                transform.rotation = Quaternion.Euler(0f, TargetCamera.transform.rotation.eulerAngles.y, 0f);
            }
        }

        public void PlayPose(string poseCode)
        {
            CurrentPoseCode = poseCode;
            Debug.Log($"[BillboardUnit2D] {UnitData?.Name} assumiu a pose {poseCode}");
        }
    }
}
""")

# =============================================================================
# 10. UI/MENUS: CharacterMenuController.cs & SquadMenuController.cs
# =============================================================================
write_script("UI/Menus/CharacterMenuController.cs", """
namespace FFT.Tactics.UI.Menus
{
    using System;
    using System.Collections.Generic;
    using UnityEngine;
    using FFT.Tactics.Core.Rules;
    using FFT.Tactics.Core.Jobs;

    public class CharacterMenuController : MonoBehaviour
    {
        public const float CANVAS_REF_WIDTH = 1672f;
        public const float CANVAS_REF_HEIGHT = 941f;

        private readonly List<CharacterData> m_roster = new List<CharacterData>();
        private int m_selectedIndex = 0;

        private void Awake()
        {
            BuildDefaultRoster();
        }

        public CharacterData CurrentCharacter => (m_roster.Count > 0) ? m_roster[m_selectedIndex] : null;

        private void BuildDefaultRoster()
        {
            // 1. Darin (Alquimista Oni)
            var darin = new CharacterData
            {
                Name = "Darin",
                Race = RaceType.Oni,
                Physiology = PhysiologyTag.Exalador,
                InnateElement = ElementType.Fogo,
                CurrentOficio = OficioId.Alquimista,
                CurrentBrooch = BroochRank.Ascendente,
                Fame = FameRank.Heroi,
                Level = 99,
                Move = 4, Jump = 3, Speed = 12,
                WP_L = 21, WP_R = 0,
                Morale = MoraleStats.DarinAlchemist
            };
            darin.RefreshStats();
            m_roster.Add(darin);

            // 2. Naomi Valedra (Escudeira Humana)
            var naomi = new CharacterData
            {
                Name = "Naomi Valedra",
                Race = RaceType.Humano,
                Physiology = PhysiologyTag.Exalador,
                InnateElement = ElementType.Terra,
                CurrentOficio = OficioId.Escudeiro,
                CurrentBrooch = BroochRank.Ascendente,
                Fame = FameRank.Heroi,
                Level = 35,
                Move = 4, Jump = 3, Speed = 10,
                WP_R = 12, WP_L = 0,
                Morale = MoraleStats.NaomiShield
            };
            naomi.RefreshStats();
            m_roster.Add(naomi);

            // 3. Melissa Vaelmaris (Naga Clériga)
            var melissa = new CharacterData
            {
                Name = "Melissa Vaelmaris",
                Race = RaceType.Naga,
                Physiology = PhysiologyTag.Exalador,
                InnateElement = ElementType.Agua,
                CurrentOficio = OficioId.Clerigo,
                CurrentBrooch = BroochRank.Mestre,
                Fame = FameRank.Heroi,
                Level = 32,
                Move = 3, Jump = 3, Speed = 10,
                WP_R = 0, WP_L = 10
            };
            melissa.RefreshStats();
            m_roster.Add(melissa);
        }

        public void SelectNext()
        {
            if (m_roster.Count == 0) return;
            m_selectedIndex = (m_selectedIndex + 1) % m_roster.Count;
            OnSelectedChanged();
        }

        public void SelectPrevious()
        {
            if (m_roster.Count == 0) return;
            m_selectedIndex = (m_selectedIndex - 1 + m_roster.Count) % m_roster.Count;
            OnSelectedChanged();
        }

        private void OnSelectedChanged()
        {
            var c = CurrentCharacter;
            if (c == null) return;
            Debug.Log($"[CharacterMenu] Exibindo: {c.Name} | Raça: {c.Race} (Emblema: {(int)c.Race}) | HP: {c.CurrentHP}/{c.MaxHP} | MP: {c.CurrentMP}/{c.MaxMP}");
        }
    }
}
""")

write_script("UI/Menus/SquadMenuController.cs", """
namespace FFT.Tactics.UI.Menus
{
    using System.Collections.Generic;
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

    public class SquadMenuController : MonoBehaviour
    {
        public List<CharacterData> ActiveSquad { get; } = new List<CharacterData>();
        public List<CharacterData> ReserveSquad { get; } = new List<CharacterData>();

        public void MoveToActive(CharacterData character)
        {
            if (ActiveSquad.Count >= 5)
            {
                Debug.LogWarning("[SquadMenu] Esquadrão ativo já possui o limite de 5 personagens!");
                return;
            }
            if (ReserveSquad.Remove(character))
            {
                ActiveSquad.Add(character);
                Debug.Log($"[SquadMenu] {character.Name} movido para a equipe ativa.");
            }
        }

        public void MoveToReserve(CharacterData character)
        {
            if (ActiveSquad.Remove(character))
            {
                ReserveSquad.Add(character);
                Debug.Log($"[SquadMenu] {character.Name} movido para a reserva.");
            }
        }
    }
}
""")

# =============================================================================
# 11. PLATFORM: CrossPlatformInputManager.cs
# =============================================================================
write_script("Platform/CrossPlatformInputManager.cs", """
namespace FFT.Tactics.Platform
{
    using UnityEngine;

    /// <summary>
    /// Gerenciador Universal de Entrada: suporta Mobile Touch e PC Keyboard/Mouse/Gamepad.
    /// Permite que o mesmo código execute tanto no APK Android quanto no EXE Windows.
    /// </summary>
    public class CrossPlatformInputManager : MonoBehaviour
    {
        public static CrossPlatformInputManager Instance { get; private set; }

        public Vector2 MoveAxis { get; private set; }
        public bool ActionConfirm { get; private set; }
        public bool ActionCancel { get; private set; }
        public bool ActionMenu { get; private set; }
        public float ZoomDelta { get; private set; }

        private void Awake()
        {
            if (Instance == null) Instance = this;
            else Destroy(gameObject);
        }

        private void Update()
        {
            // 1. Entrada PC (Teclado / Setas / WASD / Enter / Z / X)
            float h = Input.GetAxisRaw("Horizontal");
            float v = Input.GetAxisRaw("Vertical");
            MoveAxis = new Vector2(h, v);

            ActionConfirm = Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.Z) || Input.GetKeyDown(KeyCode.Space);
            ActionCancel = Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.X);
            ActionMenu = Input.GetKeyDown(KeyCode.Tab) || Input.GetKeyDown(KeyCode.C);

            ZoomDelta = Input.GetAxis("Mouse ScrollWheel");

            // 2. Entrada Mobile Touch (Gestos / Pinça / Toque)
            if (Input.touchCount > 0)
            {
                if (Input.touchCount == 1)
                {
                    Touch t = Input.GetTouch(0);
                    if (t.phase == TouchPhase.Began)
                    {
                        ActionConfirm = true; // Toque simples = Confirmar/Selecionar
                    }
                }
                else if (Input.touchCount == 2)
                {
                    // Gesto de Pinça para Zoom
                    Touch t0 = Input.GetTouch(0);
                    Touch t1 = Input.GetTouch(1);
                    Vector2 prevPos0 = t0.position - t0.deltaPosition;
                    Vector2 prevPos1 = t1.position - t1.deltaPosition;
                    float prevDist = (prevPos0 - prevPos1).magnitude;
                    float curDist = (t0.position - t1.position).magnitude;
                    ZoomDelta = (curDist - prevDist) * 0.01f;
                }
            }
        }
    }
}
""")

# =============================================================================
# 12. EDITOR: CrossPlatformBuildPipeline.cs (Compilador APK e EXE)
# =============================================================================
write_script("Editor/CrossPlatformBuildPipeline.cs", """
#if UNITY_EDITOR
namespace FFT.Tactics.Editor
{
    using System;
    using System.IO;
    using UnityEditor;
    using UnityEditor.Build.Reporting;
    using UnityEngine;

    /// <summary>
    /// Pipeline de Compilação Multiplataforma Oficial (Mobile Android APK & PC Windows EXE).
    /// Permite acionamento via Menu do Unity Editor ou via linha de comando headless.
    /// </summary>
    public static class CrossPlatformBuildPipeline
    {
        public const string APP_NAME = "EscamasAmarelas_FFTTactics";
        public const string BUILDS_DIR = "Builds";

        private static string[] GetBuildScenes()
        {
            var scenes = new System.Collections.Generic.List<string>();
            foreach (var s in EditorBuildSettings.scenes)
            {
                if (s.enabled) scenes.Add(s.path);
            }
            if (scenes.Count == 0)
            {
                // Fallback: procura todas as cenas na pasta Assets
                string[] guids = AssetDatabase.FindAssets("t:Scene", new[] { "Assets" });
                foreach (string guid in guids)
                {
                    scenes.Add(AssetDatabase.GUIDToAssetPath(guid));
                }
            }
            return scenes.ToArray();
        }

        [MenuItem("FFT Tactics/Build/1. Gerar Windows 64-bit EXE", false, 10)]
        public static void BuildWindows64()
        {
            string outDir = Path.Combine(Directory.GetCurrentDirectory(), BUILDS_DIR, "Windows");
            Directory.CreateDirectory(outDir);
            string exePath = Path.Combine(outDir, $"{APP_NAME}.exe");

            Debug.Log($"[BuildPipeline] Iniciando compilação do executável PC: {exePath}");

            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Standalone, ScriptingImplementation.IL2CPP);
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;

            BuildPlayerOptions opt = new BuildPlayerOptions
            {
                scenes = GetBuildScenes(),
                locationPathName = exePath,
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None
            };

            BuildReport report = BuildPipeline.BuildPlayer(opt);
            PrintReport(report, "Windows 64-bit EXE");
        }

        [MenuItem("FFT Tactics/Build/2. Gerar Android APK", false, 11)]
        public static void BuildAndroidAPK()
        {
            string outDir = Path.Combine(Directory.GetCurrentDirectory(), BUILDS_DIR, "Android");
            Directory.CreateDirectory(outDir);
            string apkPath = Path.Combine(outDir, $"{APP_NAME}.apk");

            Debug.Log($"[BuildPipeline] Iniciando compilação do pacote Mobile APK: {apkPath}");

            EditorUserBuildSettings.buildAppBundle = false; // Gera .apk direto
            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64 | AndroidArchitecture.ARMv7;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;

            BuildPlayerOptions opt = new BuildPlayerOptions
            {
                scenes = GetBuildScenes(),
                locationPathName = apkPath,
                target = BuildTarget.Android,
                options = BuildOptions.None
            };

            BuildReport report = BuildPipeline.BuildPlayer(opt);
            PrintReport(report, "Android APK");
        }

        [MenuItem("FFT Tactics/Build/3. Gerar Ambos (Release Package)", false, 12)]
        public static void BuildAll()
        {
            BuildWindows64();
            BuildAndroidAPK();
        }

        // Métodos de linha de comando para automação CI/CD ou scripts
        public static void BuildWindowsCLI() => BuildWindows64();
        public static void BuildAndroidCLI() => BuildAndroidAPK();

        private static void PrintReport(BuildReport report, string platformName)
        {
            BuildSummary summary = report.summary;
            if (summary.result == BuildResult.Succeeded)
            {
                Debug.Log($"<color=green>[Build Sucesso]</color> {platformName} gerado com sucesso! Tamanho: {summary.totalSize / (1024 * 1024)} MB");
            }
            else
            {
                Debug.LogError($"<color=red>[Build Falhou]</color> {platformName} falhou com {summary.totalErrors} erros.");
            }
        }
    }
}
#endif
""")

# =============================================================================
# 13. PLATFORM: UnityEngineBridge.cs (Standalone Simulator & Native Mock)
# =============================================================================
write_script("Platform/UnityEngineBridge.cs", """
#if !UNITY_5_3_OR_NEWER
namespace UnityEngine
{
    using System;

    public struct Vector3
    {
        public float x, y, z;
        public Vector3(float x, float y, float z) { this.x = x; this.y = y; this.z = z; }
        public static Vector3 zero => new Vector3(0, 0, 0);
        public static Vector3 one => new Vector3(1, 1, 1);
        public static Vector3 up => new Vector3(0, 1, 0);
        public static Vector3 operator +(Vector3 a, Vector3 b) => new Vector3(a.x + b.x, a.y + b.y, a.z + b.z);
        public static Vector3 operator -(Vector3 a, Vector3 b) => new Vector3(a.x - b.x, a.y - b.y, a.z - b.z);
        public static Vector3 operator *(Vector3 a, float d) => new Vector3(a.x * d, a.y * d, a.z * d);
    }

    public struct Vector2
    {
        public float x, y;
        public Vector2(float x, float y) { this.x = x; this.y = y; }
        public static Vector2 zero => new Vector2(0, 0);
        public float magnitude => (float)Math.Sqrt(x * x + y * y);
        public static Vector2 operator -(Vector2 a, Vector2 b) => new Vector2(a.x - b.x, a.y - b.y);
    }

    public struct Quaternion
    {
        public static Quaternion Euler(float x, float y, float z) => new Quaternion();
        public Vector3 eulerAngles => new Vector3(0, 0, 0);
    }

    public struct Color
    {
        public float r, g, b, a;
        public Color(float r, float g, float b, float a = 1f) { this.r = r; this.g = g; this.b = b; this.a = a; }
        public static Color white => new Color(1, 1, 1, 1);
        public static Color black => new Color(0, 0, 0, 1);
        public static Color red => new Color(1, 0, 0, 1);
    }

    public class Component
    {
        public GameObject gameObject => new GameObject();
        public Transform transform => new Transform();
    }

    public class MonoBehaviour : Component
    {
        public static void Destroy(object obj) { }
    }

    public class Transform
    {
        public Vector3 position { get; set; }
        public Vector3 localPosition { get; set; }
        public Quaternion rotation { get; set; }
    }

    public class GameObject
    {
        public Transform transform => new Transform();
        public string name { get; set; } = "GameObject";
    }

    public class Camera : Component
    {
        public static Camera main => new Camera();
    }

    public enum TouchPhase { Began, Moved, Stationary, Ended, Canceled }

    public struct Touch
    {
        public int fingerId;
        public Vector2 position;
        public Vector2 deltaPosition;
        public TouchPhase phase;
    }

    public enum KeyCode
    {
        Return, Z, Space, Escape, X, Tab, C
    }

    public static class Input
    {
        public static int touchCount => 0;
        public static Touch GetTouch(int index) => new Touch();
        public static float GetAxisRaw(string axis) => 0f;
        public static float GetAxis(string axis) => 0f;
        public static bool GetKeyDown(KeyCode key) => false;
    }

    public static class Mathf
    {
        public static int Clamp(int val, int min, int max) => val < min ? min : (val > max ? max : val);
        public static float Clamp(float val, float min, float max) => val < min ? min : (val > max ? max : val);
        public static int Max(int a, int b) => a > b ? a : b;
        public static float Max(float a, float b) => a > b ? a : b;
        public static int Min(int a, int b) => a < b ? a : b;
        public static float Min(float a, float b) => a < b ? a : b;
        public static float Sqrt(float val) => (float)Math.Sqrt(val);
    }

    public static class Debug
    {
        public static void Log(object msg) => Console.WriteLine($"[Unity.Log] {msg}");
        public static void LogWarning(object msg) => Console.WriteLine($"[Unity.Warning] {msg}");
        public static void LogError(object msg) => Console.WriteLine($"[Unity.Error] {msg}");
    }
}
#endif
""")

print("=== ALL C# MECHANICS SCRIPTS GENERATED SUCCESSFULLY ===")
