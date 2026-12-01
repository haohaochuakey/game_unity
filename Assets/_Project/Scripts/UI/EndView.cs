using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UI;

namespace TheLastRoom.UI
{
    public sealed class EndView : MonoBehaviour
    {
        public event Action RestartPressed;
        public event Action QuitPressed;

        private GameObject overlay;
        private CanvasGroup group;
        private RectTransform content;
        private Text eyebrow;
        private Text title;
        private Text subtitle;
        private Text timeValue;
        private Text attemptsValue;
        private Text primaryLabel;
        private Image primaryImage;
        private Text hint;
        private Button primary;
        private Coroutine animationRoutine;

        public bool IsVisible => overlay != null && overlay.activeInHierarchy;

        public void Build(RectTransform canvas)
        {
            var dim = UiFactory.Panel(canvas, "End Overlay", new Color(0.015f, 0.02f, 0.025f, 0.92f));
            UiFactory.Fill(dim.rectTransform);
            overlay = dim.gameObject;
            group = overlay.AddComponent<CanvasGroup>();

            var contentGo = new GameObject("End Content", typeof(RectTransform));
            contentGo.transform.SetParent(dim.transform, false);
            content = (RectTransform)contentGo.transform;
            UiFactory.Fill(content);

            eyebrow = UiFactory.Label(content, "Eyebrow", "CĂN PHÒNG CUỐI CÙNG  //  PHÒNG 01", 13, UiTheme.Accent,
                TextAnchor.MiddleCenter, FontStyle.Bold);
            UiFactory.Place(eyebrow.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(0f, 196f), new Vector2(700f, 20f));

            title = UiFactory.Label(content, "Title", "BẠN ĐÃ THOÁT", 70, UiTheme.Accent,
                TextAnchor.MiddleCenter, FontStyle.Bold);
            UiFactory.Place(title.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(0f, 118f), new Vector2(1400f, 92f));
            UiFactory.AddShadow(title, new Color(0f, 0f, 0f, 0.55f), new Vector2(0f, -5f));

            subtitle = UiFactory.Label(content, "Subtitle", "", 20, UiTheme.Muted, TextAnchor.MiddleCenter);
            UiFactory.Place(subtitle.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(0f, 58f), new Vector2(1200f, 30f));

            var stats = UiFactory.Panel(content, "Stats", UiTheme.WithAlpha(UiTheme.Surface, 0.9f));
            UiFactory.Place(stats.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(0f, -34f), new Vector2(460f, 96f));

            var timeLabel = UiFactory.Label(stats.transform, "Time Label", "THỜI GIAN", 12, UiTheme.Muted,
                TextAnchor.MiddleCenter, FontStyle.Bold);
            UiFactory.Place(timeLabel.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(-110f, 22f), new Vector2(180f, 18f));

            timeValue = UiFactory.Label(stats.transform, "Time Value", "00:00", 30, UiTheme.Text,
                TextAnchor.MiddleCenter, FontStyle.Bold);
            UiFactory.Place(timeValue.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(-110f, -14f), new Vector2(180f, 40f));

            var divider = UiFactory.Panel(stats.transform, "Divider", UiTheme.Border, UiFactory.Pill);
            UiFactory.Place(divider.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                Vector2.zero, new Vector2(1f, 62f));

            var attemptsLabel = UiFactory.Label(stats.transform, "Attempts Label", "LƯỢT THỬ CÒN LẠI", 12,
                UiTheme.Muted, TextAnchor.MiddleCenter, FontStyle.Bold);
            UiFactory.Place(attemptsLabel.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(110f, 22f), new Vector2(200f, 18f));

            attemptsValue = UiFactory.Label(stats.transform, "Attempts Value", "0 / 3", 30, UiTheme.Text,
                TextAnchor.MiddleCenter, FontStyle.Bold);
            UiFactory.Place(attemptsValue.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(110f, -14f), new Vector2(200f, 40f));

            primary = UiFactory.Button(content, "Primary", "CHƠI LẠI   [R]", 22, UiTheme.Accent,
                UiTheme.AccentInk, () => RestartPressed?.Invoke());
            primaryImage = primary.GetComponent<Image>();
            primaryLabel = primary.GetComponentInChildren<Text>();
            UiFactory.Place(primary.GetComponent<RectTransform>(), new Vector2(0.5f, 0.5f),
                new Vector2(0.5f, 0.5f), new Vector2(0f, -146f), new Vector2(440f, 64f));

            var quit = UiFactory.Button(content, "Quit", "THOÁT", 17, UiTheme.SurfaceRaised, UiTheme.Muted,
                () => QuitPressed?.Invoke());
            UiFactory.Place(quit.GetComponent<RectTransform>(), new Vector2(0.5f, 0.5f),
                new Vector2(0.5f, 0.5f), new Vector2(0f, -226f), new Vector2(200f, 52f));

            hint = UiFactory.Label(content, "Hint", "Nhấn R để chơi lại.", 13, UiTheme.Muted,
                TextAnchor.MiddleCenter);
            UiFactory.Place(hint.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(0f, -278f), new Vector2(800f, 20f));

            overlay.SetActive(false);
        }

        public void Show(bool escaped, string time, string attempts)
        {
            title.text = escaped ? "BẠN ĐÃ THOÁT" : "PHONG TỎA";
            title.color = escaped ? UiTheme.Accent : UiTheme.Danger;
            eyebrow.text = escaped ? "CĂN PHÒNG CUỐI CÙNG  //  ĐÃ THOÁT" : "CĂN PHÒNG CUỐI CÙNG  //  PHONG TỎA";
            eyebrow.color = escaped ? UiTheme.Accent : UiTheme.Danger;
            subtitle.text = escaped
                ? "Cánh cửa khép lại sau lưng. Hành lang trống không."
                : "Ba lần nhập sai. Căn phòng tự phong tỏa.";
            timeValue.text = time;
            attemptsValue.text = attempts;
            primaryLabel.text = escaped ? "CHƠI LẠI   [R]" : "THỬ LẠI   [R]";
            primaryImage.color = Color.white;
            var colors = primary.colors;
            colors.normalColor = escaped ? UiTheme.Accent : UiTheme.Danger;
            colors.highlightedColor = Color.Lerp(colors.normalColor, Color.white, 0.18f);
            colors.pressedColor = Color.Lerp(colors.normalColor, Color.black, 0.2f);
            colors.selectedColor = colors.normalColor;
            primary.colors = colors;
            primaryLabel.color = UiTheme.AccentInk;
            hint.text = escaped ? "Nhấn R để chơi lại." : "Nhấn R để thử lại.";

            if (animationRoutine != null)
            {
                StopCoroutine(animationRoutine);
            }

            overlay.SetActive(true);
            animationRoutine = StartCoroutine(AnimateIn());
        }

        public void Hide()
        {
            overlay.SetActive(false);
        }

        private IEnumerator AnimateIn()
        {
            group.alpha = 0f;
            content.localScale = Vector3.one * 0.985f;
            float elapsed = 0f;

            while (elapsed < 0.24f)
            {
                elapsed += Time.deltaTime;
                float t = Mathf.Clamp01(elapsed / 0.24f);
                group.alpha = t;
                content.localScale = Vector3.one * Mathf.Lerp(0.985f, 1f, t);
                yield return null;
            }

            group.alpha = 1f;
            content.localScale = Vector3.one;
        }
    }
}
