namespace SfNL.Battle.Units
{
    using UnityEngine;
    using SfNL.Core.Rules;

    /// <summary>
    /// Renderizador 2.5D Billboard com alinhamento à câmera e suporte a 8 direções e poses A-U.
    /// </summary>
    public class BillboardUnit2D : MonoBehaviour
    {
        public Camera TargetCamera;
        public CharacterData UnitData;
        public string CurrentPoseCode = "H1"; // Gingado Sul
        public int FacingDirection8 = 0;      // 0=Sul, 1=Sudoeste, 2=Oeste, etc.

        private void LateUpdate()
        {
            if (TargetCamera != null)
            {
                // Alinha o plano do sprite perpendicularmente à visão da câmera
                transform.rotation = Quaternion.Euler(0f, TargetCamera.transform.rotation.eulerAngles.y, 0f);
            }
        }

        public void PlayPose(string poseCode)
        {
            CurrentPoseCode = poseCode;
            string uName = (UnitData != null) ? UnitData.Name : "Unidade";
            Debug.Log(string.Format("[BillboardUnit2D] {0} assumiu a pose {1}", uName, poseCode));
        }
    }
}
