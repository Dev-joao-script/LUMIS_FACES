namespace SfNL.Core.Entities
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Rules;

    /// <summary>
    /// Classe base para Golens invocados no SfNL (Manual V109, aba 'Golens' B2:M6 e regras de Ofício).
    /// Regras oficiais dos Golens do Golemista:
    /// 1. Golens NÃO tem evasão de nenhum tipo e nem AIONS.
    /// 2. Se petrificados, permanecem podendo realizar ataques básicos, mas ficam impedidos de usar habilidades ativas.
    /// 3. Todos os danos dos Golens do Golemista são do tipo Metal.
    /// 4. Entrada efetiva em campo causa dano de impacto: 30% do HP máximo do Golem em Área +1 (inclusive aliados).
    /// 5. Morte efetiva do invocador dissolve imediatamente suas invocações.
    /// 6. Se não houver quadrado elegível livre, a invocação entra em fila FIFO; CT continua avançando e duração só inicia ao surgir.
    /// </summary>
    public abstract class GolemEntity
    {
        public string Name { get; set; }
        public CharacterData Summoner { get; set; }
        public int MaxHP { get; set; }
        public int CurrentHP { get; set; }
        public int Move { get; set; }
        public int Speed { get; set; }
        public int AttackRange { get; set; }
        public float HitChance { get; set; }
        public float DamageMitigationPercent { get; set; } // Mitigação decimal (ex: 0.50f = 50%)
        public virtual ElementType DamageElement { get { return ElementType.Metal; } }
        public int AttackPowerPA { get; set; }
        public bool IsPetrified { get; set; }
        public bool IsSpawnedOnField { get; set; }
        public int TurnsRemaining { get; set; }

        public GolemEntity(string name, CharacterData summoner, float hpMult, int move, int speed,
            int range, float hit, float mit, float paMult)
        {
            Name = name;
            Summoner = summoner;
            Move = move;
            Speed = speed;
            AttackRange = range;
            HitChance = hit;
            DamageMitigationPercent = mit;
            IsPetrified = false;
            IsSpawnedOnField = false;
            TurnsRemaining = 10;

            int ownerHp = (summoner != null) ? summoner.MaxHP : 500;
            MaxHP = (int)Math.Floor(ownerHp * hpMult);
            CurrentHP = MaxHP;

            int ownerPa = (summoner != null) ? summoner.PA : 10;
            AttackPowerPA = (paMult > 0f) ? (int)Math.Floor(ownerPa * paMult) : ownerPa;
        }

        /// <summary>
        /// Dano de impacto provocado no momento em que a entidade efetivamente surge no mapa.
        /// Dano-base = 30% do HP máximo do Golem em Área +1 (atinge quaisquer unidades, inclusive aliadas).
        /// </summary>
        public int CalculateEntryImpactDamage()
        {
            return (int)Math.Floor(MaxHP * 0.30f);
        }

        /// <summary>
        /// Caminho real de recebimento de dano aplicando a mitigação percentual do Golem.
        /// Retorna o dano restante efetivamente descontado do CurrentHP.
        /// </summary>
        public int ReceiveDamage(int incomingDamage, out int mitigatedAmount)
        {
            if (incomingDamage <= 0)
            {
                mitigatedAmount = 0;
                return 0;
            }
            mitigatedAmount = (int)Math.Floor(incomingDamage * DamageMitigationPercent);
            int netDamage = incomingDamage - mitigatedAmount;
            CurrentHP = Math.Max(0, CurrentHP - netDamage);
            return netDamage;
        }

        public int ReceiveDamage(int incomingDamage)
        {
            int dummy;
            return ReceiveDamage(incomingDamage, out dummy);
        }

        public abstract int ExecuteBasicAttack(CharacterData target);
    }

    /// <summary>
    /// Golem Ward: HP 150%, Chance 50%, Alcance 10, Move 0, Speed 5, Mitigação 30%.
    /// Laser frontal em linha reta: 150% do ataque-base do invocador. Não se desloca.
    /// </summary>
    public class GolemWard : GolemEntity
    {
        public GolemWard(CharacterData summoner)
            : base("Golem Ward", summoner, 1.50f, 0, 5, 10, 0.50f, 0.30f, 0.0f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 1.50f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }
    }

    /// <summary>
    /// Golem de Assalto: HP 200%, Chance 40%, Alcance 1, Move 3, Speed 5, Mitigação 40%, PA 150%.
    /// Soco: 200% do ataque-base do invocador.
    /// Ataque concentrado: investe em linha reta causando dano igual ao seu HP a todas as unidades alcançadas.
    /// </summary>
    public class GolemAssalto : GolemEntity
    {
        public GolemAssalto(CharacterData summoner)
            : base("Golem de Assalto", summoner, 2.00f, 3, 5, 1, 0.40f, 0.40f, 1.50f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 2.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public int ExecuteConcentratedCharge(CharacterData target)
        {
            if (target == null || IsPetrified) return 0;
            int damage = CurrentHP; // Dano igual ao seu HP conforme Golens!C3
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }
    }

    /// <summary>
    /// Golem de Artilharia: HP 250%, Chance 30%, Alcance 1, Move 2, Speed 8, Mitigação 45%, PA 160%.
    /// Soco básico: 300% do ataque-base. Laser linha reta: 200%. Laser 4 direções: 150%.
    /// </summary>
    public class GolemArtilharia : GolemEntity
    {
        public GolemArtilharia(CharacterData summoner)
            : base("Golem de Artilharia", summoner, 2.50f, 2, 8, 1, 0.30f, 0.45f, 1.60f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 3.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public int ExecuteStraightLaser(CharacterData target)
        {
            if (target == null || IsPetrified) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 2.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public int ExecuteOmniLaser(CharacterData target)
        {
            if (target == null || IsPetrified) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 1.50f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }
    }

    /// <summary>
    /// Golem de Defesa: HP 300%, Chance 20%, Alcance 1, Move 1, Speed 16, Mitigação 50%, PA 170%.
    /// Soco: 400% do ataque-base. Laser 4 direções: 200%.
    /// Aura de Defesa: +10% de resistência contra todo tipo de dano a aliados na Área +3.
    /// </summary>
    public class GolemDefesa : GolemEntity
    {
        public GolemDefesa(CharacterData summoner)
            : base("Golem de Defesa", summoner, 3.00f, 1, 16, 1, 0.20f, 0.50f, 1.70f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 4.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public int ExecuteOmniLaser(CharacterData target)
        {
            if (target == null || IsPetrified) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 2.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        /// <summary>
        /// Aura de Defesa: +10% de resistência para aliados na Área +3.
        /// </summary>
        public float GetDefenseAuraResistanceBonus(int chebyshevDistance)
        {
            if (IsPetrified) return 0.0f;
            return (chebyshevDistance <= 3) ? 0.10f : 0.0f;
        }
    }

    /// <summary>
    /// Arma Final: HP 400%, Chance 20%, Alcance 20, Move 1, Speed 15, Mitigação 55%, PA 200%.
    /// Aura de Defesa +10% em aliados Área +3.
    /// Se move 3 vezes 2 quadrados; dispara 4 lasers aleatórios em distância 7 (dano Golem / 4; explosão 20%).
    /// Laser frontal: 500% do ataque-base (preparação de 3 turnos).
    /// Autodestruição passiva em Área +3 (dano = HP / número de quadrados).
    /// </summary>
    public class GolemArmaFinal : GolemEntity
    {
        public int LaserCountdown { get; set; }

        public GolemArmaFinal(CharacterData summoner)
            : base("Arma Final", summoner, 4.00f, 1, 15, 20, 0.20f, 0.55f, 2.00f)
        {
            LaserCountdown = 3;
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 5.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public float GetDefenseAuraResistanceBonus(int chebyshevDistance)
        {
            if (IsPetrified) return 0.0f;
            return (chebyshevDistance <= 3) ? 0.10f : 0.0f;
        }

        public int CalculateSelfDestructionDamage(int targetTileCount)
        {
            int tiles = Math.Max(1, targetTileCount);
            return (int)Math.Floor((float)CurrentHP / tiles);
        }
    }

    /// <summary>
    /// Exceção Canônica: Golem de Terra da Sacerdotisa da Terra (Encantamentos x Ofícios, linha 115).
    /// NÃO pertence ao Golemista. Elemento próprio: TERRA (NÃO Metal!).
    /// HP: 150%, Dano-base: 150%, Move: 3.
    /// </summary>
    public class GolemDeTerra : GolemEntity
    {
        public override ElementType DamageElement { get { return ElementType.Terra; } }

        public GolemDeTerra(CharacterData summoner)
            : base("Golem de Terra", summoner, 1.50f, 3, 6, 1, 0.50f, 0.20f, 1.50f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)Math.Floor(ownerPa * 1.50f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }
    }

    /// <summary>
    /// Gerenciador da Fila FIFO e Ciclo de Invocação de Golens.
    /// </summary>
    public class GolemInvocationManager
    {
        private readonly Queue<GolemEntity> m_fifoQueue = new Queue<GolemEntity>();
        private readonly List<GolemEntity> m_activeGolens = new List<GolemEntity>();

        public IEnumerable<GolemEntity> ActiveGolens { get { return m_activeGolens; } }
        public int QueuedCount { get { return m_fifoQueue.Count; } }

        public void EnqueueGolem(GolemEntity golem)
        {
            if (golem != null) m_fifoQueue.Enqueue(golem);
        }

        public GolemEntity TrySpawnNext(bool tileAvailable)
        {
            if (!tileAvailable || m_fifoQueue.Count == 0) return null;
            GolemEntity next = m_fifoQueue.Dequeue();
            next.IsSpawnedOnField = true;
            m_activeGolens.Add(next);
            return next;
        }

        /// <summary>
        /// A morte efetiva do invocador dissolve imediatamente todos os seus autômatos.
        /// </summary>
        public void CheckSummonerDeath(CharacterData summoner)
        {
            if (summoner == null || !summoner.IsDead) return;

            for (int i = m_activeGolens.Count - 1; i >= 0; i--)
            {
                if (m_activeGolens[i].Summoner == summoner)
                {
                    m_activeGolens.RemoveAt(i);
                }
            }
        }
    }
}
