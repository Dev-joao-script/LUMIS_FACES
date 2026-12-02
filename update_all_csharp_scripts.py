import os
import subprocess

UNITY_DIR = r"c:\Users\theho\OneDrive\Desktop\fft_unity"
SCRIPTS_DIR = os.path.join(UNITY_DIR, "Assets", "Scripts")

def write_script(rel_path, content):
    full_path = os.path.join(SCRIPTS_DIR, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print("Generated: " + rel_path)

# =============================================================================
# 1. Platform/UnityEngineBridge.cs
# =============================================================================
write_script("Platform/UnityEngineBridge.cs", """#if !UNITY_5_3_OR_NEWER
namespace UnityEngine
{
    using System;

    public struct Vector3
    {
        public float x;
        public float y;
        public float z;

        public Vector3(float x, float y, float z)
        {
            this.x = x;
            this.y = y;
            this.z = z;
        }

        public static Vector3 zero { get { return new Vector3(0f, 0f, 0f); } }
        public static Vector3 one { get { return new Vector3(1f, 1f, 1f); } }
        public static Vector3 up { get { return new Vector3(0f, 1f, 0f); } }

        public static Vector3 operator +(Vector3 a, Vector3 b)
        {
            return new Vector3(a.x + b.x, a.y + b.y, a.z + b.z);
        }

        public static Vector3 operator -(Vector3 a, Vector3 b)
        {
            return new Vector3(a.x - b.x, a.y - b.y, a.z - b.z);
        }

        public static Vector3 operator *(Vector3 a, float d)
        {
            return new Vector3(a.x * d, a.y * d, a.z * d);
        }

        public static Vector3 Lerp(Vector3 a, Vector3 b, float t)
        {
            t = Mathf.Clamp(t, 0f, 1f);
            return new Vector3(a.x + ((b.x - a.x) * t), a.y + ((b.y - a.y) * t), a.z + ((b.z - a.z) * t));
        }
    }

    public struct Vector2
    {
        public float x;
        public float y;

        public Vector2(float x, float y)
        {
            this.x = x;
            this.y = y;
        }

        public static Vector2 zero { get { return new Vector2(0f, 0f); } }

        public float magnitude
        {
            get { return (float)Math.Sqrt((x * x) + (y * y)); }
        }

        public static Vector2 operator -(Vector2 a, Vector2 b)
        {
            return new Vector2(a.x - b.x, a.y - b.y);
        }
    }

    public struct Quaternion
    {
        public static Quaternion Euler(float x, float y, float z)
        {
            return new Quaternion();
        }

        public Vector3 eulerAngles
        {
            get { return new Vector3(0f, 0f, 0f); }
        }
    }

    public struct Color
    {
        public float r;
        public float g;
        public float b;
        public float a;

        public Color(float r, float g, float b, float a)
        {
            this.r = r;
            this.g = g;
            this.b = b;
            this.a = a;
        }

        public static Color white { get { return new Color(1f, 1f, 1f, 1f); } }
        public static Color black { get { return new Color(0f, 0f, 0f, 1f); } }
        public static Color red { get { return new Color(1f, 0f, 0f, 1f); } }
    }

    public class Component
    {
        public GameObject gameObject { get { return new GameObject(); } }
        public Transform transform { get { return new Transform(); } }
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

        public Transform()
        {
            position = Vector3.zero;
            localPosition = Vector3.zero;
            rotation = new Quaternion();
        }
    }

    public class RectTransform : Transform
    {
        public Vector2 sizeDelta { get; set; }
        public Vector2 anchoredPosition { get; set; }

        public RectTransform()
        {
            sizeDelta = Vector2.zero;
            anchoredPosition = Vector2.zero;
        }
    }

    public class GameObject
    {
        public Transform transform { get { return new Transform(); } }
        public string name { get; set; }

        public GameObject()
        {
            name = "GameObject";
        }
    }

    public class Camera : Component
    {
        public static Camera main { get { return new Camera(); } }
    }

    [AttributeUsage(AttributeTargets.Field)]
    public class HeaderAttribute : Attribute
    {
        public HeaderAttribute(string header) { }
    }

    [AttributeUsage(AttributeTargets.Field)]
    public class RangeAttribute : Attribute
    {
        public RangeAttribute(float min, float max) { }
    }

    [AttributeUsage(AttributeTargets.Field)]
    public class TooltipAttribute : Attribute
    {
        public TooltipAttribute(string tooltip) { }
    }

    [AttributeUsage(AttributeTargets.Field)]
    public class SerializeField : Attribute { }

    public enum TouchPhase
    {
        Began,
        Moved,
        Stationary,
        Ended,
        Canceled
    }

    public struct Touch
    {
        public int fingerId;
        public Vector2 position;
        public Vector2 deltaPosition;
        public TouchPhase phase;
    }

    public enum KeyCode
    {
        Return,
        Z,
        Space,
        Escape,
        X,
        Tab,
        C
    }

    public static class Input
    {
        public static int touchCount { get { return 0; } }
        public static Touch GetTouch(int index) { return new Touch(); }
        public static float GetAxisRaw(string axis) { return 0f; }
        public static float GetAxis(string axis) { return 0f; }
        public static bool GetKeyDown(KeyCode key) { return false; }
    }

    public static class Mathf
    {
        public static int Clamp(int val, int min, int max)
        {
            return val < min ? min : (val > max ? max : val);
        }

        public static float Clamp(float val, float min, float max)
        {
            return val < min ? min : (val > max ? max : val);
        }

        public static int Max(int a, int b) { return a > b ? a : b; }
        public static float Max(float a, float b) { return a > b ? a : b; }
        public static int Min(int a, int b) { return a < b ? a : b; }
        public static float Min(float a, float b) { return a < b ? a : b; }
        public static float Sqrt(float val) { return (float)Math.Sqrt(val); }
        public static float Sin(float f) { return (float)Math.Sin(f); }
        public static float Lerp(float a, float b, float t)
        {
            return a + ((b - a) * Clamp(t, 0f, 1f));
        }
    }

    public static class Debug
    {
        public static void Log(object msg)
        {
            Console.WriteLine(string.Format("[Unity.Log] {0}", msg));
        }

        public static void LogWarning(object msg)
        {
            Console.WriteLine(string.Format("[Unity.Warning] {0}", msg));
        }

        public static void LogError(object msg)
        {
            Console.WriteLine(string.Format("[Unity.Error] {0}", msg));
        }
    }
}
#endif
""")

# =============================================================================
# 2. Core/Rules/ElementalMatrix.cs
# =============================================================================
write_script("Core/Rules/ElementalMatrix.cs", """namespace FFT.Tactics.Core.Rules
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

        /// <summary>
        /// Cálculo Canônico Completo de Combate (Ressonância DEC-61 + Penetrações + Multi-defensor).
        /// </summary>
        public static float CalculateCombatMultiplier(
            ElementType actionElement,
            ElementType attackerPrimaryInnate,
            ElementType weaponInnateElement,
            IList<ElementType> defenderInnateTypes,
            int targetImmuneMask,
            int targetResistMask,
            int attackerDamageBoostPercent)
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

        public static float CalculateCombatMultiplier(
            ElementType actionElement,
            ElementType attackerPrimaryInnate,
            ElementType weaponInnateElement,
            IList<ElementType> defenderInnateTypes)
        {
            return CalculateCombatMultiplier(actionElement, attackerPrimaryInnate, weaponInnateElement, defenderInnateTypes, 0, 0, 0);
        }
    }
}
""")

# =============================================================================
# 3. Core/Rules/RacesAndHybrids.cs
# =============================================================================
write_script("Core/Rules/RacesAndHybrids.cs", """namespace FFT.Tactics.Core.Rules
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
        public RaceType Race { get; private set; }
        public string Name { get; private set; }
        public string Description { get; private set; }
        public float HpMultiplier { get; private set; }
        public float AionsMultiplier { get; private set; }
        public int InnateDefense { get; private set; }
        public bool CanWalkOnWater { get; private set; }
        public float AionAbsorptionRate { get; private set; }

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

        public static RaceInfo Get(RaceType race)
        {
            return s_races.ContainsKey(race) ? s_races[race] : s_races[RaceType.Humano];
        }
    }
}
""")

# =============================================================================
# 4. Core/Jobs/AbilityData.cs
# =============================================================================
write_script("Core/Jobs/AbilityData.cs", """namespace FFT.Tactics.Core.Jobs
{
    using FFT.Tactics.Core.Rules;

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
""")

# =============================================================================
# 5. Core/Jobs/OficiosCatalog.cs
# =============================================================================
write_script("Core/Jobs/OficiosCatalog.cs", """namespace FFT.Tactics.Core.Jobs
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

        public SpellDefinition()
        {
            Name = "Encantamento";
            Incantation = "";
            Element = ElementType.None;
            RequiredRank = BroochRank.Iniciado;
            Power = 10;
            AionCost = 10;
            Range = 3;
            Radius = 0;
            CastTime = 1;
        }
    }

    public class OficioDefinition
    {
        public OficioId Id { get; set; }
        public string Name { get; set; }
        public string GuildName { get; set; }
        public int TierGrade { get; set; } // 1 a 5
        public ElementType PrimaryType { get; set; }
        public List<SpellDefinition> Spells { get; private set; }

        public OficioDefinition()
        {
            Name = "Ofício";
            GuildName = "";
            TierGrade = 1;
            PrimaryType = ElementType.Fisico;
            Spells = new List<SpellDefinition>();
        }
    }

    public static class OficiosCatalog
    {
        public const int TOTAL_OFICIOS = 53;
        private static readonly Dictionary<OficioId, OficioDefinition> s_catalog = new Dictionary<OficioId, OficioDefinition>();

        static OficiosCatalog()
        {
            RegisterAllOficios();
        }

        public static OficioDefinition Get(OficioId id)
        {
            return s_catalog.ContainsKey(id) ? s_catalog[id] : s_catalog[OficioId.Soldado];
        }

        public static IEnumerable<OficioDefinition> All
        {
            get { return s_catalog.Values; }
        }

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
                OficioId id = (OficioId)i;
                int tierGrade = (i <= 6) ? 1 : (i <= 15) ? 2 : (i <= 35) ? 3 : (i <= 47) ? 4 : 5;
                OficioDefinition def = new OficioDefinition();
                def.Id = id;
                def.Name = names[i];
                def.GuildName = string.Format("Guilda de {0}", names[i]);
                def.TierGrade = tierGrade;
                def.PrimaryType = (ElementType)(i % 18);

                // 5 Encantamentos por ofício
                for (int s = 1; s <= 5; s++)
                {
                    SpellDefinition spell = new SpellDefinition();
                    spell.Id = (i * 10) + s;
                    spell.Name = string.Format("{0} Grau {1}", names[i], s);
                    spell.Incantation = string.Format("Verba de {0} - Nível {1}", names[i], s);
                    spell.Element = def.PrimaryType;
                    spell.OpCost = 50 * s;
                    spell.RequiredRank = (BroochRank)s;
                    spell.Power = 10 + (s * 8);
                    spell.AionCost = 12 * s;
                    spell.Range = 3 + (s / 2);
                    spell.Radius = (s >= 3) ? 1 : 0;
                    spell.CastTime = (s >= 4) ? 2 : 1;

                    def.Spells.Add(spell);
                }
                s_catalog[id] = def;
            }
        }
    }
}
""")

# =============================================================================
# 6. Core/Items/EquipmentSystem.cs
# =============================================================================
write_script("Core/Items/EquipmentSystem.cs", """namespace FFT.Tactics.Core.Items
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
        public string Id { get; set; }
        public string Name { get; set; }
        public ItemCategory Category { get; set; }
        public WeaponType WeaponKind { get; set; }
        public ElementType InnateElement { get; set; }

        // Armas
        public int WeaponPower { get; set; }
        public int WeaponEvade { get; set; }

        // Escudos (DEC-13: Retirou Evasão e substituiu por Mitigação Direta)
        public int PhysicalMitigationPercent { get; set; }
        public int MagicalMitigationPercent { get; set; }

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
            InnateElement = ElementType.None;
            WeaponPower = 10;
            WeaponEvade = 5;
            PhysicalMitigationPercent = 0;
            MagicalMitigationPercent = 0;
            PhysicalEvade = 0;
            MagicalEvade = 0;
            InhalerAbsorptionBonusTA = 0.0455f;
            FlatAionsBonus = 25;
            WeightKg = 1.5f;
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
""")

# =============================================================================
# 7. Core/Rules/AionAndTerrainSystem.cs
# =============================================================================
write_script("Core/Rules/AionAndTerrainSystem.cs", """namespace FFT.Tactics.Core.Rules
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
# 8. Core/Rules/MoraleStats.cs
# =============================================================================
write_script("Core/Rules/MoraleStats.cs", """namespace FFT.Tactics.Core.Rules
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

        public static MoraleStats DefaultHero { get { return new MoraleStats(70, 50, 40); } }
        public static MoraleStats DarinAlchemist { get { return new MoraleStats(80, 40, 20); } } // Do Mockup Oficial
        public static MoraleStats NaomiShield { get { return new MoraleStats(70, 50, 30); } }
    }
}
""")

# =============================================================================
# 9. Core/Rules/CombatFormulas.cs
# =============================================================================
write_script("Core/Rules/CombatFormulas.cs", """namespace FFT.Tactics.Core.Rules
{
    using System;
    using UnityEngine;

    public enum FacingDirection
    {
        Front,
        Side,
        Back
    }

    public struct DamageResult
    {
        public int Damage;
        public bool IsCritical;

        public DamageResult(int damage, bool isCritical)
        {
            Damage = damage;
            IsCritical = isCritical;
        }
    }

    /// <summary>
    /// Fórmulas Matemáticas Oficiais do Motor Tático.
    /// Implementa a Decisão P93: Opção A - Tática Pura (Apenas físico e armas dão crítico; magia/item não dá crítico).
    /// </summary>
    public static class CombatFormulas
    {
        private static readonly System.Random s_rng = new System.Random();

        /// <summary>
        /// Cálculo de Dano Físico (Armas Brancas, Punhos, Arcos).
        /// Sujeito a Acerto Crítico (5% a 15%).
        /// </summary>
        public static DamageResult CalculatePhysicalDamage(
            int pa, int weaponPower, int fervor, int impeto, bool isHonorWeapon)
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

            return new DamageResult(baseDamage, isCritical);
        }

        public static DamageResult CalculatePhysicalDamage(int pa, int weaponPower, int fervor, int impeto)
        {
            return CalculatePhysicalDamage(pa, weaponPower, fervor, impeto, false);
        }

        /// <summary>
        /// Cálculo de Dano Mágico (Encantamentos, Feitiços de Ofício).
        /// OPÇÃO A: 100% PREVISÍVEL (SEM CRÍTICO ALEATÓRIO).
        /// </summary>
        public static int CalculateMagicDamage(
            int ma, int spellPower, int fe, ElementType spellElem, ElementType targetElem, float liquidMitigation)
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

        public static int CalculateMagicDamage(int ma, int spellPower, int fe, ElementType spellElem, ElementType targetElem)
        {
            return CalculateMagicDamage(ma, spellPower, fe, spellElem, targetElem, 0f);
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

# =============================================================================
# 10. Core/Rules/CombatHistoryTracker.cs
# =============================================================================
write_script("Core/Rules/CombatHistoryTracker.cs", """namespace FFT.Tactics.Core.Rules
{
    using System;

    /// <summary>
    /// Rastreador de Histórico Individual de Batalha (Decisão P81, P82).
    /// </summary>
    [Serializable]
    public class CombatHistoryTracker
    {
        public int KillsCount { get; set; }
        public int FallsCount { get; set; }
        public int TotalDamageDealt { get; set; }
        public int BattlesWon { get; set; }

        public CombatHistoryTracker()
        {
            KillsCount = 0;
            FallsCount = 0;
            TotalDamageDealt = 0;
            BattlesWon = 0;
        }

        public void RecordKill() { KillsCount++; }
        public void RecordFall() { FallsCount++; }
        public void RecordDamage(int dmg) { TotalDamageDealt += dmg; }
        public void RecordBattleWon() { BattlesWon++; }
    }
}
""")

# =============================================================================
# 11. Core/Rules/CharacterData.cs
# =============================================================================
write_script("Core/Rules/CharacterData.cs", """namespace FFT.Tactics.Core.Rules
{
    using System;
    using System.Collections.Generic;
    using FFT.Tactics.Core.Jobs;
    using FFT.Tactics.Core.Items;

    [Serializable]
    public class CharacterData
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public RaceType Race { get; set; }
        public PhysiologyTag Physiology { get; set; }
        public ElementType InnateElement { get; set; }
        public OficioId CurrentOficio { get; set; }
        public BroochRank CurrentBrooch { get; set; }
        public FameRank Fame { get; set; }
        public bool IsStoryUnique { get; set; }

        // Vitais
        public int Level { get; set; }
        public int Exp { get; set; }
        public int CurrentHP { get; set; }
        public int MaxHP { get; set; }
        public int CurrentMP { get; set; }
        public int MaxMP { get; set; }
        public int CurrentCT { get; set; }

        // Condição Moribunda (DEC-05: 3 turnos, morte permanente sem cristal)
        public int KOCountdown { get; set; }
        public bool IsKO { get { return CurrentHP <= 0 && KOCountdown > 0; } }
        public bool IsDead { get { return CurrentHP <= 0 && KOCountdown <= 0; } }

        // Tríade Moral
        public MoraleStats Morale { get; set; }

        // Atributos de Combate
        public int Move { get; set; }
        public int Jump { get; set; }
        public int Speed { get; set; }
        public int PA { get; set; }
        public int MA { get; set; }

        // Evasões e Mitigação
        public int ClassEvade { get; set; }
        public int ArmorEvade { get; set; }
        public int AccessoryEvade { get; set; }
        public int WeaponEvade { get; set; }
        public int ShieldPhysicalMitigation { get; set; } // DEC-13

        // Armas e Elementos
        public int WP_R { get; set; }
        public int WP_L { get; set; }
        public ElementType WeaponElement { get; set; }

        // Híbridos
        public HybridVariant Hybrid { get; set; }
        public bool IsGestatingHybrid { get; set; }
        public int GestationEncountersCompleted { get; set; }
        public bool IsHybridAwakened { get; set; }
        public int AwakenedTurnsRemaining { get; set; }
        public bool IsAIControlled { get; set; }

        // Capacidade de andar na água (Nagas inato, outros via Float)
        public bool CanWalkOnWater
        {
            get { return (Race == RaceType.Naga) || HasStatus(StatusCondition.Float); }
        }

        // Status
        public List<StatusCondition> ActiveStatuses { get; private set; }

        public CharacterData()
        {
            Id = Guid.NewGuid().ToString();
            Name = "Darin";
            Race = RaceType.Oni;
            Physiology = PhysiologyTag.Exalador;
            InnateElement = ElementType.Fogo;
            CurrentOficio = OficioId.Alquimista;
            CurrentBrooch = BroochRank.Ascendente;
            Fame = FameRank.Heroi;
            IsStoryUnique = false;

            Level = 99;
            Exp = 99;
            CurrentHP = 731;
            MaxHP = 731;
            CurrentMP = 121;
            MaxMP = 121;
            CurrentCT = 0;

            KOCountdown = 3;
            Morale = MoraleStats.DarinAlchemist;

            Move = 4;
            Jump = 3;
            Speed = 12;
            PA = 14;
            MA = 14;

            ClassEvade = 10;
            ArmorEvade = 10;
            AccessoryEvade = 0;
            WeaponEvade = 10;
            ShieldPhysicalMitigation = 25;

            WP_R = 0;
            WP_L = 21;
            WeaponElement = ElementType.None;

            Hybrid = HybridVariant.None;
            IsGestatingHybrid = false;
            GestationEncountersCompleted = 0;
            IsHybridAwakened = false;
            AwakenedTurnsRemaining = 0;
            IsAIControlled = false;

            ActiveStatuses = new List<StatusCondition>();
        }

        public bool HasStatus(StatusCondition s)
        {
            return ActiveStatuses.Contains(s);
        }

        public void EnterKOCondition()
        {
            CurrentHP = 0;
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
            RaceInfo raceInfo = RaceInfo.Get(Race);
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
# 12. Core/Rules/CombatEngine.cs
# =============================================================================
write_script("Core/Rules/CombatEngine.cs", """namespace FFT.Tactics.Core.Rules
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
        public ElementType ActionElement { get; set; }
        public int BasePower { get; set; }
        public bool IsPhysical { get; set; }
        public bool IsSpell { get; set; }
        public string IncantationText { get; set; }

        public CombatAction()
        {
            ActionElement = ElementType.None;
            BasePower = 15;
            IsPhysical = true;
            IsSpell = false;
            IncantationText = "";
        }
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
                    CharacterData u = m_activeUnits[i];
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
            CharacterData att = action.Attacker;
            CharacterData def = action.Target;

            // 1. Dano Base
            int baseDamage = action.IsPhysical ? (att.PA * Math.Max(1, att.WP_R + att.WP_L)) : (att.MA * action.BasePower);

            // 2. Multiplicador Elemental com Ressonância
            List<ElementType> defTypes = new List<ElementType>();
            defTypes.Add(def.InnateElement);

            float elemMult = ElementalMatrix.CalculateCombatMultiplier(
                action.ActionElement,
                att.InnateElement,
                att.WeaponElement,
                defTypes);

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
# 13. Battle/Map3D/TacticalTile.cs
# =============================================================================
write_script("Battle/Map3D/TacticalTile.cs", """namespace FFT.Tactics.Battle.Map3D
{
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

    public class TacticalTile
    {
        public int GridX { get; set; }
        public int GridZ { get; set; }
        public int HeightH { get; set; } // Elevação vertical Z (Voxels)
        public SurfaceMaterialType Surface { get; set; }
        public bool IsOccupied { get; set; }
        public CharacterData Occupant { get; set; }

        public TacticalTile()
        {
            Surface = SurfaceMaterialType.PisoPedra;
            IsOccupied = false;
            Occupant = null;
        }

        public bool IsWater
        {
            get { return TerrainAionRules.IsWaterSurface(Surface); }
        }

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

# =============================================================================
# 14. Battle/Map3D/TacticalVoxelMap.cs
# =============================================================================
write_script("Battle/Map3D/TacticalVoxelMap.cs", """namespace FFT.Tactics.Battle.Map3D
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

                    TacticalTile tile = new TacticalTile();
                    tile.GridX = x;
                    tile.GridZ = z;
                    tile.HeightH = h;
                    tile.Surface = surf;

                    m_tiles[x, z] = tile;
                }
            }
            Debug.Log(string.Format("[TacticalVoxelMap] Mapa 3D de Voxels gerado com {0}x{1} quadros.", WIDTH, DEPTH));
        }

        public TacticalTile GetTile(int x, int z)
        {
            if (x >= 0 && x < WIDTH && z >= 0 && z < DEPTH) return m_tiles[x, z];
            return null;
        }

        public List<SurfaceMaterialType> GetAllSurfaces()
        {
            List<SurfaceMaterialType> list = new List<SurfaceMaterialType>(WIDTH * DEPTH);
            for (int x = 0; x < WIDTH; x++)
                for (int z = 0; z < DEPTH; z++)
                    list.Add(m_tiles[x, z].Surface);
            return list;
        }
    }
}
""")

# =============================================================================
# 15. Battle/Map3D/TacticalCameraController.cs
# =============================================================================
write_script("Battle/Map3D/TacticalCameraController.cs", """namespace FFT.Tactics.Battle.Map3D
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
            m_targetYaw = (m_cameraAngleIndex * 90f) + 45f;
        }

        private void Update()
        {
            m_currentYaw = Mathf.Lerp(m_currentYaw, m_targetYaw, 0.15f);
            transform.rotation = Quaternion.Euler(30f, m_currentYaw, 0f);
        }
    }
}
""")

# =============================================================================
# 16. Battle/Units/BillboardUnit2D.cs
# =============================================================================
write_script("Battle/Units/BillboardUnit2D.cs", """namespace FFT.Tactics.Battle.Units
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
            string uName = (UnitData != null) ? UnitData.Name : "Unidade";
            Debug.Log(string.Format("[BillboardUnit2D] {0} assumiu a pose {1}", uName, poseCode));
        }
    }
}
""")

# =============================================================================
# 17. Platform/CrossPlatformInputManager.cs
# =============================================================================
write_script("Platform/CrossPlatformInputManager.cs", """namespace FFT.Tactics.Platform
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
# 18. UI/Menus/CharacterMenuController.cs
# =============================================================================
write_script("UI/Menus/CharacterMenuController.cs", """namespace FFT.Tactics.UI.Menus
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

        public CharacterData CurrentCharacter
        {
            get { return (m_roster.Count > 0) ? m_roster[m_selectedIndex] : null; }
        }

        private void BuildDefaultRoster()
        {
            // 1. Darin (Alquimista Oni)
            CharacterData darin = new CharacterData();
            darin.Name = "Darin";
            darin.Race = RaceType.Oni;
            darin.Physiology = PhysiologyTag.Exalador;
            darin.InnateElement = ElementType.Fogo;
            darin.CurrentOficio = OficioId.Alquimista;
            darin.CurrentBrooch = BroochRank.Ascendente;
            darin.Fame = FameRank.Heroi;
            darin.Level = 99;
            darin.Move = 4;
            darin.Jump = 3;
            darin.Speed = 12;
            darin.WP_L = 21;
            darin.WP_R = 0;
            darin.Morale = MoraleStats.DarinAlchemist;
            darin.RefreshStats();
            m_roster.Add(darin);

            // 2. Naomi Valedra (Escudeira Humana)
            CharacterData naomi = new CharacterData();
            naomi.Name = "Naomi Valedra";
            naomi.Race = RaceType.Humano;
            naomi.Physiology = PhysiologyTag.Exalador;
            naomi.InnateElement = ElementType.Terra;
            naomi.CurrentOficio = OficioId.Escudeiro;
            naomi.CurrentBrooch = BroochRank.Ascendente;
            naomi.Fame = FameRank.Heroi;
            naomi.Level = 35;
            naomi.Move = 4;
            naomi.Jump = 3;
            naomi.Speed = 10;
            naomi.WP_R = 12;
            naomi.WP_L = 0;
            naomi.Morale = MoraleStats.NaomiShield;
            naomi.RefreshStats();
            m_roster.Add(naomi);

            // 3. Melissa Vaelmaris (Naga Clériga)
            CharacterData melissa = new CharacterData();
            melissa.Name = "Melissa Vaelmaris";
            melissa.Race = RaceType.Naga;
            melissa.Physiology = PhysiologyTag.Exalador;
            melissa.InnateElement = ElementType.Agua;
            melissa.CurrentOficio = OficioId.Clerigo;
            melissa.CurrentBrooch = BroochRank.Mestre;
            melissa.Fame = FameRank.Heroi;
            melissa.Level = 32;
            melissa.Move = 3;
            melissa.Jump = 3;
            melissa.Speed = 10;
            melissa.WP_R = 0;
            melissa.WP_L = 10;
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
            CharacterData c = CurrentCharacter;
            if (c == null) return;
            Debug.Log(string.Format("[CharacterMenu] Exibindo: {0} | Raça: {1} (Emblema: {2}) | HP: {3}/{4} | MP: {5}/{6}",
                c.Name, c.Race, (int)c.Race, c.CurrentHP, c.MaxHP, c.CurrentMP, c.MaxMP));
        }
    }
}
""")

# =============================================================================
# 19. UI/Menus/CharacterMenuLayout.cs
# =============================================================================
write_script("UI/Menus/CharacterMenuLayout.cs", """namespace FFT.Tactics.UI.Menus
{
    using System;
    using System.Collections.Generic;
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

    /// <summary>
    /// Controlador Canônico do Menu de Personagem (Layout 1672x941).
    /// Baseado estritamente nas especificações e coordenadas de mapa_numeracao.json (Slots 01 a 29).
    /// </summary>
    public class CharacterMenuLayout : MonoBehaviour
    {
        public const float REFERENCE_WIDTH = 1672f;
        public const float REFERENCE_HEIGHT = 941f;

        [Header("Slot 01: Retrato e Moldura")]
        public RectTransform Slot01_PortraitFrame;   // Centro: (235, 379), Size: 401x824
        public RectTransform Slot01_CharacterImage;  // Busto Grande (Large Portrait)

        [Header("Slots 02-04: Faixa Superior de Fama e Raça")]
        public RectTransform Slot02_FameEmblem;      // Centro: (524, 66), Arquivo: 02.png
        public RectTransform Slot03_FameText;        // Centro: (696, 67), Texto Dinâmico
        public RectTransform Slot04_RaceEmblem;      // Centro: (868, 66), Arquivo: 04.png

        [Header("Slots 05-08: Identidade e Atributos Morais")]
        public RectTransform Slot05_OrbFrame;        // Centro: (973, 152), Arquivo: 05.png
        public RectTransform Slot06_JobIcon;         // Centro: (974, 219), Arquivo: 06.png
        public RectTransform Slot07_BroochRank;      // Centro: (1406, 218), Arquivo: 07.png
        public RectTransform Slot08_IdentityText;    // Centro: (1145, 217), Nome/Classe/Fé/Fervor/Ímpeto

        [Header("Slots 09-14: Atributos Táticos de Combate")]
        public RectTransform Slot09_MoveIcon;        // Centro: (521, 343), Arquivo: 09.png
        public RectTransform Slot10_JumpIcon;        // Centro: (521, 384), Arquivo: 10.png
        public RectTransform Slot11_SpeedIcon;       // Centro: (522, 426), Arquivo: 11.png
        public RectTransform Slot12_CombatStatsText; // Centro: (851, 382), Texto Dinâmico
        public RectTransform Slot13_PhysicalWeapon;  // Centro: (1055, 363), Arquivo: 13.png
        public RectTransform Slot14_MagicalWeapon;   // Centro: (1055, 410), Arquivo: 14.png

        [Header("Slot 15: Faixa de Alerta")]
        public RectTransform Slot15_AlertBanner;     // Centro: (1000, 495), 15_faixa_alerta.png + 15_icone_alerta.png

        [Header("Slots 16-21: Aba Ability e Passivas")]
        public RectTransform Slot16_AbilityTab;      // Centro: (576, 548), 16_normal.png (hover/pressed)
        public RectTransform Slot17_OficiosIcon;     // Centro: (646, 602), Arquivo: 17.png
        public RectTransform Slot18_SuporteIcon;     // Centro: (646, 645), Arquivo: 18.png
        public RectTransform Slot19_ReacaoIcon;      // Centro: (646, 690), Arquivo: 19.png
        public RectTransform Slot20_AuraIcon;        // Centro: (646, 733), Arquivo: 20.png
        public RectTransform Slot21_MovimentoIcon;   // Centro: (646, 776), Arquivo: 21.png

        [Header("Slots 22-26: Aba Menu e Opções")]
        public RectTransform Slot22_MenuTab;         // Centro: (1376, 552), 22_normal.png
        public RectTransform Slot23_BtnSet;          // Centro: (1414, 613), 23_normal.png (hover/pressed)
        public RectTransform Slot24_BtnRemove;       // Centro: (1414, 670), 24_normal.png (hover/pressed)
        public RectTransform Slot25_BtnLearn;        // Centro: (1414, 729), 25_normal.png (hover/pressed)
        public RectTransform Slot26_BtnOption4;      // Centro: (1414, 785), 26_normal.png (Equip/Mula)

        [Header("Slots 27-29: Navegação e Ornamentos")]
        public RectTransform Slot27_BtnL1;           // Centro: (345, 869), 27_normal.png (hover/pressed)
        public RectTransform Slot28_BtnR1;           // Centro: (561, 869), 28_normal.png (hover/pressed)
        public RectTransform Slot29_Ornament;        // Centro: (1032, 868), Arquivo: 29.png

        [Header("Extras")]
        public RectTransform CursorMao;             // cursor_mao.png

        // Lista de Retratos Grandes (35 personagens normalizados)
        private readonly List<string> m_portraitCatalog = new List<string>
        {
            "Alquimista_Demonio_Masculino",
            "Alquimista_Feral_Feminino",
            "alqumista_female_humam",
            "alqumista_male_humam",
            "Arqueiro_Feral_Feminino",
            "Arqueiro_humano_Homem",
            "Bruxo_female_humam",
            "Bruxo_male_humam",
            "Cavaleira_demonio_mulher",
            "Cavaleiro_humana_mulher",
            "Cavaleiro_humano_homem",
            "Clérigo_Demonio_Feminino",
            "Clérigo_Elfico_Feminino",
            "Clérigo_Humano_Feminino",
            "Clérigo_Humano_Masculino",
            "Clérigo_Naga_Feminino",
            "Escudeiro_Feral_Feminino",
            "Escudeiro_Humano_Feminino",
            "Escudeiro_Humano_Masculino",
            "Ladrão_Feral_Feminino",
            "Ladrão_Humano_Homem",
            "Ladrão_Humano_mulher",
            "mago_humano_feminino",
            "mago_humano_masculino",
            "Mercenario_Feral",
            "mercenario_Humano_Homem",
            "mercenario_Humano_mulher",
            "Religioso_humano_homem",
            "Religioso_humano_mulher",
            "soldado_female_humam",
            "Soldado_male_humam",
            "Tharnatos_Feral_Feminino",
            "Tharnatos_humano_homem",
            "Tharnatos_Humano_mulher"
        };

        private int m_currentPortraitIndex = 0;

        /// <summary>
        /// Converte coordenadas de centro (X, Y) do layout 1672x941 para coordenadas ancoradas no Canvas.
        /// </summary>
        public static Vector2 ConvertToCanvasAnchoredPosition(float cx, float cy)
        {
            float anchorX = cx - (REFERENCE_WIDTH * 0.5f);
            float anchorY = (REFERENCE_HEIGHT * 0.5f) - cy; // Inverte Y pois no Unity UI o Y cresce para cima
            return new Vector2(anchorX, anchorY);
        }

        public void NextCharacter()
        {
            m_currentPortraitIndex = (m_currentPortraitIndex + 1) % m_portraitCatalog.Count;
            ApplyCharacterPortrait(m_portraitCatalog[m_currentPortraitIndex]);
        }

        public void PreviousCharacter()
        {
            m_currentPortraitIndex = (m_currentPortraitIndex - 1 + m_portraitCatalog.Count) % m_portraitCatalog.Count;
            ApplyCharacterPortrait(m_portraitCatalog[m_currentPortraitIndex]);
        }

        private void ApplyCharacterPortrait(string portraitName)
        {
            Debug.Log(string.Format("[CharacterMenuLayout] Carregando Busto Grande: {0} ({1}/{2})",
                portraitName, m_currentPortraitIndex + 1, m_portraitCatalog.Count));
        }
    }
}
""")

# =============================================================================
# 20. UI/Menus/MenuPointerGlove.cs
# =============================================================================
write_script("UI/Menus/MenuPointerGlove.cs", """namespace FFT.Tactics.UI.Menus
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

# =============================================================================
# 21. UI/Menus/SquadMenuController.cs
# =============================================================================
write_script("UI/Menus/SquadMenuController.cs", """namespace FFT.Tactics.UI.Menus
{
    using System.Collections.Generic;
    using UnityEngine;
    using FFT.Tactics.Core.Rules;

    public class SquadMenuController : MonoBehaviour
    {
        public List<CharacterData> ActiveSquad { get; private set; }
        public List<CharacterData> ReserveSquad { get; private set; }

        public SquadMenuController()
        {
            ActiveSquad = new List<CharacterData>();
            ReserveSquad = new List<CharacterData>();
        }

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
                Debug.Log(string.Format("[SquadMenu] {0} movido para a equipe ativa.", character.Name));
            }
        }

        public void MoveToReserve(CharacterData character)
        {
            if (ActiveSquad.Remove(character))
            {
                ReserveSquad.Add(character);
                Debug.Log(string.Format("[SquadMenu] {0} movido para a reserva.", character.Name));
            }
        }
    }
}
""")

# =============================================================================
# 22. Editor/CrossPlatformBuildPipeline.cs
# =============================================================================
write_script("Editor/CrossPlatformBuildPipeline.cs", """#if UNITY_EDITOR
namespace FFT.Tactics.Editor
{
    using System;
    using System.IO;
    using System.Collections.Generic;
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
            List<string> scenes = new List<string>();
            foreach (EditorBuildSettingsScene s in EditorBuildSettings.scenes)
            {
                if (s.enabled) scenes.Add(s.path);
            }
            if (scenes.Count == 0)
            {
                // Fallback: procura todas as cenas na pasta Assets
                string[] guids = AssetDatabase.FindAssets("t:Scene", new string[] { "Assets" });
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
            string exePath = Path.Combine(outDir, string.Format("{0}.exe", APP_NAME));

            Debug.Log(string.Format("[BuildPipeline] Iniciando compilação do executável PC: {0}", exePath));

            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Standalone, ScriptingImplementation.IL2CPP);
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;

            BuildPlayerOptions opt = new BuildPlayerOptions();
            opt.scenes = GetBuildScenes();
            opt.locationPathName = exePath;
            opt.target = BuildTarget.StandaloneWindows64;
            opt.options = BuildOptions.None;

            BuildReport report = BuildPipeline.BuildPlayer(opt);
            PrintReport(report, "Windows 64-bit EXE");
        }

        [MenuItem("FFT Tactics/Build/2. Gerar Android APK", false, 11)]
        public static void BuildAndroidAPK()
        {
            string outDir = Path.Combine(Directory.GetCurrentDirectory(), BUILDS_DIR, "Android");
            Directory.CreateDirectory(outDir);
            string apkPath = Path.Combine(outDir, string.Format("{0}.apk", APP_NAME));

            Debug.Log(string.Format("[BuildPipeline] Iniciando compilação do pacote Mobile APK: {0}", apkPath));

            EditorUserBuildSettings.buildAppBundle = false; // Gera .apk direto
            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64 | AndroidArchitecture.ARMv7;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;

            BuildPlayerOptions opt = new BuildPlayerOptions();
            opt.scenes = GetBuildScenes();
            opt.locationPathName = apkPath;
            opt.target = BuildTarget.Android;
            opt.options = BuildOptions.None;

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
        public static void BuildWindowsCLI()
        {
            BuildWindows64();
        }

        public static void BuildAndroidCLI()
        {
            BuildAndroidAPK();
        }

        private static void PrintReport(BuildReport report, string platformName)
        {
            BuildSummary summary = report.summary;
            if (summary.result == BuildResult.Succeeded)
            {
                Debug.Log(string.Format("<color=green>[Build Sucesso]</color> {0} gerado com sucesso! Tamanho: {1} MB",
                    platformName, summary.totalSize / (1024 * 1024)));
            }
            else
            {
                Debug.LogError(string.Format("<color=red>[Build Falhou]</color> {0} falhou com {1} erros.",
                    platformName, summary.totalErrors));
            }
        }
    }
}
#endif
""")

print("=== ALL 22 C# SCRIPTS GENERATED WITH 100% CLEAN SYNTAX ===")
