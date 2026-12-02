namespace SfNL.Core.Rules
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
