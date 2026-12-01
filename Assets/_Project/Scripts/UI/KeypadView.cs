using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace TheLastRoom.UI
{
    public sealed class KeypadView : MonoBehaviour
    {
        public event Action<int> DigitPressed;
        public event Action ClearPressed;
        public event Action SubmitPressed;
        public event Action ClosePressed;

        private GameObject overlay;
        private CanvasGroup group;
        private RectTransform card;
        private Text[] digitTexts;
        private Text attemptsText;
        private Text errorText;
        private Image[] pips;
        private Coroutine animationRoutine;
        private Coroutine shakeRoutine;
        private Vector2 cardHome;

        public bool IsVisible => overlay != null && overlay.activeInHierarchy;

        public void Build(RectTransform canvas)
        {
            var dim = UiFactory.Panel(canvas, "Keypad Overlay", UiTheme.Dim);
            UiFactory.Fill(dim.rectTransform);
            overlay = dim.gameObject;
            group = overlay.AddComponent<CanvasGroup>();

            var dimButton = overlay.AddComponent<Button>();
            dimButton.transition = Selectable.Transition.None;
            dimButton.targetGraphic = dim;
            dimButton.onClick.AddListener(() => ClosePressed?.Invoke());

            var panel = UiFactory.Panel(dim.transform, "Keypad Card", UiTheme.Surface);
            card = panel.rectTransform;
            UiFactory.Place(card, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero,
                new Vector2(560f, 720f));
            cardHome = card.anchoredPosition;
            UiFactory.AddShadow(panel, new Color(0f, 0f, 0f, 0.55f), new Vector2(0f, -16f));

            var accentLine = UiFactory.Panel(card, "Accent", UiTheme.Accent, UiFactory.Pill);
            UiFactory.Place(accentLine.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -16f), new Vector2(64f, 4f));

            var header = UiFactory.Label(card, "Header", "MỞ KHÓA CỬA", 32, UiTheme.Text,
                TextAnchor.UpperCenter, FontStyle.Bold);
            UiFactory.Place(header.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -30f), new Vector2(500f, 42f));

            var subtitle = UiFactory.Label(card, "Subtitle", "Nhập mã bốn chữ số", 17, UiTheme.Muted,
                TextAnchor.UpperCenter);
            UiFactory.Place(subtitle.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -78f), new Vector2(500f, 24f));

            var digits = new GameObject("Digits", typeof(RectTransform));
            digits.transform.SetParent(card, false);
            UiFactory.Place((RectTransform)digits.transform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -118f), new Vector2(302f, 88f));

            digitTexts = new Text[4];
            for (int i = 0; i < digitTexts.Length; i++)
            {
                var box = UiFactory.Panel(digits.transform, "Digit " + (i + 1), new Color(0.03f, 0.05f, 0.06f, 1f));
                UiFactory.Place(box.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                    new Vector2(i * 78f, 0f), new Vector2(68f, 88f));

                digitTexts[i] = UiFactory.Label(box.transform, "Value", "\u00B7", 40, UiTheme.Muted,
                    TextAnchor.MiddleCenter, FontStyle.Bold);
                UiFactory.Fill(digitTexts[i].rectTransform);
            }

            var pipRow = new GameObject("Attempt Pips", typeof(RectTransform));
            pipRow.transform.SetParent(card, false);
            UiFactory.Place((RectTransform)pipRow.transform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -220f), new Vector2(100f, 8f));

            pips = new Image[3];
            for (int i = 0; i < pips.Length; i++)
            {
                pips[i] = UiFactory.Panel(pipRow.transform, "Pip " + (i + 1), UiTheme.Accent, UiFactory.Pill);
                UiFactory.Place(pips[i].rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                    new Vector2(i * 37f, 0f), new Vector2(26f, 8f));
            }

            attemptsText = UiFactory.Label(card, "Attempts", "Còn 3/3 lượt thử", 16, UiTheme.Muted,
                TextAnchor.UpperCenter);
            UiFactory.Place(attemptsText.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -236f), new Vector2(460f, 22f));

            errorText = UiFactory.Label(card, "Error", string.Empty, 17, UiTheme.Danger,
                TextAnchor.UpperCenter, FontStyle.Bold);
            UiFactory.Place(errorText.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -262f), new Vector2(500f, 24f));

            var gridGo = new GameObject("Pad", typeof(RectTransform), typeof(GridLayoutGroup));
            gridGo.transform.SetParent(card, false);
            UiFactory.Place((RectTransform)gridGo.transform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -296f), new Vector2(440f, 334f));

            var grid = gridGo.GetComponent<GridLayoutGroup>();
            grid.cellSize = new Vector2(140f, 76f);
            grid.spacing = new Vector2(10f, 10f);
            grid.constraint = GridLayoutGroup.Constraint.FixedColumnCount;
            grid.constraintCount = 3;
            grid.childAlignment = TextAnchor.MiddleCenter;

            for (int i = 1; i <= 9; i++)
            {
                int captured = i;
                AddPadButton(grid.transform, captured.ToString(), 30, UiTheme.SurfaceRaised, UiTheme.Text,
                    () => DigitPressed?.Invoke(captured));
            }

            AddPadButton(grid.transform, "XÓA", 16, UiTheme.Bg, UiTheme.Muted,
                () => ClearPressed?.Invoke());
            AddPadButton(grid.transform, "0", 30, UiTheme.SurfaceRaised, UiTheme.Text,
                () => DigitPressed?.Invoke(0));
            AddPadButton(grid.transform, "XÁC NHẬN", 18, UiTheme.Accent, UiTheme.AccentInk,
                () => SubmitPressed?.Invoke());

            var footer = UiFactory.Label(card, "Footer", "ESC  đóng bàn phím", 14, UiTheme.Muted,
                TextAnchor.UpperCenter);
            UiFactory.Place(footer.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -656f), new Vector2(480f, 20f));

            overlay.SetActive(false);
        }

        private void AddPadButton(Transform parent, string label, int fontSize, Color background,
            Color foreground, UnityAction action)
        {
            UiFactory.Button(parent, "Key " + label, label, fontSize, background, foreground, action);
        }

        public void Show(int attemptsRemaining, int maxAttempts)
        {
            if (animationRoutine != null)
            {
                StopCoroutine(animationRoutine);
            }

            overlay.SetActive(true);
            card.anchoredPosition = cardHome;
            errorText.text = string.Empty;
            SetEntry(string.Empty);
            SetAttempts(attemptsRemaining, maxAttempts);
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

        public void SetEntry(string value)
        {
            for (int i = 0; i < digitTexts.Length; i++)
            {
                bool filled = i < value.Length;
                digitTexts[i].text = filled ? value[i].ToString() : "\u00B7";
                digitTexts[i].color = filled ? UiTheme.Accent : UiTheme.Muted;
            }
        }

        public void SetAttempts(int remaining, int maxAttempts)
        {
            for (int i = 0; i < pips.Length; i++)
            {
                bool active = i < maxAttempts;
                pips[i].enabled = active;

                if (!active)
                {
                    continue;
                }

                bool filled = i < remaining;
                pips[i].color = !filled
                    ? new Color(0.16f, 0.2f, 0.24f, 1f)
                    : remaining == 1 ? UiTheme.Danger : UiTheme.Accent;
            }

            attemptsText.text = "Còn " + remaining + "/" + maxAttempts + " lượt thử";
        }

        public void ShowError(string message)
        {
            errorText.text = message;

            if (shakeRoutine != null)
            {
                StopCoroutine(shakeRoutine);
            }

            shakeRoutine = StartCoroutine(ShakeCard());
        }

        public void ClearError()
        {
            errorText.text = string.Empty;
        }

        private IEnumerator ShakeCard()
        {
            float elapsed = 0f;

            while (elapsed < 0.2f)
            {
                elapsed += Time.deltaTime;
                float damping = 1f - Mathf.Clamp01(elapsed / 0.2f);
                card.anchoredPosition = cardHome + new Vector2(Mathf.Sin(elapsed * 110f) * 7f * damping, 0f);
                yield return null;
            }

            card.anchoredPosition = cardHome;
        }

        private IEnumerator AnimateIn()
        {
            group.alpha = 0f;
            card.localScale = Vector3.one * 0.96f;
            float elapsed = 0f;

            while (elapsed < 0.16f)
            {
                elapsed += Time.deltaTime;
                float t = Mathf.Clamp01(elapsed / 0.16f);
                group.alpha = t;
                card.localScale = Vector3.one * Mathf.Lerp(0.96f, 1f, t);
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
