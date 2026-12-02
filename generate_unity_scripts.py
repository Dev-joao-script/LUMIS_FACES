import os

UNITY_SCRIPTS_DIR = r"c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts"

def write_file(rel_path, content):
    full_path = os.path.join(UNITY_SCRIPTS_DIR, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Gerado: {rel_path}")

# =========================================================================
# 1. PLATFORM: UnityEngineBridge.cs (Standalone .NET & Unity Compatibility)
# =========================================================================
write_file("Platform/UnityEngineBridge.cs", """#if !UNITY_5_3_OR_NEWER
// Standalone Simulation Layer for compiling without Unity installed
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
    }

    public struct Color
    {
        public float r, g, b, a;
        public Color(float r, float g, float b, float a = 1f) { this.r = r; this.g = g; this.b = b; this.a = a; }
        public static Color white => new Color(1, 1, 1, 1);
        public static Color black => new Color(0, 0, 0, 1);
        public static Color red => new Color(1, 0, 0, 1);
        public static Color green => new Color(0, 1, 0, 1);
        public static Color blue => new Color(0, 0, 1, 1);
        public static Color yellow => new Color(1, 0.92f, 0.016f, 1);
        public static Color gold => new Color(0.83f, 0.69f, 0.22f, 1);
    }

    public struct Quaternion
    {
        public float x, y, z, w;
        public static Quaternion identity => new Quaternion();
        public static Quaternion Euler(float x, float y, float z) => new Quaternion();
    }

    public class Mathf
    {
        public const float PI = 3.141592653589793f;
        public static float Clamp(float val, float min, float max) => Math.Max(min, Math.Min(max, val));
        public static int Clamp(int val, int min, int max) => Math.Max(min, Math.Min(max, val));
        public static float Lerp(float a, float b, float t) => a + (b - a) * Clamp(t, 0f, 1f);
        public static float Max(float a, float b) => Math.Max(a, b);
        public static int Max(int a, int b) => Math.Max(a, b);
        public static float Min(float a, float b) => Math.Min(a, b);
        public static int Min(int a, int b) => Math.Min(a, b);
    }

    public class Object { }
    public class Component : Object { public Transform transform => new Transform(); public GameObject gameObject => new GameObject(); }
    public class Behaviour : Component { public bool enabled { get; set; } = true; }
    public class MonoBehaviour : Behaviour
    {
        public void StartCoroutine(object routine) { }
        public void StopAllCoroutines() { }
    }

    public class GameObject : Object
    {
        public string name { get; set; } = "GameObject";
        public Transform transform { get; } = new Transform();
        public T AddComponent<T>() where T : Component, new() => new T();
        public T GetComponent<T>() where T : Component => default;
    }

    public class Transform : Component
    {
        public Vector3 position { get; set; } = Vector3.zero;
        public Vector3 localPosition { get; set; } = Vector3.zero;
        public Vector3 localScale { get; set; } = Vector3.one;
        public Quaternion rotation { get; set; } = Quaternion.identity;
        public void LookAt(Vector3 target) { }
    }

    public class Sprite : Object { }
    public class Texture2D : Object { }

    public static class Debug
    {
        public static void Log(object msg) => Console.WriteLine($"[Unity.Log] {msg}");
        public static void LogWarning(object msg) => Console.WriteLine($"[Unity.Warning] {msg}");
        public static void LogError(object msg) => Console.WriteLine($"[Unity.Error] {msg}");
    }
}
#endif
""")

# =========================================================================
# 2. CORE: ElementalMatrix.cs (18x18 Matrix & Inhalation/Exhalation)
# =========================================================================
write_file("Core/Rules/ElementalMatrix.cs", """namespace FFT.Tactics.Core.Rules
{
    using System;
    using System.Collections.Generic;

    public enum ElementType
    {
        Neutro = 0,
        Fogo = 1,
        Gelo = 2,
        Trovao = 3,
        Terra = 4,
        Vento = 5,
        Agua = 6,
        Sagrado = 7,
        Sombra = 8,
        Veneno = 9,
        Metal = 10,
        Eter = 11,
        Vazio = 12,
        Sangue = 13,
        Astral = 14,
        Cronos = 15,
        Espirito = 16,
        Gravidade = 17
    }

    public enum PhysiologyTag
    {
        Exalador, // Libera energia elemental externa ao atacar/conjurar
        Inalador  // Absorve e sintoniza Aions da atmosfera e do terreno
    }

    public enum ElementalEffectiveness
    {
        Immune = 0,    // 0% dano (Nulo)
        Resist = 50,   // 50% dano (Meio-Dano)
        Neutral = 100, // 100% dano (Normal)
        Weak = 200,    // 200% dano (Fraqueza Crítica Tática)
        Absorb = -100  // Cura de HP (Absorção)
    }

    /// <summary>
    /// Matriz 18x18 de Tipos Elementais e Cósmicos (Substituta definitiva do Zodíaco do FFT)
    /// </summary>
    public static class ElementalMatrix
    {
        public const float WEAKNESS_MULTIPLIER = 2.0f; // 200% dano confirmado
        public const float RESIST_MULTIPLIER = 0.5f;   // 50% dano
        public const float NEUTRAL_MULTIPLIER = 1.0f;  // 100% dano
        public const float IMMUNE_MULTIPLIER = 0.0f;   // 0% dano

        private static readonly Dictionary<(ElementType, ElementType), ElementalEffectiveness> s_matrix = new();

        static ElementalMatrix()
        {
            InitializeOppositions();
        }

        private static void InitializeOppositions()
        {
            // Oposições canônicas fundamentais:
            SetEffectiveness(ElementType.Fogo, ElementType.Gelo, ElementalEffectiveness.Weak);
            SetEffectiveness(ElementType.Gelo, ElementType.Fogo, ElementalEffectiveness.Weak);

            SetEffectiveness(ElementType.Agua, ElementType.Trovao, ElementalEffectiveness.Weak);
            SetEffectiveness(ElementType.Trovao, ElementType.Agua, ElementalEffectiveness.Weak);

            SetEffectiveness(ElementType.Terra, ElementType.Vento, ElementalEffectiveness.Weak);
            SetEffectiveness(ElementType.Vento, ElementType.Terra, ElementalEffectiveness.Weak);

            SetEffectiveness(ElementType.Sagrado, ElementType.Sombra, ElementalEffectiveness.Weak);
            SetEffectiveness(ElementType.Sombra, ElementType.Sagrado, ElementalEffectiveness.Weak);

            SetEffectiveness(ElementType.Eter, ElementType.Vazio, ElementalEffectiveness.Weak);
            SetEffectiveness(ElementType.Vazio, ElementType.Eter, ElementalEffectiveness.Weak);

            SetEffectiveness(ElementType.Veneno, ElementType.Sangue, ElementalEffectiveness.Weak);
            SetEffectiveness(ElementType.Sangue, ElementType.Metal, ElementalEffectiveness.Weak);

            SetEffectiveness(ElementType.Astral, ElementType.Cronos, ElementalEffectiveness.Weak);
            SetEffectiveness(ElementType.Gravidade, ElementType.Espirito, ElementalEffectiveness.Weak);
        }

        public static void SetEffectiveness(ElementType attack, ElementType defense, ElementalEffectiveness eff)
        {
            s_matrix[(attack, defense)] = eff;
        }

        public static float GetMultiplier(ElementType attack, ElementType defense)
        {
            if (attack == ElementType.Neutro || defense == ElementType.Neutro)
                return NEUTRAL_MULTIPLIER;

            if (s_matrix.TryGetValue((attack, defense), out var eff))
            {
                return eff switch
                {
                    ElementalEffectiveness.Weak => WEAKNESS_MULTIPLIER,
                    ElementalEffectiveness.Resist => RESIST_MULTIPLIER,
                    ElementalEffectiveness.Immune => IMMUNE_MULTIPLIER,
                    ElementalEffectiveness.Absorb => -1.0f,
                    _ => NEUTRAL_MULTIPLIER
                };
            }

            return NEUTRAL_MULTIPLIER;
        }

        /// <summary>
        /// Regra Decisão P20: Arma com elemento próprio dobra o bônus se compatível com o elemento do portador.
        /// </summary>
        public static float CalculateWeaponAffinityBonus(ElementType weaponElement, ElementType characterInnateElement)
        {
            if (weaponElement == ElementType.Neutro) return 1.0f;
            return (weaponElement == characterInnateElement) ? 2.0f : 1.0f;
        }
    }
}
""")

# =========================================================================
# 3. CORE: MoraleStats.cs (Fé, Fervor, Ímpeto)
# =========================================================================
write_file("Core/Rules/MoraleStats.cs", """namespace FFT.Tactics.Core.Rules
{
    using UnityEngine;

    /// <summary>
    /// A Tríade Moral dos Personagens (Substitui completamente o Brave e Faith arcaicos do FFT).
    /// Decisão canônica P12, P85, P100.
    /// </summary>
    [System.Serializable]
    public struct MoraleStats
    {
        [Range(0, 100)] public int Fe;      // Sintonização mágica/espiritual. Amplia poder de feitiços e cura sem penalidade de dano recebido.
        [Range(0, 100)] public int Fervor;  // Convicção marcial. Escala ataques físicos, multiplicador elemental e poder de habilidades.
        [Range(0, 100)] public int Impeto;  // Coragem e determinação (ex-Brave). Ativa Reações e escala Katanas, Espadas e Punhos.

        public MoraleStats(int fe, int fervor, int impeto)
        {
            Fe = Mathf.Clamp(fe, 0, 100);
            Fervor = Mathf.Clamp(fervor, 0, 100);
            Impeto = Mathf.Clamp(impeto, 0, 100);
        }

        public static MoraleStats DefaultHero => new MoraleStats(70, 50, 40);
        public static MoraleStats DarinAlchemist => new MoraleStats(80, 40, 20); // Do Mockup Oficial
        public static MoraleStats NaomiShield => new MoraleStats(70, 50, 30);
    }
}
""")

# =========================================================================
# 4. CORE: CombatFormulas.cs (Opção A Crítico, Fórmulas Físicas/Mágicas, CT)
# =========================================================================
write_file("Core/Rules/CombatFormulas.cs", """namespace FFT.Tactics.Core.Rules
{
    using System;
    using UnityEngine;

    public enum FacingDirection
    {
        Front,
        Side,
        Back
    }

    /// <summary>
    /// Fórmulas Matemáticas Oficiais do Motor Tático.
    /// Implementa a Decisão P93: Opção A - Tática Pura (Apenas físico e armas dão crítico; magia/item não dá crítico).
    /// </summary>
    public static class CombatFormulas
    {
        private static readonly System.Random s_rng = new();

        /// <summary>
        /// Cálculo de Dano Físico (Armas Brancas, Punhos, Arcos).
        /// Sujeito a Acerto Crítico (5% a 15%).
        /// </summary>
        public static (int damage, bool isCritical) CalculatePhysicalDamage(
            int pa, int weaponPower, int fervor, int impeto, bool isHonorWeapon = false)
        {
            // Escalonamento de armas de honra (Katanas, Espadas de Cavaleiro) com Ímpeto
            float statMultiplier = isHonorWeapon ? (impeto / 100.0f * 1.5f) : 1.0f;
            float fervorBonus = 1.0f + (fervor / 200.0f); // Até +50% de bônus por Fervor
            int baseDamage = Mathf.Max(1, (int)(pa * weaponPower * statMultiplier * fervorBonus));

            // Chance de Crítico: 5% a 15% (ampliada por Fervor)
            int critChance = Mathf.Clamp(5 + (fervor / 10), 5, 15);
            bool isCritical = s_rng.Next(100) < critChance;

            if (isCritical)
            {
                baseDamage = (int)(baseDamage * 1.5f);
            }

            return (baseDamage, isCritical);
        }

        /// <summary>
        /// Cálculo de Dano Mágico (Encantamentos, Feitiços de Ofício).
        /// OPÇÃO A: 100% PREVISÍVEL (SEM CRÍTICO ALEATÓRIO).
        /// </summary>
        public static int CalculateMagicDamage(
            int ma, int spellPower, int fe, ElementType spellElem, ElementType targetElem, float liquidMitigation = 0f)
        {
            float feFactor = (fe / 100.0f);
            float baseMagic = ma * spellPower * feFactor;

            // Multiplicador da Matriz 18x18
            float elementMult = ElementalMatrix.GetMultiplier(spellElem, targetElem);

            if (elementMult < 0)
            {
                // Absorção: cura de vida
                return -(int)(baseMagic * 1.0f);
            }

            int finalDamage = (int)(baseMagic * elementMult);

            // Aplica mitigação líquida direta do Protect/Shell
            if (liquidMitigation > 0)
            {
                finalDamage = Mathf.Max(1, (int)(finalDamage - liquidMitigation));
            }

            return Mathf.Max(0, finalDamage);
        }

        /// <summary>
        /// Cálculo de Evasão Percentual baseada no Posicionamento Tático (Costas = 0%).
        /// </summary>
        public static bool CheckHitSuccess(FacingDirection facing, int classEvade, int shieldEvade, int accessoryEvade, int weaponEvade)
        {
            // Ataques pelas costas ignoram completamente a evasão!
            if (facing == FacingDirection.Back) return true;

            int totalEvade = classEvade;

            if (facing == FacingDirection.Side)
            {
                // Flanqueamento lateral ignora escudo
                totalEvade += accessoryEvade;
            }
            else // Frontal: todas as defesas ativas
            {
                totalEvade += shieldEvade + accessoryEvade + weaponEvade;
            }

            totalEvade = Mathf.Clamp(totalEvade, 0, 95);
            int roll = s_rng.Next(100);
            return roll >= totalEvade;
        }

        /// <summary>
        /// Avanço de CT (Charge Time) por clock de batalha.
        /// </summary>
        public static int AdvanceCT(int currentCT, int speed)
        {
            return currentCT + Mathf.Max(1, speed);
        }
    }
}
""")

# =========================================================================
# 5. CORE: AionEnvironmentManager.cs (Concentração de MP e Pisos Metálicos)
# =========================================================================
write_file("Core/Rules/AionEnvironmentManager.cs", """namespace FFT.Tactics.Core.Rules
{
    using UnityEngine;

    public enum SurfaceMaterialType
    {
        ChapaDeFerro,        // 0 Aions (Decisão canônica P24)
        MaquinarioMetalico,  // 0 Aions (Decisão canônica P24)
        PedraNatural,        // 5 Aions por ciclo
        RelvaFloresta,       // 10 Aions por ciclo
        AguaRasa,            // 15 Aions por ciclo
        CristalEter          // 30 Aions por ciclo
    }

    /// <summary>
    /// Gerenciador de Aions Ambientais do Cenário (Decisões P9, P10, P24).
    /// Conjuradores disputam o MP existente no mapa de combate.
    /// </summary>
    public class AionEnvironmentManager
    {
        public int TotalScenarioAions { get; private set; }
        public int CurrentScenarioAions { get; private set; }

        public AionEnvironmentManager(int startingPool = 500)
        {
            TotalScenarioAions = startingPool;
            CurrentScenarioAions = startingPool;
        }

        public static int GetSurfaceAionYield(SurfaceMaterialType material)
        {
            // Regra Canônica P24: Metal maciço e maquinário fornecem exatamente 0!
            if (material == SurfaceMaterialType.ChapaDeFerro || material == SurfaceMaterialType.MaquinarioMetalico)
            {
                return 0;
            }

            return material switch
            {
                SurfaceMaterialType.PedraNatural => 5,
                SurfaceMaterialType.RelvaFloresta => 10,
                SurfaceMaterialType.AguaRasa => 15,
                SurfaceMaterialType.CristalEter => 30,
                _ => 5
            };
        }

        public int DrainAions(int requestedAmount)
        {
            int drained = Mathf.Min(CurrentScenarioAions, requestedAmount);
            CurrentScenarioAions -= drained;
            return drained;
        }

        public void RestoreAions(int amount)
        {
            CurrentScenarioAions = Mathf.Min(TotalScenarioAions, CurrentScenarioAions + amount);
        }
    }
}
""")

# =========================================================================
# 6. CORE: CombatHistoryTracker.cs & CharacterData.cs
# =========================================================================
write_file("Core/Rules/CombatHistoryTracker.cs", """namespace FFT.Tactics.Core.Rules
{
    using System;

    /// <summary>
    /// Rastreador de Histórico Individual de Batalha (Decisão P81, P82).
    /// </summary>
    [Serializable]
    public class CombatHistoryTracker
    {
        public int KillsCount { get; set; } = 0;
        public int FallsCount { get; set; } = 0;
        public int TotalDamageDealt { get; set; } = 0;
        public int BattlesWon { get; set; } = 0;

        public void RecordKill() => KillsCount++;
        public void RecordFall() => FallsCount++;
        public void RecordDamage(int dmg) => TotalDamageDealt += dmg;
        public void RecordBattleWon() => BattlesWon++;
    }
}
""")

write_file("Core/Rules/CharacterData.cs", """namespace FFT.Tactics.Core.Rules
{
    using System;
    using System.Collections.Generic;

    public enum RaceType
    {
        Oni,
        Feral, // Ferais unificados sem subtags (P98)
        Humano,
        Medusa,
        Elfo,
        Naga
    }

    /// <summary>
    /// Modelo Canônico de Personagem Tático (Dados de Ficha AAA).
    /// </summary>
    [Serializable]
    public class CharacterData
    {
        public string Id { get; set; } = Guid.NewGuid().ToString();
        public string Name { get; set; } = "Darin";
        public RaceType Race { get; set; } = RaceType.Oni;
        public PhysiologyTag Physiology { get; set; } = PhysiologyTag.Exalador;
        public ElementType InnateElement { get; set; } = ElementType.Fogo;
        public string JobTitle { get; set; } = "Alquimista";
        public string BroochRank { get; set; } = "Ascendente";
        public string FameTitle { get; set; } = "Herói";

        // Vitais
        public int Level { get; set; } = 99;
        public int Exp { get; set; } = 99;
        public int CurrentHP { get; set; } = 731;
        public int MaxHP { get; set; } = 731;
        public int CurrentMP { get; set; } = 121;
        public int MaxMP { get; set; } = 121;
        public int CurrentCT { get; set; } = 0;
        public int KOCountdown { get; set; } = 3; // 3 turnos para morrer/cristalizar

        // A Tríade Moral
        public MoraleStats Morale { get; set; } = MoraleStats.DarinAlchemist;

        // Atributos Táticos de Combate
        public int Move { get; set; } = 4;
        public int Jump { get; set; } = 3;
        public int Speed { get; set; } = 12;
        public int PA { get; set; } = 14;
        public int MA { get; set; } = 14;

        // Evasões Percentuais
        public int ClassEvade { get; set; } = 10;
        public int ShieldEvade { get; set; } = 75;
        public int AccessoryEvade { get; set; } = 0;
        public int WeaponEvade { get; set; } = 10;

        // Poder de Arma (WP)
        public int WeaponPowerR { get; set; } = 0;
        public int WeaponPowerL { get; set; } = 21;

        // Doutrina de Treino para Heróis de História (Decisão P88)
        public string TrainingJobFocus { get; set; } = "Alquimia";
        public bool IsVisualSkinLocked { get; set; } = true;

        // Histórico
        public CombatHistoryTracker History { get; set; } = new CombatHistoryTracker();
    }
}
""")

# =========================================================================
# 7. CORE: Items & MuleInventory.cs (Decisão P84, P95)
# =========================================================================
write_file("Core/Items/ItemData.cs", """namespace FFT.Tactics.Core.Items
{
    using FFT.Tactics.Core.Rules;

    public enum ItemCategory
    {
        Arma,        // Espadas, machados, lanças E CANALIZADORES (Varinhas e Grimórios - P95)
        Escudo,      // Escudos leves e pesados
        Elmo,        // Capacetes, diademas, elmos de aço
        Armadura,    // Túnicas, couros e armaduras de placas
        Acessorio,   // Anéis, broches, botas E ORBES MÁGICOS (P95)
        Consumivel   // Frascos de poção, elixires, reagentes
    }

    [System.Serializable]
    public class ItemData
    {
        public string Id { get; set; } = "";
        public string Name { get; set; } = "Item";
        public ItemCategory Category { get; set; } = ItemCategory.Arma;
        public ElementType Element { get; set; } = ElementType.Neutro;
        public int PowerBonus { get; set; } = 0; // WP ou Defesa
        public int EvadeBonus { get; set; } = 0; // W-EV, S-EV ou A-EV
        public int Range { get; set; } = 1;
        public string CategoryIconName { get; set; } = "icon_weapon";
        public string UniqueArtTexturePath { get; set; } = "art_chaos_blade";
    }
}
""")

write_file("Core/Items/MuleInventory.cs", """namespace FFT.Tactics.Core.Items
{
    using System;
    using System.Collections.Generic;

    /// <summary>
    /// Mecânica Canônica da Mula / Mochila do Esquadrão (Decisão P84).
    /// Cada herói tem limite estrito em missão: Máx 3 armas/escudos, 2 armaduras/elmos, 2 acessórios.
    /// Total: 7 Slots de carga individual.
    /// Proibido descartar itens pelo mapa (P87).
    /// </summary>
    public class MuleInventory
    {
        public const int MAX_WEAPONS_SHIELDS = 3;
        public const int MAX_ARMORS_HELMS = 2;
        public const int MAX_ACCESSORIES = 2;
        public const int TOTAL_SLOTS_LIMIT = 7;

        private readonly List<ItemData> m_carriedItems = new();

        public IReadOnlyList<ItemData> CarriedItems => m_carriedItems;

        public bool CanAddItem(ItemData item)
        {
            if (m_carriedItems.Count >= TOTAL_SLOTS_LIMIT) return false;

            int weaponsCount = 0;
            int armorsCount = 0;
            int accessoriesCount = 0;

            foreach (var it in m_carriedItems)
            {
                if (it.Category == ItemCategory.Arma || it.Category == ItemCategory.Escudo) weaponsCount++;
                else if (it.Category == ItemCategory.Armadura || it.Category == ItemCategory.Elmo) armorsCount++;
                else if (it.Category == ItemCategory.Acessorio) accessoriesCount++;
            }

            if (item.Category == ItemCategory.Arma || item.Category == ItemCategory.Escudo)
                return weaponsCount < MAX_WEAPONS_SHIELDS;

            if (item.Category == ItemCategory.Armadura || item.Category == ItemCategory.Elmo)
                return armorsCount < MAX_ARMORS_HELMS;

            if (item.Category == ItemCategory.Acessorio)
                return accessoriesCount < MAX_ACCESSORIES;

            return true;
        }

        public bool TryAddItem(ItemData item)
        {
            if (!CanAddItem(item)) return false;
            m_carriedItems.Add(item);
            return true;
        }

        public bool RemoveItem(ItemData item)
        {
            return m_carriedItems.Remove(item);
        }
    }
}
""")

# =========================================================================
# 8. CORE: Jobs & AbilityData.cs (6 Slots Táticos, OPs)
# =========================================================================
write_file("Core/Jobs/AbilityData.cs", """namespace FFT.Tactics.Core.Jobs
{
    using FFT.Tactics.Core.Rules;

    public enum AbilitySlotType
    {
        OficioPrimario,   // Comandos de ação da classe ativa
        OficioSecundario, // Comandos de uma segunda classe aprendida
        Suporte,          // Passiva contínua (ex: Mestre de Poções, Mão Dupla)
        Reacao,           // Gatilho ativado ao levar golpe (ex: Frasco Reativo)
        Aura,             // Efeito passivo em raio de ladrilhos (Novo Slot P83)
        Movimento         // Locomoção tática (Salto +1, Teleporte)
    }

    [System.Serializable]
    public class AbilityData
    {
        public string Id { get; set; } = "";
        public string Name { get; set; } = "Habilidade";
        public AbilitySlotType SlotType { get; set; } = AbilitySlotType.OficioPrimario;
        public ElementType Element { get; set; } = ElementType.Neutro;
        public int AionCost { get; set; } = 0;
        public int OPCostToLearn { get; set; } = 250;
        public bool IsLearned { get; set; } = false;
        public string Description { get; set; } = "";
    }
}
""")

# =========================================================================
# 9. UI: SquadMenuController.cs & MenuPointerGlove.cs (Baroque AAA Layout)
# =========================================================================
write_file("UI/Menus/MenuPointerGlove.cs", """namespace FFT.Tactics.UI.Menus
{
    using UnityEngine;

    /// <summary>
    /// Luva Branca Apontadora Animada (Decisão Canônica P102).
    /// </summary>
    public class MenuPointerGlove : MonoBehaviour
    {
        private Vector3 m_targetPosition;
        private float m_bounceTimer = 0f;

        public void PointToPosition(Vector3 screenPos)
        {
            m_targetPosition = screenPos;
        }

        private void Update()
        {
            m_bounceTimer += 0.05f;
            float bounceOffset = Mathf.Sin(m_bounceTimer * 6f) * 6f;
            Vector3 posWithBounce = new Vector3(m_targetPosition.x + bounceOffset, m_targetPosition.y, m_targetPosition.z);
            transform.position = Vector3.Lerp(transform.position, posWithBounce, 0.25f);
        }
    }
}
""")

write_file("UI/Menus/SquadMenuController.cs", """namespace FFT.Tactics.UI.Menus
{
    using System.Collections.Generic;
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

    /// <summary>
    /// Controlador Oficial do Menu Barroco AAA (Mockup Darin Alquimista).
    /// Gerencia navegação L1/R1, ficha tática, pedestal celestial e submenus.
    /// </summary>
    public class SquadMenuController : MonoBehaviour
    {
        [Header("Navegacao e Aliados")]
        private List<CharacterData> m_squad = new();
        private int m_currentIndex = 0;

        [Header("Referencias de Interface")]
        public MenuPointerGlove PointerGlove;

        private void Awake()
        {
            InitializeDemoSquad();
        }

        private void InitializeDemoSquad()
        {
            // 1. Darin - Oni Alquimista (O Herói do Mockup)
            var darin = new CharacterData
            {
                Name = "Darin",
                Race = RaceType.Oni,
                JobTitle = "Alquimista",
                BroochRank = "Ascendente",
                FameTitle = "Herói",
                Level = 99,
                Exp = 99,
                CurrentHP = 731, MaxHP = 731,
                CurrentMP = 121, MaxMP = 121,
                Move = 4, Jump = 3, Speed = 12,
                WeaponPowerR = 0, WeaponPowerL = 21,
                Morale = MoraleStats.DarinAlchemist
            };
            m_squad.Add(darin);

            // 2. Naomi Valedra - Feral Escudeira
            var naomi = new CharacterData
            {
                Name = "Naomi Valedra",
                Race = RaceType.Feral,
                JobTitle = "Escudeira dos Chifres",
                BroochRank = "Escamas Amarelas",
                FameTitle = "Herói",
                Level = 18,
                Exp = 0,
                CurrentHP = 380, MaxHP = 380,
                CurrentMP = 86, MaxMP = 86,
                Move = 4, Jump = 3, Speed = 10,
                WeaponPowerR = 4, WeaponPowerL = 0,
                Morale = MoraleStats.NaomiShield
            };
            m_squad.Add(naomi);
        }

        public void NextHero()
        {
            m_currentIndex = (m_currentIndex + 1) % m_squad.Count;
            RefreshUI();
        }

        public void PreviousHero()
        {
            m_currentIndex = (m_currentIndex - 1 + m_squad.Count) % m_squad.Count;
            RefreshUI();
        }

        private void RefreshUI()
        {
            var hero = m_squad[m_currentIndex];
            Debug.Log($"[SquadMenuController] Aliado Ativo: {hero.Name} ({hero.JobTitle} - {hero.Race}) | Fé: {hero.Morale.Fe} Fervor: {hero.Morale.Fervor} Ímpeto: {hero.Morale.Impeto}");
        }

        public void SelectMenuItem(int index)
        {
            // 0 = Set, 1 = Remove, 2 = Learn, 3 = Equip
            float yPos = 375f + (index * 35f);
            if (PointerGlove != null)
            {
                PointerGlove.PointToPosition(new Vector3(740f, yPos, 0f));
            }
        }
    }
}
""")

# =========================================================================
# 10. BATTLE: TacticalVoxelMap.cs & TacticalCameraController.cs (3D Cubes)
# =========================================================================
write_file("Battle/Map3D/TacticalTile.cs", """namespace FFT.Tactics.Battle.Map3D
{
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

    /// <summary>
    /// Dados individuais de um Ladrilho / Cubo Voxel no Terreno 3D.
    /// </summary>
    public class TacticalTile
    {
        public int GridX { get; set; }
        public int GridZ { get; set; }
        public int HeightH { get; set; } // Elevação de 0h a 8h
        public SurfaceMaterialType MaterialType { get; set; } = SurfaceMaterialType.PedraNatural;
        public int MovementCost { get; set; } = 1;
        public bool IsWaterTile => MaterialType == SurfaceMaterialType.AguaRasa;
        public Vector3 WorldTopPosition => new Vector3(GridX, HeightH * 0.5f, GridZ);
    }
}
""")

write_file("Battle/Map3D/TacticalVoxelMap.cs", """namespace FFT.Tactics.Battle.Map3D
{
    using System.Collections.Generic;
    using UnityEngine;

    /// <summary>
    /// Gerador de Terreno em Cubos / Voxels 3D (Cenário FFT de Karkra).
    /// </summary>
    public class TacticalVoxelMap : MonoBehaviour
    {
        public const int GRID_SIZE_X = 12;
        public const int GRID_SIZE_Z = 12;

        private readonly TacticalTile[,] m_tiles = new TacticalTile[GRID_SIZE_X, GRID_SIZE_Z];

        public void GenerateMap()
        {
            for (int x = 0; x < GRID_SIZE_X; x++)
            {
                for (int z = 0; z < GRID_SIZE_Z; z++)
                {
                    int elevation = (x > 3 && x < 8 && z > 3 && z < 8) ? 4 : (x == 0 || z == 0 ? 0 : 2);
                    m_tiles[x, z] = new TacticalTile
                    {
                        GridX = x,
                        GridZ = z,
                        HeightH = elevation,
                        MaterialType = (elevation == 0) ? Core.Rules.SurfaceMaterialType.AguaRasa : Core.Rules.SurfaceMaterialType.PedraNatural
                    };
                }
            }
            Debug.Log("[TacticalVoxelMap] Mapa de Cubos 3D Gerado com 12x12 ladrilhos.");
        }

        public TacticalTile GetTileAt(int x, int z)
        {
            if (x >= 0 && x < GRID_SIZE_X && z >= 0 && z < GRID_SIZE_Z)
                return m_tiles[x, z];
            return null;
        }
    }
}
""")

write_file("Battle/Map3D/TacticalCameraController.cs", """namespace FFT.Tactics.Battle.Map3D
{
    using UnityEngine;

    /// <summary>
    /// Câmera Isométrica Tática 3D (Giro em 90° e Órbita 360°).
    /// </summary>
    public class TacticalCameraController : MonoBehaviour
    {
        private int m_cameraAngleIndex = 0; // 0=45°, 1=135°, 2=225°, 3=315°
        private float m_targetYaw = 45f;
        private float m_currentYaw = 45f;

        public void Rotate90(int direction)
        {
            m_cameraAngleIndex = (m_cameraAngleIndex + direction + 4) % 4;
            m_targetYaw = m_cameraAngleIndex * 90f + 45f;
        }

        private void Update()
        {
            m_currentYaw = Mathf.Lerp(m_currentYaw, m_targetYaw, 0.15f);
            transform.rotation = Quaternion.Euler(30f, m_currentYaw, 0f);
        }
    }
}
""")

# =========================================================================
# 11. BATTLE: BillboardUnit2D.cs (Sprites 2.5D com Sombras)
# =========================================================================
write_file("Battle/Units/BillboardUnit2D.cs", """namespace FFT.Tactics.Battle.Units
{
    using UnityEngine;

    /// <summary>
    /// Personagem 2.5D em Billboard sobre os Cubos 3D (Decisão Canônica).
    /// Sempre alinhado à perspectiva da câmera com sombra planar projetada no piso.
    /// </summary>
    public class BillboardUnit2D : MonoBehaviour
    {
        public Transform ShadowProjector;

        private void LateUpdate()
        {
            // Sempre encara o ângulo da câmera preservando a ilusão 2.5D do FFT
            // transform.forward = Camera.main.transform.forward;
        }

        public void SetElevation(float heightY)
        {
            transform.position = new Vector3(transform.position.x, heightY, transform.position.z);
        }
    }
}
""")

print("Todos os scripts C# gerados com sucesso no projeto Unity.")
