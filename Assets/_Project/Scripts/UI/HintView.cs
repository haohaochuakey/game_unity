using UnityEngine;
using UnityEngine.UI;
using TheLastRoom.Core;

namespace TheLastRoom.UI
{
    /// <summary>Bottom card in the top-right corner that walks the player through the hint ladder.</summary>
    public sealed class HintView : MonoBehaviour
    {
        private CanvasGroup group;
        private Text stageTitle;
        private Text badge;
        private Text body;
        private Text footer;

        public bool IsVisible { get; private set; }
        public HintStage Stage { get; private set; }

        public void Build(RectTransform canvas)
        {
            var root = new GameObject("Hint", typeof(RectTransform), typeof(CanvasGroup));
            root.transform.SetParent(canvas, false);
            group = root.GetComponent<CanvasGroup>();
            group.alpha = 0f;
            group.blocksRaycasts = false;
            group.interactable = false;

            var rect = (RectTransform)root.transform;
            UiFactory.Place(rect, new Vector2(1f, 1f), new Vector2(1f, 1f),
                new Vector2(-64f, -132f), new Vector2(520f, 232f));

            var panel = UiFactory.Panel(root.transform, "Hint Panel",
                UiTheme.WithAlpha(UiTheme.Surface, 0.96f), UiFactory.Rounded);
            UiFactory.Fill(panel.rectTransform);
            UiFactory.AddShadow(panel, new Color(0f, 0f, 0f, 0.5f), new Vector2(0f, -8f));

            var edge = UiFactory.Panel(root.transform, "Hint Edge", UiTheme.Accent, UiFactory.Pill);
            UiFactory.Place(edge.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(0f, 0f), new Vector2(4f, 232f));

            stageTitle = UiFactory.Label(root.transform, "Hint Stage", "", 13, UiTheme.Muted,
                TextAnchor.UpperLeft, FontStyle.Bold);
            stageTitle.horizontalOverflow = HorizontalWrapMode.Overflow;
            UiFactory.Place(stageTitle.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(26f, -22f), new Vector2(360f, 20f));

            badge = UiFactory.Label(root.transform, "Hint Badge", "", 13, UiTheme.Accent,
                TextAnchor.UpperRight, FontStyle.Bold);
            badge.horizontalOverflow = HorizontalWrapMode.Overflow;
            UiFactory.Place(badge.rectTransform, new Vector2(1f, 1f), new Vector2(1f, 1f),
                new Vector2(-26f, -22f), new Vector2(140f, 20f));

            body = UiFactory.Label(root.transform, "Hint Body", "", 21, UiTheme.Text,
                TextAnchor.UpperLeft);
            body.horizontalOverflow = HorizontalWrapMode.Wrap;
            body.verticalOverflow = VerticalWrapMode.Overflow;
            body.lineSpacing = 1.1f;
            UiFactory.Place(body.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(26f, -56f), new Vector2(468f, 128f));

            footer = UiFactory.Label(root.transform, "Hint Footer", "", 13, UiTheme.Muted,
                TextAnchor.LowerLeft);
            footer.horizontalOverflow = HorizontalWrapMode.Overflow;
            UiFactory.Place(footer.rectTransform, new Vector2(0f, 0f), new Vector2(0f, 0f),
                new Vector2(26f, 18f), new Vector2(468f, 20f));
        }

        public void Show(HintStage stage, int level)
        {
            Stage = stage;
            stageTitle.text = HintBook.Title(stage);
            badge.text = "GỢI Ý " + level + " / " + HintBook.MaxLevel;
            body.text = HintBook.Text(stage, level);
            footer.text = level < HintBook.MaxLevel
                ? "H  gợi ý tiếp theo          H ở gợi ý cuối để đóng"
                : "H  đóng gợi ý";
            SetVisible(true);
        }

        public void Hide()
        {
            SetVisible(false);
        }

        private void SetVisible(bool value)
        {
            IsVisible = value;
            group.alpha = value ? 1f : 0f;
        }
    }
}
