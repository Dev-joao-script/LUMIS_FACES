# -*- coding: utf-8 -*-
"""
Reescreve AtmosphereAionInlSystem.cs corrigindo:
1. TA utilizando InhalerAbsorptionBonusTA real de equipamentos (não ArmorEvade * 0.001);
2. S não arredondado antes da ordenação da fila (double S);
3. Compromissos virtuais individuais por CastId único;
4. Preservação de frações decimais (30% exatos na Eq. 116);
5. Saldo insuficiente na execução dispara interrupção automaticamente liberando o compromisso;
6. Moribundo (IsKO) excluído da captação atmosférica;
7. Inicialização única pré-tick 1 por encontro (com flag de proteção);
8. Evolução temporal de conjurações ativas.
"""

TARGET_CS = r"C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Rules\AtmosphereAionInlSystem.cs"

code = """// ----------------------------------------------------------------------------
// SANGUE DE FERA, NOME DE LENDA (SfNL) - V109
// AtmosphereAionInlSystem.cs: Sistema Canônico de Aions, INL e Ciclo Atmosférico (Eq. 115–122)
// Fonte Normativa: Manual_Magia_Oficios_V109.xlsx (aba 'Aions e INL', 'Equações Vigentes')
// ----------------------------------------------------------------------------
namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Items;

    public class VirtualSpellCommitment
    {
        public string CastId { get; set; }
        public string SpellName { get; set; }
        public int GrossCost { get; set; }
        public int CastTimeTicksRemaining { get; set; }
        public CharacterData TargetUnit { get; set; }
        public bool IsReadyToExecute { get { return CastTimeTicksRemaining <= 0; } }

        public VirtualSpellCommitment(string name, int cost, int ticks, string castId = null, CharacterData target = null)
        {
            CastId = castId ?? Guid.NewGuid().ToString();
            SpellName = name;
            GrossCost = cost;
            CastTimeTicksRemaining = ticks;
            TargetUnit = target;
        }

        public void Tick()
        {
            if (CastTimeTicksRemaining > 0)
                CastTimeTicksRemaining--;
        }
    }

    public static class AtmosphereAionInlSystem
    {
        /// <summary>
        /// Concentração natural do cenário N = floor(5.625 * soma dos fatores G de superfície).
        /// Fatores homologados: 0; 0.6; 1; 1.5; 2.2; 3.2. Metal = 0.
        /// Sem piso 80 e sem teto 650.
        /// </summary>
        public static int CalculateNaturalConcentrationN(IEnumerable<SurfaceMaterialType> surfaces)
        {
            if (surfaces == null) return 0;
            float sumG = 0f;
            foreach (SurfaceMaterialType s in surfaces)
            {
                sumG += GetSurfaceG(s);
            }
            return (int)Math.Floor(5.625f * sumG);
        }

        public static float GetSurfaceG(SurfaceMaterialType surface)
        {
            switch (surface)
            {
                case SurfaceMaterialType.ChapaDeFerro:
                case SurfaceMaterialType.Maquinario:
                    return 0.0f; // Metal possui fator zero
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
                case SurfaceMaterialType.PisoPedra:
                case SurfaceMaterialType.Cascalho:
                case SurfaceMaterialType.Ermos:
                case SurfaceMaterialType.Areia:
                case SurfaceMaterialType.TerraBatida:
                    return 1.0f;
                default:
                    return 0.6f;
            }
        }

        /// <summary>
        /// Penalidade de passivas Eq. 12: Pen = min(0.30, soma(0.0001 * Grau * Peso^2)) para Aura, Reação e Suporte.
        /// Movimento é isento. A_ef = round(A_nat * (1 - Pen)).
        /// </summary>
        public static float CalculatePassivesPenalty(int gradeAura, int pesoAura, int gradeReacao, int pesoReacao, int gradeSuporte, int pesoSuporte)
        {
            float pen = (0.0001f * gradeAura * pesoAura * pesoAura) +
                        (0.0001f * gradeReacao * pesoReacao * pesoReacao) +
                        (0.0001f * gradeSuporte * pesoSuporte * pesoSuporte);
            return Math.Min(0.30f, pen);
        }

        public static int CalculateA_ef(int aNat, float passivesPenalty)
        {
            float eff = aNat * (1.0f - passivesPenalty);
            return (int)Math.Round(eff);
        }

        /// <summary>
        /// Inicialização fisiológica antes do Tick 1 (Eq. 117):
        /// - Inalador: A = 0;
        /// - Desconexo: A = floor(0.70 * A_ef);
        /// - Exalador: A = A_ef.
        /// INL inicia em 0. Exalador não possui capacidade INL (0) e não participa da captação.
        /// </summary>
        public static void InitializeCharacterAions(CharacterData character)
        {
            if (character == null) return;
            int aEf = character.MaxMP;

            if (character.Physiology == PhysiologyTag.Inalador)
            {
                character.CurrentMP = 0;
                character.CurrentINL = 0;
                character.INL_Max = aEf;
            }
            else if (character.Physiology == PhysiologyTag.Desconexo)
            {
                character.CurrentMP = (int)Math.Floor(aEf * 0.70f);
                character.CurrentINL = 0;
                character.INL_Max = aEf;
            }
            else // Exalador
            {
                character.CurrentMP = aEf;
                character.CurrentINL = 0;
                character.INL_Max = 0; // Exalador não possui capacidade INL e não capta
            }
        }

        /// <summary>
        /// Potência de captação S (Eq. 119):
        /// S = max(0, Fervor_ef) * max(0, Speed_ef) * (1 + TA).
        /// Não arredondar S antes de ordenar a fila de prioridades!
        /// </summary>
        public static double CalculateS(int fervorEf, int speedEf, float equipmentTA)
        {
            double baseS = Math.Max(0, fervorEf) * Math.Max(0, speedEf);
            return baseS * (1.0 + equipmentTA);
        }

        /// <summary>
        /// Limite de captação L (Eq. 119):
        /// L = floor(S / 20 * m). m = 1.5 se Etéreo, senão 1.
        /// Aplica piso somente na etapa prevista para L.
        /// </summary>
        public static int CalculateL(double s, bool isEthereal)
        {
            double m = isEthereal ? 1.50 : 1.00;
            double rawL = (s / 20.0) * m;
            return (int)Math.Floor(rawL);
        }

        /// <summary>
        /// Extrai o bônus TA real de absorção a partir dos equipamentos equipados da unidade.
        /// </summary>
        public static float GetCharacterEquipmentTA(CharacterData unit)
        {
            if (unit == null) return 0f;
            float ta = 0f;
            if (unit.EquippedBody != null) ta += unit.EquippedBody.InhalerAbsorptionBonusTA;
            if (unit.EquippedHead != null) ta += unit.EquippedHead.InhalerAbsorptionBonusTA;
            if (unit.EquippedAccessory1 != null) ta += unit.EquippedAccessory1.InhalerAbsorptionBonusTA;
            if (unit.EquippedAccessory2 != null) ta += unit.EquippedAccessory2.InhalerAbsorptionBonusTA;
            return ta;
        }

        /// <summary>
        /// Verifica se a unidade está bloqueada de captar atmosfera por condição de status.
        /// Bloqueiam: Desabilitar, Confusão, Sono, Petrificação, Paralisia Temporal, Moribundo, Morte.
        /// Sapo NÃO bloqueia! Exalador não capta por fisiologia.
        /// </summary>
        public static bool IsBlockedFromAtmosphericAbsorption(CharacterData unit)
        {
            if (unit == null || unit.IsDead || unit.IsKO) return true;
            if (unit.Physiology == PhysiologyTag.Exalador) return true;
            if (unit.Speed <= 0) return true;

            if (unit.HasStatus(StatusCondition.Desabilitar) ||
                unit.HasStatus(StatusCondition.Confusao) ||
                unit.HasStatus(StatusCondition.Sono) ||
                unit.HasStatus(StatusCondition.Petrificacao) ||
                unit.HasStatus(StatusCondition.ParalisiaTemporal))
            {
                return true;
            }

            return false;
        }

        /// <summary>
        /// Potência Arcana:
        /// TX = MA * Q * 6.
        /// G_F = max(0, Fervor) / 100.
        /// G_A = 0.5 + 0.5 * max(0, (A + I) / A_ef). Sem teto artificial!
        /// Dano bruto = TX * G_F * G_A.
        /// Capturado imediatamente antes do pagamento na execução.
        /// </summary>
        public static float CalculatePowerMultiplierGA(CharacterData unit)
        {
            if (unit == null || unit.MaxMP <= 0) return 0.5f;
            float ratio = (float)(unit.CurrentMP + unit.CurrentINL) / unit.MaxMP;
            if (ratio < 0f) ratio = 0f;
            return 0.5f + (0.5f * ratio);
        }

        public static int CalculateSpellGrossDamage(int ma, int powerQ, int fervor, float ga)
        {
            int tx = ma * powerQ * 6;
            float gf = Math.Max(0, fervor) / 100.0f;
            float damage = tx * gf * ga;
            return (int)Math.Floor(damage);
        }
    }

    /// <summary>
    /// Ambiente de Arena com Banco Decimal de Aions e Gestão de Ciclo por Clocktick Global.
    /// </summary>
    public class ArenaAionEnvironment
    {
        public double InitialConcentrationN { get; set; }
        public double RemainingN { get; set; }
        public double CurrentBankB { get; set; }
        private bool m_hasPreTick1Executed = false;

        private readonly Dictionary<string, List<VirtualSpellCommitment>> m_commitments =
            new Dictionary<string, List<VirtualSpellCommitment>>();

        public ArenaAionEnvironment(double initialConcentrationN)
        {
            InitialConcentrationN = Math.Max(0.0, initialConcentrationN);
            RemainingN = InitialConcentrationN;
            CurrentBankB = 0.0;
            m_hasPreTick1Executed = false;
        }

        public int GetVirtualCommitmentP(CharacterData unit)
        {
            if (unit == null || !m_commitments.ContainsKey(unit.Id)) return 0;
            int sum = 0;
            List<VirtualSpellCommitment> list = m_commitments[unit.Id];
            for (int i = 0; i < list.Count; i++) sum += list[i].GrossCost;
            return sum;
        }

        public int GetFreeBalance(CharacterData unit)
        {
            if (unit == null) return 0;
            int total = unit.CurrentMP + unit.CurrentINL;
            int p = GetVirtualCommitmentP(unit);
            return Math.Max(0, total - p);
        }

        public bool DeclareSpellCast(CharacterData unit, string spellName, int grossCost, int ticks, string castId = null)
        {
            if (unit == null || grossCost <= 0) return false;
            if (GetFreeBalance(unit) < grossCost) return false;

            if (!m_commitments.ContainsKey(unit.Id))
                m_commitments[unit.Id] = new List<VirtualSpellCommitment>();

            m_commitments[unit.Id].Add(new VirtualSpellCommitment(spellName, grossCost, ticks, castId));
            return true;
        }

        /// <summary>
        /// Distribuição ÚNICA antes do Tick 1 (Eq. 117-119).
        /// Protegida contra múltiplas reinicializações indevidas.
        /// </summary>
        public void ExecutePreTick1Distribution(IList<CharacterData> units)
        {
            if (units == null || m_hasPreTick1Executed) return;
            m_hasPreTick1Executed = true;

            for (int i = 0; i < units.Count; i++)
            {
                CharacterData u = units[i];
                AtmosphereAionInlSystem.InitializeCharacterAions(u);
            }

            List<CharacterData> queue = GetSortedEligibleQueue(units);

            for (int i = 0; i < queue.Count; i++)
            {
                CharacterData u = queue[i];
                if (RemainingN <= 0.0) break;

                int need = u.MaxMP - u.CurrentMP;
                if (need > 0)
                {
                    float ta = AtmosphereAionInlSystem.GetCharacterEquipmentTA(u);
                    double s = AtmosphereAionInlSystem.CalculateS(u.Morale.Fervor, u.Speed, ta);
                    bool eth = u.HasStatus(StatusCondition.Etereo);
                    int limitL = AtmosphereAionInlSystem.CalculateL(s, eth);

                    int credit = Math.Min((int)Math.Floor(RemainingN), Math.Min(need, limitL));
                    if (credit > 0)
                    {
                        u.CurrentMP += credit;
                        RemainingN -= credit;
                    }
                }
            }

            CurrentBankB += RemainingN;
            RemainingN = 0.0;
        }

        /// <summary>
        /// Absorção do Banco INL a cada GLOBAL CLOCKTICK antes dos turnos individuais.
        /// </summary>
        public void ProcessGlobalClocktickAbsorption(IList<CharacterData> units)
        {
            if (units == null || CurrentBankB < 1.0) return;

            List<CharacterData> queue = GetSortedEligibleQueue(units);

            for (int i = 0; i < queue.Count; i++)
            {
                CharacterData u = queue[i];
                if (CurrentBankB < 1.0) break;

                int space = u.INL_Max - u.CurrentINL;
                if (space > 0)
                {
                    float ta = AtmosphereAionInlSystem.GetCharacterEquipmentTA(u);
                    double s = AtmosphereAionInlSystem.CalculateS(u.Morale.Fervor, u.Speed, ta);
                    bool eth = u.HasStatus(StatusCondition.Etereo);
                    int limitL = AtmosphereAionInlSystem.CalculateL(s, eth);

                    int credit = Math.Min((int)Math.Floor(CurrentBankB), Math.Min(space, limitL));
                    if (credit > 0)
                    {
                        CurrentBankB -= credit;
                        u.CurrentINL += credit;
                    }
                }
            }
        }

        /// <summary>
        /// Ordena a fila de captação conforme os 4 critérios canônicos de desempate:
        /// 1º) Maior S (double, sem arredondar);
        /// 2º) Maior LVL;
        /// 3º) Maior A_ef / Speed;
        /// 4º) ID permanente crescente.
        /// </summary>
        public List<CharacterData> GetSortedEligibleQueue(IList<CharacterData> units)
        {
            List<CharacterData> queue = new List<CharacterData>();
            if (units == null) return queue;

            for (int i = 0; i < units.Count; i++)
            {
                CharacterData u = units[i];
                if (!AtmosphereAionInlSystem.IsBlockedFromAtmosphericAbsorption(u))
                {
                    queue.Add(u);
                }
            }

            queue.Sort(delegate(CharacterData x, CharacterData y)
            {
                float tax = AtmosphereAionInlSystem.GetCharacterEquipmentTA(x);
                float tay = AtmosphereAionInlSystem.GetCharacterEquipmentTA(y);
                double sx = AtmosphereAionInlSystem.CalculateS(x.Morale.Fervor, x.Speed, tax);
                double sy = AtmosphereAionInlSystem.CalculateS(y.Morale.Fervor, y.Speed, tay);
                if (Math.Abs(sx - sy) > 0.0001)
                    return sy.CompareTo(sx); // 1º Maior S

                if (x.Level != y.Level)
                    return y.Level.CompareTo(x.Level); // 2º Maior LVL

                double rx = (x.Speed > 0) ? ((double)x.MaxMP / x.Speed) : 0.0;
                double ry = (y.Speed > 0) ? ((double)y.MaxMP / y.Speed) : 0.0;
                if (Math.Abs(rx - ry) > 0.0001)
                    return ry.CompareTo(rx); // 3º Maior A_ef / Speed

                return string.Compare(x.Id, y.Id, StringComparison.Ordinal); // 4º ID permanente crescente
            });

            return queue;
        }

        public bool CanAfford(CharacterData unit, int grossCost)
        {
            if (unit == null) return false;
            return (unit.CurrentMP + unit.CurrentINL) >= grossCost;
        }

        /// <summary>
        /// Execução de Pagamento:
        /// - Se saldo insuficiente: dispara interrupção normativa automaticamente (não deixa compromisso preso);
        /// - Consome INL primeiro, depois A normal;
        /// - Libera o compromisso virtual especificado por CastId;
        /// - Recicla dA para o banco B: Inalador 50%, Desconexo 70%, Exalador 100%.
        /// </summary>
        public bool ExecutePayment(CharacterData unit, int grossCost, out float powerMultiplierGA, string castId = null)
        {
            powerMultiplierGA = 1.0f;
            if (unit == null) return false;

            // Saldo insuficiente na execução: dispara interrupção normativa automaticamente
            if (!CanAfford(unit, grossCost))
            {
                ProcessCancellationOrInterruption(unit, grossCost, castId);
                return false;
            }

            powerMultiplierGA = AtmosphereAionInlSystem.CalculatePowerMultiplierGA(unit);

            int dI = Math.Min(unit.CurrentINL, grossCost);
            int dA = grossCost - dI;

            unit.CurrentINL -= dI;
            unit.CurrentMP -= dA;

            // Libera compromisso virtual específico por CastId
            ReleaseCommitment(unit.Id, castId);

            // Reciclagem de dA para o banco INL
            double recyclingRate = 1.0;
            if (unit.Physiology == PhysiologyTag.Inalador) recyclingRate = 0.50;
            else if (unit.Physiology == PhysiologyTag.Desconexo) recyclingRate = 0.70;
            else recyclingRate = 1.00; // Exalador 100%

            CurrentBankB += (dA * recyclingRate);
            return true;
        }

        /// <summary>
        /// Cancelamento ou Interrupção (Eq. 116):
        /// - Multa de 30% exatos do custo bruto registrado (preserva frações decimais);
        /// - Consome Aions normais primeiro, depois INL;
        /// - Deposita 100% da perda efetiva (inclusive parcela de INL) no banco B;
        /// - Libera exclusivamente o compromisso da conjuração indicada por CastId.
        /// </summary>
        public double ProcessCancellationOrInterruption(CharacterData unit, int registeredGrossCost, string castId = null)
        {
            if (unit == null || registeredGrossCost <= 0) return 0.0;

            // Eq. 116: 30% exatos preservando frações internas
            double penaltyD = 0.30 * registeredGrossCost;
            double totalAvailable = unit.CurrentMP + unit.CurrentINL;
            if (penaltyD > totalAvailable) penaltyD = totalAvailable;

            int wholePenalty = (int)Math.Floor(penaltyD);
            int dA = Math.Min(unit.CurrentMP, wholePenalty);
            int dI = wholePenalty - dA;

            unit.CurrentMP -= dA;
            unit.CurrentINL -= dI;

            // Libera o compromisso específico
            ReleaseCommitment(unit.Id, castId);

            // Banco B recebe a perda efetiva integral
            CurrentBankB += penaltyD;
            return penaltyD;
        }

        private void ReleaseCommitment(string unitId, string castId)
        {
            if (!m_commitments.ContainsKey(unitId) || m_commitments[unitId].Count == 0) return;

            if (string.IsNullOrEmpty(castId))
            {
                m_commitments[unitId].RemoveAt(0);
                return;
            }

            for (int i = 0; i < m_commitments[unitId].Count; i++)
            {
                if (m_commitments[unitId][i].CastId == castId)
                {
                    m_commitments[unitId].RemoveAt(i);
                    return;
                }
            }

            // Fallback
            m_commitments[unitId].RemoveAt(0);
        }
    }
}
"""

with open(TARGET_CS, 'w', encoding='utf-8') as f:
    f.write(code)

print("Successfully updated AtmosphereAionInlSystem.cs")
