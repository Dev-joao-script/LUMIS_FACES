// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Contabilidade Integral de Aions e INL (Eq. 11-13, 24, 106, 115-122 e CN01-CN24)
// ============================================================================

namespace SfNL.Core.Atmosphere
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using SfNL.Core.Rules;
    using SfNL.Core.Telemetry;

    public class VirtualCommitment
    {
        public string CastId { get; set; }
        public string UnitId { get; set; }
        public string AbilityId { get; set; }
        public double Cost { get; set; }
        public int TotalRecitationTurns { get; set; }
        public int RemainingRecitationTurns { get; set; }
        public int TargetX { get; set; }
        public int TargetY { get; set; }
        public string TargetUnitId { get; set; }
    }

    public class UnitAionAccount
    {
        public string UnitId { get; set; }
        public PhysiologyTag Physiology { get; set; }
        public double A_nat { get; set; }
        public double A_ef { get; set; }
        public double A { get; set; }            // Aions normais atuais
        public double I { get; set; }            // INL atual
        public double INL_max { get; set; }      // Teto de INL
        public double P { get; set; }            // Total de compromissos virtuais ativos
        public double Fervor_ef { get; set; }
        public double Speed_ef { get; set; }
        public double TA { get; set; }           // Bônus TA decimal (ex: 0.15)
        public int LVL { get; set; }
        public bool IsEthereal { get; set; }
        public bool IsAlive { get; set; }
        public bool IsMoribundo { get; set; }
        public bool HasMorsNegata { get; set; }
        public bool IsSleeping { get; set; }
        public bool IsConfused { get; set; }
        public bool IsDisabled { get; set; }
        public bool IsPetrified { get; set; }
        public bool IsStopped { get; set; }
        public bool IsFrog { get; set; }

        private bool m_explicitIncapacitating;
        public bool HasIncapacitatingCondition
        {
            get { return m_explicitIncapacitating || IsSleeping || IsConfused || IsDisabled || IsPetrified || IsStopped; }
            set { m_explicitIncapacitating = value; }
        }
        public string IneligibilityReason { get; set; }

        public readonly List<VirtualCommitment> Commitments = new List<VirtualCommitment>();

        public double ScoreS
        {
            get
            {
                return Math.Max(0.0, Fervor_ef) * Math.Max(0.0, Speed_ef) * (1.0 + TA);
            }
        }

        public double FreeBalance
        {
            get
            {
                return Math.Max(0.0, (A + I) - P);
            }
        }

        public double RawL
        {
            get
            {
                double m = IsEthereal ? 1.5 : 1.0;
                return (ScoreS / 20.0) * m;
            }
        }

        public int CalculateL()
        {
            return (int)Math.Floor(RawL);
        }

        public double CalculateTickAbsorptionPotential(double bankINL)
        {
            if (!IsAlive || (IsMoribundo && !HasMorsNegata) || Physiology == PhysiologyTag.Exalador || Speed_ef <= 0 || HasIncapacitatingCondition)
            {
                return 0.0;
            }
            int L = CalculateL();
            double space = Math.Floor(Math.Max(0.0, INL_max - I));
            return Math.Min(Math.Floor(Math.Max(0.0, bankINL)), Math.Min((double)L, space));
        }
    }

    public class AionsEconomySystem
    {
        private double m_naturalConcentrationN = 0.0;
        private double m_bankINL = 0.0;
        private bool m_isInitialized = false;
        private readonly Dictionary<string, UnitAionAccount> m_accounts = new Dictionary<string, UnitAionAccount>();
        private IBattleTraceSink m_traceSink;

        public double NaturalConcentrationN { get { return m_naturalConcentrationN; } }
        public double BankINL { get { return m_bankINL; } }
        public bool IsInitialized { get { return m_isInitialized; } }
        public IReadOnlyDictionary<string, UnitAionAccount> Accounts { get { return m_accounts; } }

        public AionsEconomySystem(IBattleTraceSink sink = null)
        {
            m_traceSink = sink;
        }

        public void SetSink(IBattleTraceSink sink)
        {
            m_traceSink = sink;
        }

        public void RegisterUnit(UnitAionAccount account)
        {
            if (account == null || string.IsNullOrEmpty(account.UnitId)) return;
            m_accounts[account.UnitId] = account;
        }

        public UnitAionAccount GetAccount(string unitId)
        {
            if (unitId != null && m_accounts.ContainsKey(unitId))
            {
                return m_accounts[unitId];
            }
            return null;
        }

        /// <summary>
        /// Configura a concentração natural N da arena (Eq. 117).
        /// </summary>
        public void SetNaturalConcentrationN(double n)
        {
            m_naturalConcentrationN = n;
        }

        /// <summary>
        /// Define diretamente o saldo do Banco Atmosférico (usado em fixtures ou depuração).
        /// </summary>
        public void SetBankINL(double b)
        {
            m_bankINL = b;
        }

        /// <summary>
        /// Inicialização Fisiológica (Seção 16.2):
        /// Inalador: A = 0; Desconexo: A = floor(0.70 * A_ef); Exalador: A = A_ef. I = 0.
        /// </summary>
        public void InitializePhysiologicalReserves()
        {
            foreach (var kvp in m_accounts)
            {
                var acc = kvp.Value;
                acc.I = 0.0;
                acc.P = 0.0;
                acc.Commitments.Clear();

                switch (acc.Physiology)
                {
                    case PhysiologyTag.Inalador:
                        acc.A = 0.0;
                        acc.INL_max = acc.A_ef;
                        break;
                    case PhysiologyTag.Desconexo:
                        acc.A = Math.Floor(0.70 * acc.A_ef);
                        acc.INL_max = acc.A_ef;
                        break;
                    case PhysiologyTag.Exalador:
                        acc.A = acc.A_ef;
                        acc.INL_max = 0.0;
                        break;
                    default:
                        acc.A = 0.0;
                        acc.INL_max = acc.A_ef;
                        break;
                }
            }
        }

        /// <summary>
        /// Rateio Inicial de Aions Normais antes do Tick 1 (Eq. 118-119 / Seção 16.3).
        /// Retorna verdadeiro se executado; no-op caso já inicializado.
        /// </summary>
        public bool PerformInitialRateio(int clocktick = 0)
        {
            if (m_isInitialized)
            {
                // Segunda tentativa é no-op comprovado
                return false;
            }
            m_isInitialized = true;

            InitializePhysiologicalReserves();

            double remainingN = m_naturalConcentrationN;

            // Construir fila de candidatos elegíveis
            var queue = new List<UnitAionAccount>();
            foreach (var acc in m_accounts.Values)
            {
                // Exaladores e unidades com Speed <= 0 são excluídas do rateio de N
                if (acc.Physiology == PhysiologyTag.Exalador) continue;
                if (acc.Speed_ef <= 0) continue;
                queue.Add(acc);
            }

            // Ordenação: 1) Maior S; 2) Maior LVL; 3) Maior A_ef/Speed; 4) Menor ID
            queue.Sort(delegate(UnitAionAccount x, UnitAionAccount y)
            {
                int cmpS = y.ScoreS.CompareTo(x.ScoreS);
                if (cmpS != 0) return cmpS;

                int cmpLvl = y.LVL.CompareTo(x.LVL);
                if (cmpLvl != 0) return cmpLvl;

                double ratioX = x.Speed_ef > 0 ? (x.A_ef / x.Speed_ef) : 0;
                double ratioY = y.Speed_ef > 0 ? (y.A_ef / y.Speed_ef) : 0;
                int cmpRatio = ratioY.CompareTo(ratioX);
                if (cmpRatio != 0) return cmpRatio;

                return string.CompareOrdinal(x.UnitId, y.UnitId);
            });

            // Passagem única de distribuição
            foreach (var acc in queue)
            {
                int L = acc.CalculateL();
                double space = Math.Floor(Math.Max(0.0, acc.A_ef - acc.A));
                double credit = Math.Min(Math.Floor(remainingN), Math.Min(space, (double)L));

                acc.A += credit;
                remainingN -= credit;

                if (m_traceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.AIONS,
                        EventType = "INITIAL_AION_RATEIO_CREDIT",
                        Clocktick = clocktick,
                        ActorUnitId = acc.UnitId,
                        FinalValue = credit,
                        Outcome = TraceOutcome.SUCCESS,
                        Reason = string.Format(CultureInfo.InvariantCulture, "Rateio inicial: L={0}, Espaço={1}, N_restante={2}, Crédito={3}", L, space, remainingN, credit)
                    };
                    ev.Parameters["effective"] = credit.ToString("F4", CultureInfo.InvariantCulture);
                    m_traceSink.Emit(ev);
                }
            }

            // Transferência única de qualquer N restante para o Banco Atmosférico B
            m_bankINL += remainingN;
            double transferredN = remainingN;
            remainingN = 0.0;

            if (m_traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.AIONS,
                    EventType = "INITIAL_AION_RATEIO_COMPLETED",
                    Clocktick = clocktick,
                    FinalValue = transferredN,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Rateio concluído: N restante transferido para Banco B: {0}", transferredN)
                };
                ev.Parameters["b_after"] = m_bankINL.ToString("F4", CultureInfo.InvariantCulture);
                m_traceSink.Emit(ev);
            }

            return true;
        }

        /// <summary>
        /// Captação de INL em CADA Clocktick (Eq. 119-121 / Seção 16.4).
        /// Implementa validação estrita do estado lógico de vida (Eq. 121) e telemetria estendida.
        /// </summary>
        public void ProcessClocktickInlAbsorption(int clocktick)
        {
            var queue = new List<UnitAionAccount>();
            foreach (var acc in m_accounts.Values)
            {
                // Eq. 121: Validação do estado lógico de vida e elegibilidade de captação
                string exclusionReason = null;
                if (!acc.IsAlive || (acc.IsMoribundo && !acc.HasMorsNegata))
                {
                    exclusionReason = !acc.IsAlive ? "UNIDADE_FALECIDA" : "UNIDADE_MORIBUNDA_SEM_MORS_NEGATA";
                }
                else if (acc.Physiology == PhysiologyTag.Exalador)
                {
                    exclusionReason = "FISIOLOGIA_EXALADORA";
                }
                else if (acc.Speed_ef <= 0)
                {
                    exclusionReason = "VELOCIDADE_NULA_OU_NEGATIVA";
                }
                else if (acc.IsSleeping)
                {
                    exclusionReason = "CONDICAO_IMPEDITIVA_SONO";
                }
                else if (acc.IsConfused)
                {
                    exclusionReason = "CONDICAO_IMPEDITIVA_CONFUSAO";
                }
                else if (acc.IsDisabled)
                {
                    exclusionReason = "CONDICAO_IMPEDITIVA_DESABILITAR";
                }
                else if (acc.IsPetrified)
                {
                    exclusionReason = "CONDICAO_IMPEDITIVA_PETRIFICACAO";
                }
                else if (acc.IsStopped)
                {
                    exclusionReason = "CONDICAO_IMPEDITIVA_PARALISIA_TEMPORAL";
                }
                else if (acc.HasIncapacitatingCondition)
                {
                    exclusionReason = "CONDICAO_IMPEDITIVA";
                }

                if (exclusionReason != null)
                {
                    acc.IneligibilityReason = exclusionReason;
                    // Moribundos e demais unidades inelegíveis devem possuir L efetivo igual a zero e ser excluídos da fila de distribuição
                    if (m_traceSink != null)
                    {
                        var ev = new BattleTraceEvent
                        {
                            Category = TraceCategory.AIONS,
                            EventType = "CLOCKTICK_INL_EXCLUDED",
                            Clocktick = clocktick,
                            ActorUnitId = acc.UnitId,
                            FinalValue = 0.0,
                            Outcome = TraceOutcome.REJECTED,
                            Reason = string.Format(CultureInfo.InvariantCulture,
                                "Exclusão da captação Eq.121: {0} (IsAlive={1}, Moribundo={2}, MorsNegata={3}, Fisiologia={4}, L_efetivo=0)",
                                exclusionReason, acc.IsAlive, acc.IsMoribundo, acc.HasMorsNegata, acc.Physiology)
                        };
                        ev.Parameters["reason"] = exclusionReason;
                        ev.Parameters["is_alive"] = acc.IsAlive.ToString();
                        ev.Parameters["is_moribundo"] = acc.IsMoribundo.ToString();
                        ev.Parameters["has_mors_negata"] = acc.HasMorsNegata.ToString();
                        ev.Parameters["physiology"] = acc.Physiology.ToString();
                        ev.Parameters["l_effective"] = "0";
                        m_traceSink.Emit(ev);
                    }
                    continue;
                }

                queue.Add(acc);
            }

            // Ordenação: 1) Maior S; 2) Maior LVL; 3) Maior A_ef/Speed; 4) Menor ID
            queue.Sort(delegate(UnitAionAccount x, UnitAionAccount y)
            {
                int cmpS = y.ScoreS.CompareTo(x.ScoreS);
                if (cmpS != 0) return cmpS;

                int cmpLvl = y.LVL.CompareTo(x.LVL);
                if (cmpLvl != 0) return cmpLvl;

                double ratioX = x.Speed_ef > 0 ? (x.A_ef / x.Speed_ef) : 0;
                double ratioY = y.Speed_ef > 0 ? (y.A_ef / y.Speed_ef) : 0;
                int cmpRatio = ratioY.CompareTo(ratioX);
                if (cmpRatio != 0) return cmpRatio;

                return string.CompareOrdinal(x.UnitId, y.UnitId);
            });

            for (int qIdx = 0; qIdx < queue.Count; qIdx++)
            {
                var acc = queue[qIdx];
                int L = acc.CalculateL();
                double rawL = acc.RawL;
                double space = Math.Floor(Math.Max(0.0, acc.INL_max - acc.I));
                double credit = Math.Min(Math.Floor(m_bankINL), Math.Min((double)L, space));

                double bBefore = m_bankINL;
                double iBefore = acc.I;

                acc.I += credit;
                m_bankINL -= credit;

                if (m_traceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.AIONS,
                        EventType = "CLOCKTICK_INL_ABSORPTION",
                        Clocktick = clocktick,
                        ActorUnitId = acc.UnitId,
                        FinalValue = credit,
                        Outcome = credit > 0 ? TraceOutcome.SUCCESS : TraceOutcome.NO_CHANGE,
                        Reason = string.Format(CultureInfo.InvariantCulture,
                            "Captação tick: B={0:F2}->{1:F2}, I={2}->{3}, L={4} (raw={5:F2}), Espaço={6}, Fila={7}",
                            bBefore, m_bankINL, iBefore, acc.I, L, rawL, space, qIdx + 1)
                    };
                    ev.Parameters["order"] = (qIdx + 1).ToString(CultureInfo.InvariantCulture);
                    ev.Parameters["queue_position"] = (qIdx + 1).ToString(CultureInfo.InvariantCulture);
                    ev.Parameters["effective"] = credit.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["b_before"] = bBefore.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["b_after"] = m_bankINL.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["ui_before"] = iBefore.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["ui_after"] = acc.I.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["fervor_ef"] = acc.Fervor_ef.ToString("F2", CultureInfo.InvariantCulture);
                    ev.Parameters["speed_ef"] = acc.Speed_ef.ToString("F2", CultureInfo.InvariantCulture);
                    ev.Parameters["ta"] = acc.TA.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["score_s"] = acc.ScoreS.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["lvl"] = acc.LVL.ToString(CultureInfo.InvariantCulture);
                    double ratio = acc.Speed_ef > 0 ? (acc.A_ef / acc.Speed_ef) : 0.0;
                    ev.Parameters["a_speed_ratio"] = ratio.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["tiebreak_id"] = acc.UnitId;
                    ev.Parameters["is_ethereal"] = acc.IsEthereal.ToString();
                    ev.Parameters["is_alive"] = acc.IsAlive.ToString();
                    ev.Parameters["is_moribundo"] = acc.IsMoribundo.ToString();
                    ev.Parameters["has_mors_negata"] = acc.HasMorsNegata.ToString();
                    ev.Parameters["l_raw"] = rawL.ToString("F4", CultureInfo.InvariantCulture);
                    ev.Parameters["l_effective"] = L.ToString(CultureInfo.InvariantCulture);
                    ev.Parameters["life_state"] = acc.IsAlive ? (acc.IsMoribundo ? "Moribundo" : "Vivo") : "Morto";
                    ev.Parameters["physiology"] = acc.Physiology.ToString();
                    ev.Parameters["conditions"] = acc.HasIncapacitatingCondition ? "Impeditiva" : "Normal";
                    m_traceSink.Emit(ev);
                }
            }
        }

        /// <summary>
        /// Declaração de Conjuração (Seção 16.6):
        /// Valida: FreeBalance = max(0, A + I - P) >= C.
        /// Se aceita, registra compromisso virtual sob CastId; A, I, B inalterados.
        /// </summary>
        public bool DeclareConjuration(string castId, string unitId, string abilityId, double cost, int recitationTurns, int targetX, int targetY, string targetUnitId, int clocktick, out string reason)
        {
            var acc = GetAccount(unitId);
            if (acc == null)
            {
                reason = "Unidade não cadastrada na economia.";
                return false;
            }

            double freeBalance = acc.FreeBalance;
            if (freeBalance < cost)
            {
                reason = string.Format(CultureInfo.InvariantCulture,
                    "Saldo livre insuficiente para declaração: Custo={0:F1}, SaldoLivre={1:F1} (A={2:F1}, I={3:F1}, P={4:F1})",
                    cost, freeBalance, acc.A, acc.I, acc.P);

                if (m_traceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.AIONS,
                        EventType = "CONJURATION_DECLARATION_REJECTED",
                        Clocktick = clocktick,
                        ActorUnitId = unitId,
                        SkillId = abilityId,
                        RawValue = cost,
                        Outcome = TraceOutcome.REJECTED,
                        Reason = reason
                    };
                    m_traceSink.Emit(ev);
                }
                return false;
            }

            var commitment = new VirtualCommitment
            {
                CastId = castId,
                UnitId = unitId,
                AbilityId = abilityId,
                Cost = cost,
                TotalRecitationTurns = recitationTurns,
                RemainingRecitationTurns = recitationTurns,
                TargetX = targetX,
                TargetY = targetY,
                TargetUnitId = targetUnitId
            };

            acc.Commitments.Add(commitment);
            acc.P += cost;
            reason = "Declaração aceita com compromisso virtual registrado.";

            if (m_traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.AIONS,
                    EventType = "CONJURATION_DECLARED",
                    Clocktick = clocktick,
                    ActorUnitId = unitId,
                    SkillId = abilityId,
                    FinalValue = cost,
                    Outcome = TraceOutcome.ACCEPTED,
                    Reason = string.Format(CultureInfo.InvariantCulture, "CastId={0} registrado. P={1:F1}. Barras A={2:F1}, I={3:F1}, B={4:F1} inalteradas.", castId, acc.P, acc.A, acc.I, m_bankINL)
                };
                ev.Parameters["p_after"] = acc.P.ToString("F4", CultureInfo.InvariantCulture);
                m_traceSink.Emit(ev);
            }

            return true;
        }

        /// <summary>
        /// Execução e Pagamento de Feitiço (Seção 16.7):
        /// Paga primeiro de INL (I), depois de Aions normais (A).
        /// Retorno fisiológico ao Banco B: Inalador 50%, Desconexo 70%, Exalador 100% de dA.
        /// </summary>
        public bool ExecuteAndPayConjuration(string castId, string unitId, int clocktick, out double dI, out double dA, out string reason)
        {
            dI = 0.0;
            dA = 0.0;
            var acc = GetAccount(unitId);
            if (acc == null)
            {
                reason = "Unidade não cadastrada.";
                return false;
            }

            VirtualCommitment commitment = null;
            for (int i = 0; i < acc.Commitments.Count; i++)
            {
                if (acc.Commitments[i].CastId == castId)
                {
                    commitment = acc.Commitments[i];
                    break;
                }
            }

            if (commitment == null)
            {
                reason = "Compromisso CastId não encontrado.";
                return false;
            }

            double cost = commitment.Cost;
            if (acc.A + acc.I < cost)
            {
                // Inadimplência na execução: cancelamento compulsório com penalidade 30%
                reason = "Saldo insuficiente na execução. Disparada interrupção compulsória.";
                CancelOrInterruptConjuration(castId, unitId, clocktick, "INSUFFICIENT_FUNDS_AT_EXECUTION");
                return false;
            }

            // Pagamento: primeiro INL, depois Aions
            dI = Math.Min(acc.I, cost);
            dA = cost - dI;

            acc.I -= dI;
            acc.A -= dA;

            // Retorno fisiológico de dA ao Banco Atmosférico B
            double returnRate = (acc.Physiology == PhysiologyTag.Inalador) ? 0.50 :
                                (acc.Physiology == PhysiologyTag.Desconexo) ? 0.70 : 1.00;
            double bankDeposit = dA * returnRate;
            m_bankINL += bankDeposit;

            // Liberação específica deste compromisso
            acc.Commitments.Remove(commitment);
            acc.P = Math.Max(0.0, acc.P - cost);

            reason = string.Format(CultureInfo.InvariantCulture,
                "Feitiço executado. Pago: dI={0:F1}, dA={1:F1}. Retorno ao Banco B={2:F1}. P restante={3:F1}",
                dI, dA, bankDeposit, acc.P);

            if (m_traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.AIONS,
                    EventType = "CONJURATION_PAID_AND_EXECUTED",
                    Clocktick = clocktick,
                    ActorUnitId = unitId,
                    SkillId = commitment.AbilityId,
                    FinalValue = cost,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = reason
                };
                ev.Parameters["dI"] = dI.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["dA"] = dA.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["bank_deposit"] = bankDeposit.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["b_after"] = m_bankINL.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["p_after"] = acc.P.ToString("F4", CultureInfo.InvariantCulture);
                m_traceSink.Emit(ev);
            }

            return true;
        }

        /// <summary>
        /// Cancelamento ou Interrupção com Multa de 30% (Seção 16.8 / Eq. 13 e 116):
        /// Multa D = min(A + I, 0.30 * C) exato sem truncamento inteiro.
        /// Débito: dA = min(A, D), dI = D - dA. Banco B recebe D integralmente.
        /// </summary>
        public bool CancelOrInterruptConjuration(string castId, string unitId, int clocktick, string interruptReason)
        {
            var acc = GetAccount(unitId);
            if (acc == null) return false;

            VirtualCommitment commitment = null;
            for (int i = 0; i < acc.Commitments.Count; i++)
            {
                if (acc.Commitments[i].CastId == castId)
                {
                    commitment = acc.Commitments[i];
                    break;
                }
            }
            if (commitment == null) return false;

            double cost = commitment.Cost;
            double penalty = 0.30 * cost; // 30% exato
            double D = Math.Min(acc.A + acc.I, penalty);

            double dA = Math.Min(acc.A, D);
            double dI = D - dA;

            acc.A -= dA;
            acc.I -= dI;
            m_bankINL += D; // Banco recebe integralmente a penalidade

            acc.Commitments.Remove(commitment);
            acc.P = Math.Max(0.0, acc.P - cost);

            if (m_traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.AIONS,
                    EventType = "CONJURATION_CANCELLED_OR_INTERRUPTED",
                    Clocktick = clocktick,
                    ActorUnitId = unitId,
                    SkillId = commitment.AbilityId,
                    FinalValue = D,
                    Outcome = TraceOutcome.ACCEPTED,
                    Reason = string.Format(CultureInfo.InvariantCulture,
                        "Interrupção CastId={0}: Multa={1:F4} (dA={2:F4}, dI={3:F4}). B+={4:F4} -> B={5:F4}. Motivo: {6}",
                        castId, D, dA, dI, D, m_bankINL, interruptReason)
                };
                ev.Parameters["penalty"] = D.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["dA"] = dA.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["dI"] = dI.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["b_after"] = m_bankINL.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["p_after"] = acc.P.ToString("F4", CultureInfo.InvariantCulture);
                m_traceSink.Emit(ev);
            }

            return true;
        }

        /// <summary>
        /// Pagamento Combinado de Habilidades / Magias Instantâneas (Eq. 115):
        /// Consome primeiro o máximo possível da barra INL (I) e completa com Aions normais (A).
        /// Retorno fisiológico ao Banco B: Inalador 50%, Desconexo 70%, Exalador 100% de dA.
        /// </summary>
        public bool PayCombinedAions(string unitId, double cost, int clocktick, out double dI, out double dA, out string reason)
        {
            dI = 0.0;
            dA = 0.0;
            var acc = GetAccount(unitId);
            if (acc == null)
            {
                reason = "Unidade não cadastrada na economia de Aions.";
                return false;
            }

            if (acc.A + acc.I < cost)
            {
                reason = string.Format(CultureInfo.InvariantCulture,
                    "Saldo insuficiente para pagamento combinado: Custo={0:F1}, SaldoTotal={1:F1} (A={2:F1}, I={3:F1})",
                    cost, acc.A + acc.I, acc.A, acc.I);
                return false;
            }

            // Consumir primeiro INL, depois Aions normais
            dI = Math.Min(acc.I, cost);
            dA = cost - dI;

            acc.I -= dI;
            acc.A -= dA;

            // Retorno fisiológico incide EXCLUSIVAMENTE sobre dA (Eq. 120 / Seção 13)
            double returnRate = (acc.Physiology == PhysiologyTag.Inalador) ? 0.50 :
                                (acc.Physiology == PhysiologyTag.Desconexo) ? 0.70 : 1.00;
            double bankDeposit = dA * returnRate;
            m_bankINL += bankDeposit;

            reason = string.Format(CultureInfo.InvariantCulture,
                "Pagamento combinado realizado: dI={0:F1}, dA={1:F1}. Retorno ao Banco B={2:F1} (Taxa={3:P0}). A_novo={4:F1}, I_novo={5:F1}, B_novo={6:F2}",
                dI, dA, bankDeposit, returnRate, acc.A, acc.I, m_bankINL);

            if (m_traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.AIONS,
                    EventType = "AIONS_COMBINED_PAYMENT",
                    Clocktick = clocktick,
                    ActorUnitId = unitId,
                    FinalValue = cost,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = reason
                };
                ev.Parameters["dI"] = dI.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["dA"] = dA.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["bank_deposit"] = bankDeposit.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["b_after"] = m_bankINL.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["a_after"] = acc.A.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["i_after"] = acc.I.ToString("F4", CultureInfo.InvariantCulture);
                m_traceSink.Emit(ev);
            }

            return true;
        }

        /// <summary>
        /// Drenagem de Aions Normais (Seções 16 e 17 / Eq. 122):
        /// Drena EXCLUSIVAMENTE da reserva normal (A), sem tocar em INL (I).
        /// Perdas por drenagem NÃO alimentam o Banco INL.
        /// </summary>
        public bool DrainNormalAions(string unitId, double amount, int clocktick, out double drainedAmount)
        {
            drainedAmount = 0.0;
            var acc = GetAccount(unitId);
            if (acc == null) return false;

            drainedAmount = Math.Min(acc.A, amount);
            acc.A -= drainedAmount;
            // INL (acc.I) e Banco B (m_bankINL) permanecem rigorosamente inalterados!

            if (m_traceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.AIONS,
                    EventType = "NORMAL_AIONS_DRAINED",
                    Clocktick = clocktick,
                    ActorUnitId = unitId,
                    FinalValue = drainedAmount,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture,
                        "Drenagem de A normal: {0:F1} drenados. A_novo={1:F1}. I={2:F1} e Banco B={3:F2} inalterados.",
                        drainedAmount, acc.A, acc.I, m_bankINL)
                };
                ev.Parameters["drained"] = drainedAmount.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["a_after"] = acc.A.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["i_after"] = acc.I.ToString("F4", CultureInfo.InvariantCulture);
                ev.Parameters["b_after"] = m_bankINL.ToString("F4", CultureInfo.InvariantCulture);
                m_traceSink.Emit(ev);
            }

            return true;
        }

        /// <summary>
        /// Ajuste de Capacidade Efetiva A_ef (Seção 18 / Eq. 120):
        /// Para Inaladores e Desconexos: INL_max = A_ef.
        /// Ao reduzir: I = min(I, INL_max_novo). Excedente é descartado sem depósito em B.
        /// Ao aumentar: não gera INL gratuitamente.
        /// </summary>
        public void UpdateCapacityA_ef(string unitId, double newA_ef, int clocktick = 0)
        {
            var acc = GetAccount(unitId);
            if (acc == null) return;

            acc.A_ef = newA_ef;
            if (acc.Physiology != PhysiologyTag.Exalador)
            {
                acc.INL_max = newA_ef;
                if (acc.I > acc.INL_max)
                {
                    double discarded = acc.I - acc.INL_max;
                    acc.I = acc.INL_max;
                    // Descarte sem depósito no banco!
                    if (m_traceSink != null)
                    {
                        var ev = new BattleTraceEvent
                        {
                            Category = TraceCategory.AIONS,
                            EventType = "INL_CAPACITY_REDUCED_DISCARD",
                            Clocktick = clocktick,
                            ActorUnitId = unitId,
                            FinalValue = discarded,
                            Outcome = TraceOutcome.SUCCESS,
                            Reason = string.Format(CultureInfo.InvariantCulture,
                                "Redução de capacidade: INL_max={0:F1}, descartados {1:F1} INL sem depósito no Banco B.",
                                acc.INL_max, discarded)
                        };
                        ev.Parameters["discarded"] = discarded.ToString("F4", CultureInfo.InvariantCulture);
                        ev.Parameters["inl_max"] = acc.INL_max.ToString("F4", CultureInfo.InvariantCulture);
                        ev.Parameters["i_after"] = acc.I.ToString("F4", CultureInfo.InvariantCulture);
                        m_traceSink.Emit(ev);
                    }
                }
            }
        }
    }
}
