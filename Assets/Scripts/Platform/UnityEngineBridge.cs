#if !UNITY_5_3_OR_NEWER
namespace UnityEngine
{
    using System;

    public struct Vector3
    {
        public float x;
        public float y;
        public float z;

        public Vector3(float x, float y, float z)
        {
            this.x = x;
            this.y = y;
            this.z = z;
        }

        public static Vector3 zero { get { return new Vector3(0f, 0f, 0f); } }
        public static Vector3 one { get { return new Vector3(1f, 1f, 1f); } }
        public static Vector3 up { get { return new Vector3(0f, 1f, 0f); } }

        public static Vector3 operator +(Vector3 a, Vector3 b)
        {
            return new Vector3(a.x + b.x, a.y + b.y, a.z + b.z);
        }

        public static Vector3 operator -(Vector3 a, Vector3 b)
        {
            return new Vector3(a.x - b.x, a.y - b.y, a.z - b.z);
        }

        public static Vector3 operator *(Vector3 a, float d)
        {
            return new Vector3(a.x * d, a.y * d, a.z * d);
        }

        public static Vector3 Lerp(Vector3 a, Vector3 b, float t)
        {
            t = Mathf.Clamp(t, 0f, 1f);
            return new Vector3(a.x + ((b.x - a.x) * t), a.y + ((b.y - a.y) * t), a.z + ((b.z - a.z) * t));
        }
    }

    public struct Vector2
    {
        public float x;
        public float y;

        public Vector2(float x, float y)
        {
            this.x = x;
            this.y = y;
        }

        public static Vector2 zero { get { return new Vector2(0f, 0f); } }

        public float magnitude
        {
            get { return (float)Math.Sqrt((x * x) + (y * y)); }
        }

        public static Vector2 operator -(Vector2 a, Vector2 b)
        {
            return new Vector2(a.x - b.x, a.y - b.y);
        }
    }

    public struct Quaternion
    {
        public static Quaternion Euler(float x, float y, float z)
        {
            return new Quaternion();
        }

        public Vector3 eulerAngles
        {
            get { return new Vector3(0f, 0f, 0f); }
        }
    }

    public struct Color
    {
        public float r;
        public float g;
        public float b;
        public float a;

        public Color(float r, float g, float b, float a)
        {
            this.r = r;
            this.g = g;
            this.b = b;
            this.a = a;
        }

        public Color(float r, float g, float b)
            : this(r, g, b, 1f)
        {
        }

        public static Color white { get { return new Color(1f, 1f, 1f, 1f); } }
        public static Color black { get { return new Color(0f, 0f, 0f, 1f); } }
        public static Color red { get { return new Color(1f, 0f, 0f, 1f); } }
        public static Color green { get { return new Color(0f, 1f, 0f, 1f); } }
        public static Color blue { get { return new Color(0f, 0f, 1f, 1f); } }
        public static Color yellow { get { return new Color(1f, 0.92f, 0.016f, 1f); } }
        public static Color cyan { get { return new Color(0f, 1f, 1f, 1f); } }
        public static Color magenta { get { return new Color(1f, 0f, 1f, 1f); } }
        public static Color gray { get { return new Color(0.5f, 0.5f, 0.5f, 1f); } }
        public static Color grey { get { return new Color(0.5f, 0.5f, 0.5f, 1f); } }
        public static Color clear { get { return new Color(0f, 0f, 0f, 0f); } }

        public static Color Lerp(Color a, Color b, float t)
        {
            t = Mathf.Clamp(t, 0f, 1f);
            return new Color(a.r + (b.r - a.r) * t, a.g + (b.g - a.g) * t, a.b + (b.b - a.b) * t, a.a + (b.a - a.a) * t);
        }
    }

    public class Component
    {
        public GameObject gameObject { get { return new GameObject(); } }
        public Transform transform { get { return new Transform(); } }
    }

    public class MonoBehaviour : Component
    {
        public static void Destroy(object obj) { }
    }

    public class Transform
    {
        public Vector3 position { get; set; }
        public Vector3 localPosition { get; set; }
        public Quaternion rotation { get; set; }

        public Transform()
        {
            position = Vector3.zero;
            localPosition = Vector3.zero;
            rotation = new Quaternion();
        }
    }

    public class RectTransform : Transform
    {
        public Vector2 sizeDelta { get; set; }
        public Vector2 anchoredPosition { get; set; }

        public RectTransform()
        {
            sizeDelta = Vector2.zero;
            anchoredPosition = Vector2.zero;
        }
    }

    public class GameObject
    {
        public Transform transform { get { return new Transform(); } }
        public string name { get; set; }

        public GameObject()
        {
            name = "GameObject";
        }
    }

    public class Camera : Component
    {
        public static Camera main { get { return new Camera(); } }
    }

    [AttributeUsage(AttributeTargets.Field)]
    public class HeaderAttribute : Attribute
    {
        public HeaderAttribute(string header) { }
    }

    [AttributeUsage(AttributeTargets.Field)]
    public class RangeAttribute : Attribute
    {
        public RangeAttribute(float min, float max) { }
    }

    [AttributeUsage(AttributeTargets.Field)]
    public class TooltipAttribute : Attribute
    {
        public TooltipAttribute(string tooltip) { }
    }

    [AttributeUsage(AttributeTargets.Field)]
    public class SerializeField : Attribute { }

    public enum TouchPhase
    {
        Began,
        Moved,
        Stationary,
        Ended,
        Canceled
    }

    public struct Touch
    {
        public int fingerId;
        public Vector2 position;
        public Vector2 deltaPosition;
        public TouchPhase phase;
    }

    public enum KeyCode
    {
        Return,
        Z,
        Space,
        Escape,
        X,
        Tab,
        C
    }

    public static class Input
    {
        public static int touchCount { get { return 0; } }
        public static Touch GetTouch(int index) { return new Touch(); }
        public static float GetAxisRaw(string axis) { return 0f; }
        public static float GetAxis(string axis) { return 0f; }
        public static bool GetKeyDown(KeyCode key) { return false; }
    }

    public static class Mathf
    {
        public static int Clamp(int val, int min, int max)
        {
            return val < min ? min : (val > max ? max : val);
        }

        public static float Clamp(float val, float min, float max)
        {
            return val < min ? min : (val > max ? max : val);
        }

        public static int Max(int a, int b) { return a > b ? a : b; }
        public static float Max(float a, float b) { return a > b ? a : b; }
        public static int Min(int a, int b) { return a < b ? a : b; }
        public static float Min(float a, float b) { return a < b ? a : b; }
        public static float Sqrt(float val) { return (float)Math.Sqrt(val); }
        public static float Sin(float f) { return (float)Math.Sin(f); }
        public static float Lerp(float a, float b, float t)
        {
            return a + ((b - a) * Clamp(t, 0f, 1f));
        }
    }

    public static class Debug
    {
        public static void Log(object msg)
        {
            Console.WriteLine(string.Format("[Unity.Log] {0}", msg));
        }

        public static void LogWarning(object msg)
        {
            Console.WriteLine(string.Format("[Unity.Warning] {0}", msg));
        }

        public static void LogError(object msg)
        {
            Console.WriteLine(string.Format("[Unity.Error] {0}", msg));
        }
    }

    public struct Rect
    {
        public float x;
        public float y;
        public float width;
        public float height;

        public Rect(float x, float y, float width, float height)
        {
            this.x = x;
            this.y = y;
            this.width = width;
            this.height = height;
        }

        public float xMin { get { return x; } set { float xMax = x + width; x = value; width = xMax - x; } }
        public float yMin { get { return y; } set { float yMax = y + height; y = value; height = yMax - y; } }
        public float xMax { get { return x + width; } }
        public float yMax { get { return y + height; } }

        public bool Contains(Vector2 point)
        {
            return point.x >= x && point.x <= x + width && point.y >= y && point.y <= y + height;
        }
    }

    public enum TextAnchor
    {
        UpperLeft, UpperCenter, UpperRight,
        MiddleLeft, MiddleCenter, MiddleRight,
        LowerLeft, LowerCenter, LowerRight
    }

    public enum FontStyle
    {
        Normal,
        Bold,
        Italic,
        BoldAndItalic
    }

    public class GUIStyleState
    {
        public Color textColor { get; set; }

        public GUIStyleState()
        {
            textColor = Color.white;
        }
    }

    public class GUIStyle
    {
        public TextAnchor alignment { get; set; }
        public int fontSize { get; set; }
        public FontStyle fontStyle { get; set; }
        public bool wordWrap { get; set; }
        public GUIStyleState normal { get; set; }

        public GUIStyle()
        {
            normal = new GUIStyleState();
            fontSize = 12;
            fontStyle = FontStyle.Normal;
            alignment = TextAnchor.UpperLeft;
            wordWrap = false;
        }

        public GUIStyle(GUIStyle other)
        {
            normal = new GUIStyleState();
            if (other != null)
            {
                alignment = other.alignment;
                fontSize = other.fontSize;
                fontStyle = other.fontStyle;
                wordWrap = other.wordWrap;
                if (other.normal != null)
                {
                    normal.textColor = other.normal.textColor;
                }
            }
        }
    }

    public class GUISkin
    {
        public GUIStyle box { get; set; }
        public GUIStyle label { get; set; }
        public GUIStyle button { get; set; }

        public GUISkin()
        {
            box = new GUIStyle();
            label = new GUIStyle();
            button = new GUIStyle();
        }
    }

    public static class GUI
    {
        private static GUISkin s_skin = new GUISkin();
        public static GUISkin skin { get { return s_skin; } set { s_skin = value; } }
        public static Color color { get; set; }
        public static Color backgroundColor { get; set; }

        public static void Box(Rect position, string text) { }
        public static void Label(Rect position, string text) { }
        public static void Label(Rect position, string text, GUIStyle style) { }
        public static bool Button(Rect position, string text) { return false; }
        public static bool Button(Rect position, string text, GUIStyle style) { return false; }
        public static string TextArea(Rect position, string text) { return text; }
        public static void BeginGroup(Rect position) { }
        public static void BeginGroup(Rect position, GUIStyle style) { }
        public static void EndGroup() { }
    }

    public static class Time
    {
        public static float deltaTime { get { return 0.016f; } }
        public static float time { get { return 0f; } }
    }

    public static class Application
    {
        public static string dataPath { get { return AppDomain.CurrentDomain.BaseDirectory; } }
    }

    public class Texture2D
    {
        public Texture2D(int width, int height) { }
        public void SetPixel(int x, int y, Color color) { }
        public void Apply() { }
        public static Texture2D whiteTexture { get { return new Texture2D(1, 1); } }
    }
}
#endif
