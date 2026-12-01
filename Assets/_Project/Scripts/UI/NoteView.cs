using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UI;

namespace TheLastRoom.UI
{
    public sealed class NoteView : MonoBehaviour
    {
        public event Action Closed;

        private GameObject overlay;
        private CanvasGroup group;
        private RectTransform card;
        private Text titleText;
        private Text bodyText;
        private Coroutine animationRoutine;

        public bool IsVisible => overlay != null && overlay.activeInHierarchy;

        public void Build(RectTransform canvas)
        {
            var dim = UiFactory.Panel(canvas, "Note Overlay", UiTheme.Dim);
            UiFactory.Fill(dim.rectTransform);
            overlay = dim.gameObject;
            group = overlay.AddComponent<CanvasGroup>();

            var dimButton = overlay.AddComponent<Button>();
            dimButton.transition = Selectable.Transition.None;
            dimButton.targetGraphic = dim;
            dimButton.onClick.AddListener(() => Closed?.Invoke());

            var memo = UiFactory.Panel(dim.transform, "Memo Card", UiTheme.Paper);
            card = memo.rectTransform;
            UiFactory.Place(card, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero,
                new Vector2(780f, 600f));
            card.localRotation = Quaternion.Euler(0f, 0f, -1.2f);
            UiFactory.AddShadow(memo, new Color(0f, 0f, 0f, 0.5f), new Vector2(0f, -14f));

            var eyebrow = UiFactory.Label(card, "Eyebrow", "BAN QUẢN LÝ  //  BẰNG CHỨNG", 13, UiTheme.PaperMuted,
                TextAnchor.UpperLeft, FontStyle.Bold);
            UiFactory.Place(eyebrow.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(40f, -34f), new Vector2(500f, 20f));

            var stamp = UiFactory.Label(card, "Stamp", "MẬT", 22, UiTheme.PaperStamp,
                TextAnchor.UpperRight, FontStyle.Bold);
            UiFactory.Place(stamp.rectTransform, new Vector2(1f, 1f), new Vector2(1f, 1f),
                new Vector2(-44f, -36f), new Vector2(300f, 28f));
            stamp.rectTransform.localRotation = Quaternion.Euler(0f, 0f, 8f);

            titleText = UiFactory.Label(card, "Title", "BIÊN BẢN BẢO TRÌ", 30, UiTheme.Ink,
                TextAnchor.UpperLeft, FontStyle.Bold);
            UiFactory.Place(titleText.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(40f, -72f), new Vector2(660f, 40f));

            var rule = UiFactory.Panel(card, "Rule", UiTheme.WithAlpha(UiTheme.Ink, 0.18f), UiFactory.Pill);
            UiFactory.Place(rule.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(40f, -116f), new Vector2(700f, 2f));

            bodyText = UiFactory.Label(card, "Body", string.Empty, 23, UiTheme.Ink, TextAnchor.UpperLeft);
            bodyText.lineSpacing = 1.25f;
            UiFactory.Place(bodyText.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(40f, -136f), new Vector2(700f, 326f));

            var signature = UiFactory.Label(card, "Signature", "- V. HALE, BAN QUẢN LÝ", 19, UiTheme.PaperMuted,
                TextAnchor.UpperRight, FontStyle.Italic);
            UiFactory.Place(signature.rectTransform, new Vector2(1f, 1f), new Vector2(1f, 1f),
                new Vector2(-40f, -472f), new Vector2(500f, 24f));

            var close = UiFactory.Button(card, "Put Down", "CẤT ĐI   [E]", 14,
                UiTheme.WithAlpha(UiTheme.PaperMuted, 0.12f), UiTheme.PaperMuted, () => Closed?.Invoke());
            UiFactory.Place(close.GetComponent<RectTransform>(), new Vector2(0.5f, 0f), new Vector2(0.5f, 0f),
                new Vector2(0f, 26f), new Vector2(300f, 40f));

            overlay.SetActive(false);
        }

        public void Show(string title, string body)
        {
            titleText.text = title;
            bodyText.text = body;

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
            card.localScale = Vector3.one * 0.98f;
            float elapsed = 0f;

            while (elapsed < 0.18f)
            {
                elapsed += Time.deltaTime;
                float t = Mathf.Clamp01(elapsed / 0.18f);
                group.alpha = t;
                card.localScale = Vector3.one * Mathf.Lerp(0.98f, 1f, t);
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
