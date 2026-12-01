using System.Collections;
using UnityEngine;
using UnityEngine.UI;

namespace TheLastRoom.UI
{
    public sealed class HudView : MonoBehaviour
    {
        private Text objective;
        private Text timer;
        private Text promptLabel;
        private Text toastText;
        private Image reticle;
        private Image[] attemptPips;
        private CanvasGroup promptGroup;
        private CanvasGroup toastGroup;

        private Coroutine promptRoutine;
        private Coroutine toastRoutine;
        private bool promptVisible;
        private bool hovered;

        public void Build(RectTransform canvas)
        {
            var root = new GameObject("HUD", typeof(RectTransform));
            root.transform.SetParent(canvas, false);
            UiFactory.Fill((RectTransform)root.transform);

            var accentBar = UiFactory.Panel(root.transform, "Accent Bar", UiTheme.Accent, UiFactory.Pill);
            UiFactory.Place(accentBar.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(64f, -52f), new Vector2(44f, 4f));

            var eyebrow = UiFactory.Label(root.transform, "Eyebrow", "CĂN PHÒNG CUỐI CÙNG  //  PHÒNG 01", 14,
                UiTheme.Muted, TextAnchor.UpperLeft, FontStyle.Bold);
            UiFactory.Place(eyebrow.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(64f, -64f), new Vector2(700f, 22f));

            objective = UiFactory.Label(root.transform, "Objective", "Tìm cách ra khỏi phòng.", 27,
                UiTheme.Text, TextAnchor.UpperLeft, FontStyle.Bold);
            UiFactory.Place(objective.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(64f, -88f), new Vector2(700f, 70f));

            timer = UiFactory.Label(root.transform, "Timer", "THỜI GIAN  00:00", 17, UiTheme.Muted,
                TextAnchor.UpperCenter);
            UiFactory.Place(timer.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                new Vector2(0f, -58f), new Vector2(280f, 24f));

            var attemptsBlock = new GameObject("Attempts", typeof(RectTransform));
            attemptsBlock.transform.SetParent(root.transform, false);
            var attemptsRect = (RectTransform)attemptsBlock.transform;
            UiFactory.Place(attemptsRect, new Vector2(1f, 1f), new Vector2(1f, 1f),
                new Vector2(-64f, -52f), new Vector2(140f, 56f));

            var attemptsLabel = UiFactory.Label(attemptsBlock.transform, "Attempts Label", "LƯỢT THỬ", 13,
                UiTheme.Muted, TextAnchor.UpperLeft, FontStyle.Bold);
            UiFactory.Place(attemptsLabel.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                Vector2.zero, new Vector2(140f, 20f));

            attemptPips = new Image[3];
            for (int i = 0; i < attemptPips.Length; i++)
            {
                var pip = UiFactory.Panel(attemptsBlock.transform, "Attempt " + (i + 1), UiTheme.Accent,
                    UiFactory.Pill);
                UiFactory.Place(pip.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                    new Vector2(i * 36f, -30f), new Vector2(28f, 8f));
                attemptPips[i] = pip;
            }

            reticle = UiFactory.Panel(root.transform, "Reticle", UiTheme.WithAlpha(UiTheme.Text, 0.85f),
                UiFactory.Dot);
            reticle.type = Image.Type.Simple;
            UiFactory.Place(reticle.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                Vector2.zero, new Vector2(6f, 6f));

            var prompt = new GameObject("Prompt", typeof(RectTransform), typeof(CanvasGroup));
            prompt.transform.SetParent(root.transform, false);
            promptGroup = prompt.GetComponent<CanvasGroup>();
            promptGroup.alpha = 0f;
            var promptRect = (RectTransform)prompt.transform;
            UiFactory.Place(promptRect, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f),
                new Vector2(0f, 84f), new Vector2(640f, 60f));

            var promptPanel = UiFactory.Panel(prompt.transform, "Prompt Panel", UiTheme.WithAlpha(UiTheme.Surface, 0.94f));
            UiFactory.Fill(promptPanel.rectTransform);
            UiFactory.AddShadow(promptPanel, new Color(0f, 0f, 0f, 0.45f), new Vector2(0f, -6f));

            var keyCap = UiFactory.Panel(prompt.transform, "Key Cap", UiTheme.Accent, UiFactory.Rounded);
            UiFactory.Place(keyCap.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f),
                new Vector2(13f, 0f), new Vector2(36f, 36f));
            var keyText = UiFactory.Label(keyCap.transform, "Key", "E", 17, UiTheme.AccentInk,
                TextAnchor.MiddleCenter, FontStyle.Bold);
            UiFactory.Fill(keyText.rectTransform);

            promptLabel = UiFactory.Label(prompt.transform, "Prompt Label", "", 22, UiTheme.Text,
                TextAnchor.MiddleLeft);
            UiFactory.Place(promptLabel.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f),
                new Vector2(62f, 0f), new Vector2(560f, 60f));

            var toast = new GameObject("Toast", typeof(RectTransform), typeof(CanvasGroup));
            toast.transform.SetParent(root.transform, false);
            toastGroup = toast.GetComponent<CanvasGroup>();
            toastGroup.alpha = 0f;
            var toastRect = (RectTransform)toast.transform;
            UiFactory.Place(toastRect, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f),
                new Vector2(0f, 164f), new Vector2(980f, 34f));

            toastText = UiFactory.Label(toast.transform, "Toast Text", "", 20, UiTheme.Text,
                TextAnchor.MiddleCenter);
            UiFactory.Fill(toastText.rectTransform);

            var controls = UiFactory.Label(root.transform, "Controls",
                "WASD  di chuyển      SHIFT  chạy      E  tương tác      H  gợi ý      ESC  tạm dừng", 14, UiTheme.Muted,
                TextAnchor.LowerLeft);
            UiFactory.Place(controls.rectTransform, new Vector2(0f, 0f), new Vector2(0f, 0f),
                new Vector2(64f, 34f), new Vector2(900f, 22f));
        }

        public void SetObjective(string value)
        {
            objective.text = value;
        }

        public void SetTimer(string clock)
        {
            timer.text = "THỜI GIAN  <color=#E9EEF3>" + clock + "</color>";
        }

        public void SetAttempts(int remaining, int max)
        {
            for (int i = 0; i < attemptPips.Length; i++)
            {
                bool active = i < max;
                attemptPips[i].enabled = active;

                if (!active)
                {
                    continue;
                }

                bool filled = i < remaining;
                attemptPips[i].color = !filled
                    ? new Color(0.16f, 0.2f, 0.24f, 1f)
                    : remaining == 1 ? UiTheme.Danger : UiTheme.Accent;
            }
        }

        public void SetPrompt(string value)
        {
            bool show = !string.IsNullOrEmpty(value);

            if (show && promptLabel.text != value)
            {
                promptLabel.text = value;
            }

            SetHovered(show);

            if (show == promptVisible)
            {
                return;
            }

            promptVisible = show;

            if (promptRoutine != null)
            {
                StopCoroutine(promptRoutine);
            }

            promptRoutine = StartCoroutine(FadeGroup(promptGroup, show ? 1f : 0f, 0.14f));
        }

        private void SetHovered(bool value)
        {
            if (hovered == value)
            {
                return;
            }

            hovered = value;
            reticle.color = value ? UiTheme.Accent : UiTheme.WithAlpha(UiTheme.Text, 0.85f);
            reticle.rectTransform.localScale = Vector3.one * (value ? 1.9f : 1f);
        }

        public void ShowToast(string message, bool danger = false, float seconds = 2.4f)
        {
            toastText.text = message;
            toastText.color = danger ? UiTheme.Danger : UiTheme.Text;

            if (toastRoutine != null)
            {
                StopCoroutine(toastRoutine);
            }

            toastRoutine = StartCoroutine(ToastRoutine(seconds));
        }

        public void HideToast()
        {
            if (toastRoutine != null)
            {
                StopCoroutine(toastRoutine);
                toastRoutine = null;
            }

            toastGroup.alpha = 0f;
        }

        private IEnumerator ToastRoutine(float seconds)
        {
            yield return FadeGroup(toastGroup, 1f, 0.12f);
            yield return new WaitForSeconds(seconds);
            yield return FadeGroup(toastGroup, 0f, 0.3f);
        }

        private IEnumerator FadeGroup(CanvasGroup group, float target, float duration)
        {
            float start = group.alpha;
            float elapsed = 0f;

            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                group.alpha = Mathf.Lerp(start, target, Mathf.Clamp01(elapsed / duration));
                yield return null;
            }

            group.alpha = target;
        }
    }
}
