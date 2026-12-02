namespace SfNL.UI.Menus
{
    using System;
    using System.Collections.Generic;
    using UnityEngine;
    using SfNL.Core.Rules;

    /// <summary>
    /// Controlador Canônico do Menu de Personagem (Layout 1672x941).
    /// Baseado estritamente nas especificações e coordenadas de mapa_numeracao.json (Slots 01 a 29).
    /// </summary>
    public class CharacterMenuLayout : MonoBehaviour
    {
        public const float REFERENCE_WIDTH = 1672f;
        public const float REFERENCE_HEIGHT = 941f;

        [Header("Slot 01: Retrato e Moldura")]
        public RectTransform Slot01_PortraitFrame;   // Centro: (235, 379), Size: 401x824
        public RectTransform Slot01_CharacterImage;  // Busto Grande (Large Portrait)

        [Header("Slots 02-04: Faixa Superior de Fama e Raça")]
        public RectTransform Slot02_FameEmblem;      // Centro: (524, 66), Arquivo: 02.png
        public RectTransform Slot03_FameText;        // Centro: (696, 67), Texto Dinâmico
        public RectTransform Slot04_RaceEmblem;      // Centro: (868, 66), Arquivo: 04.png

        [Header("Slots 05-08: Identidade e Atributos Morais")]
        public RectTransform Slot05_OrbFrame;        // Centro: (973, 152), Arquivo: 05.png
        public RectTransform Slot06_JobIcon;         // Centro: (974, 219), Arquivo: 06.png
        public RectTransform Slot07_BroochRank;      // Centro: (1406, 218), Arquivo: 07.png
        public RectTransform Slot08_IdentityText;    // Centro: (1145, 217), Nome/Classe/Fé/Fervor/Ímpeto

        [Header("Slots 09-14: Atributos Táticos de Combate")]
        public RectTransform Slot09_MoveIcon;        // Centro: (521, 343), Arquivo: 09.png
        public RectTransform Slot10_JumpIcon;        // Centro: (521, 384), Arquivo: 10.png
        public RectTransform Slot11_SpeedIcon;       // Centro: (522, 426), Arquivo: 11.png
        public RectTransform Slot12_CombatStatsText; // Centro: (851, 382), Texto Dinâmico
        public RectTransform Slot13_PhysicalWeapon;  // Centro: (1055, 363), Arquivo: 13.png
        public RectTransform Slot14_MagicalWeapon;   // Centro: (1055, 410), Arquivo: 14.png

        [Header("Slot 15: Faixa de Alerta")]
        public RectTransform Slot15_AlertBanner;     // Centro: (1000, 495), 15_faixa_alerta.png + 15_icone_alerta.png

        [Header("Slots 16-21: Aba Ability e Passivas")]
        public RectTransform Slot16_AbilityTab;      // Centro: (576, 548), 16_normal.png (hover/pressed)
        public RectTransform Slot17_OficiosIcon;     // Centro: (646, 602), Arquivo: 17.png
        public RectTransform Slot18_SuporteIcon;     // Centro: (646, 645), Arquivo: 18.png
        public RectTransform Slot19_ReacaoIcon;      // Centro: (646, 690), Arquivo: 19.png
        public RectTransform Slot20_AuraIcon;        // Centro: (646, 733), Arquivo: 20.png
        public RectTransform Slot21_MovimentoIcon;   // Centro: (646, 776), Arquivo: 21.png

        [Header("Slots 22-26: Aba Menu e Opções")]
        public RectTransform Slot22_MenuTab;         // Centro: (1376, 552), 22_normal.png
        public RectTransform Slot23_BtnSet;          // Centro: (1414, 613), 23_normal.png (hover/pressed)
        public RectTransform Slot24_BtnRemove;       // Centro: (1414, 670), 24_normal.png (hover/pressed)
        public RectTransform Slot25_BtnLearn;        // Centro: (1414, 729), 25_normal.png (hover/pressed)
        public RectTransform Slot26_BtnOption4;      // Centro: (1414, 785), 26_normal.png (Equip/Mula)

        [Header("Slots 27-29: Navegação e Ornamentos")]
        public RectTransform Slot27_BtnL1;           // Centro: (345, 869), 27_normal.png (hover/pressed)
        public RectTransform Slot28_BtnR1;           // Centro: (561, 869), 28_normal.png (hover/pressed)
        public RectTransform Slot29_Ornament;        // Centro: (1032, 868), Arquivo: 29.png

        [Header("Extras")]
        public RectTransform CursorMao;             // cursor_mao.png

        // Lista de Retratos Grandes (35 personagens normalizados)
        private readonly List<string> m_portraitCatalog = new List<string>
        {
            "Alquimista_Demonio_Masculino",
            "Alquimista_Feral_Feminino",
            "alqumista_female_humam",
            "alqumista_male_humam",
            "Arqueiro_Feral_Feminino",
            "Arqueiro_humano_Homem",
            "Bruxo_female_humam",
            "Bruxo_male_humam",
            "Cavaleira_demonio_mulher",
            "Cavaleiro_humana_mulher",
            "Cavaleiro_humano_homem",
            "Clérigo_Demonio_Feminino",
            "Clérigo_Elfico_Feminino",
            "Clérigo_Humano_Feminino",
            "Clérigo_Humano_Masculino",
            "Clérigo_Naga_Feminino",
            "Escudeiro_Feral_Feminino",
            "Escudeiro_Humano_Feminino",
            "Escudeiro_Humano_Masculino",
            "Ladrão_Feral_Feminino",
            "Ladrão_Humano_Homem",
            "Ladrão_Humano_mulher",
            "mago_humano_feminino",
            "mago_humano_masculino",
            "Mercenario_Feral",
            "mercenario_Humano_Homem",
            "mercenario_Humano_mulher",
            "Religioso_humano_homem",
            "Religioso_humano_mulher",
            "soldado_female_humam",
            "Soldado_male_humam",
            "Tharnatos_Feral_Feminino",
            "Tharnatos_humano_homem",
            "Tharnatos_Humano_mulher"
        };

        private int m_currentPortraitIndex = 0;

        /// <summary>
        /// Converte coordenadas de centro (X, Y) do layout 1672x941 para coordenadas ancoradas no Canvas.
        /// </summary>
        public static Vector2 ConvertToCanvasAnchoredPosition(float cx, float cy)
        {
            float anchorX = cx - (REFERENCE_WIDTH * 0.5f);
            float anchorY = (REFERENCE_HEIGHT * 0.5f) - cy; // Inverte Y pois no Unity UI o Y cresce para cima
            return new Vector2(anchorX, anchorY);
        }

        public void NextCharacter()
        {
            m_currentPortraitIndex = (m_currentPortraitIndex + 1) % m_portraitCatalog.Count;
            ApplyCharacterPortrait(m_portraitCatalog[m_currentPortraitIndex]);
        }

        public void PreviousCharacter()
        {
            m_currentPortraitIndex = (m_currentPortraitIndex - 1 + m_portraitCatalog.Count) % m_portraitCatalog.Count;
            ApplyCharacterPortrait(m_portraitCatalog[m_currentPortraitIndex]);
        }

        private void ApplyCharacterPortrait(string portraitName)
        {
            Debug.Log(string.Format("[CharacterMenuLayout] Carregando Busto Grande: {0} ({1}/{2})",
                portraitName, m_currentPortraitIndex + 1, m_portraitCatalog.Count));
        }
    }
}
