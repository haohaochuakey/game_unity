using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UI;

namespace TheLastRoom.UI
{
    public sealed class PauseView : MonoBehaviour
    {
        public event Action ResumePressed;
        public event Action RestartPressed;
        public event Action QuitPressed;

        private GameObject overlay;
        private CanvasGroup group;
        private RectTransform card;
        private Coroutine animationRoutine;

        public bool IsVisible => overlay != null && overlay.activeInHierarchy;

        public void Build(RectTransform canvas)
        {
            var dim = UiFactory.Panel(canvas, "Pause Overlay", new Color(0.02f, 0.03f, 0.04f, 0.72f));
            UiFactory.Fill(dim.rectTransform);
            overlay = dim.gameObject;
            group = overlay.AddComponent<CanvasGroup>();

            var panel = UiFactory.Panel(dim.transform, "Pause Card", UiTheme.Surface);
            card = panel.rectTransform;
            UiFactory.Place(card, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero,
                new Vector2(520f, 460f));
            UiFactory.AddShadow(panel, new Color(0f, 0f, 0f, 0.55f), new Vector2(0f, -16f));

            var accentLine = UiFactory.Panel(card, "Accent", UiTheme.Accent, UiFactory.Pill);
            UiFactory.Place(accentLine.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -18f), new Vector2(64f, 4f));

            var title = UiFactory.Label(card, "Title", "TẠM DỪNG", 42, UiTheme.Text, TextAnchor.UpperCenter,
                FontStyle.Bold);
            UiFactory.Place(title.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -36f), new Vector2(460f, 50f));

            var subtitle = UiFactory.Label(card, "Subtitle", "Căn phòng không đi đâu cả.", 17,
                UiTheme.Muted, TextAnchor.UpperCenter);
            UiFactory.Place(subtitle.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -98f), new Vector2(460f, 24f));

            var resume = UiFactory.Button(card, "Resume", "TIẾP TỤC", 20, UiTheme.Accent, UiTheme.AccentInk,
                () => ResumePressed?.Invoke());
            UiFactory.Place(resume.GetComponent<RectTransform>(), new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -154f), new Vector2(420f, 62f));

            var restart = UiFactory.Button(card, "Restart", "CHƠI LẠI PHÒNG", 18, UiTheme.SurfaceRaised,
                UiTheme.Text, () => RestartPressed?.Invoke());
            UiFactory.Place(restart.GetComponent<RectTransform>(), new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -230f), new Vector2(420f, 62f));

            var quit = UiFactory.Button(card, "Quit", "THOÁT GAME", 18, UiTheme.SurfaceRaised,
                UiTheme.Muted, () => QuitPressed?.Invoke());
            UiFactory.Place(quit.GetComponent<RectTransform>(), new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -306f), new Vector2(420f, 62f));

            var legend = UiFactory.Label(card, "Legend",
                "WASD  di chuyển   -   CHUỘT  nhìn   -   E  tương tác\nSHIFT  chạy   -   ESC  tiếp tục", 13, UiTheme.Muted,
                TextAnchor.UpperCenter);
            legend.lineSpacing = 1.3f;
            UiFactory.Place(legend.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -390f), new Vector2(460f, 50f));

            overlay.SetActive(false);
        }

        public void Show()
        {
            if (animationRoutine != null)
            {
                StopCoroutine(animationRoutine);
            }

            overlay.SetActive(true);
            animationRoutine = StartCoroutine(AnimateIn());
        }

        public void Hide()
        {
            if (!IsVisible)
            {
                return;
            }

            if (animationRoutine != null)
            {
                StopCoroutine(animationRoutine);
            }

            animationRoutine = StartCoroutine(AnimateOut());
        }

        private IEnumerator AnimateIn()
        {
            group.alpha = 0f;
            card.localScale = Vector3.one * 0.97f;
            float elapsed = 0f;

            while (elapsed < 0.16f)
            {
                elapsed += Time.deltaTime;
                float t = Mathf.Clamp01(elapsed / 0.16f);
                group.alpha = t;
                card.localScale = Vector3.one * Mathf.Lerp(0.97f, 1f, t);
                yield return null;
            }

            group.alpha = 1f;
            card.localScale = Vector3.one;
        }

        private IEnumerator AnimateOut()
        {
            float start = group.alpha;
            float elapsed = 0f;

            while (elapsed < 0.12f)
            {
                elapsed += Time.deltaTime;
                group.alpha = Mathf.Lerp(start, 0f, Mathf.Clamp01(elapsed / 0.12f));
                yield return null;
            }

            group.alpha = 0f;
            overlay.SetActive(false);
        }
    }
}
