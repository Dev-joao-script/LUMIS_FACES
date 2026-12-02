namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Items;

    public enum FameRank
    {
        Civil = 0,               // 0 FP, +0 Ímpeto
        Aventureiro = 1,         // 12 FP, +1 Ímpeto
        Heroi = 2,               // 30 FP, +2 Ímpeto
        Arauto = 3,              // 120 FP, +3 Ímpeto
        Beato = 4,               // 210 FP, +4 Ímpeto (Requisito estrito de Arauto da Luz)
        SantidadeLocal = 5,      // 330 FP, +5 Ímpeto
        SantidadeRegional = 6,   // 490 FP, +6 Ímpeto
        SantidadeContinental = 7,// 700 FP, +7 Ímpeto
        Tita = 8,                // 970 FP, +8 Ímpeto
        Divindade = 9            // 1320 FP, +9 Ímpeto
    }

    public class CombatAction
    {
        public CharacterData Attacker { get; set; }
        public CharacterData Target { get; set; }
        public ElementType ActionElement { get; set; }
        public ElementType SecondaryElement { get; set; }
        public int BasePower { get; set; }
        public bool IsPhysical { get; set; }
        public bool IsSpell { get; set; }
        public string IncantationText { get; set; }
        public FacingDirection Facing { get; set; }
        public int BonusHitChance { get; set; }
        public bool CanBeEvaded { get; set; }
        public bool ForceHit { get; set; }
        public System.Random CustomRng { get; set; }

        public CombatAction()
        {
            ActionElement = ElementType.None;
            SecondaryElement = ElementType.None;
            BasePower = 15;
            IsPhysical = true;
            IsSpell = false;
            IncantationText = "";
            Facing = FacingDirection.Front;
            BonusHitChance = 0;
            CanBeEvaded = true;
            ForceHit = false;
            CustomRng = null;
        }
    }

    /// <summary>
    /// Instância Oficial do Encontro de Combate (Manual V109 / Eq. 93 e Eq. 115-122).
    /// Responsável pela Timeline, Relógio Global (Clockticks), Rodadas Globais, CT individual,
    /// Resolução de Condições em ordem prioritária e verificação de Vitória/Derrota.
    /// </summary>
    public class BattleEncounter
    {
        public const int CT_MAX = 100;

        public int CurrentClocktick { get; private set; }
        public int CurrentGlobalRound { get; private set; }
        public List<CharacterData> Team1 { get; private set; }
        public List<CharacterData> Team2 { get; private set; }
        public List<CharacterData> AllUnits { get; private set; }
        public ArenaAionEnvironment Atmosphere { get; set; }
        public bool IsDaylight { get; set; }

        public bool IsBattleOver { get; private set; }
        public int WinningTeam { get; private set; } // -1 em andamento, 0 empate, 1 Equipe 1, 2 Equipe 2
        public List<string> BattleLog { get; private set; }
        public Random RNG { get; set; }

        public BattleEncounter(int seed = 0)
        {
            CurrentClocktick = 0;
            CurrentGlobalRound = 1;
            Team1 = new List<CharacterData>();
            Team2 = new List<CharacterData>();
            AllUnits = new List<CharacterData>();
            BattleLog = new List<string>();
            RNG = (seed == 0) ? new Random() : new Random(seed);
            IsBattleOver = false;
            WinningTeam = -1;
            IsDaylight = true;
        }

        public void AddParticipant(CharacterData unit, int team)
        {
            if (unit == null || AllUnits.Contains(unit)) return;
            AllUnits.Add(unit);
            if (team == 1) Team1.Add(unit);
            else Team2.Add(unit);
        }

        public void Log(string message)
        {
            string entry = string.Format("[TICK {0:D3}] {1}", CurrentClocktick, message);
            BattleLog.Add(entry);
        }

        /// <summary>
        /// Avança o Relógio Global (Clockticks) processando eventos elegíveis conforme a ordem da Eq. 93:
        /// 0: Letal
        /// 1: Ofício / Conjurações
        /// 2: Dano periódico
        /// 3: Retornos e Auto-Ressurreições
        /// 4: Recuperação periódica
        /// 5: Expiração das condições
        /// 6: Vitória / Derrota
        /// Em seguida, acumula CT individual das unidades elegíveis.
        /// </summary>
        public int AdvanceClockticks(int ticks)
        {
            if (ticks <= 0 || IsBattleOver) return 0;
            int ticksProcessed = 0;

            for (int t = 0; t < ticks; t++)
            {
                CurrentClocktick++;
                ticksProcessed++;

                // Rodada Global (a cada 100 ticks)
                if (CurrentClocktick % 100 == 0)
                {
                    CurrentGlobalRound++;
                    Log(string.Format("Início da Rodada Global {0}", CurrentGlobalRound));
                    // Regeneração racial Naga de 5% de A_nat
                    for (int i = 0; i < AllUnits.Count; i++)
                    {
                        CharacterData u = AllUnits[i];
                        if (u.DisplayedRace == RaceType.Naga && !u.IsDead)
                        {
                            int reg = u.ProcessGlobalRoundNagaRegen();
                            if (reg > 0) Log(string.Format("Naga {0} regenerou {1} Aions naturais.", u.Name, reg));
                        }
                    }
                }

                // Absorção Atmosférica de Aions/INL se houver arena configurada
                if (Atmosphere != null)
                {
                    Atmosphere.ProcessGlobalClocktickAbsorption(AllUnits);
                }

                // FASE 0: Letal (Eq. 92-93)
                ProcessPriority0Letal();

                // FASE 2: Dano periódico regido por Clockticks
                ProcessPriority2ClocktickDamage();

                // FASE 3: Retornos programados (Zombie e Auto-Ressurreição)
                ProcessPriority3Returns();

                // FASE 5: Expiração de Condições temporárias (Eq. 91)
                ProcessPriority5ConditionExpirations();

                // FASE 6: Verificação de Vitória/Derrota
                CheckVictoryDefeat();
                if (IsBattleOver) break;

                // Avanço de CT individual (Eq. 102 / Row 18)
                AdvanceIndividualCT();
            }

            return ticksProcessed;
        }

        private void ProcessPriority0Letal()
        {
            for (int i = 0; i < AllUnits.Count; i++)
            {
                CharacterData u = AllUnits[i];
                if (u.HasStatus(StatusCondition.Letal) && !u.IsDead && !u.IsKO)
                {
                    Log(string.Format("Letal executado sobre {0}: HP reduzido a zero imediatamente.", u.Name));
                    u.CurrentHP = 0;
                    u.EnterKOCondition();
                    u.RemoveCondition(StatusCondition.Letal);
                }
            }
        }

        private void ProcessPriority2ClocktickDamage()
        {
            for (int i = 0; i < AllUnits.Count; i++)
            {
                CharacterData u = AllUnits[i];
                if (u.IsDead || u.IsKO) continue;

                // COND-13: Sentença de Morte regida por Clockticks
                ConditionInstance deathSent = u.GetCondition(StatusCondition.SentencaDeMorte);
                if (deathSent != null && deathSent.RemainingDurationTicks <= 1)
                {
                    Log(string.Format("Sentença de Morte de {0} atingiu o limite: unidade abatida.", u.Name));
                    u.CurrentHP = 0;
                    u.EnterKOCondition();
                    u.RemoveCondition(StatusCondition.SentencaDeMorte);
                }

                // COND-39: Frio Periódico (3 pulsos em Clockticks)
                ConditionInstance frio = u.GetCondition(StatusCondition.FrioPeriodico);
                if (frio != null)
                {
                    int dmg = Math.Max(1, (int)frio.Intensity);
                    u.CurrentHP = Math.Max(0, u.CurrentHP - dmg);
                    Log(string.Format("Frio Periódico atinge {0} causando {1} de dano.", u.Name, dmg));
                    if (u.CurrentHP <= 0) u.EnterKOCondition();
                }
            }
        }

        private void ProcessPriority3Returns()
        {
            for (int i = 0; i < AllUnits.Count; i++)
            {
                CharacterData u = AllUnits[i];
                if (!u.IsKO) continue;

                // COND-20: Auto-Ressurreição (Eq. 84: T = 4 - ceil(LVL/30))
                ConditionInstance autoRez = u.GetCondition(StatusCondition.AutoRessurreicao);
                if (autoRez != null)
                {
                    int lvlFonte = (autoRez.CasterUnit != null) ? autoRez.CasterUnit.Level : u.Level;
                    int tTicks = Math.Max(0, 4 - (int)Math.Ceiling(lvlFonte / 30.0));
                    if (CurrentClocktick >= autoRez.AppliedClocktick + tTicks)
                    {
                        int casterMaxHp = (autoRez.CasterUnit != null) ? autoRez.CasterUnit.MaxHP : u.MaxHP;
                        int rezHp = Math.Min(u.MaxHP, Math.Max(1, (int)Math.Floor(0.125f * casterMaxHp)));
                        u.CurrentHP = rezHp;
                        u.ActiveStatuses.Remove(StatusCondition.Moribundo);
                        u.RemoveCondition(StatusCondition.AutoRessurreicao);
                        Log(string.Format("Auto-Ressurreição executada: {0} retorna à batalha com {1} HP.", u.Name, rezHp));
                    }
                }

                // COND-14: Zombie retorno alternado (3 a 10 Clockticks)
                if (u.HasStatus(StatusCondition.Zombie))
                {
                    // Retorno garantido enquanto o encontro estiver ativo
                    if (u.KOCountdown <= 1)
                    {
                        int rezHp = Math.Max(1, (int)Math.Floor(u.MaxHP * 0.5f));
                        u.CurrentHP = rezHp;
                        u.ActiveStatuses.Remove(StatusCondition.Moribundo);
                        u.KOCountdown = 3;
                        Log(string.Format("Identidade Zombie: {0} ergue-se novamente com {1} HP.", u.Name, rezHp));
                    }
                }
            }
        }

        private void ProcessPriority5ConditionExpirations()
        {
            for (int i = 0; i < AllUnits.Count; i++)
            {
                CharacterData u = AllUnits[i];
                if (u.Conditions == null) continue;

                for (int c = u.Conditions.Count - 1; c >= 0; c--)
                {
                    ConditionInstance cond = u.Conditions[c];
                    if (cond.IsPermanent || cond.IsSuspended) continue;

                    if (cond.TickClock())
                    {
                        Log(string.Format("Condição {0} ({1}) expirou em {2}.", cond.Status, cond.Id, u.Name));
                        u.Conditions.RemoveAt(c);
                        u.ActiveStatuses.Remove(cond.Status);
                    }
                }
            }
        }

        public void CheckVictoryDefeat()
        {
            int team1Alive = 0;
            int team2Alive = 0;

            for (int i = 0; i < Team1.Count; i++)
            {
                CharacterData u = Team1[i];
                // Moribundos, mortos e petrificados contam como incapacitados para derrota
                if (!u.IsDead && !u.IsKO && !u.HasStatus(StatusCondition.Petrificacao))
                    team1Alive++;
            }

            for (int i = 0; i < Team2.Count; i++)
            {
                CharacterData u = Team2[i];
                if (!u.IsDead && !u.IsKO && !u.HasStatus(StatusCondition.Petrificacao))
                    team2Alive++;
            }

            if (team1Alive == 0 && team2Alive == 0)
            {
                IsBattleOver = true;
                WinningTeam = 0; // Empate
                Log("Encontro encerrado em Empate: ambas as equipes foram incapacitadas.");
            }
            else if (team1Alive > 0 && team2Alive == 0)
            {
                IsBattleOver = true;
                WinningTeam = 1; // Equipe 1 vence
                Log("Vitória da Equipe 1! Todos os oponentes foram incapacitados.");
            }
            else if (team2Alive > 0 && team1Alive == 0)
            {
                IsBattleOver = true;
                WinningTeam = 2; // Equipe 2 vence
                Log("Vitória da Equipe 2! Todos os oponentes foram incapacitados.");
            }
        }

        private void AdvanceIndividualCT()
        {
            for (int i = 0; i < AllUnits.Count; i++)
            {
                CharacterData u = AllUnits[i];
                if (u.IsDead || u.IsKO) continue;

                // Petrificado (COND-03) e Paralisia Temporal (COND-01): CT estritamente CONGELADO!
                if (u.HasStatus(StatusCondition.Petrificacao) || u.HasStatus(StatusCondition.ParalisiaTemporal))
                {
                    continue;
                }

                // Cálculo do delta CT por tick com Aceleração / Lentidão
                int spd = u.Speed;
                if (u.HasStatus(StatusCondition.Aceleracao))
                {
                    spd *= 2;
                }
                else if (u.HasStatus(StatusCondition.Lentidao))
                {
                    spd = Math.Max(1, spd / 2);
                }

                u.CurrentCT += spd;
            }
        }

        /// <summary>
        /// Avança a timeline até que uma unidade elegível atinja CT >= 100 e esteja pronta para agir.
        /// Protegido contra loop infinito com limite de passos.
        /// </summary>
        public CharacterData AdvanceTimeline(int maxTicks = 1000)
        {
            if (AllUnits.Count == 0 || IsBattleOver) return null;

            int steps = 0;
            while (steps < maxTicks && !IsBattleOver)
            {
                // Verifica se alguma unidade apta já tem CT >= 100
                CharacterData bestCandidate = null;
                for (int i = 0; i < AllUnits.Count; i++)
                {
                    CharacterData u = AllUnits[i];
                    if (u.IsDead || u.IsKO) continue;
                    if (u.HasStatus(StatusCondition.Petrificacao) || u.HasStatus(StatusCondition.ParalisiaTemporal)) continue;

                    if (u.CurrentCT >= CT_MAX)
                    {
                        if (bestCandidate == null || u.CurrentCT > bestCandidate.CurrentCT)
                        {
                            bestCandidate = u;
                        }
                    }
                }

                if (bestCandidate != null)
                {
                    return bestCandidate;
                }

                // Avança 1 Clocktick
                AdvanceClockticks(1);
                steps++;
            }

            return null;
        }

        /// <summary>
        /// Início de Turno Próprio:
        /// - Pulso solar de Vampirismo (3% HP max se diurno sem Coleira do Vampiro);
        /// - Hemorragia (COND-27);
        /// - Verificação de impedimento de ação (Sono, Atordoamento, Paralisia).
        /// </summary>
        public bool ProcessTurnStart(CharacterData unit)
        {
            if (unit == null || unit.IsDead || unit.IsKO) return false;

            // Pulso solar de Vampiro (Vampirismo! Linha 12)
            if (unit.HasStatus(StatusCondition.Vampirismo) && IsDaylight && !unit.HasVampireCollar)
            {
                int sunDmg = Math.Max(1, (int)Math.Floor(unit.MaxHP * 0.03f));
                unit.CurrentHP = Math.Max(0, unit.CurrentHP - sunDmg);
                Log(string.Format("Vampiro {0} exposto ao sol: sofre {1} de dano solar (3% MaxHP).", unit.Name, sunDmg));
                if (unit.CurrentHP <= 0)
                {
                    unit.EnterKOCondition();
                    return false;
                }
            }

            // Hemorragia (COND-27): dano no início do turno
            if (unit.HasStatus(StatusCondition.Hemorragia))
            {
                int hemoDmg = Math.Max(1, (int)Math.Floor(unit.MaxHP * 0.10f));
                unit.CurrentHP = Math.Max(0, unit.CurrentHP - hemoDmg);
                Log(string.Format("Hemorragia atinge {0}: {1} de dano sofrido.", unit.Name, hemoDmg));
                if (unit.CurrentHP <= 0)
                {
                    unit.EnterKOCondition();
                    return false;
                }
            }

            // Atordoamento (COND-29): consome o turno e se remove
            if (unit.HasStatus(StatusCondition.Atordoamento))
            {
                Log(string.Format("{0} está atordoado e perde seu turno.", unit.Name));
                unit.RemoveCondition(StatusCondition.Atordoamento);
                return false;
            }

            // Sono (COND-02): CT acumulou, mas não pode agir enquanto dorme
            if (unit.HasStatus(StatusCondition.Sono))
            {
                Log(string.Format("{0} está dormindo e não pode agir neste turno.", unit.Name));
                return false;
            }

            // Paralisia / Petrificação
            if (unit.HasStatus(StatusCondition.Petrificacao) || unit.HasStatus(StatusCondition.ParalisiaTemporal))
            {
                return false;
            }

            return true;
        }

        /// <summary>
        /// Final de Turno Próprio (Condições!F13 e Eq. 93):
        /// - Dano de Veneno (COND-12) aplicado estritamente no final do turno próprio;
        /// - Atualização de contagem de KO;
        /// - Decremento do CT consumido (-100).
        /// </summary>
        public int ProcessTurnEnd(CharacterData unit)
        {
            if (unit == null || unit.IsDead) return 0;
            int damageDealt = 0;

            if (unit.HasStatus(StatusCondition.Veneno) && !unit.IsKO)
            {
                float mult = ElementalMatrix.GetMultiplier(ElementType.Veneno, unit.InnateElement);
                if (mult > 0.001f)
                {
                    int poisonDmg = (int)Math.Floor((unit.MaxHP / 8.0f) * mult);
                    if (poisonDmg > 0)
                    {
                        unit.CurrentHP = Math.Max(0, unit.CurrentHP - poisonDmg);
                        damageDealt = poisonDmg;
                        Log(string.Format("Veneno no fim de turno atinge {0}: {1} dano (HP={2}/{3}).",
                            unit.Name, poisonDmg, unit.CurrentHP, unit.MaxHP));
                        if (unit.CurrentHP <= 0)
                        {
                            unit.EnterKOCondition();
                        }
                    }
                }
            }

            if (unit.IsKO)
            {
                unit.UpdateTurnCountdown();
            }

            // Consumo ordinário de 100 CT do turno
            unit.CurrentCT = Math.Max(0, unit.CurrentCT - CT_MAX);
            return damageDealt;
        }
    }

    /// <summary>
    /// Motor Central de Combate SfNL (Compatibilidade com chamadas globais e instanciadas).
    /// </summary>
    public class CombatEngine
    {
        public const int CT_MAX = 100;
        private readonly BattleEncounter m_encounter;

        public BattleEncounter Encounter { get { return m_encounter; } }

        public CombatEngine()
        {
            m_encounter = new BattleEncounter();
        }

        public CombatEngine(BattleEncounter encounter)
        {
            m_encounter = encounter ?? new BattleEncounter();
        }

        public void RegisterUnit(CharacterData unit)
        {
            if (unit != null)
                m_encounter.AddParticipant(unit, 1);
        }

        public CharacterData AdvanceTimeline()
        {
            return m_encounter.AdvanceTimeline();
        }

        public bool ProcessTurnStart(CharacterData unit)
        {
            return m_encounter.ProcessTurnStart(unit);
        }

        public int ProcessTurnEnd(CharacterData unit)
        {
            return m_encounter.ProcessTurnEnd(unit);
        }

        public int AdvanceClockticks(int ticks)
        {
            return m_encounter.AdvanceClockticks(ticks);
        }

        public int ExecuteAttack(CombatAction action, out bool isHit, out bool isEvaded, out bool isMiss)
        {
            isHit = false;
            isEvaded = false;
            isMiss = false;

            if (action == null || action.Attacker == null || action.Target == null) return 0;
            CharacterData att = action.Attacker;
            CharacterData def = action.Target;

            if (def.IsDead || def.IsKO) return 0;

            // Alvo Petrificado: imune a todo dano físico e mágico
            if (def.HasStatus(StatusCondition.Petrificacao))
            {
                isHit = true;
                return 0;
            }

            System.Random rng = action.CustomRng;

            // 1. Verificação de Precisão do Atacante (Miss)
            if (!action.ForceHit)
            {
                bool attackerBlind = att.HasStatus(StatusCondition.Cegueira);
                if (!CombatFormulas.CheckHitAccuracy(attackerBlind, action.BonusHitChance, rng))
                {
                    isMiss = true;
                    return 0;
                }
            }

            // 2. Verificação de Evasão Sequencial (Eq. 105: W -> C -> S -> A)
            if (action.CanBeEvaded && !action.ForceHit)
            {
                bool incapacitated = def.HasStatus(StatusCondition.Sono) ||
                                     def.HasStatus(StatusCondition.Petrificacao) ||
                                     def.HasStatus(StatusCondition.ParalisiaTemporal) ||
                                     def.HasStatus(StatusCondition.Paralisia) ||
                                     def.IsKO || def.IsDead;

                string evadedBy;
                int weaponEvade = def.WeaponEvade;
                int classEvade = def.ClassEvade;
                int shieldEvade = action.IsPhysical ? def.ShieldPhysicalEvade : def.ShieldMagicalEvade;
                int accessoryEvade = def.AccessoryEvade;

                if (CombatFormulas.CheckSequentialEvasion(action.Facing, weaponEvade, classEvade, shieldEvade, accessoryEvade, incapacitated, rng, out evadedBy))
                {
                    isEvaded = true;
                    return 0;
                }
            }

            // Acerto confirmado
            isHit = true;

            // Acerto físico acorda unidade em sono mesmo com dano 0
            if (action.IsPhysical && def.HasStatus(StatusCondition.Sono))
            {
                def.RemoveCondition(StatusCondition.Sono);
            }

            // 3. Pipeline Canônico de Dano (Equação 53)
            int grossDamage;
            if (action.IsPhysical)
            {
                int wp = Math.Max(1, att.WP_R + att.WP_L);
                grossDamage = att.PA * wp;
            }
            else
            {
                float feFactor = Math.Max(0, att.Morale.Fe) / 100.0f;
                grossDamage = (int)Math.Floor(att.MA * action.BasePower * feFactor);
            }

            int defPoints = action.IsPhysical ? def.PhysicalDefense : 0;
            float rNat = 0f;
            if (def.IsGolem)
            {
                rNat = def.NaturalDamageMitigation;
            }
            else if (!action.IsPhysical)
            {
                rNat = CombatFormulas.CalculateMagicResistance(def.Morale.Fervor);
            }

            float mArm = 0f;
            if (action.IsPhysical)
            {
                mArm = def.ShieldPhysicalMitigation / 100.0f;
            }
            else
            {
                mArm = def.ShieldMagicalMitigation / 100.0f;
            }

            float mHab = 0f;
            if (!action.IsPhysical && def.HasStatus(StatusCondition.BarreiraMagica))
            {
                mHab = 1.0f / 3.0f; // Barreira Mágica: 1/3 de mitigação
            }

            // Multiplicador elemental total (Eq. 3 / DEC-61)
            int targetImmuneMask = 0;
            if (def.OriginalRace == RaceType.Oni)
            {
                targetImmuneMask |= (1 << (int)ElementType.Fogo);
            }

            float totalElemMult;
            ElementType weaponElem = (att.EquippedRightHand != null) ? att.EquippedRightHand.InnateElement : ElementType.None;

            if (action.SecondaryElement != ElementType.None && action.SecondaryElement != action.ActionElement)
            {
                totalElemMult = ElementalMatrix.CalculateDualCombatMultiplier(
                    action.ActionElement,
                    action.SecondaryElement,
                    att.InnateElement,
                    weaponElem,
                    new List<ElementType> { def.InnateElement },
                    targetImmuneMask, 0, 0);
            }
            else
            {
                totalElemMult = ElementalMatrix.CalculateCombatMultiplier(
                    action.ActionElement,
                    att.InnateElement,
                    weaponElem,
                    new List<ElementType> { def.InnateElement },
                    targetImmuneMask, 0, 0);
            }

            int finalDamage = CombatFormulas.CalculateLiquidDamageEq53(grossDamage, defPoints, rNat, mArm, mHab, totalElemMult);

            def.CurrentHP = Math.Max(0, def.CurrentHP - finalDamage);
            if (def.CurrentHP <= 0)
            {
                def.EnterKOCondition();
            }

            return finalDamage;
        }

        public int ExecuteAttack(CombatAction action)
        {
            bool hit, evaded, miss;
            return ExecuteAttack(action, out hit, out evaded, out miss);
        }

        public int ExecuteUmbraNexus(CharacterData caster, CharacterData target, ArenaAionEnvironment arena, out int damage, out bool blinded)
        {
            damage = 0;
            blinded = false;
            if (caster == null || target == null) return 0;

            int grossCost = 50;
            if (arena != null)
            {
                float ga;
                if (!arena.ExecutePayment(caster, grossCost, out ga))
                    return 0;
            }
            else
            {
                if ((caster.CurrentMP + caster.CurrentINL) < grossCost) return 0;
                caster.CurrentMP = Math.Max(0, caster.CurrentMP - grossCost);
            }

            int baseDmg = caster.MA * 15;
            float elemMult = ElementalMatrix.GetMultiplier(ElementType.Sombras, target.InnateElement);
            int mit = target.ShieldPhysicalMitigation;
            damage = Math.Max(0, (int)((baseDmg * (100 - mit) / 100.0f) * elemMult));

            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            if (target.CurrentHP <= 0) target.EnterKOCondition();

            if (!target.HasStatus(StatusCondition.Cegueira) && !target.IsDead)
            {
                target.ApplyCondition(StatusCondition.Cegueira, 8, caster, 0f, "Umbra Nexus");
                blinded = true;
            }

            return damage;
        }

        public List<CharacterData> ExecuteBencao(CharacterData caster, IList<CharacterData> allUnitsOnMap, Func<CharacterData, bool> isAllyPredicate)
        {
            List<CharacterData> affectedAllies = new List<CharacterData>();
            if (caster == null || allUnitsOnMap == null) return affectedAllies;

            for (int i = 0; i < allUnitsOnMap.Count; i++)
            {
                CharacterData u = allUnitsOnMap[i];
                if (u.IsDead) continue;
                if (isAllyPredicate != null && !isAllyPredicate(u)) continue;

                affectedAllies.Add(u);

                if (!u.HasStatus(StatusCondition.BarreiraMagica))
                    u.ApplyCondition(StatusCondition.BarreiraMagica, 8, caster, 0.33f, "Bênção");

                if (!u.HasStatus(StatusCondition.Veneno))
                {
                    if (!u.HasStatus(StatusCondition.Regen))
                        u.ApplyCondition(StatusCondition.Regen, 8, caster, 0.40f, "Bênção");
                }
            }

            return affectedAllies;
        }
    }
}
