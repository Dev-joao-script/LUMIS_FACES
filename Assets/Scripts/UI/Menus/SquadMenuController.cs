namespace SfNL.UI.Menus
{
    using System.Collections.Generic;
    using UnityEngine;
    using SfNL.Core.Rules;

    public class SquadMenuController : MonoBehaviour
    {
        public List<CharacterData> ActiveSquad { get; private set; }
        public List<CharacterData> ReserveSquad { get; private set; }

        public SquadMenuController()
        {
            ActiveSquad = new List<CharacterData>();
            ReserveSquad = new List<CharacterData>();
        }

        public void MoveToActive(CharacterData character)
        {
            if (ActiveSquad.Count >= 5)
            {
                Debug.LogWarning("[SquadMenu] Esquadrão ativo já possui o limite de 5 personagens!");
                return;
            }
            if (ReserveSquad.Remove(character))
            {
                ActiveSquad.Add(character);
                Debug.Log(string.Format("[SquadMenu] {0} movido para a equipe ativa.", character.Name));
            }
        }

        public void MoveToReserve(CharacterData character)
        {
            if (ActiveSquad.Remove(character))
            {
                ReserveSquad.Add(character);
                Debug.Log(string.Format("[SquadMenu] {0} movido para a reserva.", character.Name));
            }
        }
    }
}
