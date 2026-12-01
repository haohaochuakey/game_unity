using UnityEngine;

namespace TheLastRoom.World
{
    /// <summary>Procedural palette: concrete, painted metal, paper and emissive fixtures.</summary>
    public sealed class RoomMaterials
    {
        public readonly Material Floor;
        public readonly Material Wall;
        public readonly Material WallDark;
        public readonly Material Ceiling;
        public readonly Material Metal;
        public readonly Material Door;
        public readonly Material Desk;
        public readonly Material Paper;
        public readonly Material Screen;
        public readonly Material Lamp;
        public readonly Material Plastic;
        public readonly Material AlarmDome;
        public readonly Material Led;
        public readonly Material ExitGlow;

        public RoomMaterials()
        {
            Texture2D concrete = MakeNoise("Concrete", 0.22f, 3);
            Texture2D grime = MakeNoise("Grime", 0.55f, 11);

            Floor = Make("Floor Concrete", new Color(0.2f, 0.21f, 0.22f), 0.14f, 0.05f, concrete, new Vector2(4f, 3f));
            Wall = Make("Wall Concrete", new Color(0.36f, 0.37f, 0.36f), 0.06f, 0f, concrete, new Vector2(3f, 1.6f));
            WallDark = Make("Wall Dark", new Color(0.22f, 0.24f, 0.25f), 0.08f, 0f, concrete, new Vector2(2f, 1.4f));
            Ceiling = Make("Ceiling", new Color(0.16f, 0.17f, 0.18f), 0.05f, 0f, grime, new Vector2(3f, 2f));
            Metal = Make("Painted Metal", new Color(0.2f, 0.22f, 0.23f), 0.42f, 0.4f, grime, new Vector2(2f, 2f));
            Door = Make("Door Paint", new Color(0.13f, 0.24f, 0.26f), 0.34f, 0.32f, grime, new Vector2(1f, 1f));
            Desk = Make("Desk Wood", new Color(0.26f, 0.2f, 0.15f), 0.24f, 0f, grime, new Vector2(2f, 2f));
            Paper = Make("Paper", new Color(0.9f, 0.87f, 0.78f), 0.08f, 0f, null, Vector2.one);
            Plastic = Make("Plastic", new Color(0.09f, 0.1f, 0.11f), 0.2f, 0.1f, null, Vector2.one);
            Screen = Make("Keypad Screen", new Color(0.2f, 0.85f, 0.8f), 0.6f, 0.1f, null, Vector2.one,
                new Color(0.2f, 0.9f, 0.85f) * 1.6f);
            Lamp = Make("Lamp Panel", new Color(1f, 0.92f, 0.8f), 0.4f, 0f, null, Vector2.one,
                new Color(1f, 0.9f, 0.76f) * 1.4f);
            AlarmDome = Make("Alarm Dome", new Color(0.5f, 0.06f, 0.05f), 0.5f, 0f, null, Vector2.one,
                Color.black);
            Led = Make("Status LED", new Color(0.8f, 0.15f, 0.12f), 0.6f, 0f, null, Vector2.one,
                new Color(0.9f, 0.15f, 0.12f) * 1.5f);
            ExitGlow = Make("Exit Glow", new Color(1f, 1f, 1f), 0.5f, 0f, null, Vector2.one,
                new Color(1f, 0.97f, 0.9f) * 2.4f);
        }

        private static Material Make(string name, Color color, float smoothness, float metallic,
            Texture2D albedo, Vector2 tiling, Color? emission = null)
        {
            Shader shader = Shader.Find("Standard");
            if (shader == null)
            {
                shader = Shader.Find("Legacy Shaders/Diffuse");
            }

            var material = new Material(shader)
            {
                name = name,
                color = color
            };

            if (material.HasProperty("_Glossiness"))
            {
                material.SetFloat("_Glossiness", smoothness);
            }

            if (material.HasProperty("_Metallic"))
            {
                material.SetFloat("_Metallic", metallic);
            }

            if (albedo != null)
            {
                material.mainTexture = albedo;
                material.mainTextureScale = tiling;
            }

            if (emission.HasValue && material.HasProperty("_EmissionColor"))
            {
                material.EnableKeyword("_EMISSION");
                material.SetColor("_EmissionColor", emission.Value);
                material.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            }

            return material;
        }

        private static Texture2D MakeNoise(string name, float contrast, int seed)
        {
            const int size = 256;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, true)
            {
                name = name,
                wrapMode = TextureWrapMode.Repeat,
                filterMode = FilterMode.Trilinear
            };

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float n = Mathf.PerlinNoise((x + seed * 31f) * 0.085f, (y + seed * 17f) * 0.085f) * 0.55f
                              + Mathf.PerlinNoise((x + seed * 7f) * 0.29f, (y + seed * 5f) * 0.29f) * 0.3f
                              + Mathf.PerlinNoise((x + seed * 3f) * 0.95f, (y + seed * 2f) * 0.95f) * 0.15f;
                    float value = Mathf.Clamp01(0.5f + (n - 0.5f) * contrast * 2.2f);
                    float shade = Mathf.Lerp(0.7f, 1f, value);
                    texture.SetPixel(x, y, new Color(shade, shade * 0.99f, shade * 0.97f));
                }
            }

            texture.Apply();
            return texture;
        }
    }
}
