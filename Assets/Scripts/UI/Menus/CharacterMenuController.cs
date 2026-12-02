namespace SfNL.UI.Menus
{
    using System;
    using System.Collections.Generic;
    using UnityEngine;
    using SfNL.Core.Rules;
    using SfNL.Core.Jobs;

    public class CharacterMenuController : MonoBehaviour
    {
        public const float CANVAS_REF_WIDTH = 1672f;
        public const float CANVAS_REF_HEIGHT = 941f;

        private readonly List<CharacterData> m_roster = new List<CharacterData>();
        private int m_selectedIndex = 0;

        private void Awake()
        {
            BuildDefaultRoster();
        }

        public CharacterData CurrentCharacter
        {
            get { return (m_roster.Count > 0) ? m_roster[m_selectedIndex] : null; }
        }

        private void BuildDefaultRoster()
        {
            // 1. Darin (Alquimista Oni)
            CharacterData darin = new CharacterData();
            darin.Name = "Darin";
            darin.Race = RaceType.Oni;
            darin.Physiology = PhysiologyTag.Exalador;
            darin.InnateElement = ElementType.Fogo;
            darin.CurrentOficio = OficioId.Alquimista;
            darin.CurrentBrooch = BroochRank.Ascendente;
            darin.Fame = FameRank.Heroi;
            darin.Level = 99;
            darin.Move = 4;
            darin.Jump = 3;
            darin.Speed = 12;
            darin.WP_L = 21;
            darin.WP_R = 0;
            darin.Morale = MoraleStats.DarinAlchemist;
            darin.RefreshStats();
            m_roster.Add(darin);

            // 2. Naomi Valedra (Escudeira Humana)
            CharacterData naomi = new CharacterData();
            naomi.Name = "Naomi Valedra";
            naomi.Race = RaceType.Humano;
            naomi.Physiology = PhysiologyTag.Exalador;
            naomi.InnateElement = ElementType.Terra;
            naomi.CurrentOficio = OficioId.Escudeiro;
            naomi.CurrentBrooch = BroochRank.Ascendente;
            naomi.Fame = FameRank.Heroi;
            naomi.Level = 35;
            naomi.Move = 4;
            naomi.Jump = 3;
            naomi.Speed = 10;
            naomi.WP_R = 12;
            naomi.WP_L = 0;
            naomi.Morale = MoraleStats.NaomiShield;
            naomi.RefreshStats();
            m_roster.Add(naomi);

            // 3. Melissa Vaelmaris (Naga Clériga)
            CharacterData melissa = new CharacterData();
            melissa.Name = "Melissa Vaelmaris";
            melissa.Race = RaceType.Naga;
            melissa.Physiology = PhysiologyTag.Exalador;
            melissa.InnateElement = ElementType.Agua;
            melissa.CurrentOficio = OficioId.Clerigo;
            melissa.CurrentBrooch = BroochRank.Mestre;
            melissa.Fame = FameRank.Heroi;
            melissa.Level = 32;
            melissa.Move = 3;
            melissa.Jump = 3;
            melissa.Speed = 10;
            melissa.WP_R = 0;
            melissa.WP_L = 10;
            melissa.RefreshStats();
            m_roster.Add(melissa);
        }

        public void SelectNext()
        {
            if (m_roster.Count == 0) return;
            m_selectedIndex = (m_selectedIndex + 1) % m_roster.Count;
            OnSelectedChanged();
        }

        public void SelectPrevious()
        {
            if (m_roster.Count == 0) return;
            m_selectedIndex = (m_selectedIndex - 1 + m_roster.Count) % m_roster.Count;
            OnSelectedChanged();
        }

        private void OnSelectedChanged()
        {
            CharacterData c = CurrentCharacter;
            if (c == null) return;
            Debug.Log(string.Format("[CharacterMenu] Exibindo: {0} | Raça: {1} (Emblema: {2}) | HP: {3}/{4} | MP: {5}/{6}",
                c.Name, c.Race, (int)c.Race, c.CurrentHP, c.MaxHP, c.CurrentMP, c.MaxMP));
        }
    }
}
