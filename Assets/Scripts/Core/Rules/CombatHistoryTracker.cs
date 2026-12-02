namespace SfNL.Core.Rules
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
