namespace SfNL.Battle.Map3D
{
    using UnityEngine;

    /// <summary>
    /// Câmera Isométrica Tática 3D (Giro em 90° e Órbita 360°).
    /// </summary>
    public class TacticalCameraController : MonoBehaviour
    {
        private int m_cameraAngleIndex = 0; // 0=45°, 1=135°, 2=225°, 3=315°
        private float m_targetYaw = 45f;
        private float m_currentYaw = 45f;

        public void Rotate90(int direction)
        {
            m_cameraAngleIndex = (m_cameraAngleIndex + direction + 4) % 4;
            m_targetYaw = (m_cameraAngleIndex * 90f) + 45f;
        }

        private void Update()
        {
            m_currentYaw = Mathf.Lerp(m_currentYaw, m_targetYaw, 0.15f);
            transform.rotation = Quaternion.Euler(30f, m_currentYaw, 0f);
        }
    }
}
