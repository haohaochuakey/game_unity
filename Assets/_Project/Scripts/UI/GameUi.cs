using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace TheLastRoom.UI
{
    public sealed class GameUi : MonoBehaviour
    {
        public HudView Hud { get; private set; }
        public NoteView Note { get; private set; }
        public KeypadView Keypad { get; private set; }
        public PauseView Pause { get; private set; }
        public EndView End { get; private set; }
        public HintView Hint { get; private set; }
        public Canvas Canvas { get; private set; }
        public RectTransform CanvasRect { get; private set; }

        public void Configure(Camera camera, Transform parent)
        {
            transform.SetParent(parent, false);
            BuildCanvas(camera);
            EnsureEventSystem(parent);

            Hud = CreateView<HudView>("HUD View");
            Hud.Build(CanvasRect);

            Note = CreateView<NoteView>("Note View");
            Note.Build(CanvasRect);

            Keypad = CreateView<KeypadView>("Keypad View");
            Keypad.Build(CanvasRect);

            Pause = CreateView<PauseView>("Pause View");
            Pause.Build(CanvasRect);

            End = CreateView<EndView>("End View");
            End.Build(CanvasRect);

            Hint = CreateView<HintView>("Hint View");
            Hint.Build(CanvasRect);
        }

        private void BuildCanvas(Camera camera)
        {
            var go = new GameObject("UI Canvas", typeof(Canvas), typeof(CanvasScaler),
                typeof(GraphicRaycaster));
            go.transform.SetParent(transform, false);

            var canvas = go.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceCamera;
            canvas.worldCamera = camera;
            canvas.planeDistance = 0.4f;
            canvas.sortingOrder = 100;
            Canvas = canvas;
            CanvasRect = (RectTransform)go.transform;

            var scaler = go.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920f, 1080f);
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
            scaler.matchWidthOrHeight = 0.5f;
        }

        private static void EnsureEventSystem(Transform parent)
        {
            if (EventSystem.current != null)
            {
                return;
            }

            var go = new GameObject("Event System", typeof(EventSystem), typeof(StandaloneInputModule));
            go.transform.SetParent(parent, false);
        }

        private T CreateView<T>(string viewName) where T : Component
        {
            var go = new GameObject(viewName);
            go.transform.SetParent(transform, false);
            return go.AddComponent<T>();
        }
    }
}
