# Script to apply REV3 upgrades to BattleApplication.cs
import os, re

path = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update SkillDefinition class
old_skill_def = '''    public class SkillDefinition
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
    }'''

new_skill_def = '''    public class SkillDefinition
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

        // Metadados Oficiais REV3
        public OficioId JobOrigin { get; set; }
        public int JobGrade { get; set; }
        public int Weight { get; set; }
        public int BaseCost { get; set; }
        public string SlotType { get; set; } // "Ação", "Movimento", "Aura", "Reação", "Suporte"
        public string TriggerCondition { get; set; }
        public double TriggerChance { get; set; }
        public bool IsImplemented { get; set; }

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
            JobOrigin = OficioId.Soldado;
            JobGrade = 1;
            Weight = 0;
            BaseCost = 0;
            SlotType = "Ação";
            TriggerCondition = "";
            TriggerChance = 100.0;
            IsImplemented = true;
        }
    }

    public class SkillQuoteResult
    {
        public string SkillName { get; set; }
        public string LatinName { get; set; }
        public OficioId JobOrigin { get; set; }
        public int JobGrade { get; set; }
        public int Weight { get; set; }
        public int BaseCost { get; set; }
        public int QuotedCost { get; set; }
        public int CastTurns { get; set; } // Tempo de recitação em turnos próprios (Eq. 6)
        public int MinRange { get; set; }
        public int MaxRange { get; set; }
        public int AoERadius { get; set; }
        public SkillAoEGeometry Geometry { get; set; }
        public ElementType Element { get; set; }
        public string SlotType { get; set; }
        public double FreeAions { get; set; }
        public bool IsAvailable { get; set; }
        public string BlockReason { get; set; }
        public bool IsImplemented { get; set; }
    }

    public class PassiveEvaluationResult
    {
        public string EvalId { get; set; }
        public int Clocktick { get; set; }
        public string ParentEventId { get; set; }
        public string OwnerUnitId { get; set; }
        public string SlotName { get; set; }
        public string SkillId { get; set; }
        public string SkillName { get; set; }
        public string ActorUnitId { get; set; }
        public string TargetUnitId { get; set; }
        public string TriggerExpected { get; set; }
        public string EventReceived { get; set; }
        public double ChanceBase { get; set; }
        public double Modifier { get; set; }
        public double ChanceFinal { get; set; }
        public double Roll { get; set; }
        public string Classification { get; set; }
        public string Details { get; set; }
    }'''

code = code.replace(old_skill_def, new_skill_def)
with open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Updated SkillDefinition, SkillQuoteResult, PassiveEvaluationResult in BattleApplication.cs")
