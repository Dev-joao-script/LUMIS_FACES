// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Camada 2 — Battle Application: Orquestração de Encontros, Comandos e Eventos
// ============================================================================

namespace SfNL.Core.Application
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using SfNL.Core.Atmosphere;
    using SfNL.Core.Board;
    using SfNL.Core.Data;
    using SfNL.Core.Items;
    using SfNL.Core.Jobs;
    using SfNL.Core.Rules;
    using SfNL.Core.Spells;
    using SfNL.Core.Telemetry;

    public enum UnitFacing8
    {
        North,
        NorthEast,
        East,
        SouthEast,
        South,
        SouthWest,
        West,
        NorthWest
    }

    public enum BattleState
    {
        NotStarted,
        InProgress,
        Paused,
        FinishedVictoryTeam1,
        FinishedVictoryTeam2,
        Draw
    }

    public class BattleUnitState
    {
        public CharacterData Character { get; set; }
        public int TeamId { get; set; } // 1 = Aliado (Azul), 2 = Inimigo (Vermelho), 0 = Neutro
        public int GridX { get; set; }
        public int GridY { get; set; }
        public UnitFacing8 Facing { get; set; }
        public int CT { get; set; }
        public bool HasMovedThisTurn { get; set; }
        public bool HasActedThisTurn { get; set; }
        public string TokenCode { get; set; } // Ex: "C01", "M01", "A01"

        // Nomenclatura Homologada SfNL V110 (Seção 3)
        public int UnitCT { get { return CT; } set { CT = value; } }
        public int OwnTurnIndex { get; set; }
        public int CastTotalOwnTurns { get { return CastTotalTurns; } set { CastTotalTurns = value; } }
        public int CastCompletedStages { get { return CastCurrentStep; } set { CastCurrentStep = value; } }
        public int CastRemainingStages { get { return Math.Max(0, CastTotalOwnTurns - CastCompletedStages); } }
        public int EstimatedExecutionTick { get; set; }

        // Suporte especial a Procella Fārum Ludibria (GL-P05 / Seção 15 / H225:J225)
        public bool IsProcellaConsecutiveSpecial { get; set; }
        public bool IsProcellaTurn { get; set; }
        public int ProcellaConsecutiveCount { get; set; }
        public int ProcellaCalculatedResidual { get; set; }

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
                    && !HasCondition(StatusCondition.Atordoamento)
                    && !HasCondition(StatusCondition.Petrificacao)
                    && !HasCondition(StatusCondition.ParalisiaTemporal)
                    && !HasCondition(StatusCondition.ParalisiaSustentada);
            }
        }

        public bool CanAct
        {
            get
            {
                return IsAlive && CombatActionsUsed < CombatActionsAvailable
                    && !HasCondition(StatusCondition.Sono)
                    && !HasCondition(StatusCondition.Atordoamento)
                    && !HasCondition(StatusCondition.Petrificacao)
                    && !HasCondition(StatusCondition.ParalisiaTemporal)
                    && !HasCondition(StatusCondition.ParalisiaSustentada);
            }
        }

        public bool IsTurnCompleted
        {
            get
            {
                return (!CanMove && !CanAct);
            }
        }

        public readonly List<ConditionInstance> Conditions = new List<ConditionInstance>();

        public bool IsAlive
        {
            get
            {
                if (Character == null) return false;
                bool hasMorsNegata = Character.IsSkillLearned("Mors Negata!") || Character.EquippedReactionSkillId == "Mors Negata!";
                if (hasMorsNegata && Character.CurrentMP > 0 && !HasCondition(StatusCondition.Moribundo) && !Character.IsDead)
                {
                    return true;
                }
                return Character.CurrentHP > 0 && !Character.IsDead && !Character.IsKO && !HasCondition(StatusCondition.Moribundo);
            }
        }

        public bool IsKO
        {
            get
            {
                if (Character == null) return false;
                bool hasMorsNegata = Character.IsSkillLearned("Mors Negata!") || Character.EquippedReactionSkillId == "Mors Negata!";
                if (hasMorsNegata && Character.CurrentMP > 0 && !HasCondition(StatusCondition.Moribundo) && !Character.IsDead)
                {
                    return false;
                }
                return Character.IsKO || Character.CurrentHP <= 0 || HasCondition(StatusCondition.Moribundo);
            }
        }

        // Propriedades de Conjuração Tática Estilo FFT
        public string ActiveCastingSkill { get; set; }
        public int CastingTicksRemaining { get; set; }
        public int CastTotalTurns { get; set; }
        public int CastRemainingTurns { get; set; }
        public int CastCurrentStep { get; set; }
        public int CastAionCost { get; set; }
        public string ActiveCastId { get; set; }
        public bool CastTargetsUnit { get; set; }
        public string CastTargetUnitId { get; set; }
        public int CastTargetX { get; set; }
        public int CastTargetY { get; set; }
        public int CastAoERadius { get; set; }
        public string[] ActiveCastFragments { get; set; }
        public string ActiveCastEq6Details { get; set; }
        public string ActiveCastCurrentChant { get; set; }

        // Suporte para Desfazer Movimento (Undo Move)
        public int TurnStartGridX { get; set; }
        public int TurnStartGridY { get; set; }

        public bool HasCondition(StatusCondition cond)
        {
            for (int i = 0; i < Conditions.Count; i++)
            {
                if (Conditions[i].Status == cond)
                {
                    return true;
                }
            }
            return false;
        }

        public ConditionInstance GetCondition(StatusCondition cond)
        {
            for (int i = 0; i < Conditions.Count; i++)
            {
                if (Conditions[i].Status == cond)
                {
                    return Conditions[i];
                }
            }
            return null;
        }

        public void AddCondition(ConditionInstance instance)
        {
            if (instance == null) return;
            var existing = GetCondition(instance.Status);
            if (existing != null)
            {
                existing.RemainingDurationTicks = Math.Max(existing.RemainingDurationTicks, instance.RemainingDurationTicks);
                existing.Intensity = Math.Max(existing.Intensity, instance.Intensity);
            }
            else
            {
                Conditions.Add(instance);
            }
        }

        public void AddCondition(StatusCondition status, int durationTicks, CharacterData source = null)
        {
            AddCondition(new ConditionInstance("COND-" + ((int)status).ToString("D2"), status, Character, source, durationTicks, 1.0f, "Skill", 0));
        }

        public void RemoveCondition(StatusCondition cond)
        {
            for (int i = Conditions.Count - 1; i >= 0; i--)
            {
                if (Conditions[i].Status == cond)
                {
                    Conditions.RemoveAt(i);
                }
            }
        }
    }

    public class AttackPreviewResult
    {
        public string AttackerId { get; set; }
        public string DefenderId { get; set; }
        public int GrossDamage { get; set; }
        public int HitChancePercent { get; set; }
        public int WeaponEvade { get; set; }
        public int ClassEvade { get; set; }
        public int ShieldEvade { get; set; }
        public int AccessoryEvade { get; set; }
        public int DefenderDEF { get; set; }
        public double NaturalMitigation { get; set; }
        public double ArmorMitigation { get; set; }
        public double SkillMitigation { get; set; }
        public double ElementalMultiplier { get; set; }
        public int EstimatedLiquidDamage { get; set; }
        public string FacingRelative { get; set; }
    }

    public class TimelineForecastEntry
    {
        public string UnitId { get; set; }
        public string UnitName { get; set; }
        public string TokenCode { get; set; }
        public int TeamId { get; set; }
        public int CurrentCT { get; set; }
        public double EffectiveSpeed { get; set; }
        public int TicksRemaining { get; set; }
        public int PredictedTick { get; set; }

        // V110 Campos Estendidos (Seção 21 / Screenshot 8)
        public int ForecastTurnIndex { get; set; }
        public bool IsCasting { get; set; }
        public string CastingSkill { get; set; }
        public int CastStage { get; set; }
        public int CastTotalStages { get; set; }
        public bool IsActivationStep { get; set; }
        public int EstimatedCT { get; set; }
        public string ActionPremise { get; set; }
    }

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
        public bool IsBuff { get; set; }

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
            IsBuff = false;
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
        public string FormulaDetails { get; set; }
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
    }

    public class BattleApplication
    {
        public string EncounterId { get; private set; }
        public int Seed { get; private set; }
        public TacticalBoard2D Board { get; private set; }
        public AionsEconomySystem AionsEconomy { get; private set; }
        public InstrumentedRng Rng { get; private set; }
        public IBattleTraceSink TraceSink { get; private set; }

        public Dictionary<string, BattleUnitState> Units { get; private set; }
        public List<string> TurnOrderQueue { get; private set; }

        public int Clocktick { get; private set; }
        public int GlobalClocktick { get { return Clocktick; } }
        public int GlobalRound { get; private set; }
        public BattleState State { get; private set; }

        public bool QueueCloneCreation(string summonerId, CharacterData clone, int desiredX, int desiredY, out string reason)
        {
            BattleUnitState summoner = GetUnit(summonerId);
            if (summoner == null)
            {
                reason = "Invocador não encontrado.";
                return false;
            }

            int birthCT = summoner.CT;
            int teamId = summoner.TeamId;

            TacticalGridCell cell = Board.GetCell(desiredX, desiredY);
            if (cell != null && string.IsNullOrEmpty(cell.OccupantUnitId))
            {
                AddUnit(clone, teamId, desiredX, desiredY, UnitFacing8.East, "CLM");
                var spawned = GetUnit(clone.Id);
                if (spawned != null)
                {
                    spawned.CT = birthCT;
                    spawned.Character.CurrentCT = birthCT;
                }
                reason = string.Format("Clone {0} criado imediatamente na posição ({1}, {2}) com CT herdado {3}.", clone.Id, desiredX, desiredY, birthCT);
                return true;
            }
            else
            {
                SummonQueue.Add(new SummonQueueEntry
                {
                    SummonerId = summonerId,
                    CloneData = clone,
                    CT = birthCT,
                    TeamId = teamId,
                    DesiredX = desiredX,
                    DesiredY = desiredY,
                    CreatedClocktick = Clocktick
                });
                reason = string.Format("Espaço ocupado. Clone {0} enfileirado na FIFO com CT={1}.", clone.Id, birthCT);
                return true;
            }
        }
        public string ActiveTurnUnitId { get; private set; }
        public bool AutoAdvanceTimeline { get; set; }
        public string LastActiveUnitId { get; set; }

        public class SummonQueueEntry
        {
            public string SummonerId;
            public CharacterData CloneData;
            public int CT;
            public int TeamId;
            public int DesiredX;
            public int DesiredY;
            public int CreatedClocktick;
        }
        public List<SummonQueueEntry> SummonQueue = new List<SummonQueueEntry>();

        public void SetTurnUnitForTest(string unitId)
        {
            ActiveTurnUnitId = unitId;
        }

        public static int CalculateCTIncrement(BattleUnitState u)
        {
            if (u == null || !u.IsAlive) return 0;

            // Condições que congelam CT (Seção 11):
            // - Paralisia Temporal (COND-01 / Stop)
            // - Petrificação (COND-08)
            // - Paralisia Sustentada (COND-03)
            if (u.HasCondition(StatusCondition.ParalisiaTemporal) ||
                u.HasCondition(StatusCondition.Petrificacao) ||
                u.HasCondition(StatusCondition.ParalisiaSustentada))
            {
                return 0;
            }

            int baseSpeed = (u.Character != null) ? u.Character.Speed : 10;

            // Teto comum de Speed 60 e exceção de Passista da Morte (Seção 10 & 16)
            bool isPassista = (u.Character != null && u.Character.CurrentOficio == OficioId.PassistaDaMorte);
            int effectiveSpeed = isPassista ? baseSpeed : Math.Min(60, baseSpeed);

            double multiplier = 1.0;

            // Aceleração e Lentidão são mutuamente exclusivas per Seção 10
            if (u.HasCondition(StatusCondition.Aceleracao))
            {
                multiplier = 1.5;
            }
            else if (u.HasCondition(StatusCondition.VinculumTardum))
            {
                multiplier = 0.6; // Redução de 40% (Speed * 0.60)
            }
            else if (u.HasCondition(StatusCondition.Lentidao))
            {
                multiplier = 0.5;
            }

            double rawDelta = (double)effectiveSpeed * multiplier;
            // Arredondamento ao inteiro mais próximo, 0.5 afastado de zero (Mecânicas Gerais!D64)
            int finalDelta = (int)Math.Round(rawDelta, MidpointRounding.AwayFromZero);

            return Math.Max(0, finalDelta);
        }

        public List<string> CombatActionLog { get; private set; }
        public event Action<string> OnCombatActionLogged;

        public void LogCombatAction(string message)
        {
            if (CombatActionLog == null) CombatActionLog = new List<string>();
            string stamped = string.Format("[T+{0}] {1}", Clocktick, message);
            CombatActionLog.Add(stamped);
            if (OnCombatActionLogged != null)
            {
                OnCombatActionLogged(stamped);
            }
        }

        public static string GetLatinKey(string skillName)
        {
            if (string.IsNullOrEmpty(skillName)) return "Fiat Lux!";
            if (skillName.IndexOf("Ignis", StringComparison.OrdinalIgnoreCase) >= 0) return "Ignis Orbis!";
            if (skillName.IndexOf("Ventus", StringComparison.OrdinalIgnoreCase) >= 0) return "Ventus Orbis!";
            if (skillName.IndexOf("Glacie", StringComparison.OrdinalIgnoreCase) >= 0) return "Glacie Orbis!";
            if (skillName.IndexOf("Umbra", StringComparison.OrdinalIgnoreCase) >= 0) return "Umbra Orbis!";
            if (skillName.IndexOf("Tria", StringComparison.OrdinalIgnoreCase) >= 0) return "Tria Dono!";
            if (skillName.IndexOf("Passus", StringComparison.OrdinalIgnoreCase) >= 0) return "Passus Celerior!";
            if (skillName.IndexOf("Maleficia", StringComparison.OrdinalIgnoreCase) >= 0) return "Maleficia Tollantur!";
            return skillName;
        }

        public static string GetChantPart(string skillName, int currentStep, int totalSteps, BattleUnitState caster = null)
        {
            if (totalSteps <= 1)
            {
                return GetLatinKey(skillName);
            }

            if (caster != null && caster.ActiveCastFragments != null && currentStep >= 1 && currentStep <= caster.ActiveCastFragments.Length)
            {
                return caster.ActiveCastFragments[currentStep - 1];
            }

            // Busca texto original cadastrado no catálogo oficial V109
            string rawText = null;
            var sp = SpellsCatalogV109.GetByLatinKey(skillName) ?? SpellsCatalogV109.GetByCode(skillName);
            if (sp != null && !string.IsNullOrEmpty(sp.LatinIncantation))
            {
                rawText = sp.LatinIncantation;
            }

            if (string.IsNullOrEmpty(rawText))
            {
                rawText = skillName;
            }

            string latinKey = GetLatinKey(skillName);
            string[] frags = IncantationSplitter.Split(rawText, latinKey, totalSteps);
            if (currentStep >= 1 && currentStep <= frags.Length)
            {
                return frags[currentStep - 1];
            }

            return latinKey;
        }

        public BattleApplication(string encounterId = null, int boardWidth = 12, int boardHeight = 12, int seed = 12345, IBattleTraceSink sink = null)
        {
            EncounterId = string.IsNullOrEmpty(encounterId) ? "ENC_" + DateTime.UtcNow.ToString("yyyyMMdd_HHmmss") : encounterId;
            Seed = seed;
            Board = new TacticalBoard2D(boardWidth, boardHeight);
            Units = new Dictionary<string, BattleUnitState>();
            TurnOrderQueue = new List<string>();
            TraceSink = sink;
            Rng = new InstrumentedRng(seed, sink);
            AionsEconomy = new AionsEconomySystem(sink);

            Clocktick = 0;
            GlobalRound = 1;
            State = BattleState.NotStarted;
            ActiveTurnUnitId = null;
            AutoAdvanceTimeline = true;
            InitializeSkillsCatalog();
        }

        public BattleUnitState GetUnit(string unitId)
        {
            if (string.IsNullOrEmpty(unitId)) return null;
            BattleUnitState u;
            return Units.TryGetValue(unitId, out u) ? u : null;
        }

        public void SetTraceSink(IBattleTraceSink sink)
        {
            TraceSink = sink;
            Rng.SetSink(sink);
            AionsEconomy.SetSink(sink);
        }

        public bool AddUnit(CharacterData character, int teamId, int x, int y, UnitFacing8 facing, string tokenCode = null)
        {
            if (character == null || string.IsNullOrEmpty(character.Id)) return false;
            if (Units.ContainsKey(character.Id)) return false;
            if (!Board.IsWithinBounds(x, y)) return false;

            var cell = Board.GetCell(x, y);
            if (!cell.IsWalkable || !string.IsNullOrEmpty(cell.OccupantUnitId)) return false;

            string code = tokenCode;
            if (string.IsNullOrEmpty(code))
            {
                string jobPrefix = character.CurrentOficio.ToString().Substring(0, 1).ToUpperInvariant();
                code = jobPrefix + (Units.Count + 1).ToString("D2");
            }

            var unitState = new BattleUnitState
            {
                Character = character,
                TeamId = teamId,
                GridX = x,
                GridY = y,
                Facing = facing,
                CT = character.CurrentCT,
                TokenCode = code
            };

            Units[character.Id] = unitState;
            Board.SetOccupant(x, y, character.Id);

            // Registrar na economia de Aions
            var aionAcc = new UnitAionAccount
            {
                UnitId = character.Id,
                Physiology = character.Physiology,
                A_nat = character.A_nat > 0 ? character.A_nat : character.MaxMP,
                A_ef = character.MaxMP,
                Fervor_ef = character.Morale.Fervor,
                Speed_ef = character.Speed,
                TA = 0.0,
                LVL = character.Level,
                IsAlive = true,
                HasIncapacitatingCondition = false
            };
            AionsEconomy.RegisterUnit(aionAcc);

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.BATTLE,
                    EventType = "UNIT_ADDED_TO_ENCOUNTER",
                    ActorUnitId = character.Id,
                    TeamId = teamId,
                    Position = cell.ChessCoordinate,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Unidade {0} ({1}) posicionada em {2}", character.Name, code, cell.ChessCoordinate)
                };
                TraceSink.Emit(ev);
            }

            return true;
        }

        public bool RemoveUnit(string unitId)
        {
            if (string.IsNullOrEmpty(unitId) || !Units.ContainsKey(unitId)) return false;

            var unit = Units[unitId];
            Board.ClearOccupant(unit.GridX, unit.GridY);
            Units.Remove(unitId);

            if (ActiveTurnUnitId == unitId)
            {
                ActiveTurnUnitId = null;
            }

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.BATTLE,
                    EventType = "UNIT_REMOVED_FROM_ENCOUNTER",
                    ActorUnitId = unitId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Unidade {0} removida do encontro", unitId)
                };
                TraceSink.Emit(ev);
            }

            return true;
        }

        public void StartBattle()
        {
            if (State != BattleState.NotStarted) return;

            // Capturar Snapshots Pré-Rateio
            var header = new EncounterHeaderData
            {
                EncounterId = EncounterId,
                Seed = Seed
            };

            foreach (var kvp in Units)
            {
                var u = kvp.Value;
                var snap = new UnitInitialSnapshot
                {
                    TokenCode = u.TokenCode,
                    UnitId = u.Character.Id,
                    Name = u.Character.Name,
                    TeamId = u.TeamId,
                    Race = u.Character.DisplayedRace.ToString(),
                    Physiology = u.Character.Physiology.ToString(),
                    InnateElement = u.Character.InnateElement.ToString(),
                    Level = u.Character.Level,
                    Exp = u.Character.Exp,
                    Fame = u.Character.Fame.ToString(),
                    JobId = u.Character.CurrentOficio.ToString(),
                    SkinId = u.Character.CurrentSkin.ToString(),
                    DominioRank = u.Character.CurrentDominio.ToString(),
                    MaxHP = u.Character.MaxHP,
                    CurrentHP = u.Character.CurrentHP,
                    A_nat = u.Character.A_nat > 0 ? u.Character.A_nat : u.Character.MaxMP,
                    MaxMP = u.Character.MaxMP,
                    CurrentMP = u.Character.CurrentMP,
                    CurrentINL = u.Character.CurrentINL,
                    PA = u.Character.PA,
                    MA = u.Character.MA,
                    Speed = u.Character.Speed,
                    Move = u.Character.Move,
                    Jump = u.Character.Jump,
                    PhysicalDefense = u.Character.PhysicalDefense,
                    S_EV = u.Character.ShieldPhysicalEvade,
                    C_EV = u.Character.ClassEvade,
                    A_EV = u.Character.ArmorEvade,
                    Impeto = u.Character.Morale.Impeto,
                    Fe = u.Character.Morale.Fe,
                    Fervor = u.Character.Morale.Fervor,
                    SlotMovement = u.Character.EquippedMovementSkillId,
                    SlotAura = u.Character.EquippedAuraSkillId,
                    SlotReaction = u.Character.EquippedReactionSkillId,
                    SlotSupport = u.Character.EquippedSupportSkillId,
                    PreRateioNormalA = u.Character.CurrentMP,
                    PreRateioINL = u.Character.CurrentINL
                };
                snap.LearnedSkills.AddRange(u.Character.LearnedSkillIds);
                snap.FavoriteSkills.AddRange(u.Character.FavoriteSkillIds);
                header.UnitsPreRateio.Add(snap);
            }

            // 1. Calcular concentração natural da arena N (Eq. 117)
            double sumG;
            int N = Board.CalculateTotalNaturalConcentrationN(out sumG);
            AionsEconomy.SetNaturalConcentrationN(N);

            header.ArenaConfig = string.Format("12x12 (Rio central x=4,5, Ruínas x=8,9 - Total N={0:F1})", N);
            header.TotalAtmosphericN = N;

            // 2. Realizar Rateio Inicial antes do Tick 1
            AionsEconomy.PerformInitialRateio(0);
            header.BankBInitial = AionsEconomy.BankINL;

            // Capturar Fila de Absorção e Rateio Inicial Individual
            foreach (var kvp in Units)
            {
                var acc = AionsEconomy.GetAccount(kvp.Key);
                if (acc != null)
                {
                    kvp.Value.Character.CurrentMP = (int)acc.A;
                    kvp.Value.Character.CurrentINL = (int)acc.I;
                    kvp.Value.Character.INL_Max = (int)acc.INL_max;
                    header.InitialRateio[kvp.Value.TokenCode] = acc.A;
                    header.AbsorptionQueue.Add(kvp.Value.TokenCode);
                }
            }

            // Capturar Snapshots Pós-Rateio
            foreach (var kvp in Units)
            {
                var u = kvp.Value;
                var snap = new UnitInitialSnapshot
                {
                    TokenCode = u.TokenCode,
                    UnitId = u.Character.Id,
                    Name = u.Character.Name,
                    TeamId = u.TeamId,
                    Race = u.Character.DisplayedRace.ToString(),
                    Physiology = u.Character.Physiology.ToString(),
                    InnateElement = u.Character.InnateElement.ToString(),
                    Level = u.Character.Level,
                    Exp = u.Character.Exp,
                    Fame = u.Character.Fame.ToString(),
                    JobId = u.Character.CurrentOficio.ToString(),
                    SkinId = u.Character.CurrentSkin.ToString(),
                    DominioRank = u.Character.CurrentDominio.ToString(),
                    MaxHP = u.Character.MaxHP,
                    CurrentHP = u.Character.CurrentHP,
                    A_nat = u.Character.A_nat > 0 ? u.Character.A_nat : u.Character.MaxMP,
                    MaxMP = u.Character.MaxMP,
                    CurrentMP = u.Character.CurrentMP,
                    CurrentINL = u.Character.CurrentINL,
                    PA = u.Character.PA,
                    MA = u.Character.MA,
                    Speed = u.Character.Speed,
                    Move = u.Character.Move,
                    Jump = u.Character.Jump,
                    PhysicalDefense = u.Character.PhysicalDefense,
                    S_EV = u.Character.ShieldPhysicalEvade,
                    C_EV = u.Character.ClassEvade,
                    A_EV = u.Character.ArmorEvade,
                    Impeto = u.Character.Morale.Impeto,
                    Fe = u.Character.Morale.Fe,
                    Fervor = u.Character.Morale.Fervor,
                    SlotMovement = u.Character.EquippedMovementSkillId,
                    SlotAura = u.Character.EquippedAuraSkillId,
                    SlotReaction = u.Character.EquippedReactionSkillId,
                    SlotSupport = u.Character.EquippedSupportSkillId,
                    PreRateioNormalA = u.Character.CurrentMP,
                    PreRateioINL = u.Character.CurrentINL,
                    PosRateioNormalA = u.Character.CurrentMP,
                    PosRateioINL = u.Character.CurrentINL
                };
                snap.LearnedSkills.AddRange(u.Character.LearnedSkillIds);
                snap.FavoriteSkills.AddRange(u.Character.FavoriteSkillIds);
                header.UnitsPosRateio.Add(snap);
            }

            var logWriter = TraceSink as BattleLogWriter;
            if (logWriter != null)
            {
                logWriter.SetEncounterHeader(header);
                logWriter.EnsureLogHeaderWritten();
                logWriter.WriteArenaCells(Board);

                // Registrar distribuição inicial de Aions em aions_initial_distribution.csv
                foreach (var u in header.UnitsPosRateio)
                {
                    logWriter.WriteAionsInitialDistributionRecord(u.TokenCode, u.Physiology,
                        u.MaxMP, u.MaxMP, u.A_nat, u.PosRateioNormalA, u.PosRateioINL, header.BankBInitial,
                        "Eq.117", "Rateio Inicial Concluído");
                }
            }

            State = BattleState.InProgress;

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.BATTLE,
                    EventType = "BATTLE_STARTED",
                    Clocktick = 0,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Batalha iniciada. N={0} (Soma G={1:F2}). Total de unidades: {2}", N, sumG, Units.Count)
                };
                TraceSink.Emit(ev);
            }
        }

        /// <summary>
        /// Avança exatamente um Clocktick respeitando as Fases Globais (Fases 0 a 8) e Eq. 93 (Seções 7 e 8 do SfNL V110).
        /// </summary>
        public void AdvanceOneClocktick()
        {
            if (State != BattleState.InProgress) return;
            if (ActiveTurnUnitId != null) return; // REV3 Seção 2: Impede avanço indevido enquanto existir turno ativo

            // FASE 0 — Abertura do Clocktick
            Clocktick++;

            int newRound = (Clocktick / 100) + 1;
            if (newRound > GlobalRound)
            {
                if (GlobalRound > 0 && TraceSink != null)
                {
                    var roundEndEv = new BattleTraceEvent
                    {
                        Category = TraceCategory.CLOCKTICK,
                        EventType = "GLOBAL_ROUND_ENDED",
                        Clocktick = Clocktick,
                        GlobalRound = GlobalRound,
                        Outcome = TraceOutcome.SUCCESS
                    };
                    TraceSink.Emit(roundEndEv);
                }
                GlobalRound = newRound;
                if (TraceSink != null)
                {
                    var roundStartEv = new BattleTraceEvent
                    {
                        Category = TraceCategory.CLOCKTICK,
                        EventType = "GLOBAL_ROUND_STARTED",
                        Clocktick = Clocktick,
                        GlobalRound = GlobalRound,
                        Outcome = TraceOutcome.SUCCESS
                    };
                    TraceSink.Emit(roundStartEv);
                }
            }

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.CLOCKTICK,
                    EventType = "GLOBAL_CLOCKTICK_BEGIN",
                    Clocktick = Clocktick,
                    GlobalRound = GlobalRound,
                    Outcome = TraceOutcome.SUCCESS
                };
                TraceSink.Emit(ev);
            }

            // FASE 1 — Identificação dos eventos globais elegíveis
            // FASE 2 — Resolução de eventos concorrentes conforme Eq. 93

            // Prioridade 0 (Letal per COND-41 / Eq. 55 / Eq. 93):
            // Aplicação elegível => HP_atual = 0 imediatamente; sem dano.
            // Verifica imunidades (Petrificação imune) e sobrevivência de Ofício: Mors Negata! mantém vivo se Aions>0 e existir aliado vivo.
            foreach (var u in Units.Values)
            {
                if (u.HasCondition(StatusCondition.Letal))
                {
                    u.RemoveCondition(StatusCondition.Letal);
                    if (u.HasCondition(StatusCondition.Petrificacao))
                    {
                        if (TraceSink != null)
                        {
                            var ev = new BattleTraceEvent
                            {
                                Category = TraceCategory.CONDITION,
                                EventType = "LETAL_IMMUNE",
                                Clocktick = Clocktick,
                                ActorUnitId = u.Character.Id,
                                Reason = "Unidade imune a Letal por Petrificação (COND-03)."
                            };
                            TraceSink.Emit(ev);
                        }
                    }
                    else
                    {
                        bool hasMorsNegata = (u.Character != null && (u.Character.IsSkillLearned("Mors Negata!") || u.Character.EquippedReactionSkillId == "Mors Negata!"));
                        var acc = AionsEconomy.GetAccount(u.Character.Id);
                        double currentA = acc != null ? acc.A : u.Character.CurrentMP;
                        bool hasAliveAlly = false;
                        foreach (var other in Units.Values)
                        {
                            if (other.TeamId == u.TeamId && other.Character.Id != u.Character.Id && other.IsAlive && other.Character.CurrentHP > 0)
                            {
                                hasAliveAlly = true;
                                break;
                            }
                        }

                        u.Character.CurrentHP = 0;
                        if (hasMorsNegata && currentA > 0 && hasAliveAlly)
                        {
                            if (TraceSink != null)
                            {
                                var ev = new BattleTraceEvent
                                {
                                    Category = TraceCategory.PASSIVE,
                                    EventType = "MORS_NEGATA_SURVIVED",
                                    Clocktick = Clocktick,
                                    ActorUnitId = u.Character.Id,
                                    Reason = "Mors Negata! manteve a unidade viva com HP=0."
                                };
                                TraceSink.Emit(ev);
                            }
                        }
                        else
                        {
                            if (!u.HasCondition(StatusCondition.Moribundo))
                            {
                                u.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, u.Character, null, 999, 1f, "KO", Clocktick));
                            }
                            u.Character.EnterKOCondition();
                            // Limpa condições temporárias per Eq. 55 / Eq. 85
                            u.Conditions.RemoveAll(c => c.Status != StatusCondition.Moribundo && !c.IsPermanent);
                        }
                    }
                }

                // Confirmação de unidades que chegaram a HP <= 0 por dano
                if (u.Character.CurrentHP <= 0 && !u.Character.IsDead && !u.HasCondition(StatusCondition.Moribundo))
                {
                    bool hasMorsNegata = (u.Character != null && (u.Character.IsSkillLearned("Mors Negata!") || u.Character.EquippedReactionSkillId == "Mors Negata!"));
                    var acc = AionsEconomy.GetAccount(u.Character.Id);
                    double currentA = acc != null ? acc.A : u.Character.CurrentMP;
                    bool hasAliveAlly = false;
                    foreach (var other in Units.Values)
                    {
                        if (other.TeamId == u.TeamId && other.Character.Id != u.Character.Id && other.IsAlive && other.Character.CurrentHP > 0)
                        {
                            hasAliveAlly = true;
                            break;
                        }
                    }

                    if (hasMorsNegata && currentA > 0 && hasAliveAlly)
                    {
                        // Permanece vivo com HP=0
                    }
                    else
                    {
                        u.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, u.Character, null, 999, 1f, "KO", Clocktick));
                        u.Character.EnterKOCondition();
                    }
                }
            }

            // Prioridade 1: Encantamentos de Ofício programados e elegíveis (Eq. 93 P1)

            // Prioridade 2: Efeitos periódicos de dano (Eq. 93 P2 / Eq. 55 / Eq. 56)
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                if (u.HasCondition(StatusCondition.FrioPeriodico))
                {
                    var cond = u.GetCondition(StatusCondition.FrioPeriodico);
                    int tickDmg = Math.Max(1, (int)cond.Intensity);
                    u.Character.CurrentHP = Math.Max(0, u.Character.CurrentHP - tickDmg);

                    if (TraceSink != null)
                    {
                        var ev = new BattleTraceEvent
                        {
                            Category = TraceCategory.DAMAGE,
                            EventType = "PERIODIC_TICK_DAMAGE",
                            Clocktick = Clocktick,
                            ActorUnitId = u.Character.Id,
                            FinalValue = tickDmg,
                            Reason = "Dano periódico de Frio Periódico (COND-39)"
                        };
                        TraceSink.Emit(ev);
                    }
                }
            }

            // Prioridade 3: Retornos programados e Auto-Ressurreições (Eq. 93 P3 / Eq. 92)
            foreach (var u in Units.Values)
            {
                if (u.HasCondition(StatusCondition.AutoRessurreicao) && (u.IsKO || u.Character.CurrentHP <= 0))
                {
                    var autoCond = u.GetCondition(StatusCondition.AutoRessurreicao);
                    if (autoCond.RemainingDurationTicks <= 0)
                    {
                        int reviveHp = Math.Max(1, (int)Math.Floor(u.Character.MaxHP * 0.125));
                        u.Character.CurrentHP = reviveHp;
                        u.RemoveCondition(StatusCondition.AutoRessurreicao);
                        u.RemoveCondition(StatusCondition.Moribundo);
                        // IsKO is derived from CurrentHP > 0
                        if (TraceSink != null)
                        {
                            var ev = new BattleTraceEvent
                            {
                                Category = TraceCategory.HEAL,
                                EventType = "AUTO_REVIVE_TRIGGERED",
                                Clocktick = Clocktick,
                                ActorUnitId = u.Character.Id,
                                FinalValue = reviveHp,
                                Reason = "Auto-Ressurreição executada per Eq. 92 (P3 da Eq. 93)"
                            };
                            TraceSink.Emit(ev);
                        }
                    }
                }
            }

            // Prioridade 4: Efeitos periódicos de recuperação (Eq. 93 P4)
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                if (u.HasCondition(StatusCondition.Regen))
                {
                    int heal = Math.Max(1, (int)Math.Floor(u.Character.MaxHP * 0.05));
                    u.Character.CurrentHP = Math.Min(u.Character.MaxHP, u.Character.CurrentHP + heal);
                }
                var cell = Board.GetCell(u.GridX, u.GridY);
                if (cell != null && cell.Surface == SurfaceType.Agua && u.Character.OriginalRace == RaceType.Naga)
                {
                    u.Character.NagaAionRegenAccumulator += (float)(u.Character.MaxMP * 0.05 / 10.0);
                    if (u.Character.NagaAionRegenAccumulator >= 1.0f)
                    {
                        int aHeal = (int)Math.Floor(u.Character.NagaAionRegenAccumulator);
                        u.Character.NagaAionRegenAccumulator -= aHeal;
                        u.Character.CurrentMP = Math.Min(u.Character.MaxMP, u.Character.CurrentMP + aHeal);
                    }
                }
            }

            // Prioridade 5: Expiração de condições (Eq. 93 P5 / Eq. 91)
            // Se possuir efeito elegível no mesmo tick da expiração, executa antes da remoção!
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;
                bool isPetrified = u.HasCondition(StatusCondition.Petrificacao);

                for (int i = u.Conditions.Count - 1; i >= 0; i--)
                {
                    var cond = u.Conditions[i];
                    if (!isPetrified)
                    {
                        if (cond.RemainingDurationTicks > 0)
                        {
                            cond.RemainingDurationTicks--;
                        }

                        if (cond.RemainingDurationTicks <= 0 && !cond.IsPermanent)
                        {
                            // Execução de último efeito antes da remoção (Eq. 91 / Seção 1 e Teste 2)
                            if (cond.OnExpiringAction != null)
                            {
                                cond.OnExpiringAction(u.Character);
                            }

                            u.Conditions.RemoveAt(i);
                            if (TraceSink != null)
                            {
                                var ev = new BattleTraceEvent
                                {
                                    Category = TraceCategory.CONDITION,
                                    EventType = "CONDITION_EXPIRED",
                                    Clocktick = Clocktick,
                                    ActorUnitId = u.Character.Id,
                                    ConditionId = cond.Id,
                                    Outcome = TraceOutcome.EXPIRED,
                                    Reason = "Duração da condição expirada naturalmente per Eq. 91"
                                };
                                TraceSink.Emit(ev);
                            }
                        }
                    }
                }
            }

            // Prioridade 6: Verificação de Vitória / Derrota (Eq. 93 P6)
            CheckVictoryConditions();

            // FASE 3 — Atualização de condições e atributos efetivos
            foreach (var kvp in Units)
            {
                var accSync = AionsEconomy.GetAccount(kvp.Key);
                if (accSync != null)
                {
                    var uState = kvp.Value;
                    accSync.IsAlive = uState.IsAlive && uState.Character.CurrentHP > 0;
                    accSync.IsMoribundo = uState.IsKO || uState.Character.CurrentHP <= 0 || uState.HasCondition(StatusCondition.Moribundo);
                    accSync.HasMorsNegata = (uState.Character != null && (uState.Character.IsSkillLearned("Mors Negata!") || uState.Character.EquippedReactionSkillId == "Mors Negata!"));
                    accSync.IsSleeping = uState.HasCondition(StatusCondition.Sono);
                    accSync.IsConfused = uState.HasCondition(StatusCondition.Confusao);
                    accSync.IsDisabled = uState.HasCondition(StatusCondition.Desabilitar);
                    accSync.IsPetrified = uState.HasCondition(StatusCondition.Petrificacao);
                    accSync.IsStopped = uState.HasCondition(StatusCondition.ParalisiaTemporal);
                    accSync.IsEthereal = uState.HasCondition(StatusCondition.Etereo);
                    accSync.IsFrog = uState.HasCondition(StatusCondition.Sapo);
                    accSync.Speed_ef = uState.Character.Speed;
                    accSync.Fervor_ef = uState.Character.Morale.Fervor;
                }
            }

            // FASE 4 — Verificação de encerramento
            if (State != BattleState.InProgress)
            {
                return;
            }

            // FASE 5 — Captação atmosférica (Eq. 119-121)
            AionsEconomy.ProcessClocktickInlAbsorption(Clocktick);

            foreach (var kvp in Units)
            {
                var acc = AionsEconomy.GetAccount(kvp.Key);
                if (acc != null)
                {
                    kvp.Value.Character.CurrentMP = (int)acc.A;
                    kvp.Value.Character.CurrentINL = (int)acc.I;
                }
            }

            // FASE 6 — Incremento de CT (Eq. 5, Eq. 79, D64, Seções 10 e 11)
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive) continue;

                int ctBefore = u.CT;
                int deltaCT = CalculateCTIncrement(u);

                u.CT += deltaCT;
                u.Character.CurrentCT = u.CT;

                if (TraceSink != null)
                {
                    if (deltaCT == 0)
                    {
                        var ev = new BattleTraceEvent
                        {
                            Category = TraceCategory.CLOCKTICK,
                            EventType = "UNIT_CT_FROZEN",
                            Clocktick = Clocktick,
                            ActorUnitId = u.Character != null ? u.Character.Id : u.TokenCode,
                            Reason = "Acúmulo de CT congelado por condição ou incapacitação"
                        };
                        ev.Parameters["ct_before"] = ctBefore.ToString(CultureInfo.InvariantCulture);
                        ev.Parameters["ct_after"] = u.CT.ToString(CultureInfo.InvariantCulture);
                        TraceSink.Emit(ev);
                    }
                    else
                    {
                        var ev = new BattleTraceEvent
                        {
                            Category = TraceCategory.CLOCKTICK,
                            EventType = "UNIT_CT_INCREMENTED",
                            Clocktick = Clocktick,
                            ActorUnitId = u.Character != null ? u.Character.Id : u.TokenCode,
                            Reason = "Incremento de CT por Speed efetiva"
                        };
                        ev.Parameters["ct_before"] = ctBefore.ToString(CultureInfo.InvariantCulture);
                        ev.Parameters["delta_ct"] = deltaCT.ToString(CultureInfo.InvariantCulture);
                        ev.Parameters["ct_after"] = u.CT.ToString(CultureInfo.InvariantCulture);
                        TraceSink.Emit(ev);
                    }
                }
            }

            // FASE 7 — Atualização da fila de turnos elegíveis (Seção 12)
            if (TurnOrderQueue == null) TurnOrderQueue = new List<string>();
            TurnOrderQueue.Clear();
            var eligibleUnits = new List<BattleUnitState>();
            foreach (var u in Units.Values)
            {
                if (u.IsAlive && u.CT >= 100 && !u.HasCondition(StatusCondition.ParalisiaTemporal) && !u.HasCondition(StatusCondition.Petrificacao) && !u.IsKO && !u.HasCondition(StatusCondition.Moribundo))
                {
                    eligibleUnits.Add(u);
                }
            }
            eligibleUnits.Sort(delegate(BattleUnitState a, BattleUnitState b)
            {
                int c = b.CT.CompareTo(a.CT);
                if (c != 0) return c;
                int teamComp = a.TeamId.CompareTo(b.TeamId);
                if (teamComp != 0) return teamComp;
                string idA = a.Character != null ? a.Character.Id : (a.TokenCode ?? "");
                string idB = b.Character != null ? b.Character.Id : (b.TokenCode ?? "");
                return string.CompareOrdinal(idA, idB);
            });
            for (int i = 0; i < eligibleUnits.Count; i++)
            {
                TurnOrderQueue.Add(eligibleUnits[i].Character != null ? eligibleUnits[i].Character.Id : eligibleUnits[i].TokenCode);
            }

            // FASE 8 — Encerramento da fase global e disponibilização dos turnos próprios
            if (TraceSink != null)
            {
                int aliveCount = 0;
                double totalA = 0.0;
                double totalI = 0.0;
                foreach (var u in Units.Values)
                {
                    if (u.IsAlive)
                    {
                        aliveCount++;
                        totalA += u.Character.CurrentMP;
                        totalI += u.Character.CurrentINL;
                    }
                }

                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.CLOCKTICK,
                    EventType = "GLOBAL_CLOCKTICK_END",
                    Clocktick = Clocktick,
                    GlobalRound = GlobalRound,
                    Outcome = TraceOutcome.SUCCESS
                };
                ev.Parameters["alive_units"] = aliveCount.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["bank_b"] = AionsEconomy.BankINL.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["total_a"] = totalA.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["total_i"] = totalI.ToString("F4", CultureInfo.InvariantCulture);
                TraceSink.Emit(ev);
            }

            if (ActiveTurnUnitId == null)
            {
                TryOpenTurnForReadyUnit();
            }
        }

        private void CheckVictoryConditions()
        {
            int team1Alive = 0;
            int team2Alive = 0;
            int team1Total = 0;
            int team2Total = 0;

            foreach (var u in Units.Values)
            {
                if (u.TeamId == 1)
                {
                    team1Total++;
                    if (u.IsAlive && !u.HasCondition(StatusCondition.Petrificacao)) team1Alive++;
                }
                else if (u.TeamId == 2)
                {
                    team2Total++;
                    if (u.IsAlive && !u.HasCondition(StatusCondition.Petrificacao)) team2Alive++;
                }
            }

            BattleState previousState = State;
            if (team1Total > 0 && team2Total > 0)
            {
                if (team1Alive == 0 && team2Alive == 0)
                {
                    State = BattleState.Draw;
                }
                else if (team1Alive > 0 && team2Alive == 0)
                {
                    State = BattleState.FinishedVictoryTeam1;
                }
                else if (team2Alive > 0 && team1Alive == 0)
                {
                    State = BattleState.FinishedVictoryTeam2;
                }
            }

            if ((State == BattleState.FinishedVictoryTeam1 || State == BattleState.FinishedVictoryTeam2 || State == BattleState.Draw) && previousState == BattleState.InProgress)
            {
                ActiveTurnUnitId = null;

                if (TraceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.BATTLE,
                        EventType = "BATTLE_FINISHED",
                        Clocktick = Clocktick,
                        GlobalRound = GlobalRound,
                        Outcome = TraceOutcome.SUCCESS,
                        Reason = "Batalha encerrada com estado terminal: " + State.ToString()
                    };
                    TraceSink.Emit(ev);

                    var logWriter = TraceSink as BattleLogWriter;
                    if (logWriter != null)
                    {
                        var finalSnapshots = new List<UnitInitialSnapshot>();
                        foreach (var kvp in Units)
                        {
                            var u = kvp.Value;
                            var s = new UnitInitialSnapshot
                            {
                                TokenCode = u.TokenCode,
                                UnitId = u.Character.Id,
                                Name = u.Character.Name,
                                TeamId = u.TeamId,
                                CurrentHP = u.Character.CurrentHP,
                                MaxHP = u.Character.MaxHP,
                                CurrentMP = u.Character.CurrentMP,
                                MaxMP = u.Character.MaxMP,
                                CurrentINL = u.Character.CurrentINL
                            };
                            finalSnapshots.Add(s);
                        }
                        logWriter.FinalizeEncounter(State.ToString(), "Batalha encerrada com vitória comprovada pelo motor.", finalSnapshots);
                        logWriter.Flush();
                    }
                }
            }
        }

        public bool TryOpenTurnForReadyUnit()
        {
            CheckVictoryConditions();
            if (State != BattleState.InProgress) return false;
            if (ActiveTurnUnitId != null) return true;

            var readyUnits = new List<BattleUnitState>();
            foreach (var u in Units.Values)
            {
                if (u.IsAlive && u.CT >= 100)
                {
                    // Paralisia Temporal, Petrificação e Moribundo não abrem turno executável (Seção 11)
                    if (!u.HasCondition(StatusCondition.ParalisiaTemporal) &&
                        !u.HasCondition(StatusCondition.Petrificacao) &&
                        !u.HasCondition(StatusCondition.Moribundo) &&
                        !u.IsKO)
                    {
                        readyUnits.Add(u);
                    }
                }
            }

            if (readyUnits.Count == 0) return false;

            // Ordenação: 1. Maior CT absoluto descendente; 2. Menor ID permanente ordinal crescente (Seção 12)
            readyUnits.Sort(delegate(BattleUnitState a, BattleUnitState b)
            {
                int ctComp = b.CT.CompareTo(a.CT);
                if (ctComp != 0) return ctComp;
                int teamComp = a.TeamId.CompareTo(b.TeamId);
                if (teamComp != 0) return teamComp;
                string idA = (a.Character != null && !string.IsNullOrEmpty(a.Character.Id)) ? a.Character.Id : (a.TokenCode ?? "");
                string idB = (b.Character != null && !string.IsNullOrEmpty(b.Character.Id)) ? b.Character.Id : (b.TokenCode ?? "");
                return string.CompareOrdinal(idA, idB);
            });

            var readyUnit = readyUnits[0];
            if (readyUnit.Character.Id != LastActiveUnitId)
            {
                // Reinicia sequência de Procella se outra unidade receber turno
                foreach (var u in Units.Values)
                {
                    u.ProcellaConsecutiveCount = 0;
                }
            }
            LastActiveUnitId = readyUnit.Character.Id;

            ActiveTurnUnitId = readyUnit.Character.Id;
            readyUnit.OwnTurnIndex++;

            readyUnit.TurnStartGridX = readyUnit.GridX;
            readyUnit.TurnStartGridY = readyUnit.GridY;
            readyUnit.HasMovedThisTurn = false;
            readyUnit.HasActedThisTurn = false;

            // Se a unidade estiver com Sono ou Atordoamento, ações são bloqueadas (Seção 11)
            if (readyUnit.HasCondition(StatusCondition.Sono) || readyUnit.HasCondition(StatusCondition.Atordoamento))
            {
                readyUnit.MoveActionsAvailable = 0;
                readyUnit.CombatActionsAvailable = 0;
            }
            else
            {
                readyUnit.MoveActionsAvailable = 1;
                readyUnit.CombatActionsAvailable = 1;
            }
            readyUnit.MoveActionsUsed = 0;
            readyUnit.CombatActionsUsed = 0;

            // Processar recitação dinâmica ativa per Eq. 6 e Opção A (Seção 17)
            if (!string.IsNullOrEmpty(readyUnit.ActiveCastingSkill))
            {
                if (readyUnit.CastCurrentStep < readyUnit.CastTotalTurns - 1)
                {
                    // Avanço para próximo estágio intermediário de recitação
                    readyUnit.CastCurrentStep++;
                    readyUnit.CastRemainingTurns = Math.Max(0, readyUnit.CastTotalTurns - readyUnit.CastCurrentStep);
                    readyUnit.CastingTicksRemaining = readyUnit.CastRemainingTurns;
                    
                    // Decisão Autoral V110: Recitação ocupa ACT
                    readyUnit.CombatActionsUsed = 1;
                    readyUnit.HasActedThisTurn = true;

                    string chant = (readyUnit.ActiveCastFragments != null && readyUnit.ActiveCastFragments.Length >= readyUnit.CastCurrentStep)
                        ? readyUnit.ActiveCastFragments[readyUnit.CastCurrentStep - 1]
                        : GetChantPart(readyUnit.ActiveCastingSkill, readyUnit.CastCurrentStep, readyUnit.CastTotalTurns, readyUnit);

                    readyUnit.ActiveCastCurrentChant = chant;
                    LogCombatAction(string.Format("[RECITAÇÃO {0}/{1}] [{2}] {3} entoa: \"{4}\"",
                        readyUnit.CastCurrentStep, readyUnit.CastTotalTurns, readyUnit.TokenCode, readyUnit.Character.Name, chant));

                    if (TraceSink != null)
                    {
                        var evStage = new BattleTraceEvent
                        {
                            Category = TraceCategory.CASTING,
                            EventType = "CONJURATION_STAGE_ADVANCED",
                            Clocktick = Clocktick,
                            ActorUnitId = readyUnit.Character.Id,
                            Outcome = TraceOutcome.SUCCESS,
                            Reason = string.Format(CultureInfo.InvariantCulture,
                                "Estágio {0}/{1} de {2} concluído no turno próprio. Texto: {3}",
                                readyUnit.CastCurrentStep, readyUnit.CastTotalTurns, readyUnit.ActiveCastingSkill, chant)
                        };
                        evStage.Parameters["step"] = readyUnit.CastCurrentStep.ToString();
                        evStage.Parameters["total_steps"] = readyUnit.CastTotalTurns.ToString();
                        TraceSink.Emit(evStage);
                    }
                }
                else if (readyUnit.CastCurrentStep == readyUnit.CastTotalTurns - 1)
                {
                    // Turno T: Clímax Latino, Pagamento e Ativação!
                    readyUnit.CastCurrentStep = readyUnit.CastTotalTurns;
                    readyUnit.CastRemainingTurns = 0;
                    readyUnit.CastingTicksRemaining = 0;

                    // Decisão Autoral V110: Ativação ocupa ACT
                    readyUnit.CombatActionsUsed = 1;
                    readyUnit.HasActedThisTurn = true;

                    string latinKey = GetLatinKey(readyUnit.ActiveCastingSkill);
                    readyUnit.ActiveCastCurrentChant = latinKey;
                    LogCombatAction(string.Format("[CLÍMAX LATINO {0}/{0}] [{1}] {2} brada: \"{3}\" — DETONAÇÃO!",
                        readyUnit.CastTotalTurns, readyUnit.TokenCode, readyUnit.Character.Name, latinKey));

                    ExecuteCompletedConjuration(readyUnit);
                    readyUnit.ActiveCastingSkill = null;

                    if (TraceSink != null)
                    {
                        var evStage = new BattleTraceEvent
                        {
                            Category = TraceCategory.CASTING,
                            EventType = "CONJURATION_STAGE_ADVANCED",
                            Clocktick = Clocktick,
                            ActorUnitId = readyUnit.Character.Id,
                            Outcome = TraceOutcome.SUCCESS,
                            Reason = string.Format(CultureInfo.InvariantCulture,
                                "Ativação final de {0} executada com chave latina: {1}",
                                readyUnit.ActiveCastingSkill, latinKey)
                        };
                        evStage.Parameters["step"] = readyUnit.CastTotalTurns.ToString();
                        evStage.Parameters["total_steps"] = readyUnit.CastTotalTurns.ToString();
                        TraceSink.Emit(evStage);
                    }
                }
            }

            // Atualizar previsão de execução (EstimatedExecutionTick)
            UpdateEstimatedExecutionTicks();

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.TURN,
                    EventType = "UNIT_TURN_STARTED",
                    Clocktick = Clocktick,
                    ActorUnitId = readyUnit.Character.Id,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture,
                        "Turno de {0} iniciado. CT={1}, OwnTurnIndex={2}, MOVE={3}, ACT={4}",
                        readyUnit.Character.Name, readyUnit.CT, readyUnit.OwnTurnIndex, readyUnit.CanMove, readyUnit.CanAct)
                };
                ev.Parameters["ct_initial"] = readyUnit.CT.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["own_turn_index"] = readyUnit.OwnTurnIndex.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["move_available"] = readyUnit.CanMove.ToString();
                ev.Parameters["act_available"] = readyUnit.CanAct.ToString();
                TraceSink.Emit(ev);
            }

            return true;
        }

        public void UpdateEstimatedExecutionTicks()
        {
            foreach (var u in Units.Values)
            {
                if (!u.IsAlive || string.IsNullOrEmpty(u.ActiveCastingSkill))
                {
                    u.EstimatedExecutionTick = 0;
                    continue;
                }

                int deltaCT = CalculateCTIncrement(u);
                int ticksPerInterval = deltaCT > 0 ? (int)Math.Ceiling(80.0 / deltaCT) : 9999;
                u.EstimatedExecutionTick = Clocktick + (u.CastRemainingStages * ticksPerInterval);
            }
        }

        /// <summary>
        /// Avança clockticks até que alguma unidade atinja CT >= 100 e esteja apta a agir.
        /// Implementa prevenção de loops infinitos / impasse (Seção 23).
        /// </summary>
        public bool AdvanceToNextTurn(int maxTicks = 2000)
        {
            if (State != BattleState.InProgress) return false;
            if (ActiveTurnUnitId == null && TryOpenTurnForReadyUnit()) return true;

            int ticksAdvanced = 0;
            while (ticksAdvanced < maxTicks && State == BattleState.InProgress)
            {
                AdvanceOneClocktick();
                ticksAdvanced++;

                if (ActiveTurnUnitId != null)
                {
                    return true;
                }
            }

            if (ticksAdvanced >= maxTicks && State == BattleState.InProgress)
            {
                LogCombatAction(string.Format("ALERTA: Limite de segurança atingido ({0} ticks sem turnos). Impasse detectado.", maxTicks));
                return false;
            }

            return false;
        }

        private class ForecastUnitSnapshot
        {
            public string UnitId;
            public string UnitName;
            public string TokenCode;
            public int TeamId;
            public int CT;
            public int BaseSpeed;
            public bool HasAceleracao;
            public bool HasLentidao;
            public bool HasVinculumTardum;
            public bool IsFrozen;
            public bool IsAlive;
            public bool IsPassista;
            public string ActiveCastingSkill;
            public int CastTotalTurns;
            public int CastCurrentStep;
            public int CastRemainingTurns;

            public int CalculateEffectiveSpeed()
            {
                if (IsFrozen || !IsAlive) return 0;
                int spd = IsPassista ? BaseSpeed : Math.Min(60, BaseSpeed);
                double mult = 1.0;
                if (HasAceleracao) mult = 1.5;
                else if (HasVinculumTardum) mult = 0.6;
                else if (HasLentidao) mult = 0.5;
                return (int)Math.Round(spd * mult, MidpointRounding.AwayFromZero);
            }
        }

        /// <summary>
        /// Gera a lista de previsão de próximos turnos (AT List) mediante snapshot isolado (Seção 21).
        /// NÃO altera HP, MP, INL, Banco B, CT, RNG nem logs do estado real.
        /// </summary>
        public List<TimelineForecastEntry> GetTimelineForecast(int count = 10, int maxTicks = 120)
        {
            var result = new List<TimelineForecastEntry>();
            if (Units == null || Units.Count == 0) return result;

            var simUnits = new List<ForecastUnitSnapshot>();
            foreach (var kvp in Units)
            {
                var u = kvp.Value;
                if (u.Character == null || !u.IsAlive) continue;

                simUnits.Add(new ForecastUnitSnapshot
                {
                    UnitId = u.Character.Id,
                    UnitName = u.Character.Name,
                    TokenCode = u.TokenCode,
                    TeamId = u.TeamId,
                    CT = u.CT,
                    BaseSpeed = u.Character.Speed,
                    HasAceleracao = u.HasCondition(StatusCondition.Aceleracao),
                    HasLentidao = u.HasCondition(StatusCondition.Lentidao),
                    HasVinculumTardum = u.HasCondition(StatusCondition.VinculumTardum),
                    IsFrozen = u.HasCondition(StatusCondition.ParalisiaTemporal) ||
                               u.HasCondition(StatusCondition.Petrificacao) ||
                               u.HasCondition(StatusCondition.ParalisiaSustentada),
                    IsAlive = u.IsAlive,
                    IsPassista = u.Character.CurrentOficio == OficioId.PassistaDaMorte,
                    ActiveCastingSkill = u.ActiveCastingSkill,
                    CastTotalTurns = u.CastTotalTurns,
                    CastCurrentStep = u.CastCurrentStep,
                    CastRemainingTurns = u.CastRemainingTurns
                });
            }

            int simTick = Clocktick;
            int simTurnCounter = 0;

            for (int step = 0; step < maxTicks && result.Count < count; step++)
            {
                var ready = new List<ForecastUnitSnapshot>();
                foreach (var su in simUnits)
                {
                    if (su.IsAlive && !su.IsFrozen && su.CT >= 100)
                    {
                        ready.Add(su);
                    }
                }

                if (ready.Count > 0)
                {
                    ready.Sort(delegate(ForecastUnitSnapshot a, ForecastUnitSnapshot b)
                    {
                        int c = b.CT.CompareTo(a.CT);
                        if (c != 0) return c;
                        return string.CompareOrdinal(a.UnitId, b.UnitId);
                    });

                    foreach (var su in ready)
                    {
                        if (result.Count >= count) break;
                        simTurnCounter++;

                        bool isCasting = !string.IsNullOrEmpty(su.ActiveCastingSkill);
                        int currentStep = su.CastCurrentStep;
                        bool isActivation = false;
                        string premise = "Premissa: MOVE+ACT (100 CT)";
                        int c_ct = 100;

                        if (isCasting)
                        {
                            currentStep++;
                            su.CastCurrentStep = currentStep;
                            isActivation = (currentStep >= su.CastTotalTurns);
                            if (isActivation)
                            {
                                su.ActiveCastingSkill = null;
                            }
                            premise = isActivation ? "Ativação: Chave Latina + ACT (80 CT)" : string.Format("Recitação Etapa {0}/{1} (80 CT)", currentStep, su.CastTotalTurns);
                            c_ct = 80;
                        }

                        result.Add(new TimelineForecastEntry
                        {
                            UnitId = su.UnitId,
                            UnitName = su.UnitName,
                            TokenCode = su.TokenCode,
                            TeamId = su.TeamId,
                            CurrentCT = su.CT,
                            EffectiveSpeed = su.CalculateEffectiveSpeed(),
                            TicksRemaining = Math.Max(0, simTick - Clocktick),
                            PredictedTick = simTick,
                            ForecastTurnIndex = simTurnCounter,
                            IsCasting = isCasting,
                            CastingSkill = isCasting ? (su.ActiveCastingSkill ?? "Ativação") : null,
                            CastStage = currentStep,
                            CastTotalStages = su.CastTotalTurns,
                            IsActivationStep = isActivation,
                            EstimatedCT = su.CT,
                            ActionPremise = premise
                        });

                        int gross = Math.Max(0, su.CT - c_ct);
                        su.CT = Math.Min(60, gross);
                    }
                }
                else
                {
                    simTick++;
                    foreach (var su in simUnits)
                    {
                        if (su.IsAlive && !su.IsFrozen)
                        {
                            su.CT += su.CalculateEffectiveSpeed();
                        }
                    }
                }
            }

            return result;
        }

        public List<TimelineForecastEntry> GetTimeline(int count = 8)
        {
            var forecast = GetTimelineForecast(count);
            if (forecast != null && forecast.Count > 0)
            {
                return forecast;
            }

            // Fallback simples
            var list = new List<TimelineForecastEntry>();
            if (Units == null) return list;

            foreach (var kvp in Units)
            {
                var u = kvp.Value;
                if (!u.IsAlive || u.HasCondition(StatusCondition.ParalisiaTemporal) || u.HasCondition(StatusCondition.Petrificacao)) continue;

                int effSpeed = CalculateCTIncrement(u);
                int needed = 100 - u.CT;
                int ticks = (needed > 0 && effSpeed > 0) ? (int)Math.Ceiling((double)needed / effSpeed) : 0;

                list.Add(new TimelineForecastEntry
                {
                    UnitId = u.Character != null ? u.Character.Id : kvp.Key,
                    UnitName = u.Character != null ? u.Character.Name : kvp.Key,
                    TokenCode = u.TokenCode,
                    TeamId = u.TeamId,
                    CurrentCT = u.CT,
                    EffectiveSpeed = effSpeed,
                    TicksRemaining = ticks,
                    PredictedTick = Clocktick + ticks,
                    EstimatedCT = u.CT,
                    ActionPremise = "Premissa padrão 100 CT"
                });
            }

            list.Sort(delegate(TimelineForecastEntry a, TimelineForecastEntry b)
            {
                int cmp = a.PredictedTick.CompareTo(b.PredictedTick);
                if (cmp != 0) return cmp;
                return b.EffectiveSpeed.CompareTo(a.EffectiveSpeed);
            });

            if (list.Count > count)
            {
                list.RemoveRange(count, list.Count - count);
            }
            return list;
        }

        // ====================================================================
        // COMANDOS DE BATALHA (Seção 13)
        // ====================================================================

        public bool CommandMove(string unitId, int targetX, int targetY, out string reason)
        {
            if (State != BattleState.InProgress)
            {
                reason = "Batalha não está em progresso.";
                return false;
            }

            if (ActiveTurnUnitId != unitId)
            {
                reason = "Não é o turno próprio desta unidade.";
                return false;
            }

            BattleUnitState unit;
            if (!Units.TryGetValue(unitId, out unit) || !unit.IsAlive)
            {
                reason = "Unidade inexistente ou incapacitada.";
                return false;
            }

            if (!unit.CanMove)
            {
                reason = "A unidade não possui permissão de Movimento (MOVE) disponível neste turno (ou está impedida por condição).";
                return false;
            }

            if (unit.HasCondition(StatusCondition.Imobilizar) || unit.HasCondition(StatusCondition.Sono) || unit.HasCondition(StatusCondition.Petrificacao))
            {
                reason = "Condição impeditiva impede movimentação.";
                return false;
            }

            bool isNaga = (unit.Character.OriginalRace == RaceType.Naga);
            var enemyCoords = new HashSet<string>();
            foreach (var kvp in Units)
            {
                if (kvp.Value.IsAlive && kvp.Value.TeamId != unit.TeamId)
                {
                    enemyCoords.Add(kvp.Value.GridX + "," + kvp.Value.GridY);
                }
            }
            var validMoves = Board.FindValidMoveTargets(unit.GridX, unit.GridY, unit.Character.Move, unit.Character.Jump, isNaga, enemyCoords);

            TacticalGridCell targetCell = null;
            for (int i = 0; i < validMoves.Count; i++)
            {
                if (validMoves[i].X == targetX && validMoves[i].Y == targetY)
                {
                    targetCell = validMoves[i];
                    break;
                }
            }

            if (targetCell == null)
            {
                reason = "Quadrado de destino fora do alcance ou bloqueado.";
                return false;
            }

            // Executar movimento
            Board.ClearOccupant(unit.GridX, unit.GridY);
            unit.GridX = targetX;
            unit.GridY = targetY;
            Board.SetOccupant(targetX, targetY, unitId);
            unit.HasMovedThisTurn = true;
            unit.MoveActionsUsed++;
            reason = "Movimento realizado com sucesso.";

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.MOVEMENT,
                    EventType = "UNIT_MOVED",
                    Clocktick = Clocktick,
                    ActorUnitId = unitId,
                    Position = targetCell.ChessCoordinate,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Unidade moveu para {0}", targetCell.ChessCoordinate)
                };
                TraceSink.Emit(ev);
            }

            // Avaliação de passivas de movimento (Seção 14)
            EvaluatePassivesQueue("MOVEMENT_PERFORMED", unit, null, "EV_MOVE_" + Clocktick);

            return true;
        }

        public static FacingDirection GetRelativeFacing(int ax, int ay, int dx, int dy, UnitFacing8 defFacing)
        {
            int vx = ax - dx;
            int vy = ay - dy;

            int fx = 0, fy = 0;
            switch (defFacing)
            {
                case UnitFacing8.North:     fx = 0; fy = 1; break;
                case UnitFacing8.NorthEast: fx = 1; fy = 1; break;
                case UnitFacing8.East:      fx = 1; fy = 0; break;
                case UnitFacing8.SouthEast: fx = 1; fy = -1; break;
                case UnitFacing8.South:     fx = 0; fy = -1; break;
                case UnitFacing8.SouthWest: fx = -1; fy = -1; break;
                case UnitFacing8.West:      fx = -1; fy = 0; break;
                case UnitFacing8.NorthWest: fx = -1; fy = 1; break;
            }

            int dot = (vx * fx) + (vy * fy);
            if (dot > 0) return FacingDirection.Front;
            if (dot < 0) return FacingDirection.Back;
            return FacingDirection.Side;
        }

        public AttackPreviewResult PreviewAttack(string attackerId, string defenderId)
        {
            BattleUnitState attacker, defender;
            if (!Units.TryGetValue(attackerId, out attacker) || !Units.TryGetValue(defenderId, out defender))
            {
                return null;
            }

            var res = new AttackPreviewResult
            {
                AttackerId = attackerId,
                DefenderId = defenderId
            };

            // Dano bruto por família de arma (REV3 Seção 7)
            int grossDamage = 0;
            var wpItem = attacker.Character.EquippedRightHand;
            int weaponPower = (wpItem != null && wpItem.WeaponPower > 0) ? wpItem.WeaponPower : attacker.Character.WP_R;
            if (weaponPower <= 0) weaponPower = Math.Max(1, (int)Math.Round(attacker.Character.PA * 0.2));

            SfNL.Core.Items.WeaponType wKind = (wpItem != null) ? wpItem.WeaponKind : SfNL.Core.Items.WeaponType.Espada;
            switch (wKind)
            {
                case SfNL.Core.Items.WeaponType.Espada:
                case SfNL.Core.Items.WeaponType.GraEspada:
                case SfNL.Core.Items.WeaponType.Katana:
                    grossDamage = attacker.Character.PA * weaponPower;
                    break;
                case SfNL.Core.Items.WeaponType.Machado:
                case SfNL.Core.Items.WeaponType.Mangual:
                case SfNL.Core.Items.WeaponType.Maca:
                    grossDamage = attacker.Character.PA * weaponPower;
                    break;
                case SfNL.Core.Items.WeaponType.Arco:
                case SfNL.Core.Items.WeaponType.Besta:
                    grossDamage = (int)Math.Round(((attacker.Character.PA + attacker.Character.Speed) / 2.0) * weaponPower);
                    break;
                case SfNL.Core.Items.WeaponType.Adaga:
                    grossDamage = (int)Math.Round(((attacker.Character.PA + attacker.Character.Speed) / 2.0) * weaponPower);
                    break;
                case SfNL.Core.Items.WeaponType.Cajado:
                case SfNL.Core.Items.WeaponType.Varinha:
                    grossDamage = attacker.Character.MA * weaponPower;
                    break;
                case SfNL.Core.Items.WeaponType.Desarmado:
                default:
                    grossDamage = attacker.Character.PA * Math.Max(1, (int)Math.Round(attacker.Character.PA * 0.2));
                    break;
            }
            if (grossDamage < 1) grossDamage = 1;
            res.GrossDamage = grossDamage;

            // Direcionalidade
            FacingDirection facing = GetRelativeFacing(attacker.GridX, attacker.GridY, defender.GridX, defender.GridY, defender.Facing);
            res.FacingRelative = facing.ToString();

            // Evasões elegíveis (Eq. 105)
            res.WeaponEvade = (facing == FacingDirection.Back || facing == FacingDirection.Side) ? 0 : defender.Character.WeaponEvade;
            res.ClassEvade = (facing == FacingDirection.Back) ? 0 : defender.Character.ClassEvade;
            res.ShieldEvade = (facing == FacingDirection.Back) ? 0 : (facing == FacingDirection.Side) ? (defender.Character.ShieldPhysicalEvade / 2) : defender.Character.ShieldPhysicalEvade;
            res.AccessoryEvade = defender.Character.AccessoryEvade;

            // Precisão (Cegueira -50%)
            int baseHit = 100;
            if (attacker.HasCondition(StatusCondition.Cegueira)) baseHit -= 50;
            res.HitChancePercent = Math.Max(0, baseHit);

            // Defesa e mitigações
            res.DefenderDEF = defender.Character.PhysicalDefensePoints;
            res.NaturalMitigation = defender.Character.NaturalDamageMitigation;
            res.ArmorMitigation = (defender.Character.EquippedBody != null) ? defender.Character.EquippedBody.PhysicalMitigationPercent : 0.0;
            res.SkillMitigation = 0.0;

            // Multiplicador elemental
            double elemMult = ElementalMatrix.GetMultiplier(attacker.Character.WeaponElement, defender.Character.InnateElement);
            res.ElementalMultiplier = elemMult;

            // Dano líquido previsto via Eq. 53
            res.EstimatedLiquidDamage = CombatFormulas.CalculateLiquidDamageEq53(
                grossDamage,
                res.DefenderDEF,
                (float)res.NaturalMitigation,
                (float)res.ArmorMitigation,
                (float)res.SkillMitigation,
                (float)elemMult);

            return res;
        }

        public bool CommandAttack(string attackerId, string defenderId, out string reason)
        {
            if (State != BattleState.InProgress)
            {
                reason = "Batalha não está em progresso.";
                return false;
            }

            if (ActiveTurnUnitId != attackerId)
            {
                reason = "Não é o turno do atacante.";
                return false;
            }

            BattleUnitState attacker, defender;
            if (!Units.TryGetValue(attackerId, out attacker) || !Units.TryGetValue(defenderId, out defender))
            {
                reason = "Atacante ou defensor inexistente.";
                return false;
            }

            if (!attacker.IsAlive || !defender.IsAlive)
            {
                reason = "Unidade atacante ou defensora incapacitada.";
                return false;
            }

            if (!attacker.CanAct)
            {
                reason = "A unidade não possui permissão de Combate (ACT) disponível neste turno (ou está impedida por condição).";
                return false;
            }

                        // Distancia (Arqueiro alcanca ate 5 quadrados)
            int dist = Math.Abs(attacker.GridX - defender.GridX) + Math.Abs(attacker.GridY - defender.GridY);
            int range = (attacker.Character.CurrentOficio == OficioId.Arqueiro) ? 5 : 1;
            if (dist > range)
            {
                reason = "Alvo fora de alcance para o ataque da unidade.";
                return false;
            }

            var preview = PreviewAttack(attackerId, defenderId);

            // Checagem de acerto (com Cegueira)
            int hitRoll = Rng.Next(0, 100, "HIT_CHECK", attackerId, Clocktick);
            if (hitRoll >= preview.HitChancePercent)
            {
                reason = "Ataque errou o alvo (Precisão).";
                LogCombatAction(string.Format("[ERRO DE PRECISÃO] [{0}] {1} errou o ataque contra [{2}] {3} (Chance: {4}% | Sorteio: {5})!",
                    attacker.TokenCode, attacker.Character.Name, defender.TokenCode, defender.Character.Name, preview.HitChancePercent, hitRoll));
                attacker.HasActedThisTurn = true;
                attacker.CombatActionsUsed++;
                return true;
            }

            // Checagem de acerto crítico (REV3 Seção 7)
            int critRoll = Rng.Next(0, 100, "CRITICAL_CHECK", attackerId, Clocktick);
            bool isCrit = (critRoll < 5); // 5% chance base
            int effGrossDamage = preview.GrossDamage;
            if (isCrit)
            {
                effGrossDamage = (int)Math.Round(effGrossDamage * 1.5);
                LogCombatAction(string.Format("[GOLPE CRÍTICO!] [{0}] {1} desferiu um ataque crítico (1.5x)!", attacker.TokenCode, attacker.Character.Name));
            }

            // Checagem de evasão sequencial instrumentada Eq. 105 (W -> C -> S -> A - REV3 Seção 8)
            FacingDirection facing = (FacingDirection)Enum.Parse(typeof(FacingDirection), preview.FacingRelative);
            string evadedBy = null;
            bool evaded = false;
            bool isInc = defender.HasCondition(StatusCondition.Sono) || defender.HasCondition(StatusCondition.Petrificacao) || !defender.IsAlive;
            if (!isInc)
            {
                int effW = (facing == FacingDirection.Front) ? Math.Max(0, defender.Character.WeaponEvade) : 0;
                int effC = (facing == FacingDirection.Front) ? Math.Max(0, defender.Character.ClassEvade) : (facing == FacingDirection.Side ? (defender.Character.ClassEvade / 2) : 0);
                int effS = (facing == FacingDirection.Front) ? Math.Max(0, defender.Character.ShieldPhysicalEvade) : (facing == FacingDirection.Side ? (defender.Character.ShieldPhysicalEvade / 2) : 0);
                int effA = Math.Max(0, defender.Character.AccessoryEvade);

                if (effW > 0 && Rng.Next(0, 100, "EVASION_WEAPON", defenderId, Clocktick) < effW) { evaded = true; evadedBy = "Arma (W-EV " + effW + "%)"; }
                else if (effC > 0 && Rng.Next(0, 100, "EVASION_CLASS", defenderId, Clocktick) < effC) { evaded = true; evadedBy = "Classe (C-EV " + effC + "%)"; }
                else if (effS > 0 && Rng.Next(0, 100, "EVASION_SHIELD", defenderId, Clocktick) < effS) { evaded = true; evadedBy = "Escudo (S-EV " + effS + "%)"; }
                else if (effA > 0 && Rng.Next(0, 100, "EVASION_ACCESSORY", defenderId, Clocktick) < effA) { evaded = true; evadedBy = "Acessório (A-EV " + effA + "%)"; }
            }

            if (TraceSink != null)
            {
                var evEv = new BattleTraceEvent
                {
                    Category = TraceCategory.DAMAGE,
                    EventType = "EVASION_CHECK",
                    Clocktick = Clocktick,
                    ActorUnitId = defenderId,
                    Outcome = evaded ? TraceOutcome.SUCCESS : TraceOutcome.REJECTED,
                    Reason = evaded ? ("Evadido por " + evadedBy) : "Golpe conectado"
                };
                evEv.Parameters["evaded"] = evaded.ToString();
                evEv.Parameters["evaded_by"] = evadedBy ?? "None";
                TraceSink.Emit(evEv);
            }

            if (evaded)
            {
                reason = "Ataque foi evadido por " + evadedBy;
                LogCombatAction(string.Format("[EVASÃO] [{0}] {1} tentou atacar [{2}] {3}, mas o golpe foi evadido por {4}!",
                    attacker.TokenCode, attacker.Character.Name, defender.TokenCode, defender.Character.Name, evadedBy));
                attacker.HasActedThisTurn = true;
                attacker.CombatActionsUsed++;
                return true;
            }

            // Dano líquido via Eq. 53
            int liquidDamage = CombatFormulas.CalculateLiquidDamageEq53(
                effGrossDamage,
                preview.DefenderDEF,
                (float)preview.NaturalMitigation,
                (float)preview.ArmorMitigation,
                (float)preview.SkillMitigation,
                (float)preview.ElementalMultiplier);
            int hpBefore = defender.Character.CurrentHP;
            defender.Character.CurrentHP = Math.Max(0, defender.Character.CurrentHP - liquidDamage);
            int hpAfter = defender.Character.CurrentHP;

            LogCombatAction(string.Format("[ATAQUE FÍSICO] [{0}] {1} atacou [{2}] {3} ({4}): Dano Bruto {5}{6} · Defesa -{7} · Mult. {8:F2}x = {9} Dano Líquido | HP: {10} -> {11} (Restante: {11}/{12})",
                attacker.TokenCode, attacker.Character.Name, defender.TokenCode, defender.Character.Name, preview.FacingRelative,
                effGrossDamage, (isCrit ? " [CRÍTICO]" : ""), preview.DefenderDEF, preview.ElementalMultiplier, liquidDamage, hpBefore, hpAfter, defender.Character.MaxHP));

            // Avaliação de passivas de reação (Seção 14)
            EvaluatePassivesQueue("PHYSICAL_ATTACK", attacker, defender, "EV_ATK_" + Clocktick);

            // Se defensor estava dormindo, acorda ao receber dano físico
            if (defender.HasCondition(StatusCondition.Sono))
            {
                defender.RemoveCondition(StatusCondition.Sono);
            }

            attacker.HasActedThisTurn = true;
            attacker.CombatActionsUsed++;
            reason = string.Format(CultureInfo.InvariantCulture, "Ataque acertou! Dano líquido: {0}. HP Defensor: {1}->{2}", liquidDamage, hpBefore, hpAfter);

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.DAMAGE,
                    EventType = "PHYSICAL_ATTACK_EXECUTED",
                    Clocktick = Clocktick,
                    ActorUnitId = attackerId,
                    FinalValue = liquidDamage,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = reason
                };
                ev.TargetUnitIds.Add(defenderId);
                TraceSink.Emit(ev);
            }

            // Verificar se defensor foi a KO
            if (defender.Character.CurrentHP <= 0)
            {
                defender.Character.EnterKOCondition();
                defender.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, defender.Character, null, 999, 1f, "KO", Clocktick));
                LogCombatAction(string.Format("[INCAPACITAÇÃO / KO] [{0}] {1} foi abatido e entra em estado Moribundo!",
                    defender.TokenCode, defender.Character.Name));
            }

            CheckVictoryConditions();
            return true;
        }

        public bool CommandEndTurn(string unitId, out string reason)
        {
            if (ActiveTurnUnitId != unitId)
            {
                reason = "Não é o turno desta unidade.";
                return false;
            }

            BattleUnitState unit;
            if (!Units.TryGetValue(unitId, out unit))
            {
                reason = "Unidade não encontrada.";
                return false;
            }

            // Processar efeitos de fim de turno próprio: Veneno (COND-12)
            if (unit.HasCondition(StatusCondition.Veneno))
            {
                // COND-12: D_veneno = floor(HPmax_ef / 8 * M18(Veneno, inato_alvo) * produto(1 - redução_específica))
                // Dano-base de 12,5% (HPmax_ef / 8) antes de modificadores da Matriz 18x18
                double basePoison = Math.Floor((double)unit.Character.MaxHP / 8.0);
                float m18 = ElementalMatrix.GetMultiplier(ElementType.Veneno, unit.Character.InnateElement);
                int poisonDmg = (int)Math.Floor(basePoison * m18);

                if (poisonDmg > 0)
                {
                    unit.Character.CurrentHP = Math.Max(0, unit.Character.CurrentHP - poisonDmg);
                    if (unit.Character.CurrentHP <= 0)
                    {
                        unit.Character.EnterKOCondition();
                    }
                }
                else if (poisonDmg < 0)
                {
                    // Absorção de Veneno (cura HP)
                    unit.Character.CurrentHP = Math.Min(unit.Character.MaxHP, unit.Character.CurrentHP - poisonDmg);
                }

                if (TraceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.DAMAGE,
                        EventType = "TURN_END_POISON_DAMAGE",
                        Clocktick = Clocktick,
                        ActorUnitId = unitId,
                        FinalValue = poisonDmg,
                        Reason = string.Format(CultureInfo.InvariantCulture,
                            "Dano de Veneno COND-12: base={0:F0} (12.5% MaxHP={1}), M18(Veneno, {2})={3:F1}, DanoFinal={4}",
                            basePoison, unit.Character.MaxHP, unit.Character.InnateElement, m18, poisonDmg)
                    };
                    TraceSink.Emit(ev);
                }
            }

            // Economia de Ações e CT Residual Homologados SfNL V110 (Eq. 128 / Seções 14 e 15):
            // C_CT = 60 + 20M + 20U
            // R = max(0, UnitCT_antes - C_CT)
            // UnitCT_final = min(60, R)
            // Descarte = max(0, R - 60)
            int ctInitial = unit.CT;
            int m = (unit.MoveActionsUsed > 0) ? 1 : 0;
            int u = (unit.CombatActionsUsed > 0) ? 1 : 0;

            int c_ct = 60 + 20 * m + 20 * u;
            int grossResidual = Math.Max(0, ctInitial - c_ct);
            int finalResidual = grossResidual;
            int discardedByCap = 0;

            if (unit.IsProcellaTurn)
            {
                unit.IsProcellaTurn = false;
                unit.ProcellaConsecutiveCount++;
                int ctResidual = Math.Max(0, ctInitial - 100);
                int effSpeed = CalculateCTIncrement(unit);
                int bonus = (unit.ProcellaConsecutiveCount == 1) ? 50 : (unit.ProcellaConsecutiveCount == 2) ? 40 : 0;

                if (unit.ProcellaConsecutiveCount >= 3)
                {
                    finalResidual = 0;
                    unit.Character.CurrentMP = 0;
                    var acc = AionsEconomy.GetAccount(unitId);
                    if (acc != null) acc.A = 0;
                    unit.ProcellaConsecutiveCount = 0;
                }
                else
                {
                    finalResidual = ctResidual + effSpeed + bonus;
                }
                discardedByCap = 0;
            }
            else if (unit.IsProcellaConsecutiveSpecial)
            {
                finalResidual = unit.ProcellaCalculatedResidual;
                discardedByCap = 0;
            }
            else
            {
                // Regra Homologada V110 Eq. 128
                finalResidual = Math.Min(60, grossResidual);
                discardedByCap = Math.Max(0, grossResidual - 60);
            }

            unit.CT = finalResidual;
            unit.Character.CurrentCT = unit.CT;
            unit.MoveActionsUsed = 0;
            unit.CombatActionsUsed = 0;
            ActiveTurnUnitId = null;

            if (TraceSink != null)
            {
                var evDeduct = new BattleTraceEvent
                {
                    Category = TraceCategory.TURN,
                    EventType = "UNIT_CT_DEDUCTED",
                    Clocktick = Clocktick,
                    ActorUnitId = unitId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture,
                        "Dedução de CT Eq. 128: Inicial={0}, Custo={1} (M={2}, U={3}), ResidualBruto={4}, Final={5}, Descarte={6}",
                        ctInitial, c_ct, m, u, grossResidual, finalResidual, discardedByCap)
                };
                evDeduct.Parameters["ct_initial"] = ctInitial.ToString(CultureInfo.InvariantCulture);
                evDeduct.Parameters["ct_cost"] = c_ct.ToString(CultureInfo.InvariantCulture);
                evDeduct.Parameters["m_move"] = m.ToString();
                evDeduct.Parameters["u_act"] = u.ToString();
                evDeduct.Parameters["residual_gross"] = grossResidual.ToString(CultureInfo.InvariantCulture);
                evDeduct.Parameters["residual_final"] = finalResidual.ToString(CultureInfo.InvariantCulture);
                evDeduct.Parameters["discarded_by_cap"] = discardedByCap.ToString(CultureInfo.InvariantCulture);
                TraceSink.Emit(evDeduct);

                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.TURN,
                    EventType = "UNIT_TURN_ENDED",
                    Clocktick = Clocktick,
                    ActorUnitId = unitId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture,
                        "Turno de {0} encerrado. Ações: Move={1}, Act={2}. CT: {3}->{4} (Custo={5}, Descarte={6}). Orientação final={7}",
                        unit.Character.Name, m == 1, u == 1, ctInitial, unit.CT, c_ct, discardedByCap, unit.Facing)
                };
                ev.Parameters["ct_initial"] = ctInitial.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["ct_spent"] = c_ct.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["ct_refund"] = (100 - c_ct).ToString(CultureInfo.InvariantCulture);
                ev.Parameters["ct_final"] = unit.CT.ToString(CultureInfo.InvariantCulture);
                ev.Parameters["move_used"] = (m == 1).ToString();
                ev.Parameters["act_used"] = (u == 1).ToString();
                ev.Parameters["facing_final"] = unit.Facing.ToString();
                TraceSink.Emit(ev);
            }

            // Se houver outra unidade pronta para agir no mesmo Clocktick, abre seu turno imediatamente
            if (State == BattleState.InProgress)
            {
                if (!TryOpenTurnForReadyUnit() && AutoAdvanceTimeline)
                {
                    AdvanceToNextTurn();
                }
            }

            reason = "Turno finalizado com sucesso.";
            return true;
        }

        /// <summary>
        /// Finaliza o turno permitindo ao jogador definir a orientação final do personagem (N, S, E, W).
        /// </summary>
        public bool CommandEndTurn(string unitId, UnitFacing8? newFacing, out string reason)
        {
            if (newFacing.HasValue)
            {
                BattleUnitState u;
                if (Units.TryGetValue(unitId, out u))
                {
                    u.Facing = newFacing.Value;
                }
            }
            return CommandEndTurn(unitId, out reason);
        }

        /// <summary>
        /// Desfaz o movimento do turno corrente se o jogador ainda não realizou uma ação (Estilo FFT).
        /// </summary>
        public bool CommandUndoMove(string unitId, out string reason)
        {
            if (State != BattleState.InProgress)
            {
                reason = "Batalha não está em progresso.";
                return false;
            }
            if (ActiveTurnUnitId != unitId)
            {
                reason = "Não é o turno próprio desta unidade.";
                return false;
            }
            BattleUnitState unit;
            if (!Units.TryGetValue(unitId, out unit) || !unit.IsAlive)
            {
                reason = "Unidade inexistente ou incapacitada.";
                return false;
            }
            if (!unit.HasMovedThisTurn)
            {
                reason = "A unidade ainda não se movimentou neste turno.";
                return false;
            }
            if (unit.HasActedThisTurn)
            {
                reason = "Não é possível desfazer o movimento após agir.";
                return false;
            }

            Board.ClearOccupant(unit.GridX, unit.GridY);
            unit.GridX = unit.TurnStartGridX;
            unit.GridY = unit.TurnStartGridY;
            Board.SetOccupant(unit.GridX, unit.GridY, unitId);
            unit.HasMovedThisTurn = false;
            if (unit.MoveActionsUsed > 0) unit.MoveActionsUsed--;
            reason = "Movimento desfeito com sucesso.";

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.MOVEMENT,
                    EventType = "UNIT_MOVE_UNDONE",
                    Clocktick = Clocktick,
                    ActorUnitId = unitId,
                    Position = Board.GetCell(unit.GridX, unit.GridY).ChessCoordinate,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = "Movimento revertido para a coordenada inicial do turno."
                };
                TraceSink.Emit(ev);
            }

            return true;
        }

        // ================================================================
        // CATÁLOGO DE HABILIDADES, ALCANCE E GEOMETRIAS DE AoE (CORE)
        // ================================================================
        private readonly Dictionary<string, SkillDefinition> m_skillsCatalog = new Dictionary<string, SkillDefinition>(StringComparer.OrdinalIgnoreCase);

        private void InitializeSkillsCatalog()
        {
            m_skillsCatalog["Ataque Físico"] = new SkillDefinition
            {
                Name = "Ataque Físico",
                LatinName = "Ictus",
                JobOrigin = OficioId.Soldado,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                AoEVerticalTolerance = 1,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = false,
                CanTargetEnemies = true,
                RequiresLineOfSight = true,
                CostAions = 0,
                ChargeTicks = 0,
                Element = ElementType.Fisico,
                Power = 15,
                IsImplemented = true
            };

            m_skillsCatalog["Ignis Orbis!"] = new SkillDefinition
            {
                Name = "Ignis Orbis!",
                LatinName = "Ignis Orbis!",
                JobOrigin = OficioId.Mago,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 24,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 24,
                ChargeTicks = 2,
                Element = ElementType.Fogo,
                ConditionApplied = null,
                ConditionDuration = 0,
                Power = 18,
                IsImplemented = true
            };

            m_skillsCatalog["Ventus Orbis!"] = new SkillDefinition
            {
                Name = "Ventus Orbis!",
                LatinName = "Ventus Orbis!",
                JobOrigin = OficioId.Mago,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 22,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 22,
                ChargeTicks = 2,
                Element = ElementType.Vento,
                ConditionApplied = StatusCondition.Silencio,
                ConditionDuration = 8,
                Power = 15,
                IsImplemented = true
            };

            m_skillsCatalog["Glacie Orbis!"] = new SkillDefinition
            {
                Name = "Glacie Orbis!",
                LatinName = "Glacie Orbis!",
                JobOrigin = OficioId.Mago,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 26,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 26,
                ChargeTicks = 2,
                Element = ElementType.Gelo,
                ConditionApplied = StatusCondition.FrioPeriodico,
                ConditionDuration = 3,
                Power = 15,
                IsImplemented = true
            };

            m_skillsCatalog["Tria Dono"] = new SkillDefinition
            {
                Name = "Tria Dono",
                LatinName = "Tria Dono",
                JobOrigin = OficioId.Escudeiro,
                JobGrade = 3,
                Weight = 1,
                BaseCost = 15,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 3,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Cross,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 15,
                ChargeTicks = 1,
                Element = ElementType.Agua,
                IsHeal = true,
                Power = 20,
                IsImplemented = true
            };

            // === SOLDADO: Encantamentos de Ofício (G1, G5) + Passivas (G2, G3, G4) ===
            m_skillsCatalog["Ferrum Custodiat!"] = new SkillDefinition
            {
                Name = "Ferrum Custodiat!",
                LatinName = "Ferrum Custodiat!",
                JobOrigin = OficioId.Soldado,
                JobGrade = 1,
                Weight = 1,
                BaseCost = 0,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 0,
                ChargeTicks = 0,
                Element = ElementType.None,
                ConditionApplied = StatusCondition.Protect,
                ConditionDuration = 3,
                Power = 0,
                IsBuff = true,
                IsImplemented = true
            };
            m_skillsCatalog["Ferrum Custodiat"] = m_skillsCatalog["Ferrum Custodiat!"];

            m_skillsCatalog["Vulnus Differatur!"] = new SkillDefinition
            {
                Name = "Vulnus Differatur!",
                LatinName = "Vulnus Differatur!",
                JobOrigin = OficioId.Soldado,
                JobGrade = 5,
                Weight = 3,
                BaseCost = 14,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = false,
                CanTargetEnemies = true,
                CostAions = 14,
                ChargeTicks = 0,
                Element = ElementType.Fisico,
                ConditionApplied = StatusCondition.Hemorragia,
                ConditionDuration = 1,
                Power = 14,
                IsImplemented = true
            };

            m_skillsCatalog["Tela Repellantur!"] = new SkillDefinition
            {
                Name = "Tela Repellantur!",
                LatinName = "Tela Repellantur!",
                JobOrigin = OficioId.Soldado,
                JobGrade = 2,
                Weight = 2,
                BaseCost = 0,
                SlotType = "Suporte",
                Power = 0,
                IsBuff = true,
                TriggerCondition = "PHYSICAL_ATTACK_EXECUTED",
                TriggerChance = 35.0,
                IsImplemented = true
            };

            m_skillsCatalog["Vis Exhauriatur!"] = new SkillDefinition
            {
                Name = "Vis Exhauriatur!",
                LatinName = "Vis Exhauriatur!",
                JobOrigin = OficioId.Soldado,
                JobGrade = 3,
                Weight = 3,
                BaseCost = 0,
                SlotType = "Aura",
                Power = 0,
                IsBuff = true,
                TriggerCondition = "PHYSICAL_ATTACK_EXECUTED",
                TriggerChance = 25.0,
                IsImplemented = true
            };

            m_skillsCatalog["Passus Celerior!"] = new SkillDefinition
            {
                Name = "Passus Celerior!",
                LatinName = "Passus Celerior!",
                JobOrigin = OficioId.Soldado,
                JobGrade = 4,
                Weight = 1,
                BaseCost = 0,
                SlotType = "Movimento",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                Power = 0,
                IsBuff = true,
                TriggerCondition = "MOVEMENT_EXECUTED",
                TriggerChance = 100.0,
                IsImplemented = true
            };
            m_skillsCatalog["Passus Celerior"] = m_skillsCatalog["Passus Celerior!"];

            // === ESCUDEIRO: Rima Ostende (G1 Ofício) + Orbis Sarcinae (G2 Suporte) ===
            m_skillsCatalog["Rima Ostende"] = new SkillDefinition
            {
                Name = "Rima Ostende",
                LatinName = "Rima Ostende",
                JobOrigin = OficioId.Escudeiro,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 8,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 8,
                ChargeTicks = 0,
                Element = ElementType.None,
                Power = 0,
                IsBuff = true,
                IsImplemented = true
            };

            m_skillsCatalog["Orbis Sarcinae"] = new SkillDefinition
            {
                Name = "Orbis Sarcinae",
                LatinName = "Orbis Sarcinae",
                JobOrigin = OficioId.Escudeiro,
                JobGrade = 2,
                Weight = 5,
                BaseCost = 0,
                SlotType = "Suporte",
                Power = 0,
                IsBuff = true,
                TriggerCondition = "AION_TRANSACTION",
                TriggerChance = 100.0,
                IsImplemented = true
            };

            m_skillsCatalog["Defensa Parantis"] = new SkillDefinition
            {
                Name = "Defensa Parantis",
                LatinName = "Defensa Parantis",
                JobOrigin = OficioId.Escudeiro,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Reação",
                Power = 0,
                IsBuff = true,
                TriggerCondition = "PHYSICAL_ATTACK_EXECUTED",
                TriggerChance = 35.0,
                IsImplemented = true
            };

            // === ARQUEIRO: Aether Ventus! (G1), Ictus Triplex! (G2), Ultio Remota! (G3 Suporte) ===
            m_skillsCatalog["Aether Ventus!"] = new SkillDefinition
            {
                Name = "Aether Ventus!",
                LatinName = "Aether Ventus!",
                JobOrigin = OficioId.Arqueiro,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 12,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 12,
                ChargeTicks = 0,
                Element = ElementType.Vento,
                ConditionApplied = StatusCondition.Etereo,
                ConditionDuration = 2,
                Power = 0,
                IsBuff = true,
                IsImplemented = true
            };

            m_skillsCatalog["Ictus Triplex!"] = new SkillDefinition
            {
                Name = "Ictus Triplex!",
                LatinName = "Ictus Triplex!",
                JobOrigin = OficioId.Arqueiro,
                JobGrade = 2,
                Weight = 6,
                BaseCost = 20,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 5,
                VerticalTolerance = 3,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = false,
                CanTargetEnemies = true,
                CostAions = 20,
                ChargeTicks = 0,
                Element = ElementType.Fisico,
                Power = 22,
                IsImplemented = true
            };

            m_skillsCatalog["Ultio Remota!"] = new SkillDefinition
            {
                Name = "Ultio Remota!",
                LatinName = "Ultio Remota!",
                JobOrigin = OficioId.Arqueiro,
                JobGrade = 3,
                Weight = 1,
                BaseCost = 0,
                SlotType = "Suporte",
                Power = 0,
                IsBuff = true,
                TriggerCondition = "PHYSICAL_ATTACK_EXECUTED",
                TriggerChance = 35.0,
                IsImplemented = true
            };

            // === ALQUIMISTA: Maleficia Tollantur! (Suporte passivo) ===
            m_skillsCatalog["Maleficia Tollantur!"] = new SkillDefinition
            {
                Name = "Maleficia Tollantur!",
                LatinName = "Maleficia Tollantur!",
                JobOrigin = OficioId.Alquimista,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 0,
                SlotType = "Suporte",
                Power = 0,
                IsBuff = true,
                TriggerCondition = "ITEM_USED",
                TriggerChance = 100.0,
                IsImplemented = true
            };

            // === RELIGIOSO: Fides Crescat! (G1), Ardor Crescat! (G2), Impetus Crescat! (G3), Aura Sanandi ===
            m_skillsCatalog["Fides Crescat!"] = new SkillDefinition
            {
                Name = "Fides Crescat!",
                LatinName = "Fides Crescat!",
                JobOrigin = OficioId.Religioso,
                JobGrade = 1,
                Weight = 2,
                BaseCost = 10,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 10,
                ChargeTicks = 1,
                Element = ElementType.None,
                ConditionApplied = StatusCondition.FeAmplificada,
                ConditionDuration = 4,
                Power = 0,
                IsBuff = true,
                IsImplemented = true
            };

            m_skillsCatalog["Ardor Crescat!"] = new SkillDefinition
            {
                Name = "Ardor Crescat!",
                LatinName = "Ardor Crescat!",
                JobOrigin = OficioId.Religioso,
                JobGrade = 2,
                Weight = 2,
                BaseCost = 12,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 12,
                ChargeTicks = 1,
                Element = ElementType.None,
                ConditionApplied = StatusCondition.FervorAmplificado,
                ConditionDuration = 4,
                Power = 0,
                IsBuff = true,
                IsImplemented = true
            };

            m_skillsCatalog["Impetus Crescat!"] = new SkillDefinition
            {
                Name = "Impetus Crescat!",
                LatinName = "Impetus Crescat!",
                JobOrigin = OficioId.Religioso,
                JobGrade = 3,
                Weight = 2,
                BaseCost = 14,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 14,
                ChargeTicks = 1,
                Element = ElementType.None,
                ConditionApplied = StatusCondition.ImpetoAmplificado,
                ConditionDuration = 4,
                Power = 0,
                IsBuff = true,
                IsImplemented = true
            };

            m_skillsCatalog["Aura Sanandi"] = new SkillDefinition
            {
                Name = "Aura Sanandi",
                LatinName = "Aura Sanandi",
                JobOrigin = OficioId.Religioso,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Aura",
                Power = 0,
                IsBuff = true,
                TriggerCondition = "UNIT_TURN_STARTED",
                TriggerChance = 100.0,
                IsImplemented = true
            };

            m_skillsCatalog["Linha de Fogo"] = new SkillDefinition
            {
                Name = "Linha de Fogo",
                LatinName = "Linea Ignis",
                JobOrigin = OficioId.Bruxo,
                JobGrade = 2,
                Weight = 4,
                BaseCost = 30,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 5,
                VerticalTolerance = 2,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.Line,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 30,
                ChargeTicks = 2,
                Element = ElementType.Fogo,
                Power = 20,
                IsImplemented = true
            };

            m_skillsCatalog["Baforada Draconiana"] = new SkillDefinition
            {
                Name = "Baforada Draconiana",
                LatinName = "Halitus Draconis",
                JobOrigin = OficioId.Soldado,
                JobGrade = 2,
                Weight = 4,
                BaseCost = 35,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 3,
                VerticalTolerance = 2,
                AoERadius = 2,
                Geometry = SkillAoEGeometry.Cone,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 35,
                ChargeTicks = 1,
                Element = ElementType.Fogo,
                Power = 25,
                IsImplemented = true
            };

            m_skillsCatalog["Bênção dos Santos"] = new SkillDefinition
            {
                Name = "Bênção dos Santos",
                LatinName = "Benedictio Sanctorum",
                JobOrigin = OficioId.Religioso,
                JobGrade = 3,
                Weight = 6,
                BaseCost = 50,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 99,
                AoERadius = 99,
                Geometry = SkillAoEGeometry.AllField,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 50,
                ChargeTicks = 3,
                ConditionApplied = StatusCondition.BarreiraMagica,
                ConditionDuration = 8,
                Power = 0,
                IsBuff = true,
                IsImplemented = true
            };

            m_skillsCatalog["Poção de Cura"] = new SkillDefinition
            {
                Name = "Poção de Cura",
                LatinName = "Potio Sanationis",
                JobOrigin = OficioId.Alquimista,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Ação",
                MinRange = 0,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 0,
                ChargeTicks = 0,
                IsHeal = true,
                Power = 30,
                IsImplemented = true
            };
            m_skillsCatalog["Poção Cura"] = m_skillsCatalog["Poção de Cura"];

            m_skillsCatalog["Pó de Fênix"] = new SkillDefinition
            {
                Name = "Pó de Fênix",
                LatinName = "Pulvis Phoenicis",
                JobOrigin = OficioId.Alquimista,
                JobGrade = 1,
                Weight = 0,
                BaseCost = 0,
                SlotType = "Ação",
                MinRange = 1,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 0,
                ChargeTicks = 0,
                IsHeal = true,
                Power = 20,
                IsImplemented = true
            };
        }

        public static bool IsPassiveSkill(SkillDefinition def)
        {
            if (def == null || string.IsNullOrEmpty(def.SlotType)) return false;
            string s = def.SlotType.Trim();
            return string.Equals(s, "Movimento", StringComparison.OrdinalIgnoreCase)
                || string.Equals(s, "Suporte", StringComparison.OrdinalIgnoreCase)
                || string.Equals(s, "Reação", StringComparison.OrdinalIgnoreCase)
                || string.Equals(s, "Reacao", StringComparison.OrdinalIgnoreCase)
                || string.Equals(s, "Aura", StringComparison.OrdinalIgnoreCase);
        }

        public static bool HasSwordOrShieldEquipped(CharacterData c)
        {
            if (c == null) return false;
            bool hasSword = (c.EquippedRightHand != null && c.EquippedRightHand.WeaponKind == WeaponType.Espada)
                         || (c.EquippedLeftHand != null && c.EquippedLeftHand.WeaponKind == WeaponType.Espada);
            bool hasShield = (c.EquippedLeftHand != null && c.EquippedLeftHand.Category == ItemCategory.Escudo)
                          || (c.EquippedRightHand != null && c.EquippedRightHand.Category == ItemCategory.Escudo);
            return hasSword || hasShield;
        }

        public SkillQuoteResult QuoteSkill(string unitId, string skillName)
        {
            BattleUnitState u = GetUnit(unitId);
            if (u == null || !m_skillsCatalog.ContainsKey(skillName)) return null;

            SkillDefinition def = m_skillsCatalog[skillName];
            var res = new SkillQuoteResult
            {
                SkillName = def.Name,
                LatinName = def.LatinName,
                JobOrigin = def.JobOrigin,
                JobGrade = def.JobGrade,
                Weight = def.Weight,
                BaseCost = def.BaseCost,
                MinRange = def.MinRange,
                MaxRange = def.MaxRange,
                AoERadius = def.AoERadius,
                Geometry = def.Geometry,
                Element = def.Element,
                SlotType = def.SlotType,
                IsImplemented = def.IsImplemented
            };

            // 1. Custo Final em Aions (Eq. 11)
            if (def.BaseCost == 0)
            {
                res.QuotedCost = 0;
            }
            else
            {
                double impeto = u.Character.Morale.Impeto;
                double cRaw = Math.Round(def.BaseCost * (1.0 - (impeto / 100.0)));
                int aNat = u.Character.A_nat > 0 ? u.Character.A_nat : u.Character.MaxMP;
                int aEf = u.Character.MaxMP;
                int floorVal = (int)Math.Ceiling(0.01 * aNat);
                int capVal = (int)Math.Floor(0.06 * Math.Max(1, def.JobGrade) * aEf);
                if (capVal < floorVal) capVal = floorVal;

                int finalC = (int)Math.Max(floorVal, Math.Min(capVal, cRaw));
                res.QuotedCost = finalC;
            }

            // 2. Tempo de Conjuração em Turnos Próprios (Eq. 6 / Eq. 115)
            if (def.Name != null && def.Name.IndexOf("Portal da estrela sombria", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                res.CastTurns = 15;
                res.FormulaDetails = "T = 15 turnos próprios fixos (Exceção Homologada Encantamentos x Ofícios linha 6813)";
            }
            else if (def.Weight == 0 || def.SlotType != "Ação" || def.ChargeTicks == 0)
            {
                res.CastTurns = 0; // Ação imediata
                res.FormulaDetails = "T = 0 (Ação imediata sem carga)";
            }
            else
            {
                string formulaBreakdown;
                int finalT = IncantationSplitter.CalculateCastTurns(def.Weight, u.Character.Morale.Fe, 0, out formulaBreakdown);
                res.CastTurns = finalT;
                res.FormulaDetails = formulaBreakdown;
            }

            // 3. Saldo Livre de Aions (Eq. 115)
            var acc = AionsEconomy.GetAccount(unitId);
            double normalA = acc != null ? acc.A : u.Character.CurrentMP;
            double inlA = acc != null ? acc.I : u.Character.CurrentINL;
            double pCommit = acc != null ? acc.P : 0.0;
            double freeAions = Math.Max(0.0, normalA + inlA - pCommit);
            res.FreeAions = freeAions;

            // 4. Verificação de Disponibilidade e Motivo de Bloqueio
            if (!u.IsAlive)
            {
                res.IsAvailable = false;
                res.BlockReason = "Unidade incapacitada ou KO.";
            }
            else if (IsPassiveSkill(def))
            {
                res.IsAvailable = false;
                res.BlockReason = string.Format("Passiva de {0}: permanece ativa automaticamente enquanto equipada.", def.SlotType);
            }
            else if (string.Equals(def.Name, "Ferrum Custodiat!", StringComparison.OrdinalIgnoreCase) && !HasSwordOrShieldEquipped(u.Character))
            {
                res.IsAvailable = false;
                res.BlockReason = "Exige Espada ou Escudo equipado para assumir postura defensiva.";
            }
            else if (u.CombatActionsUsed >= u.CombatActionsAvailable && def.SlotType == "Ação")
            {
                res.IsAvailable = false;
                res.BlockReason = "Ação de combate já consumida neste turno.";
            }
            else if (u.HasCondition(StatusCondition.Silencio) && def.Element != ElementType.Fisico && def.BaseCost > 0)
            {
                res.IsAvailable = false;
                res.BlockReason = "Silenciado: conjuração bloqueada.";
            }
            else if (res.QuotedCost > freeAions)
            {
                res.IsAvailable = false;
                res.BlockReason = string.Format(CultureInfo.InvariantCulture,
                    "Aions insuficientes: livre {0:F1}, necessário {1}.", freeAions, res.QuotedCost);
            }
            else if (!def.IsImplemented)
            {
                res.IsAvailable = false;
                res.BlockReason = "Habilidade ainda não implementada no motor.";
            }
            else
            {
                res.IsAvailable = true;
                res.BlockReason = "Disponível.";
            }

            // Registrar no log oficial
            var logWriter = TraceSink as BattleLogWriter;
            if (logWriter != null)
            {
                string quoteId = "Q_" + logWriter.NextSeqId();
                logWriter.WriteSkillQuoteRecord(quoteId, Clocktick, unitId,
                    def.Name, def.Name, def.JobOrigin.ToString(),
                    def.BaseCost, res.QuotedCost, def.Weight, res.CastTurns,
                    def.MaxRange, def.Geometry.ToString(), res.FreeAions, res.IsAvailable, res.BlockReason);
            }

            return res;
        }

        public List<PassiveEvaluationResult> EvaluatePassivesQueue(string eventType, BattleUnitState attacker, BattleUnitState defender, string parentEventId = null)
        {
            var results = new List<PassiveEvaluationResult>();
            int order = 1;

            // 1º Atacante: Movimento -> Aura -> Suporte -> Reação (Eq. 56)
            if (attacker != null)
            {
                EvaluateSlotPassive(attacker, "Movimento", attacker.Character.EquippedMovementSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(attacker, "Aura", attacker.Character.EquippedAuraSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(attacker, "Suporte", attacker.Character.EquippedSupportSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(attacker, "Reação", attacker.Character.EquippedReactionSkillId, eventType, attacker, defender, parentEventId, ref order, results);
            }

            // 2º Defensor: Movimento -> Aura -> Suporte -> Reação (Eq. 56)
            if (defender != null)
            {
                EvaluateSlotPassive(defender, "Movimento", defender.Character.EquippedMovementSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(defender, "Aura", defender.Character.EquippedAuraSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(defender, "Suporte", defender.Character.EquippedSupportSkillId, eventType, attacker, defender, parentEventId, ref order, results);
                EvaluateSlotPassive(defender, "Reação", defender.Character.EquippedReactionSkillId, eventType, attacker, defender, parentEventId, ref order, results);
            }

            return results;
        }

        private void EvaluateSlotPassive(BattleUnitState owner, string slotName, string skillId, string eventType,
            BattleUnitState attacker, BattleUnitState defender, string parentEventId, ref int order, List<PassiveEvaluationResult> results)
        {
            var logWriter = TraceSink as BattleLogWriter;
            long seq = logWriter != null ? logWriter.NextSeqId() : 0;
            string evalId = "PE_" + seq;

            var r = new PassiveEvaluationResult
            {
                EvalId = evalId,
                Clocktick = Clocktick,
                ParentEventId = parentEventId ?? ("EVT_" + Clocktick),
                OwnerUnitId = owner != null && owner.Character != null ? owner.Character.Id : "N/A",
                SlotName = slotName,
                SkillId = skillId ?? "",
                SkillName = skillId ?? "",
                ActorUnitId = attacker != null && attacker.Character != null ? attacker.Character.Id : "N/A",
                TargetUnitId = defender != null && defender.Character != null ? defender.Character.Id : "N/A",
                TriggerExpected = "",
                EventReceived = eventType ?? "",
                ChanceBase = 0.0,
                Modifier = 0.0,
                ChanceFinal = 0.0,
                Roll = 0.0,
                Classification = "NOT_IMPLEMENTED",
                Details = ""
            };

            if (string.IsNullOrEmpty(skillId))
            {
                r.Classification = "NOT_IMPLEMENTED";
                r.Details = "Slot vazio (nenhuma habilidade equipada).";
            }
            else if (!m_skillsCatalog.ContainsKey(skillId))
            {
                r.Classification = "NOT_IMPLEMENTED";
                r.Details = "Habilidade " + skillId + " sem comportamento implementado no catálogo.";
            }
            else
            {
                SkillDefinition def = m_skillsCatalog[skillId];
                r.SkillName = def.Name;
                r.TriggerExpected = def.TriggerCondition;
                r.ChanceBase = def.TriggerChance;

                // Verificar correspondência do gatilho
                bool triggerMatched = false;
                if (string.Equals(slotName, "Movimento", StringComparison.OrdinalIgnoreCase) && eventType == "MOVEMENT_EXECUTED")
                {
                    triggerMatched = true;
                }
                else if (string.Equals(slotName, "Aura", StringComparison.OrdinalIgnoreCase) && eventType == "UNIT_TURN_STARTED")
                {
                    triggerMatched = true;
                }
                else if (string.Equals(slotName, "Suporte", StringComparison.OrdinalIgnoreCase))
                {
                    triggerMatched = true; // Suporte contínuo
                }
                else if (string.Equals(slotName, "Reação", StringComparison.OrdinalIgnoreCase) &&
                    (eventType == "PHYSICAL_ATTACK_EXECUTED" || eventType == "DAMAGE_RECEIVED" || eventType == "PHYSICAL_ATTACK_DECLARED"))
                {
                    triggerMatched = true;
                }

                if (!triggerMatched)
                {
                    r.Classification = "NOT_ELIGIBLE";
                    r.Details = "Gatilho esperado (" + def.TriggerCondition + ") não corresponde ao evento recebido (" + eventType + ").";
                }
                else if (owner != null && !owner.IsAlive)
                {
                    r.Classification = "NOT_ELIGIBLE";
                    r.Details = "Proprietário está incapacitado ou KO.";
                }
                else
                {
                    // Elegível: realizar sorteio de probabilidade
                    r.Classification = "TRIGGER_MATCHED";
                    double mod = 0.0;
                    if (owner != null && owner.Character != null)
                    {
                        if (owner.Character.Morale.Fe >= 15) mod += 5.0; // Bônus de Fé
                    }
                    r.Modifier = mod;
                    r.ChanceFinal = Math.Min(100.0, r.ChanceBase + mod);

                    int roll = Rng != null ? Rng.Next(1, 101, "PASSIVE_EVAL", r.OwnerUnitId, Clocktick) : 50;
                    r.Roll = roll;

                    if (roll > r.ChanceFinal)
                    {
                        r.Classification = "RNG_FAILED";
                        r.Details = string.Format(CultureInfo.InvariantCulture, "Elegível, mas falhou no sorteio (Chance {0:F1}%, Rolado {1}).", r.ChanceFinal, roll);
                    }
                    else
                    {
                        r.Classification = "EXECUTED";
                        r.Details = string.Format(CultureInfo.InvariantCulture, "Habilidade {0} ativada com sucesso (Chance {1:F1}%, Rolado {2}).", def.Name, r.ChanceFinal, roll);
                    }
                }
            }

            results.Add(r);

            if (TraceSink != null)
            {
                var qEv = new BattleTraceEvent
                {
                    Category = TraceCategory.PASSIVE,
                    EventType = "PASSIVE_QUEUE_ENQUEUE",
                    Clocktick = Clocktick,
                    ActorUnitId = r.OwnerUnitId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format("Avaliação de passiva do slot {0} para {1} (ordem {2})", slotName, r.OwnerUnitId, order)
                };
                qEv.Parameters["slot"] = slotName;
                qEv.Parameters["skill"] = r.SkillId;
                qEv.Parameters["order"] = order.ToString();
                qEv.Parameters["classification"] = r.Classification;
                TraceSink.Emit(qEv);
            }

            if (logWriter != null)
            {
                logWriter.WritePassiveEvaluationRecord(r.EvalId, r.Clocktick, r.ParentEventId,
                    r.OwnerUnitId, r.SlotName, r.SkillId, r.SkillName, r.ActorUnitId, r.TargetUnitId,
                    r.TriggerExpected, r.EventReceived, r.ChanceBase, r.Modifier, r.ChanceFinal,
                    r.Roll, r.Classification, r.Details);

                if (r.Classification == "EXECUTED" || r.Classification == "QUEUED")
                {
                    string qId = "PQ_" + logWriter.NextSeqId();
                    logWriter.WritePassiveQueueRecord(qId, r.Clocktick, r.ParentEventId, r.EvalId,
                        r.OwnerUnitId, r.SlotName, r.SkillId, order++, r.Classification, r.Details);
                }
            }

            // Telemetria detalhada para REACTION_EVALUATED
            if (string.Equals(slotName, "Reação", StringComparison.OrdinalIgnoreCase) && TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.PASSIVE,
                    EventType = "REACTION_EVALUATED",
                    Clocktick = Clocktick,
                    ActorUnitId = r.OwnerUnitId,
                    Outcome = (r.Classification == "EXECUTED" ? TraceOutcome.SUCCESS : TraceOutcome.FAILED),
                    Reason = r.Details
                };
                ev.Parameters["parent_event"] = r.ParentEventId;
                ev.Parameters["owner"] = r.OwnerUnitId;
                ev.Parameters["slot"] = slotName;
                ev.Parameters["emitter"] = r.ActorUnitId;
                ev.Parameters["original_target"] = r.TargetUnitId;
                ev.Parameters["trigger_expected"] = r.TriggerExpected;
                ev.Parameters["event_received"] = r.EventReceived;
                ev.Parameters["chance_base"] = r.ChanceBase.ToString("F1", CultureInfo.InvariantCulture);
                ev.Parameters["modifier"] = r.Modifier.ToString("F1", CultureInfo.InvariantCulture);
                ev.Parameters["chance_final"] = r.ChanceFinal.ToString("F1", CultureInfo.InvariantCulture);
                ev.Parameters["roll"] = r.Roll.ToString("F0", CultureInfo.InvariantCulture);
                ev.Parameters["classification"] = r.Classification;
                TraceSink.Emit(ev);
            }
        }

        public SkillDefinition GetSkillDefinition(string skillName)
        {
            if (string.IsNullOrEmpty(skillName)) return null;
            SkillDefinition def;
            if (m_skillsCatalog.TryGetValue(skillName, out def)) return def;

            // Fallback genérico para habilidades não explicitadas
            return new SkillDefinition
            {
                Name = skillName,
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 2,
                AoERadius = 1,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CostAions = 20,
                ChargeTicks = 1,
                Power = 15
            };
        }

        /// <summary>
        /// Determina todos os quadrados legais que podem ser selecionados como alvo da habilidade (Seção 3).
        /// Calculado estritamente no Core do motor.
        /// </summary>
        public List<TacticalGridCell> CalculateSkillRange(string casterUnitId, string skillName)
        {
            var validCells = new List<TacticalGridCell>();
            if (State != BattleState.InProgress) return validCells;

            BattleUnitState caster;
            if (!Units.TryGetValue(casterUnitId, out caster) || !caster.IsAlive) return validCells;

            SkillDefinition def = GetSkillDefinition(skillName);
            if (def == null) return validCells;

            // Silêncio impede magias que custam Aions
            if (def.CostAions > 0 && caster.HasCondition(StatusCondition.Silencio))
            {
                return validCells;
            }

                        TacticalGridCell casterCell = Board.GetCell(caster.GridX, caster.GridY);
            int cz = casterCell != null ? casterCell.ElevationZ : 0;

            int minR = def.MinRange;
            int maxR = def.MaxRange;
            int vertTol = def.VerticalTolerance;
            if (skillName != null && skillName.IndexOf("Ataque", StringComparison.OrdinalIgnoreCase) >= 0 && caster.Character.CurrentOficio == OficioId.Arqueiro)
            {
                minR = 1;
                maxR = 5;
                vertTol = 3;
            }

            for (int x = 0; x < Board.Width; x++)
            {
                for (int y = 0; y < Board.Height; y++)
                {
                    int dist = Math.Abs(x - caster.GridX) + Math.Abs(y - caster.GridY);
                    if (dist >= minR && dist <= maxR)
                    {
                        TacticalGridCell cell = Board.GetCell(x, y);
                        if (cell == null) continue;

                        // TolerÃ¢ncia de elevaÃ§Ã£o vertical
                        if (Math.Abs(cell.ElevationZ - cz) > vertTol) continue;
                        validCells.Add(cell);
                    }
                }
            }

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.ACTION,
                    EventType = "SKILL_RANGE_CALCULATED",
                    Clocktick = Clocktick,
                    ActorUnitId = casterUnitId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Habilidade {0}: {1} quadrados no alcance.", skillName, validCells.Count)
                };
                TraceSink.Emit(ev);
            }

            return validCells;
        }

        /// <summary>
        /// Calcula em tempo real no Core a área de efeito (AoE) e a previsão de impacto da habilidade (Seções 4 e 5).
        /// Não consome recursos, permissões ou RNG.
        /// </summary>
        public SkillPreviewResult CalculateSkillAoEPreview(string casterUnitId, string skillName, int targetX, int targetY, bool targetUnit = false)
        {
            SkillDefinition def = GetSkillDefinition(skillName);
            SkillPreviewResult res = new SkillPreviewResult
            {
                SkillName = skillName,
                TargetX = targetX,
                TargetY = targetY,
                TargetUnit = targetUnit,
                CostAions = def != null ? def.CostAions : 0,
                ChargeTicks = def != null ? def.ChargeTicks : 0,
                Geometry = def != null ? def.Geometry : SkillAoEGeometry.SingleTarget
            };

            BattleUnitState caster = GetUnit(casterUnitId);
            if (caster == null || def == null) return res;

            TacticalGridCell centerCell = Board.GetCell(targetX, targetY);
            int centerZ = centerCell != null ? centerCell.ElevationZ : 0;
            string centerOccupant = centerCell != null ? centerCell.OccupantUnitId : null;
            if (targetUnit && centerOccupant != null)
            {
                res.TargetUnitId = centerOccupant;
            }

            // 1. Resolução Geométrica dos Quadrados Afetados (Seção 4)
            HashSet<string> affectedCoords = new HashSet<string>();

            switch (def.Geometry)
            {
                case SkillAoEGeometry.SingleTarget:
                    if (centerCell != null) affectedCoords.Add(targetX + "," + targetY);
                    break;

                case SkillAoEGeometry.Diamond:
                    for (int dx = -def.AoERadius; dx <= def.AoERadius; dx++)
                    {
                        for (int dy = -def.AoERadius; dy <= def.AoERadius; dy++)
                        {
                            if (Math.Abs(dx) + Math.Abs(dy) <= def.AoERadius)
                            {
                                int tx = targetX + dx;
                                int ty = targetY + dy;
                                TacticalGridCell tc = Board.GetCell(tx, ty);
                                if (tc != null && Math.Abs(tc.ElevationZ - centerZ) <= def.AoEVerticalTolerance)
                                {
                                    affectedCoords.Add(tx + "," + ty);
                                }
                            }
                        }
                    }
                    break;

                case SkillAoEGeometry.Cross:
                    if (centerCell != null) affectedCoords.Add(targetX + "," + targetY);
                    int[] cdx = { 0, 1, 0, -1 };
                    int[] cdy = { 1, 0, -1, 0 };
                    for (int step = 1; step <= def.AoERadius; step++)
                    {
                        for (int i = 0; i < 4; i++)
                        {
                            int tx = targetX + (cdx[i] * step);
                            int ty = targetY + (cdy[i] * step);
                            TacticalGridCell tc = Board.GetCell(tx, ty);
                            if (tc != null && Math.Abs(tc.ElevationZ - centerZ) <= def.AoEVerticalTolerance)
                            {
                                affectedCoords.Add(tx + "," + ty);
                            }
                        }
                    }
                    break;

                case SkillAoEGeometry.Line:
                    int ldx = Math.Sign(targetX - caster.GridX);
                    int ldy = Math.Sign(targetY - caster.GridY);
                    int curX = caster.GridX + ldx;
                    int curY = caster.GridY + ldy;
                    for (int step = 0; step < def.MaxRange; step++)
                    {
                        TacticalGridCell tc = Board.GetCell(curX, curY);
                        if (tc == null) break;
                        affectedCoords.Add(curX + "," + curY);
                        curX += ldx;
                        curY += ldy;
                    }
                    break;

                case SkillAoEGeometry.Cone:
                    int cDirX = Math.Sign(targetX - caster.GridX);
                    int cDirY = Math.Sign(targetY - caster.GridY);
                    for (int dist = 1; dist <= def.MaxRange; dist++)
                    {
                        int span = dist - 1;
                        for (int side = -span; side <= span; side++)
                        {
                            int cx = cDirX != 0 ? caster.GridX + (cDirX * dist) : caster.GridX + side;
                            int cy = cDirY != 0 ? caster.GridY + (cDirY * dist) : caster.GridY + side;
                            TacticalGridCell tc = Board.GetCell(cx, cy);
                            if (tc != null) affectedCoords.Add(cx + "," + cy);
                        }
                    }
                    break;

                case SkillAoEGeometry.SelfCentered:
                    for (int dx = -def.AoERadius; dx <= def.AoERadius; dx++)
                    {
                        for (int dy = -def.AoERadius; dy <= def.AoERadius; dy++)
                        {
                            if (Math.Abs(dx) + Math.Abs(dy) <= def.AoERadius)
                            {
                                int tx = caster.GridX + dx;
                                int ty = caster.GridY + dy;
                                TacticalGridCell tc = Board.GetCell(tx, ty);
                                if (tc != null) affectedCoords.Add(tx + "," + ty);
                            }
                        }
                    }
                    break;

                case SkillAoEGeometry.AllField:
                    for (int x = 0; x < Board.Width; x++)
                    {
                        for (int y = 0; y < Board.Height; y++)
                        {
                            affectedCoords.Add(x + "," + y);
                        }
                    }
                    break;
            }

            foreach (var coord in affectedCoords)
            {
                string[] parts = coord.Split(',');
                int px = int.Parse(parts[0]);
                int py = int.Parse(parts[1]);
                TacticalGridCell cell = Board.GetCell(px, py);
                if (cell != null) res.AffectedCells.Add(cell);
            }

            // 2. Avaliação de Unidades no Alcance da AoE (Seção 5)
            for (int i = 0; i < res.AffectedCells.Count; i++)
            {
                TacticalGridCell cell = res.AffectedCells[i];
                string occ = cell.OccupantUnitId;
                BattleUnitState target = null;
                if (!string.IsNullOrEmpty(occ))
                {
                    target = GetUnit(occ);
                }
                if (target == null)
                {
                    // Fallback: varredura direta de unidades nas coordenadas do grid
                    foreach (var kvp in Units)
                    {
                        if (kvp.Value.GridX == cell.X && kvp.Value.GridY == cell.Y && kvp.Value.IsAlive)
                        {
                            target = kvp.Value;
                            cell.OccupantUnitId = kvp.Key;
                            break;
                        }
                    }
                }
                if (target == null) continue;

                string tId = target.Character.Id;
                bool isAlly = (target.TeamId == caster.TeamId);

                // Verificação de elegibilidade
                if (def.Name == "Pó de Fênix")
                {
                    if (!target.IsKO)
                    {
                        res.ExcludedUnits.Add(target);
                        res.ExclusionReasons[tId] = "Alvo já está vivo (não é KO).";
                        continue;
                    }
                }
                else
                {
                    if (!target.IsAlive)
                    {
                        res.ExcludedUnits.Add(target);
                        res.ExclusionReasons[tId] = "Alvo incapacitado / KO.";
                        continue;
                    }
                }

                // Imunidade absoluta racial (ex: Oni a Fogo)
                if (def.Element == ElementType.Fogo && target.Character.OriginalRace == RaceType.Oni)
                {
                    res.ExcludedUnits.Add(target);
                    res.ExclusionReasons[tId] = "Imunidade racial absoluta a Fogo (Oni).";
                    continue;
                }

                if (isAlly) res.AffectedAlliesCount++;
                else res.AffectedEnemiesCount++;

                res.AffectedUnits.Add(target);
                res.HitChancePerUnit[tId] = 100; // Magias canônicas possuem acerto base 100%

                if (def.IsHeal)
                {
                    int healVal = (int)Math.Max(10, Math.Round(caster.Character.MA * 3.5));
                    if (def.Name == "Pó de Fênix") healVal = (int)Math.Floor(target.Character.MaxHP * 0.20);
                    res.EstimatedHealingPerUnit[tId] = healVal;
                }
                else if (def.IsBuff || def.Power <= 0)
                {
                    // Habilidade defensiva, de suporte ou postura: nunca causa dano
                    res.EstimatedDamagePerUnit[tId] = 0;
                }
                else
                {
                    // Multiplicador elemental
                    double elemMult = 1.0;
                    if (def.Element != ElementType.None)
                    {
                        elemMult = ElementalMatrix.GetMultiplier(def.Element, target.Character.InnateElement);
                    }
                    res.ElementalMultiplierPerUnit[tId] = elemMult;

                    int gross = (int)Math.Round(caster.Character.MA * def.Power * elemMult);
                    int netDmg = Math.Max(1, gross - target.Character.PhysicalDefense);
                    res.EstimatedDamagePerUnit[tId] = netDmg;
                }

                if (def.ConditionApplied.HasValue)
                {
                    res.PredictedConditionsPerUnit[tId] = def.ConditionApplied.Value.ToString();
                }
            }

            return res;
        }

        /// <summary>
        /// Executa uma conjuração concluída (após decorridos os turnos de recitação devidos).
        /// </summary>
        public void ExecuteCompletedConjuration(BattleUnitState caster)
        {
            if (caster == null || string.IsNullOrEmpty(caster.ActiveCastingSkill)) return;

            string skillName = caster.ActiveCastingSkill;
            SkillDefinition def = GetSkillDefinition(skillName);
            if (def == null) return;

            int tx = caster.CastTargetX;
            int ty = caster.CastTargetY;

            // Se mirar em unidade, rastrear posição atual da unidade alvo se ainda estiver viva (Estilo FFT)
            if (caster.CastTargetsUnit && !string.IsNullOrEmpty(caster.CastTargetUnitId))
            {
                BattleUnitState tgtUnit = GetUnit(caster.CastTargetUnitId);
                if (tgtUnit != null && tgtUnit.IsAlive)
                {
                    tx = tgtUnit.GridX;
                    ty = tgtUnit.GridY;
                }
            }

            SkillPreviewResult preview = CalculateSkillAoEPreview(caster.Character.Id, skillName, tx, ty, caster.CastTargetsUnit);

            // 1. Snapshot de Potência Mágica Pré-Pagamento (Eq. 24 / Eq. 106 / Seção 15)
            var accPre = AionsEconomy.GetAccount(caster.Character.Id);
            double prePayA = accPre != null ? accPre.A : caster.Character.CurrentMP;
            double prePayI = accPre != null ? accPre.I : caster.Character.CurrentINL;
            double aEf = accPre != null ? accPre.A_ef : Math.Max(1.0, caster.Character.MaxMP);
            double rRatio = aEf > 0 ? Math.Max(0.0, (prePayA + prePayI) / aEf) : 0.0;
            double gaSnapshot = 0.5 + 0.5 * rRatio;

            // 2. Débito oficial de Aions via AionsEconomySystem (INL primeiro, depois A normal)
            double dI = 0.0, dA = 0.0;
            string payReason = "";
            if (!string.IsNullOrEmpty(caster.ActiveCastId))
            {
                AionsEconomy.ExecuteAndPayConjuration(caster.ActiveCastId, caster.Character.Id, Clocktick, out dI, out dA, out payReason);
            }
            else
            {
                int cost = caster.CastAionCost > 0 ? caster.CastAionCost : def.CostAions;
                AionsEconomy.PayCombinedAions(caster.Character.Id, cost, Clocktick, out dI, out dA, out payReason);
            }

            var acc = AionsEconomy.GetAccount(caster.Character.Id);
            if (acc != null)
            {
                caster.Character.CurrentMP = (int)acc.A;
                caster.Character.CurrentINL = (int)acc.I;
            }

            LogCombatAction(string.Format("[CUSTO DE AIONS] {0} debitou {1} Aions (Débito INL: {2:F1} | Débito Normal: {3:F1})",
                skillName, caster.CastAionCost > 0 ? caster.CastAionCost : def.CostAions, dI, dA));

            int unitsHit = 0;
            for (int i = 0; i < preview.AffectedUnits.Count; i++)
            {
                BattleUnitState target = preview.AffectedUnits[i];
                if (target == null || !target.IsAlive) continue;

                unitsHit++;
                string tId = target.Character.Id;

                if (def.IsHeal)
                {
                    int heal = preview.EstimatedHealingPerUnit.ContainsKey(tId) ? preview.EstimatedHealingPerUnit[tId] : 20;
                    int oldHP = target.Character.CurrentHP;
                    if (def.Name == "Pó de Fênix" && target.IsKO)
                    {
                        target.Character.CurrentHP = Math.Max(1, heal);
                        target.Character.ActiveStatuses.Remove(StatusCondition.Moribundo);
                        target.RemoveCondition(StatusCondition.Moribundo);
                    }
                    else
                    {
                        target.Character.CurrentHP = Math.Min(target.Character.MaxHP, target.Character.CurrentHP + heal);
                    }
                    LogCombatAction(string.Format("[CURA MÁGICA] {0} curou [{1}] {2}: +{3} HP | HP: {4} -> {5} (Restante: {5}/{6})",
                        skillName, target.TokenCode, target.Character.Name, heal, oldHP, target.Character.CurrentHP, target.Character.MaxHP));
                }
                else if (def.IsBuff || def.Power <= 0)
                {
                    ApplyNonDamagingSkillEffect(caster, target, def, skillName);
                }
                else
                {
                    // Cálculo de dano por alvo via Matriz 18x18 e Eq. 24 / Eq. 53 utilizando gaSnapshot pré-débito
                    double elemMult = ElementalMatrix.GetMultiplier(def.Element, target.Character.InnateElement);
                    double gf = Math.Max(0.0, caster.Character.Morale.Fervor) / 100.0;
                    int gross = (int)Math.Round(caster.Character.MA * def.Power * elemMult * gaSnapshot * gf);
                    if (gross < 1) gross = (int)Math.Round(caster.Character.MA * def.Power * elemMult * gaSnapshot);
                    if (gross < 1) gross = 1;

                    int defVal = target.Character.PhysicalDefense;
                    int netDmg = Math.Max(1, gross - defVal);

                    int oldHP = target.Character.CurrentHP;
                    target.Character.CurrentHP = Math.Max(0, target.Character.CurrentHP - netDmg);
                    int newHP = target.Character.CurrentHP;

                    LogCombatAction(string.Format("[DANO MÁGICO] {0} atingiu [{1}] {2} em ({3}, {4}): Dano Bruto {5} · Mitigação/Defesa -{6} · Mult. Elemental {7:F2}x = {8} Dano Líquido | HP: {9} -> {10} (Restante: {10}/{11})",
                        skillName, target.TokenCode, target.Character.Name, target.GridX, target.GridY, gross, defVal, elemMult, netDmg, oldHP, newHP, target.Character.MaxHP));

                    if (newHP <= 0)
                    {
                        target.Character.EnterKOCondition();
                        target.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, target.Character, null, 999, 1f, "KO", Clocktick));
                        LogCombatAction(string.Format("[INCAPACITAÇÃO / KO] [{0}] {1} foi abatido pelo impacto de {2} e entra em estado Moribundo!",
                            target.TokenCode, target.Character.Name, skillName));
                    }
                }

                if (def.ConditionApplied.HasValue)
                {
                    target.AddCondition(new ConditionInstance("COND_SKILL", def.ConditionApplied.Value, target.Character, caster.Character, def.ConditionDuration, 1.0f, skillName, Clocktick));
                    LogCombatAction(string.Format("[CONDIÇÃO DE STATUS] {0} infligiu {1} em [{2}] {3} por {4} turnos!",
                        skillName, def.ConditionApplied.Value, target.TokenCode, target.Character.Name, def.ConditionDuration));
                }
            }

            if (unitsHit == 0)
            {
                LogCombatAction(string.Format("[IMPACTO EM TERRENO] {0} detonou em ({1}, {2}) sem atingir combatentes.", skillName, tx, ty));
            }

            var logWriter = TraceSink as BattleLogWriter;
            if (logWriter != null)
            {
                logWriter.WriteConjurationRecord(caster.ActiveCastId ?? "CAST", Clocktick, caster.Character.Id,
                    skillName, caster.CastAionCost, 0.0, caster.CastTotalTurns, caster.CastTotalTurns, 0,
                    string.Format("({0}, {1})", tx, ty), "EXECUTED", payReason);
            }

            caster.ActiveCastingSkill = null;
            caster.CastingTicksRemaining = 0;
            caster.CastTotalTurns = 0;
            caster.CastRemainingTurns = 0;
            caster.ActiveCastId = null;
            caster.ActiveCastFragments = null;
            caster.ActiveCastCurrentChant = null;
            caster.ActiveCastEq6Details = null;

            CheckVictoryConditions();
        }

        /// <summary>
        /// Interrompe uma conjuração em andamento aplicando retenção de 30% per Eq. 115 e cancelando o compromisso P.
        /// </summary>
        public bool InterruptActiveConjuration(string unitId, string reason)
        {
            BattleUnitState u = GetUnit(unitId);
            if (u == null || string.IsNullOrEmpty(u.ActiveCastingSkill)) return false;

            string castId = u.ActiveCastId ?? ("CAST_" + unitId + "_" + Clocktick);
            string skillName = u.ActiveCastingSkill;

            AionsEconomy.CancelOrInterruptConjuration(castId, unitId, Clocktick, reason);

            var acc = AionsEconomy.GetAccount(unitId);
            if (acc != null)
            {
                u.Character.CurrentMP = (int)acc.A;
                u.Character.CurrentINL = (int)acc.I;
            }

            LogCombatAction(string.Format("[CONJURAÇÃO INTERROMPIDA] [{0}] {1} teve a recitação de {2} interrompida! Motivo: {3}. Multa de 30% per Eq. 115 transferida ao Banco do Cenário.",
                u.TokenCode, u.Character.Name, skillName, reason));

            u.ActiveCastingSkill = null;
            u.CastingTicksRemaining = 0;
            u.CastTotalTurns = 0;
            u.CastRemainingTurns = 0;
            u.CastCurrentStep = 0;
            u.ActiveCastId = null;
            u.ActiveCastFragments = null;
            u.ActiveCastCurrentChant = null;
            u.ActiveCastEq6Details = null;

            return true;
        }

        /// <summary>
        /// Executa ou declara uma habilidade no Core, consumindo permissão ACT e Aions (Seção 6 e 7).
        /// </summary>
        public bool CommandExecuteSkill(string casterId, string skillName, int targetX, int targetY, bool targetUnit, out string reason)
        {
            if (State != BattleState.InProgress)
            {
                reason = "Batalha não está em progresso.";
                return false;
            }

            if (ActiveTurnUnitId != casterId)
            {
                reason = "Não é o turno próprio desta unidade.";
                return false;
            }

            BattleUnitState caster = GetUnit(casterId);
            if (caster == null || !caster.IsAlive)
            {
                reason = "Conjurador inexistente ou incapacitado.";
                return false;
            }

            if (!caster.CanAct)
            {
                reason = "A unidade já utilizou sua permissão de Combate (ACT) neste turno.";
                return false;
            }

            // Exceção Homologada Encantamentos x Ofícios!H225:J225: Procella Fārum Ludibria
            if (skillName.IndexOf("Procella", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                bool hasSword = caster.Character.EquippedRightHand != null &&
                    (caster.Character.EquippedRightHand.Name.IndexOf("Espada", StringComparison.OrdinalIgnoreCase) >= 0 ||
                     caster.Character.EquippedRightHand.Category == ItemCategory.Arma);
                bool isPassistaSkin = caster.Character.CurrentOficio == OficioId.PassistaDaMorte ||
                    caster.Character.CurrentSkin == OficioId.PassistaDaMorte;
                if (!hasSword || !isPassistaSkin)
                {
                    reason = "Procella Fārum Ludibria exige estar equipado com espada e na skin de Passista da Morte.";
                    return false;
                }

                caster.IsProcellaTurn = true;
                int procellaCost = 0;
                if (caster.ProcellaConsecutiveCount == 0 || caster.ProcellaConsecutiveCount == 1)
                {
                    procellaCost = (int)Math.Ceiling(0.60 * caster.Character.CurrentMP);
                }
                else
                {
                    procellaCost = 0; // 3º uso consecutivo é gratuito!
                }

                if (procellaCost > 0)
                {
                    var acc = AionsEconomy.GetAccount(casterId);
                    if (acc != null)
                    {
                        double dI = Math.Min(acc.I, procellaCost);
                        double dA = procellaCost - dI;
                        acc.I -= dI;
                        acc.A -= dA;
                        caster.Character.CurrentMP = (int)acc.A;
                        caster.Character.CurrentINL = (int)acc.I;
                    }
                    else
                    {
                        caster.Character.CurrentMP = Math.Max(0, caster.Character.CurrentMP - procellaCost);
                    }
                }

                caster.CombatActionsUsed++;
                caster.HasActedThisTurn = true;
                reason = string.Format(CultureInfo.InvariantCulture,
                    "Procella Fārum Ludibria executada com sucesso (Uso consecutivo {0}, Custo {1} Aions).",
                    caster.ProcellaConsecutiveCount + 1, procellaCost);
                return true;
            }

            SkillDefinition def = GetSkillDefinition(skillName);
            if (def == null)
            {
                reason = "Habilidade desconhecida.";
                return false;
            }

            if (IsPassiveSkill(def))
            {
                reason = string.Format("'{0}' é habilidade passiva ({1}): permanece ativa automaticamente enquanto equipada no slot e não é acionada manualmente.", def.Name, def.SlotType);
                return false;
            }

            if (string.Equals(def.Name, "Ferrum Custodiat!", StringComparison.OrdinalIgnoreCase) && !HasSwordOrShieldEquipped(caster.Character))
            {
                reason = "Ferrum Custodiat! exige estar equipado com Espada ou Escudo.";
                return false;
            }

            // Validar custos e tempo cotados via QuoteSkill
            SkillQuoteResult quote = QuoteSkill(casterId, skillName);
            int quotedCost = quote != null ? quote.QuotedCost : def.CostAions;
            int castTurns = quote != null ? quote.CastTurns : def.ChargeTicks;
            double freeAions = quote != null ? quote.FreeAions : caster.Character.CurrentMP;

            if (quotedCost > 0 && freeAions < quotedCost)
            {
                reason = string.Format("Aions livres insuficientes ({0} necessários, {1:F1} disponíveis).", quotedCost, freeAions);
                return false;
            }

            // Validar alcance
            var validCells = CalculateSkillRange(casterId, skillName);
            bool inRange = false;
            for (int i = 0; i < validCells.Count; i++)
            {
                if (validCells[i].X == targetX && validCells[i].Y == targetY)
                {
                    inRange = true;
                    break;
                }
            }

            if (!inRange)
            {
                reason = "Quadrado de destino fora do alcance legal da habilidade.";
                return false;
            }

            // Habilidade com Tempo de Carga / Recitação de Turnos (Eq. 6 / REV3)
            if (castTurns > 1)
            {
                string rawIncantation = def.LatinName;
                var spDef = SpellsCatalogV109.GetByLatinKey(skillName) ?? SpellsCatalogV109.GetByCode(skillName);
                if (spDef != null && !string.IsNullOrEmpty(spDef.LatinIncantation))
                {
                    rawIncantation = spDef.LatinIncantation;
                }
                else if (!string.IsNullOrEmpty(def.LatinName))
                {
                    rawIncantation = def.LatinName;
                }

                string[] fragments = IncantationSplitter.Split(rawIncantation, def.LatinName, castTurns);

                caster.ActiveCastingSkill = skillName;
                caster.CastTotalTurns = castTurns;
                caster.CastRemainingTurns = Math.Max(0, castTurns - 1);
                caster.CastingTicksRemaining = Math.Max(0, castTurns - 1);
                caster.CastCurrentStep = 1;
                caster.ActiveCastFragments = fragments;
                caster.ActiveCastEq6Details = quote != null ? quote.FormulaDetails : "";
                caster.CastTargetsUnit = targetUnit;
                caster.CastTargetX = targetX;
                caster.CastTargetY = targetY;
                caster.CastAoERadius = def.AoERadius;
                caster.CastAionCost = quotedCost;

                TacticalGridCell tc = Board.GetCell(targetX, targetY);
                caster.CastTargetUnitId = (targetUnit && tc != null) ? tc.OccupantUnitId : null;

                string castId = "CAST_" + casterId + "_" + Clocktick;
                caster.ActiveCastId = castId;

                string decReason;
                AionsEconomy.DeclareConjuration(castId, casterId, skillName, quotedCost, castTurns, targetX, targetY, caster.CastTargetUnitId, Clocktick, out decReason);

                string chant = (fragments != null && fragments.Length > 0) ? fragments[0] : GetChantPart(skillName, 1, castTurns, caster);
                caster.ActiveCastCurrentChant = chant;
                LogCombatAction(string.Format("[RECITAÇÃO 1/{0}] [{1}] {2} entoa: \"{3}\"", castTurns, caster.TokenCode, caster.Character.Name, chant));

                var logWriter = TraceSink as BattleLogWriter;
                if (logWriter != null)
                {
                    logWriter.WriteConjurationRecord(castId, Clocktick, casterId, skillName, quotedCost, quotedCost, castTurns, 1, castTurns - 1, string.Format("({0}, {1})", targetX, targetY), "DECLARED", chant);
                }

                caster.CombatActionsUsed++;
                caster.HasActedThisTurn = true;

                if (TraceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.CASTING,
                        EventType = "SKILL_CHARGE_STARTED",
                        Clocktick = Clocktick,
                        ActorUnitId = casterId,
                        Outcome = TraceOutcome.SUCCESS,
                        Reason = string.Format(CultureInfo.InvariantCulture, "Declaração de {0}: {1} turnos de recitação requeridos. {2}", skillName, castTurns, caster.ActiveCastEq6Details)
                    };
                    TraceSink.Emit(ev);
                }

                reason = string.Format("Conjuração iniciada: {0} ({1} turnos de recitação). Turno 1 entoado.", skillName, castTurns);
                return true;
            }
            else if (castTurns == 1)
            {
                // T = 1 (REV3): Ativação imediata pela chave latina, sem turnos intermediários de recitação
                string latinKey = GetLatinKey(skillName);
                LogCombatAction(string.Format("[RECITAÇÃO 1/1 & CLÍMAX LATINO] [{0}] {1} brada: \"{2}\"!",
                    caster.TokenCode, caster.Character.Name, latinKey));
                LogCombatAction(string.Format("[DISPARO DE MAGIA] A conjuração de {0} ativa imediatamente e detona na área!",
                    skillName));

                caster.ActiveCastingSkill = skillName;
                caster.CastTotalTurns = 1;
                caster.CastRemainingTurns = 0;
                caster.CastingTicksRemaining = 0;
                caster.CastCurrentStep = 1;
                caster.ActiveCastFragments = new string[] { latinKey };
                caster.ActiveCastCurrentChant = latinKey;
                caster.ActiveCastEq6Details = quote != null ? quote.FormulaDetails : "T = 1 (Ativação Imediata)";
                caster.CastTargetsUnit = targetUnit;
                caster.CastTargetX = targetX;
                caster.CastTargetY = targetY;
                caster.CastAoERadius = def.AoERadius;
                caster.CastAionCost = quotedCost;

                ExecuteCompletedConjuration(caster);

                caster.CombatActionsUsed++;
                caster.HasActedThisTurn = true;

                if (TraceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.CASTING,
                        EventType = "SKILL_INSTANT_LATIN_ACTIVATION",
                        Clocktick = Clocktick,
                        ActorUnitId = casterId,
                        Outcome = TraceOutcome.SUCCESS,
                        Reason = string.Format(CultureInfo.InvariantCulture, "Ativação imediata T=1 de {0} pela chave latina {1}.", skillName, latinKey)
                    };
                    TraceSink.Emit(ev);
                }

                reason = string.Format("Encantamento executado com clímax latino imediato: {0} ({1}).", skillName, latinKey);
                return true;
            }



            // Habilidade Instantânea (Charge == 0)
            SkillPreviewResult preview = CalculateSkillAoEPreview(casterId, skillName, targetX, targetY, targetUnit);

            if (def.CostAions > 0)
            {
                double dI = 0.0, dA = 0.0;
                string payReason;
                if (!AionsEconomy.PayCombinedAions(caster.Character.Id, def.CostAions, Clocktick, out dI, out dA, out payReason))
                {
                    reason = "Saldo livre insuficiente de Aions/INL para executar a habilidade instantânea.";
                    return false;
                }
                var acc = AionsEconomy.GetAccount(caster.Character.Id);
                if (acc != null)
                {
                    caster.Character.CurrentMP = (int)acc.A;
                    caster.Character.CurrentINL = (int)acc.I;
                }
            }

            // Aplicar efeitos nas unidades afetadas
            for (int i = 0; i < preview.AffectedUnits.Count; i++)
            {
                BattleUnitState target = preview.AffectedUnits[i];
                string tId = target.Character.Id;

                if (def.IsHeal)
                {
                    int heal = preview.EstimatedHealingPerUnit.ContainsKey(tId) ? preview.EstimatedHealingPerUnit[tId] : 20;
                    int oldHP = target.Character.CurrentHP;
                    if (def.Name == "Pó de Fênix" && target.IsKO)
                    {
                        target.Character.CurrentHP = Math.Max(1, heal);
                        target.Character.ActiveStatuses.Remove(StatusCondition.Moribundo);
                        target.RemoveCondition(StatusCondition.Moribundo);
                    }
                    else
                    {
                        target.Character.CurrentHP = Math.Min(target.Character.MaxHP, target.Character.CurrentHP + heal);
                    }
                    LogCombatAction(string.Format("[CURA] {0} curou [{1}] {2}: +{3} HP | HP: {4} -> {5} (Restante: {5}/{6})",
                        skillName, target.TokenCode, target.Character.Name, heal, oldHP, target.Character.CurrentHP, target.Character.MaxHP));
                }
                else if (def.IsBuff || def.Power <= 0)
                {
                    ApplyNonDamagingSkillEffect(caster, target, def, skillName);
                }
                else
                {
                    int dmg = preview.EstimatedDamagePerUnit.ContainsKey(tId) ? preview.EstimatedDamagePerUnit[tId] : 10;
                    int oldHP = target.Character.CurrentHP;
                    target.Character.CurrentHP = Math.Max(0, target.Character.CurrentHP - dmg);
                    int newHP = target.Character.CurrentHP;

                    LogCombatAction(string.Format("[HABILIDADE] {0} atingiu [{1}] {2}: Dano {3} | HP: {4} -> {5} (Restante: {5}/{6})",
                        skillName, target.TokenCode, target.Character.Name, dmg, oldHP, newHP, target.Character.MaxHP));

                    if (newHP <= 0)
                    {
                        target.Character.EnterKOCondition();
                        target.AddCondition(new ConditionInstance("COND-42", StatusCondition.Moribundo, target.Character, null, 999, 1f, "KO", Clocktick));
                        LogCombatAction(string.Format("[INCAPACITAÇÃO / KO] [{0}] {1} foi abatido!", target.TokenCode, target.Character.Name));
                    }
                }

                if (def.ConditionApplied.HasValue)
                {
                    target.AddCondition(new ConditionInstance("COND_SKILL", def.ConditionApplied.Value, target.Character, caster.Character, def.ConditionDuration, 1.0f, skillName, Clocktick));
                    LogCombatAction(string.Format("[CONDIÇÃO DE STATUS] {0} infligiu {1} em [{2}] {3} por {4} turnos!",
                        skillName, def.ConditionApplied.Value, target.TokenCode, target.Character.Name, def.ConditionDuration));
                }
            }

            caster.CombatActionsUsed++;
            caster.HasActedThisTurn = true;
            CheckVictoryConditions();

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.ACTION,
                    EventType = "SKILL_EXECUTED",
                    Clocktick = Clocktick,
                    ActorUnitId = casterId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Habilidade {0} executada atingindo {1} unidades.", skillName, preview.AffectedUnits.Count)
                };
                TraceSink.Emit(ev);
            }

            reason = string.Format("{0} executado com sucesso.", skillName);
            return true;
        }

        private void ApplyNonDamagingSkillEffect(BattleUnitState caster, BattleUnitState target, SkillDefinition def, string skillName)
        {
            if (target == null || target.Character == null || def == null) return;

            if (string.Equals(def.Name, "Ferrum Custodiat!", StringComparison.OrdinalIgnoreCase))
            {
                double blockChance = Math.Max(0.0, Math.Min(100.0, (target.Character.Morale.Impeto / 2.0) + target.Character.ShieldPhysicalEvade));
                LogCombatAction(string.Format("[POSTURA DEFENSIVA] [{0}] {1} ativou {2} — Bloqueio ativo (P_bloqueio = {3:F0}% | HP preservado: {4}/{5})",
                    target.TokenCode, target.Character.Name, def.LatinName, blockChance, target.Character.CurrentHP, target.Character.MaxHP));
            }
            else if (string.Equals(def.Name, "Fides Crescat!", StringComparison.OrdinalIgnoreCase))
            {
                MoraleStats m = target.Character.Morale;
                m.Fe = Math.Min(100, m.Fe + 1);
                target.Character.Morale = m;
                LogCombatAction(string.Format("[ENCANTAMENTO] [{0}] {1} recebeu {2} (Fé +1 -> {3})",
                    target.TokenCode, target.Character.Name, def.LatinName, target.Character.Morale.Fe));
            }
            else if (string.Equals(def.Name, "Ardor Crescat!", StringComparison.OrdinalIgnoreCase))
            {
                MoraleStats m = target.Character.Morale;
                m.Fervor = Math.Min(100, m.Fervor + 5);
                target.Character.Morale = m;
                LogCombatAction(string.Format("[ENCANTAMENTO] [{0}] {1} recebeu {2} (Fervor +5 -> {3})",
                    target.TokenCode, target.Character.Name, def.LatinName, target.Character.Morale.Fervor));
            }
            else if (string.Equals(def.Name, "Impetus Crescat!", StringComparison.OrdinalIgnoreCase))
            {
                MoraleStats m = target.Character.Morale;
                m.Impeto = Math.Min(100, m.Impeto + 10);
                target.Character.Morale = m;
                LogCombatAction(string.Format("[ENCANTAMENTO] [{0}] {1} recebeu {2} (Ímpeto +10 -> {3})",
                    target.TokenCode, target.Character.Name, def.LatinName, target.Character.Morale.Impeto));
            }
            else if (string.Equals(def.Name, "Rima Ostende", StringComparison.OrdinalIgnoreCase))
            {
                LogCombatAction(string.Format("[ENCANTAMENTO TÁTICO] [{0}] {1} ativou {2} — Vulnerabilidades de terreno e inimigos reveladas!",
                    target.TokenCode, target.Character.Name, def.LatinName));
            }
            else if (string.Equals(def.Name, "Aether Ventus!", StringComparison.OrdinalIgnoreCase))
            {
                LogCombatAction(string.Format("[ENCANTAMENTO TÁTICO] [{0}] {1} ativou {2} — Forma etérea/invisível ativada!",
                    target.TokenCode, target.Character.Name, def.LatinName));
            }
            else
            {
                LogCombatAction(string.Format("[ENCANTAMENTO DE SUPORTE] {0} ativado em [{1}] {2} (sem dano).",
                    skillName, target.TokenCode, target.Character.Name));
            }
        }
    }
}
