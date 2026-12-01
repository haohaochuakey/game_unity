using UnityEngine;
using UnityEngine.UI;

namespace TheLastRoom.UI
{
    public static class UiTheme
    {
        public static readonly Color Bg = Hex("#0B0F12");
        public static readonly Color Surface = Hex("#151C22");
        public static readonly Color SurfaceRaised = Hex("#1B242C");
        public static readonly Color Text = Hex("#E9EEF3");
        public static readonly Color Muted = Hex("#93A1AE");
        public static readonly Color Accent = Hex("#5BE0CF");
        public static readonly Color AccentInk = Hex("#05211D");
        public static readonly Color Danger = Hex("#FF6B5E");
        public static readonly Color Border = Hex("#2A353F");
        public static readonly Color Paper = Hex("#E9E2D0");
        public static readonly Color Ink = Hex("#22201B");
        public static readonly Color PaperMuted = Hex("#6A6355");
        public static readonly Color PaperStamp = Hex("#A33B32");
        public static readonly Color Dim = new Color(0.02f, 0.03f, 0.04f, 0.8f);

        public static Color Hex(string value)
        {
            return ColorUtility.TryParseHtmlString(value, out Color color) ? color : Color.magenta;
        }

        public static Color WithAlpha(Color color, float alpha)
        {
            color.a = alpha;
            return color;
        }
    }

    public static class UiFactory
    {
        private static Font font;
        private static Sprite rounded;
        private static Sprite pill;
        private static Sprite dot;

        public static Font Font
        {
            get
            {
                if (font == null)
                {
                    font = UnityEngine.Font.CreateDynamicFontFromOSFont(
                        new[] { "Arial", "Segoe UI", "Tahoma" }, 16);
                    if (font == null)
                    {
                        font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
                    }
                }

                return font;
            }
        }

        public static Sprite Rounded => rounded != null ? rounded : rounded = MakeRounded(64, 14);
        public static Sprite Pill => pill != null ? pill : pill = MakeRounded(64, 31);
        public static Sprite Dot => dot != null ? dot : dot = MakeCircle(32);

        public static Text Label(Transform parent, string name, string content, int size, Color color,
            TextAnchor anchor = TextAnchor.MiddleCenter, FontStyle style = FontStyle.Normal)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Text));
            go.transform.SetParent(parent, false);

            var text = go.GetComponent<Text>();
            text.font = Font;
            text.text = content;
            text.fontSize = size;
            text.color = color;
            text.alignment = anchor;
            text.fontStyle = style;
            text.horizontalOverflow = HorizontalWrapMode.Wrap;
            text.verticalOverflow = VerticalWrapMode.Overflow;
            text.supportRichText = true;
            text.raycastTarget = false;
            return text;
        }

        public static Image Panel(Transform parent, string name, Color color, Sprite sprite = null)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            go.transform.SetParent(parent, false);

            var image = go.GetComponent<Image>();
            image.sprite = sprite != null ? sprite : Rounded;
            image.type = Image.Type.Sliced;
            image.color = color;
            return image;
        }

        public static Button Button(Transform parent, string name, string label, int fontSize,
            Color background, Color foreground, UnityEngine.Events.UnityAction onClick)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image),
                typeof(Button));
            go.transform.SetParent(parent, false);

            var image = go.GetComponent<Image>();
            image.sprite = Rounded;
            image.type = Image.Type.Sliced;
            image.color = Color.white;

            var button = go.GetComponent<Button>();
            button.targetGraphic = image;

            ColorBlock colors = button.colors;
            colors.normalColor = background;
            colors.highlightedColor = Lighten(background, 0.16f);
            colors.pressedColor = Lighten(background, -0.14f);
            colors.selectedColor = Lighten(background, 0.06f);
            colors.disabledColor = new Color(background.r, background.g, background.b, 0.4f);
            colors.fadeDuration = 0.12f;
            colors.colorMultiplier = 1f;
            button.colors = colors;

            var text = Label(go.transform, "Label", label, fontSize, foreground, TextAnchor.MiddleCenter,
                FontStyle.Bold);
            Fill(text.rectTransform, 8f);

            button.onClick.AddListener(onClick);
            return button;
        }

        public static void Fill(RectTransform rect, float padding = 0f)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.offsetMin = new Vector2(padding, padding);
            rect.offsetMax = new Vector2(-padding, -padding);
        }

        public static void Place(RectTransform rect, Vector2 anchor, Vector2 pivot, Vector2 position,
            Vector2 size)
        {
            rect.anchorMin = anchor;
            rect.anchorMax = anchor;
            rect.pivot = pivot;
            rect.anchoredPosition = position;
            rect.sizeDelta = size;
        }

        public static void AddShadow(Graphic graphic, Color color, Vector2 distance)
        {
            var shadow = graphic.gameObject.AddComponent<Shadow>();
            shadow.effectColor = color;
            shadow.effectDistance = distance;
        }

        public static Text WorldLabel(Transform parent, string name, string content, Vector3 localPosition,
            Quaternion localRotation, float widthMeters, int fontSize, Color color,
            TextAnchor anchor = TextAnchor.MiddleCenter, FontStyle style = FontStyle.Normal)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Canvas));
            go.transform.SetParent(parent, false);
            go.transform.localPosition = localPosition;
            go.transform.localRotation = localRotation;

            var rect = (RectTransform)go.transform;
            rect.sizeDelta = new Vector2(400f, 100f);
            float scale = widthMeters / 400f;
            go.transform.localScale = new Vector3(scale, scale, scale);

            var canvas = go.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.WorldSpace;

            var text = Label(go.transform, name + " Text", content, fontSize, color, anchor, style);
            Fill(text.rectTransform);
            return text;
        }

        private static Color Lighten(Color color, float amount)
        {
            return new Color(
                Mathf.Clamp01(color.r + amount),
                Mathf.Clamp01(color.g + amount),
                Mathf.Clamp01(color.b + amount),
                color.a);
        }

        private static Sprite MakeRounded(int size, int radius)
        {
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false)
            {
                name = "UI Rounded " + radius,
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear
            };

            var pixels = new Color32[size * size];
            float half = size * 0.5f;
            float inner = half - radius;

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float px = Mathf.Abs(x + 0.5f - half) - inner;
                    float py = Mathf.Abs(y + 0.5f - half) - inner;
                    float outside = new Vector2(Mathf.Max(px, 0f), Mathf.Max(py, 0f)).magnitude
                                    + Mathf.Min(Mathf.Max(px, py), 0f) - radius;
                    float alpha = Mathf.Clamp01(0.5f - outside);
                    pixels[y * size + x] = new Color32(255, 255, 255, (byte)(alpha * 255f));
                }
            }

            texture.SetPixels32(pixels);
            texture.Apply();

            var border = new Vector4(radius, radius, radius, radius);
            return Sprite.Create(texture, new Rect(0f, 0f, size, size), new Vector2(0.5f, 0.5f), 100f, 0,
                SpriteMeshType.FullRect, border);
        }

        private static Sprite MakeCircle(int size)
        {
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false)
            {
                name = "UI Dot",
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear
            };

            var pixels = new Color32[size * size];
            float half = size * 0.5f;

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float distance = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f),
                        new Vector2(half, half));
                    float alpha = Mathf.Clamp01(half - distance);
                    pixels[y * size + x] = new Color32(255, 255, 255, (byte)(alpha * 255f));
                }
            }

            texture.SetPixels32(pixels);
            texture.Apply();
            return Sprite.Create(texture, new Rect(0f, 0f, size, size), new Vector2(0.5f, 0.5f), 100f);
        }
    }
}
