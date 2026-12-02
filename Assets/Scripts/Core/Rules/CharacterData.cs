namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Jobs;
    using SfNL.Core.Items;

    [Serializable]
    public class JobProgressState
    {
        public OficioId JobId { get; set; }
        public DominioRank Rank { get; set; }
        public int EarnedPO { get; set; }
        public HashSet<int> LearnedSkillTiers { get; private set; }

        public JobProgressState(OficioId id)
        {
            JobId = id;
            Rank = DominioRank.Iniciado;
            EarnedPO = 0;
            LearnedSkillTiers = new HashSet<int>();
        }
    }

    [Serializable]
    public class CharacterData
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public RaceType OriginalRace { get; set; }
        public RaceType DisplayedRace { get; set; }

        // Compatibilidade com código legado que acessa 'Race'
        public RaceType Race
        {
            get { return DisplayedRace; }
            set { DisplayedRace = value; }
        }

        public PhysiologyTag Physiology { get; set; }
        public ElementType InnateElement { get; set; }
        public OficioId CurrentOficio { get; set; }
        public OficioId CurrentSkin { get; set; }
        public DominioRank CurrentDominio { get; set; }

        // Compatibilidade com código que acessa CurrentBrooch
        public BroochRank CurrentBrooch
        {
            get { return (BroochRank)CurrentDominio; }
            set { CurrentDominio = (DominioRank)value; }
        }

        public FameRank Fame { get; set; }
        public bool IsStoryUnique { get; set; }
        public bool IsDebugFixture { get; set; }

        public void SetDebugStats(int maxHp, int pa, int ma, int speed, int faith, int fervor, int impetus)
        {
            IsDebugFixture = true;
            MaxHP = maxHp;
            CurrentHP = maxHp;
            PA = pa;
            MA = ma;
            Speed = speed;
            Morale = new MoraleStats(impetus, faith, fervor);
        }

        // Economia de Ofício
        public int CurrentPO { get; set; } // Saldo corrente de Pontos de Ofício

        // Nível e Experiência
        public int Level { get; set; }
        public int Exp { get; set; }

        // Atributos Natais (Eq. 101 - Sorte triangular discreta no Join e sorte +-2%)
        public double NatalRawHP { get; set; }
        public double NatalRawAions { get; set; }
        public double NatalRawPA { get; set; }
        public double NatalRawMA { get; set; }
        public double NatalRawSpeed { get; set; }

        // Atributos RAW acumulados (Eq. 102 - sem arredondamento a cada nível)
        public double RawHP { get; set; }
        public double RawAions { get; set; }
        public double RawPA { get; set; }
        public double RawMA { get; set; }
        public double RawSpeed { get; set; }

        // Histórico de Ofícios por nível (LevelJobHistory[k] = Ofício utilizado no nível k)
        public List<OficioId> LevelJobHistory { get; private set; }

        // Estado de domínio de cada ofício desbloqueado
        private readonly Dictionary<OficioId, JobProgressState> m_unlockedJobs = new Dictionary<OficioId, JobProgressState>();
        public Dictionary<OficioId, JobProgressState> UnlockedJobs { get { return m_unlockedJobs; } }

        // Vitais e Barras
        public int CurrentHP { get; set; }
        public int MaxHP { get; set; }
        public int CurrentMP { get; set; } // Aions efetivos correntes
        public int MaxMP { get; set; }    // A_ef
        public int A_nat { get; set; }    // Aions naturais desenvolvidos
        public int CurrentINL { get; set; } // Banco de Aions Inalados da atmosfera
        public int INL_Max { get; set; }    // Teto de INL = A_ef
        public bool HasVampireCollar { get; set; }
        public int CurrentCT { get; set; }

        // Histórico de Batalhas e Conquistas
        public int LifetimeKills { get; set; }
        public int FirstBloods { get; set; }
        public int TripleKills { get; set; }
        public bool HasSecretGuildUnlocked { get; set; }
        public bool HasSecretGuildInvite { get; set; }
        public bool HasArtificerSupport { get; set; }
        public bool HasPsionicSupport { get; set; }

        private readonly Dictionary<string, int> m_jobGrades = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

        public int GetJobGrade(string jobName)
        {
            if (string.IsNullOrEmpty(jobName)) return 0;
            return m_jobGrades.ContainsKey(jobName) ? m_jobGrades[jobName] : 0;
        }

        public void SetJobGrade(string jobName, int grade)
        {
            if (!string.IsNullOrEmpty(jobName))
                m_jobGrades[jobName] = grade;
        }

        // Slots de Equipamentos Equipados
        public EquipmentItem EquippedRightHand { get; set; }
        public EquipmentItem EquippedLeftHand { get; set; }
        public EquipmentItem EquippedHead { get; set; }
        public EquipmentItem EquippedBody { get; set; }
        public EquipmentItem EquippedAccessory1 { get; set; }
        public EquipmentItem EquippedAccessory2 { get; set; }
        public List<EquipmentItem> LoadedWeapons { get; private set; }
        public List<EquipmentItem> Inventory { get; private set; }

        // Repertório Universal e Slots de Habilidades Equipadas (REV3 - Imagens 1, 2 e Seção 7.4/7.6)
        public HashSet<string> LearnedSkillIds { get; private set; }
        public List<string> FavoriteSkillIds { get; private set; }
        public string EquippedMovementSkillId { get; set; }
        public string EquippedAuraSkillId { get; set; }
        public string EquippedReactionSkillId { get; set; }
        public string EquippedSupportSkillId { get; set; }

        public void LearnSkill(string skillId)
        {
            if (string.IsNullOrEmpty(skillId)) return;
            if (!LearnedSkillIds.Contains(skillId))
            {
                LearnedSkillIds.Add(skillId);
            }
        }

        public bool IsSkillLearned(string skillId)
        {
            if (string.IsNullOrEmpty(skillId)) return false;
            return LearnedSkillIds.Contains(skillId);
        }

        public bool AddFavorite(string skillId)
        {
            if (string.IsNullOrEmpty(skillId)) return false;
            if (!IsSkillLearned(skillId)) return false;
            if (FavoriteSkillIds.Contains(skillId)) return false;
            if (FavoriteSkillIds.Count >= 8) return false; // Máximo homologado: 8
            FavoriteSkillIds.Add(skillId);
            return true;
        }

        public bool RemoveFavorite(string skillId)
        {
            if (string.IsNullOrEmpty(skillId)) return false;
            return FavoriteSkillIds.Remove(skillId);
        }

        public bool EquipSlot(string slotName, string skillId, bool inCombat, out string failureReason)
        {
            failureReason = null;
            if (string.Equals(slotName, "Movimento", StringComparison.OrdinalIgnoreCase))
            {
                if (inCombat)
                {
                    failureReason = "Troca de Movimento bloqueada em combate.";
                    return false;
                }
                EquippedMovementSkillId = skillId;
                return true;
            }
            if (string.Equals(slotName, "Aura", StringComparison.OrdinalIgnoreCase))
            {
                EquippedAuraSkillId = skillId;
                return true;
            }
            if (string.Equals(slotName, "Reacao", StringComparison.OrdinalIgnoreCase) || string.Equals(slotName, "Reação", StringComparison.OrdinalIgnoreCase))
            {
                EquippedReactionSkillId = skillId;
                return true;
            }
            if (string.Equals(slotName, "Suporte", StringComparison.OrdinalIgnoreCase))
            {
                EquippedSupportSkillId = skillId;
                return true;
            }
            failureReason = "Slot desconhecido: " + slotName;
            return false;
        }

        // Condição Moribunda (DEC-05: 3 turnos, morte permanente)
        public int KOCountdown { get; set; }
        public bool IsKO { get { return CurrentHP <= 0 && KOCountdown > 0; } }
        public bool IsDead { get { return CurrentHP <= 0 && KOCountdown <= 0; } }

        // Tríade Moral (Ímpeto, Fé, Fervor - Eq. 102/Row 19)
        public MoraleStats Morale { get; set; }
        public double BaseNatalImpeto { get; set; }
        public double BaseNatalFe { get; set; }
        public double BaseNatalFervor { get; set; }

        // Atributos de Combate Efetivos
        public int Move { get; set; }
        public int Jump { get; set; }
        public int Speed { get; set; }
        public int PA { get; set; }
        public int MA { get; set; }
        public int PhysicalDefensePoints { get; set; } // Defesa Física Eq. 111

        // Evasões e Mitigações (Eq. 105)
        public int ClassEvade { get; set; }          // C-EV
        public int ArmorEvade { get; set; }          // A-EV
        public int AccessoryEvade { get; set; }
        public int WeaponEvade { get; set; }         // W-EV
        public int ShieldPhysicalEvade { get; set; } // S-EV
        public int ShieldMagicalEvade { get; set; }  // S-MEV
        public int ShieldPhysicalMitigation { get; set; }
        public int ShieldMagicalMitigation { get; set; }
        public int PhysicalDefense { get { return PhysicalDefensePoints; } }
        public bool IsGolem { get; set; }
        public float NaturalDamageMitigation { get; set; }

        // Naga regen acumulador fracionário
        public float NagaAionRegenAccumulator { get; set; }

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

        public bool CanWalkOnWater
        {
            get { return (DisplayedRace == RaceType.Naga) || HasStatus(StatusCondition.Float); }
        }

        // Status Conditions e Identidades Permanentes
        public List<ConditionInstance> Conditions { get; private set; }
        public List<StatusCondition> ActiveStatuses { get; private set; }
        public HashSet<string> PermanentIdentities { get; private set; }

        public CharacterData()
        {
            Id = Guid.NewGuid().ToString();
            Name = "Recruta";
            OriginalRace = RaceType.Humano;
            DisplayedRace = RaceType.Humano;
            Physiology = PhysiologyTag.Inalador;
            InnateElement = ElementType.Fisico;
            CurrentOficio = OficioId.Soldado;
            CurrentSkin = OficioId.Soldado;
            CurrentDominio = DominioRank.Iniciado;
            Fame = FameRank.Civil;
            IsStoryUnique = false;

            Level = 1;
            Exp = 0;
            CurrentPO = 0;

            LevelJobHistory = new List<OficioId>();
            Conditions = new List<ConditionInstance>();
            ActiveStatuses = new List<StatusCondition>();
            PermanentIdentities = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            LoadedWeapons = new List<EquipmentItem>();
            Inventory = new List<EquipmentItem>();
            LearnedSkillIds = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            FavoriteSkillIds = new List<string>();
            EquippedMovementSkillId = "";
            EquippedAuraSkillId = "";
            EquippedReactionSkillId = "";
            EquippedSupportSkillId = "";
            LearnedSkillIds.Add("Ataque Físico");

            // Inicialização padrão LVL 1 RAW
            NatalStats natal = RawProgressionSystem.RollNatalStats(OriginalRace, new Random());
            NatalRawHP = RawHP = natal.RawHP;
            NatalRawAions = RawAions = natal.RawAions;
            NatalRawPA = RawPA = natal.RawPA;
            NatalRawMA = RawMA = natal.RawMA;
            NatalRawSpeed = RawSpeed = natal.RawSpeed;

            BaseNatalImpeto = 10.0;
            BaseNatalFe = 10.0;
            BaseNatalFervor = 10.0;
            Morale = new MoraleStats(10, 10, 10);

            KOCountdown = 3;
            RefreshStats();
            CurrentHP = MaxHP;
            CurrentMP = MaxMP;
        }

        // ------------------------------------------------------------------------
        // Fábricas Canônicas: Unidades de Progressão vs Unidades de Demonstração
        // ------------------------------------------------------------------------

        public static CharacterData CreateProgressionUnit(string name, RaceType race, PhysiologyTag physiology, OficioId initialJob, int seed = 0)
        {
            Random rng = (seed == 0) ? new Random() : new Random(seed);
            CharacterData u = new CharacterData();
            u.Name = name ?? "Recruta";
            u.OriginalRace = race;
            u.DisplayedRace = race;
            u.Physiology = physiology;
            u.InnateElement = (race == RaceType.Oni) ? ElementType.Fogo : (race == RaceType.Naga) ? ElementType.Agua : ElementType.Fisico;
            u.CurrentOficio = initialJob;
            u.CurrentSkin = initialJob;
            u.CurrentDominio = DominioRank.Iniciado;
            u.Fame = FameRank.Civil;
            u.Level = 1;
            u.Exp = 0;

            NatalStats natal = RawProgressionSystem.RollNatalStats(race, rng);
            u.NatalRawHP = u.RawHP = natal.RawHP;
            u.NatalRawAions = u.RawAions = natal.RawAions;
            u.NatalRawPA = u.RawPA = natal.RawPA;
            u.NatalRawMA = u.RawMA = natal.RawMA;
            u.NatalRawSpeed = u.RawSpeed = natal.RawSpeed;

            // Fisiologia determina base natal da Tríade
            switch (physiology)
            {
                case PhysiologyTag.Exalador: u.BaseNatalImpeto = 12.0; u.BaseNatalFe = 10.0; u.BaseNatalFervor = 8.0; break;
                case PhysiologyTag.Inalador: u.BaseNatalImpeto = 8.0; u.BaseNatalFe = 10.0; u.BaseNatalFervor = 12.0; break;
                default: u.BaseNatalImpeto = 10.0; u.BaseNatalFe = 10.0; u.BaseNatalFervor = 10.0; break;
            }
            u.Morale = new MoraleStats((int)Math.Round(u.BaseNatalImpeto), (int)Math.Round(u.BaseNatalFe), (int)Math.Round(u.BaseNatalFervor));

            u.UnlockJob(initialJob);
            if (initialJob == OficioId.Mago)
            {
                u.LearnSkill("Ignis Orbis!");
                u.LearnSkill("Ventus Orbis!");
                u.LearnSkill("Glacie Orbis!");
                u.AddFavorite("Ignis Orbis!");
                u.AddFavorite("Ventus Orbis!");
                u.AddFavorite("Glacie Orbis!");
            }
            else if (initialJob == OficioId.Soldado || initialJob == OficioId.Escudeiro)
            {
                u.LearnSkill("Tria Dono");
                u.AddFavorite("Ataque Físico");
                u.AddFavorite("Tria Dono");
            }
            else if (initialJob == OficioId.Alquimista)
            {
                u.LearnSkill("Ignis Orbis!");
                u.LearnSkill("Ventus Orbis!");
                u.AddFavorite("Ignis Orbis!");
                u.AddFavorite("Ataque Físico");
            }
            else
            {
                u.AddFavorite("Ataque Físico");
            }
            u.RefreshStats();
            u.CurrentHP = u.MaxHP;
            u.CurrentMP = u.MaxMP;
            return u;
        }

        public static CharacterData CreateDemoDarin()
        {
            CharacterData darin = CreateProgressionUnit("Darin", RaceType.Oni, PhysiologyTag.Exalador, OficioId.Alquimista, 12345);
            darin.InnateElement = ElementType.Fogo;
            darin.Fame = FameRank.Heroi;
            darin.LevelUpTo(99, OficioId.Alquimista);
            darin.CurrentDominio = DominioRank.Ascendente;
            darin.CurrentBrooch = BroochRank.Ascendente;
            darin.Morale = MoraleStats.DarinAlchemist;
            darin.RefreshStats();
            darin.CurrentHP = darin.MaxHP;
            darin.CurrentMP = darin.MaxMP;
            return darin;
        }

        public static CharacterData CreateDemoNaomi()
        {
            CharacterData naomi = CreateProgressionUnit("Naomi", RaceType.Elfico, PhysiologyTag.Inalador, OficioId.Mago, 54321);
            naomi.InnateElement = ElementType.Vento;
            naomi.LevelUpTo(50, OficioId.Mago);
            naomi.CurrentDominio = DominioRank.Virtuoso;
            naomi.RefreshStats();
            naomi.CurrentHP = naomi.MaxHP;
            naomi.CurrentMP = naomi.MaxMP;
            return naomi;
        }

        public static CharacterData CreateDemoMelissa()
        {
            CharacterData melissa = CreateProgressionUnit("Melissa", RaceType.Humano, PhysiologyTag.Desconexo, OficioId.Soldado, 99999);
            melissa.InnateElement = ElementType.Luz;
            melissa.LevelUpTo(40, OficioId.Soldado);
            melissa.CurrentDominio = DominioRank.Mestre;
            melissa.RefreshStats();
            melissa.CurrentHP = melissa.MaxHP;
            melissa.CurrentMP = melissa.MaxMP;
            return melissa;
        }

        // ------------------------------------------------------------------------
        // Progressão por Nível (Eq. 102): Acumula ganhos RAW sem recalcular histórico
        // ------------------------------------------------------------------------

        public void LevelUp(OficioId jobDuringLevel)
        {
            if (Level >= 120) return;
            Level++;
            LevelJobHistory.Add(jobDuringLevel);

            double dHp, dAions, dPa, dMa, dSpd;
            RawProgressionSystem.CalculateLevelGain(OriginalRace, Level, (int)jobDuringLevel, out dHp, out dAions, out dPa, out dMa, out dSpd);

            RawHP += dHp;
            RawAions += dAions;
            RawPA += dPa;
            RawMA += dMa;
            RawSpeed += dSpd;

            // Atualiza Tríade Moral (Eq. 102 / Row 19)
            double dI, dFe, dFv;
            RawProgressionSystem.CalculateTriadeGain(Physiology, (int)jobDuringLevel, out dI, out dFe, out dFv);
            BaseNatalImpeto += dI;
            BaseNatalFe += dFe;
            BaseNatalFervor += dFv;
            Morale = new MoraleStats((int)Math.Round(BaseNatalImpeto), (int)Math.Round(BaseNatalFe), (int)Math.Round(BaseNatalFervor));

            RefreshStats();
        }

        public void LevelUpTo(int targetLevel, OficioId jobDuringLevels)
        {
            targetLevel = Math.Min(120, targetLevel);
            while (Level < targetLevel)
            {
                LevelUp(jobDuringLevels);
            }
        }

        public void UnlockJob(OficioId job)
        {
            if (!m_unlockedJobs.ContainsKey(job))
                m_unlockedJobs[job] = new JobProgressState(job);
        }

        public bool IsJobUnlocked(OficioId job)
        {
            return m_unlockedJobs.ContainsKey(job);
        }

        public JobProgressState GetJobProgress(OficioId job)
        {
            return m_unlockedJobs.ContainsKey(job) ? m_unlockedJobs[job] : null;
        }

        public void EquipSkin(OficioId skinJob)
        {
            CurrentSkin = skinJob;
            RefreshStats();
        }

        public bool HasStatus(StatusCondition s)
        {
            if (ActiveStatuses.Contains(s)) return true;
            for (int i = 0; i < Conditions.Count; i++)
            {
                if (Conditions[i].Status == s && !Conditions[i].IsSuspended)
                    return true;
            }
            return false;
        }

        public ConditionInstance ApplyCondition(StatusCondition status, int durationTicks = -1, CharacterData caster = null, float intensity = 0f, string source = "", int currentTick = 0)
        {
            // Petrificação bloqueia novas condições comuns e Letal
            if (HasStatus(StatusCondition.Petrificacao) && status != StatusCondition.Petrificacao)
                return null;

            // Inato Terra é imune à Petrificação
            if (status == StatusCondition.Petrificacao && InnateElement == ElementType.Terra)
                return null;

            // Oni é imune a Óleo
            if (status == StatusCondition.Oleo && DisplayedRace == RaceType.Oni)
                return null;

            // Remove instância existente antes de reaplicar
            RemoveCondition(status);

            ConditionInstance inst = ConditionSystem.CreateInstance(status, this, caster, durationTicks, intensity, source, currentTick);
            Conditions.Add(inst);
            if (!ActiveStatuses.Contains(status))
                ActiveStatuses.Add(status);

            if (status == StatusCondition.Petrificacao)
            {
                SuspendConditionsForPetrification();
            }

            return inst;
        }

        public bool RemoveCondition(StatusCondition status)
        {
            bool removed = false;
            for (int i = Conditions.Count - 1; i >= 0; i--)
            {
                if (Conditions[i].Status == status)
                {
                    Conditions.RemoveAt(i);
                    removed = true;
                }
            }
            ActiveStatuses.Remove(status);

            if (status == StatusCondition.Petrificacao)
            {
                ResumeConditionsAfterPetrification();
            }

            return removed;
        }

        public ConditionInstance GetCondition(StatusCondition status)
        {
            for (int i = 0; i < Conditions.Count; i++)
            {
                if (Conditions[i].Status == status && !Conditions[i].IsSuspended)
                    return Conditions[i];
            }
            return null;
        }

        public void SuspendConditionsForPetrification()
        {
            for (int i = 0; i < Conditions.Count; i++)
            {
                if (Conditions[i].Status != StatusCondition.Petrificacao)
                {
                    Conditions[i].IsSuspended = true;
                }
            }
        }

        public void ResumeConditionsAfterPetrification()
        {
            for (int i = 0; i < Conditions.Count; i++)
            {
                Conditions[i].IsSuspended = false;
            }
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
        /// Recalcula os atributos efetivos e exibidos conforme a norma V109 (Eq. 102, 103, 111, 122).
        /// - Aplica multiplicadores da Skin atual (d_skin);
        /// - Aplica bônus raciais uma única vez;
        /// - Conecta bônus de equipamentos e escudos;
        /// - Reseta atributos de escudo se nenhum escudo estiver equipado.
        /// </summary>
        public void RefreshStats()
        {
            RaceInfo raceInfo = RaceInfo.Get(OriginalRace);
            JobGrowthDeviation skinDev = RawProgressionSystem.GetJobDeviation((int)CurrentSkin);

            double mHp = (skinDev != null) ? (1.0 + (skinDev.DeltaHpSkinPercent / 100.0)) : 1.0;
            double mAions = (skinDev != null) ? (1.0 + (skinDev.DeltaAionsSkinPercent / 100.0)) : 1.0;
            double mPa = (skinDev != null) ? (1.0 + (skinDev.DeltaPaSkinPercent / 100.0)) : 1.0;
            double mMa = (skinDev != null) ? (1.0 + (skinDev.DeltaMaSkinPercent / 100.0)) : 1.0;
            double mSpd = (skinDev != null) ? (1.0 + (skinDev.DeltaSpeedSkinPercent / 100.0)) : 1.0;

            // Bônus multiplicativos raciais (uma única vez)
            double raceHpMult = raceInfo.HpMultiplier;       // Oni +10%, Feral +25%, Draconiano +22%, etc.
            double raceAionsMult = raceInfo.AionsMultiplier; // Draconiano +28%, Naga +50%, etc.

            // Híbrido desperto (+30%)
            double hybridMult = IsHybridAwakened ? 1.30 : 1.0;

            // Equipamentos
            int equipHp = 0;
            int equipAions = 0;
            int equipPa = 0;
            int equipMa = 0;
            int equipSpeed = 0;
            int equipDef = 0;

            // Limpa atributos de escudo e equipamentos preventivamente
            ShieldPhysicalEvade = 0;
            ShieldMagicalEvade = 0;
            ShieldPhysicalMitigation = 0;
            ShieldMagicalMitigation = 0;
            WeaponEvade = 0;
            AccessoryEvade = 0;
            ArmorEvade = 0;
            WP_R = (EquippedRightHand != null && EquippedRightHand.Category == ItemCategory.Arma) ? EquippedRightHand.WeaponPower : 0;
            WP_L = (EquippedLeftHand != null && EquippedLeftHand.Category == ItemCategory.Arma) ? EquippedLeftHand.WeaponPower : 0;
            WeaponElement = (EquippedRightHand != null && EquippedRightHand.Category == ItemCategory.Arma) ? EquippedRightHand.InnateElement : ElementType.Fisico;

            int equipMove = 0;
            int equipJump = 0;
            if (EquippedLeftHand != null)
            {
                if (EquippedLeftHand.Category == ItemCategory.Escudo)
                {
                    ShieldPhysicalEvade = EquippedLeftHand.ShieldPhysicalEvade;
                    ShieldMagicalEvade = EquippedLeftHand.ShieldMagicalEvade;
                    ShieldPhysicalMitigation = EquippedLeftHand.PhysicalMitigationPercent;
                    ShieldMagicalMitigation = EquippedLeftHand.MagicalMitigationPercent;
                    equipDef += EquippedLeftHand.DefensePoints;
                }
                else if (EquippedLeftHand.Category == ItemCategory.Arma)
                {
                    WeaponEvade += EquippedLeftHand.WeaponEvade;
                }
                equipHp += EquippedLeftHand.HpBonus;
                equipPa += EquippedLeftHand.PaBonus;
                equipMa += EquippedLeftHand.MaBonus;
                equipMove += EquippedLeftHand.MoveBonus;
                equipJump += EquippedLeftHand.JumpBonus;
            }
            if (EquippedRightHand != null)
            {
                WeaponEvade += EquippedRightHand.WeaponEvade;
                equipHp += EquippedRightHand.HpBonus;
                equipPa += EquippedRightHand.PaBonus;
                equipMa += EquippedRightHand.MaBonus;
                equipMove += EquippedRightHand.MoveBonus;
                equipJump += EquippedRightHand.JumpBonus;
            }
            if (EquippedHead != null)
            {
                equipHp += EquippedHead.HpBonus;
                equipDef += EquippedHead.DefensePoints;
                equipMove += EquippedHead.MoveBonus;
                equipJump += EquippedHead.JumpBonus;
            }
            if (EquippedBody != null)
            {
                equipHp += EquippedBody.HpBonus;
                equipDef += EquippedBody.DefensePoints;
                ArmorEvade += EquippedBody.PhysicalEvade;
                equipMove += EquippedBody.MoveBonus;
                equipJump += EquippedBody.JumpBonus;
            }
            if (EquippedAccessory1 != null)
            {
                AccessoryEvade += EquippedAccessory1.PhysicalEvade;
                equipMove += EquippedAccessory1.MoveBonus;
                equipJump += EquippedAccessory1.JumpBonus;
            }
            if (EquippedAccessory2 != null)
            {
                AccessoryEvade += EquippedAccessory2.PhysicalEvade;
                equipMove += EquippedAccessory2.MoveBonus;
                equipJump += EquippedAccessory2.JumpBonus;
            }

            // MaxHP (Eq. 102 / Row 16)
            double calcHp = (RawHP * mHp * raceHpMult * hybridMult) + equipHp;
            MaxHP = Math.Max(1, (int)Math.Round(calcHp));

            // Aions naturais e efetivos (Eq. 122 / Row 17)
            double calcAionsNat = RawAions * mAions * raceAionsMult * hybridMult;
            A_nat = Math.Max(1, (int)Math.Round(calcAionsNat));

            // Penalidade de passivas (Aura, Reação, Suporte: max 30%)
            float passivePenalty = CalculatePassivesPenalty();
            double calcAionsEf = (A_nat * (1.0 - Math.Min(0.30, passivePenalty))) + equipAions;
            MaxMP = Math.Max(1, (int)Math.Round(calcAionsEf));

            // Fisiologia determina capacidade de INL: Exalador não acumula INL próprio (INL_Max = 0)
            if (Physiology == PhysiologyTag.Exalador)
                INL_Max = 0;
            else
                INL_Max = MaxMP;

            // Atributos de Combate PA e MA
            double calcPa = (RawPA * mPa) + raceInfo.BonusPA + equipPa;
            PA = Math.Max(1, (int)Math.Round(calcPa));

            double calcMa = (RawMA * mMa) + raceInfo.BonusMA + equipMa;
            MA = Math.Max(1, (int)Math.Round(calcMa));

            // Speed (Eq. 102 / Row 18: Cap ordinário de 60)
            double calcSpd = (RawSpeed * mSpd) + raceInfo.BonusSpeed + equipSpeed;
            Speed = Math.Max(1, Math.Min(60, (int)Math.Round(calcSpd)));

            // Defesa física natural (Eq. 111): DEF_base + escudo + bônus Draconiano
            PhysicalDefensePoints = RawProgressionSystem.CalculateNaturalDefense(Level, OriginalRace, equipDef, 0);

            // Move e Jump Base segundo a Fisiologia (SfNL V109 / FFT):
            // Inalador: Move=3, Jump=1 (sem somar bônus de itens ou habilidades)
            // Exalador: Move=4, Jump=2 (sem somar bônus de itens ou habilidades)
            // Desconexo / outros: Move=3, Jump=1
            int baseMove = (Physiology == PhysiologyTag.Exalador) ? 4 : 3;
            int baseJump = (Physiology == PhysiologyTag.Exalador) ? 2 : 1;
            int passiveMoveBonus = (!string.IsNullOrEmpty(EquippedMovementSkillId) &&
                EquippedMovementSkillId.IndexOf("Passus Celerior", StringComparison.OrdinalIgnoreCase) >= 0) ? 1 : 0;

            Move = Math.Max(1, baseMove + raceInfo.BonusMove + equipMove + passiveMoveBonus);
            Jump = Math.Max(1, baseJump + equipJump);

            // C-EV da Skin atual
            ClassEvade = (skinDev != null) ? (int)Math.Round(skinDev.ClassEvade * 100.0) : 5;

            // Clamp dos vitais atuais
            if (CurrentHP > MaxHP) CurrentHP = MaxHP;
            if (CurrentMP > MaxMP) CurrentMP = MaxMP;
            if (CurrentINL > INL_Max) CurrentINL = INL_Max;
        }

        public float CalculatePassivesPenalty()
        {
            // Eq. 122: Penalidade somada de Aura, Reação e Suporte: min(0,30, sum(0,0001 * G_i * Peso_i^2))
            // Por padrão 0 caso não haja passivas pesadas equipadas
            return 0.0f;
        }

        /// <summary>
        /// Regeneração racial Naga de 5% de A_nat ao fim de cada rodada global.
        /// </summary>
        public int ProcessGlobalRoundNagaRegen()
        {
            if (DisplayedRace != RaceType.Naga || IsDead) return 0;
            RaceInfo info = RaceInfo.Get(RaceType.Naga);
            if (info.GlobalRoundAionRegenNatPercent <= 0f) return 0;

            float regenRaw = (A_nat * info.GlobalRoundAionRegenNatPercent) + NagaAionRegenAccumulator;
            int wholeCredits = (int)Math.Floor(regenRaw);
            NagaAionRegenAccumulator = regenRaw - wholeCredits;

            int space = MaxMP - CurrentMP;
            int actualGain = Math.Min(space, wholeCredits);
            if (actualGain > 0)
            {
                CurrentMP += actualGain;
            }
            return actualGain;
        }
    }
}
