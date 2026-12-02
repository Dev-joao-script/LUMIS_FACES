namespace SfNL.Platform
{
    using UnityEngine;

    /// <summary>
    /// Gerenciador Universal de Entrada: suporta Mobile Touch e PC Keyboard/Mouse/Gamepad.
    /// Permite que o mesmo código execute tanto no APK Android quanto no EXE Windows.
    /// </summary>
    public class CrossPlatformInputManager : MonoBehaviour
    {
        public static CrossPlatformInputManager Instance { get; private set; }

        public Vector2 MoveAxis { get; private set; }
        public bool ActionConfirm { get; private set; }
        public bool ActionCancel { get; private set; }
        public bool ActionMenu { get; private set; }
        public float ZoomDelta { get; private set; }

        private void Awake()
        {
            if (Instance == null) Instance = this;
            else Destroy(gameObject);
        }

        private void Update()
        {
            // 1. Entrada PC (Teclado / Setas / WASD / Enter / Z / X)
            float h = Input.GetAxisRaw("Horizontal");
            float v = Input.GetAxisRaw("Vertical");
            MoveAxis = new Vector2(h, v);

            ActionConfirm = Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.Z) || Input.GetKeyDown(KeyCode.Space);
            ActionCancel = Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.X);
            ActionMenu = Input.GetKeyDown(KeyCode.Tab) || Input.GetKeyDown(KeyCode.C);

            ZoomDelta = Input.GetAxis("Mouse ScrollWheel");

            // 2. Entrada Mobile Touch (Gestos / Pinça / Toque)
            if (Input.touchCount > 0)
            {
                if (Input.touchCount == 1)
                {
                    Touch t = Input.GetTouch(0);
                    if (t.phase == TouchPhase.Began)
                    {
                        ActionConfirm = true; // Toque simples = Confirmar/Selecionar
                    }
                }
                else if (Input.touchCount == 2)
                {
                    // Gesto de Pinça para Zoom
                    Touch t0 = Input.GetTouch(0);
                    Touch t1 = Input.GetTouch(1);
                    Vector2 prevPos0 = t0.position - t0.deltaPosition;
                    Vector2 prevPos1 = t1.position - t1.deltaPosition;
                    float prevDist = (prevPos0 - prevPos1).magnitude;
                    float curDist = (t0.position - t1.position).magnitude;
                    ZoomDelta = (curDist - prevDist) * 0.01f;
                }
            }
        }
    }
}
