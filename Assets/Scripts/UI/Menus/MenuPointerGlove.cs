namespace SfNL.UI.Menus
{
    using UnityEngine;

    /// <summary>
    /// Luva Branca Apontadora Animada (Decisão Canônica P102).
    /// </summary>
    public class MenuPointerGlove : MonoBehaviour
    {
        private Vector3 m_targetPosition;
        private float m_bounceTimer = 0f;

        public void PointToPosition(Vector3 screenPos)
        {
            m_targetPosition = screenPos;
        }

        private void Update()
        {
            m_bounceTimer += 0.05f;
            float bounceOffset = Mathf.Sin(m_bounceTimer * 6f) * 6f;
            Vector3 posWithBounce = new Vector3(m_targetPosition.x + bounceOffset, m_targetPosition.y, m_targetPosition.z);
            transform.position = Vector3.Lerp(transform.position, posWithBounce, 0.25f);
        }
    }
}
