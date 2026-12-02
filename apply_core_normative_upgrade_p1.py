import io
import sys

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    code = f.read()

print("Original BattleApplication length:", len(code))

# ====================================================================
# 1. Atualizar BattleUnitState com Economia de Ações
# ====================================================================
state_target = """        public bool HasMovedThisTurn { get; set; }
        public bool HasActedThisTurn { get; set; }
        public string TokenCode { get; set; } // Ex: "C01", "M01", "A01" """

state_replacement = """        public bool HasMovedThisTurn { get; set; }
        public bool HasActedThisTurn { get; set; }
        public string TokenCode { get; set; } // Ex: "C01", "M01", "A01"

        // Economia de Ações por Turno Próprio (MOVE e ACT Independentes)
        public int MoveActionsAvailable { get; set; }
        public int CombatActionsAvailable { get; set; }
        public int MoveActionsUsed { get; set; }
        public int CombatActionsUsed { get; set; }

        public bool CanMove
        {
            get
            {
                return IsAlive && MoveActionsUsed < MoveActionsAvailable
                    && !HasCondition(StatusCondition.Imobilizar)
                    && !HasCondition(StatusCondition.Sono)
                    && !HasCondition(StatusCondition.Petrificacao)
                    && !HasCondition(StatusCondition.ParalisiaTemporal);
            }
        }

        public bool CanAct
        {
            get
            {
                return IsAlive && CombatActionsUsed < CombatActionsAvailable
                    && !HasCondition(StatusCondition.Sono)
                    && !HasCondition(StatusCondition.Petrificacao)
                    && !HasCondition(StatusCondition.ParalisiaTemporal);
            }
        }

        public bool IsTurnCompleted
        {
            get
            {
                return (!CanMove && !CanAct);
            }
        }"""

# Use regex or clean replace
if "public bool HasMovedThisTurn { get; set; }" in code:
    idx_hmt = code.find("public bool HasMovedThisTurn { get; set; }")
    idx_tc = code.find("public string TokenCode { get; set; }", idx_hmt)
    end_tc = code.find("\n", idx_tc) + 1
    code = code[:idx_hmt] + state_replacement.strip() + "\n" + code[end_tc:]
    print("1. BattleUnitState enriquecido com Economia de Ações!")
else:
    print("ERRO ao encontrar HasMovedThisTurn em BattleUnitState!")
    sys.exit(1)

# ====================================================================
# 2. Inserir Geometrias de AoE e Classes de Definição/Previsão de Habilidades
# ====================================================================
defs_anchor = "    public class TimelineForecastEntry\n    {\n        public string UnitId { get; set; };"
idx_tfe = code.find("public class TimelineForecastEntry")
end_tfe = code.find("}", idx_tfe) + 1

skill_defs_code = """

    // ================================================================
    // GEOMETRIAS DE ÁREA DE EFEITO (AoE) E DEFINIÇÃO DE HABILIDADES
    // ================================================================
    public enum SkillAoEGeometry
    {
        SingleTarget,   // Alvo único (1 quadrado)
        Diamond,        // Área +1, +2, +3 (Manhattan)
        Line,           // Linha reta a partir do emissor
        Cross,          // Cruz (+1 cardeais)
        Cone,           // Cone direcional
        SelfCentered,   // Centrada no emissor
        AllField        // Campo inteiro (Global)
    }

    public class SkillDefinition
    {
        public string Name { get; set; }
        public string LatinName { get; set; }
        public int MinRange { get; set; }
        public int MaxRange { get; set; }
        public int VerticalTolerance { get; set; }
        public int AoERadius { get; set; }
        public int AoEVerticalTolerance { get; set; }
        public SkillAoEGeometry Geometry { get; set; }
        public bool CanTargetGround { get; set; }
        public bool CanTargetAllies { get; set; }
        public bool CanTargetEnemies { get; set; }
        public bool RequiresLineOfSight { get; set; }
        public int CostAions { get; set; }
        public int ChargeTicks { get; set; }
        public ElementType Element { get; set; }
        public StatusCondition? ConditionApplied { get; set; }
        public int ConditionDuration { get; set; }
        public int Power { get; set; }
        public bool IsHeal { get; set; }

        public SkillDefinition()
        {
            VerticalTolerance = 2;
            AoEVerticalTolerance = 2;
            CanTargetGround = true;
            CanTargetAllies = true;
            CanTargetEnemies = true;
            Element = ElementType.None;
            Power = 15;
            IsHeal = false;
        }
    }

    public class SkillPreviewResult
    {
        public string SkillName { get; set; }
        public int TargetX { get; set; }
        public int TargetY { get; set; }
        public bool TargetUnit { get; set; }
        public string TargetUnitId { get; set; }
        public int CostAions { get; set; }
        public int ChargeTicks { get; set; }
        public SkillAoEGeometry Geometry { get; set; }

        public List<TacticalGridCell> AffectedCells { get; set; }
        public List<BattleUnitState> AffectedUnits { get; set; }
        public List<BattleUnitState> ExcludedUnits { get; set; }
        public Dictionary<string, string> ExclusionReasons { get; set; }

        public int AffectedAlliesCount { get; set; }
        public int AffectedEnemiesCount { get; set; }

        public Dictionary<string, int> EstimatedDamagePerUnit { get; set; }
        public Dictionary<string, int> EstimatedHealingPerUnit { get; set; }
        public Dictionary<string, int> HitChancePerUnit { get; set; }
        public Dictionary<string, double> ElementalMultiplierPerUnit { get; set; }
        public Dictionary<string, string> PredictedConditionsPerUnit { get; set; }

        public SkillPreviewResult()
        {
            AffectedCells = new List<TacticalGridCell>();
            AffectedUnits = new List<BattleUnitState>();
            ExcludedUnits = new List<BattleUnitState>();
            ExclusionReasons = new Dictionary<string, string>();
            EstimatedDamagePerUnit = new Dictionary<string, int>();
            EstimatedHealingPerUnit = new Dictionary<string, int>();
            HitChancePerUnit = new Dictionary<string, int>();
            ElementalMultiplierPerUnit = new Dictionary<string, double>();
            PredictedConditionsPerUnit = new Dictionary<string, string>();
        }
    }"""

code = code[:end_tfe] + skill_defs_code + code[end_tfe:]
print("2. Geometrias de AoE e estruturas de definição de skills inseridas!")

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Etapa 1 e 2 gravadas no BattleApplication.cs")
