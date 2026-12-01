using UnityEngine;
using TheLastRoom.Interaction;
using TheLastRoom.UI;

namespace TheLastRoom.World
{
    public sealed class RoomKit
    {
        public Transform Root;
        public Transform DoorPivot;
        public Renderer DoorStatus;
        public Transform KeypadHousing;
        public Transform NoteSurface;
        public Transform ExitPoint;
        public Light MainLight;
        public Light FlickerLight;
        public Light DeskLight;
        public Light CorridorLight;
        public Light AlarmLight;
        public Renderer AlarmDome;
        public NoteInteractable Note;
        public KeypadInteractable Keypad;
        public DoorInteractable Door;
        public Vector3 PlayerSpawnPosition;
        public Quaternion PlayerSpawnRotation;
    }

    public static class RoomBuilder
    {
        public const float HalfX = 4.6f;
        public const float HalfZ = 3.6f;
        public const float CeilingHeight = 3.2f;

        public static RoomKit Build(Transform parent, RoomMaterials mats)
        {
            var kit = new RoomKit
            {
                PlayerSpawnPosition = new Vector3(0f, 0.02f, -2.35f),
                PlayerSpawnRotation = Quaternion.Euler(0f, 10f, 0f)
            };

            var env = new GameObject("Environment").transform;
            env.SetParent(parent, false);
            kit.Root = env;

            BuildShell(env, mats);
            BuildDoor(env, mats, kit);
            BuildKeypad(env, mats, kit);
            BuildFurniture(env, mats, kit);
            BuildSigns(env, mats);
            BuildLights(env, mats, kit);
            BuildExit(env, mats, kit);

            return kit;
        }

        private static void BuildShell(Transform env, RoomMaterials mats)
        {
            Box(env, "Floor", new Vector3(0f, -0.05f, 0f), new Vector3(9.4f, 0.1f, 7.4f), mats.Floor);
            Box(env, "Ceiling", new Vector3(0f, CeilingHeight + 0.05f, 0f),
                new Vector3(9.4f, 0.1f, 7.4f), mats.Ceiling);

            Box(env, "Wall West", new Vector3(-HalfX - 0.1f, CeilingHeight / 2f, 0f),
                new Vector3(0.2f, CeilingHeight, 7.4f), mats.Wall);
            Box(env, "Wall East", new Vector3(HalfX + 0.1f, CeilingHeight / 2f, 0f),
                new Vector3(0.2f, CeilingHeight, 7.4f), mats.Wall);
            Box(env, "Wall South", new Vector3(0f, CeilingHeight / 2f, -HalfZ - 0.1f),
                new Vector3(9.4f, CeilingHeight, 0.2f), mats.Wall);

            Box(env, "Wall North Left", new Vector3(-1.525f, CeilingHeight / 2f, HalfZ + 0.1f),
                new Vector3(6.35f, CeilingHeight, 0.2f), mats.Wall);
            Box(env, "Wall North Right", new Vector3(3.725f, CeilingHeight / 2f, HalfZ + 0.1f),
                new Vector3(1.95f, CeilingHeight, 0.2f), mats.Wall);
            Box(env, "Wall North Header", new Vector3(2.2f, 2.675f, HalfZ + 0.1f),
                new Vector3(1.1f, 1.05f, 0.2f), mats.Wall);

            for (int i = 0; i < 3; i++)
            {
                Box(env, "Ceiling Beam " + i, new Vector3(0f, 3.13f, -2.4f + i * 2.4f),
                    new Vector3(9.2f, 0.14f, 0.16f), mats.Metal);
            }

            Cylinder(env, "Ceiling Pipe", new Vector3(-2.4f, 3.02f, 0f), 0.07f, 7.2f, mats.Metal,
                Quaternion.Euler(90f, 0f, 0f));

            for (int i = 0; i < 4; i++)
            {
                Box(env, "Baseboard " + i, new Vector3(i < 2 ? -HalfX + 0.02f : HalfX - 0.02f, 0.07f,
                        i % 2 == 0 ? -1.8f : 1.8f), new Vector3(0.04f, 0.14f, 3.4f), mats.WallDark);
            }
        }

        private static void BuildDoor(Transform env, RoomMaterials mats, RoomKit kit)
        {
            Box(env, "Frame Left", new Vector3(1.6f, 1.1f, HalfZ + 0.1f),
                new Vector3(0.1f, 2.2f, 0.28f), mats.Metal);
            Box(env, "Frame Right", new Vector3(2.8f, 1.1f, HalfZ + 0.1f),
                new Vector3(0.1f, 2.2f, 0.28f), mats.Metal);
            Box(env, "Frame Top", new Vector3(2.2f, 2.2f, HalfZ + 0.1f),
                new Vector3(1.3f, 0.1f, 0.28f), mats.Metal);

            var pivot = new GameObject("Door Pivot").transform;
            pivot.SetParent(env, false);
            pivot.localPosition = new Vector3(1.65f, 0f, HalfZ + 0.1f);
            kit.DoorPivot = pivot;

            var panel = Box(pivot, "Door Panel", new Vector3(0.55f, 1.06f, 0f),
                new Vector3(1.06f, 2.12f, 0.07f), mats.Door);

            var body = panel.AddComponent<Rigidbody>();
            body.isKinematic = true;
            body.useGravity = false;

            Box(pivot, "Push Bar", new Vector3(0.55f, 1.08f, -0.09f),
                new Vector3(0.78f, 0.05f, 0.04f), mats.Metal);
            Box(pivot, "Pull Handle", new Vector3(0.94f, 1.18f, -0.08f),
                new Vector3(0.06f, 0.16f, 0.05f), mats.Metal);
            Box(pivot, "Hinge Top", new Vector3(0.03f, 1.85f, 0f),
                new Vector3(0.05f, 0.12f, 0.1f), mats.Metal);
            Box(pivot, "Hinge Bottom", new Vector3(0.03f, 0.25f, 0f),
                new Vector3(0.05f, 0.12f, 0.1f), mats.Metal);

            kit.Door = pivot.gameObject.AddComponent<DoorInteractable>();
        }

        private static void BuildKeypad(Transform env, RoomMaterials mats, RoomKit kit)
        {
            // Unscaled pivot: the housing is a scaled cube, so the screen, keys and LED are
            // parented here instead. Any ray that lands on a key now resolves to the keypad
            // instead of dying on a decoration with no interactable.
            var keypad = new GameObject("Keypad").transform;
            keypad.SetParent(env, false);
            keypad.localPosition = new Vector3(3.18f, 1.32f, 3.55f);
            kit.KeypadHousing = keypad;
            kit.Keypad = keypad.gameObject.AddComponent<KeypadInteractable>();

            Box(keypad, "Keypad Housing", Vector3.zero,
                new Vector3(0.3f, 0.46f, 0.1f), mats.Metal);

            var screen = Box(keypad, "Keypad Screen", new Vector3(0f, 0.13f, -0.058f),
                new Vector3(0.22f, 0.12f, 0.012f), mats.Screen);
            screen.GetComponent<MeshRenderer>().shadowCastingMode =
                UnityEngine.Rendering.ShadowCastingMode.Off;

            for (int row = 0; row < 4; row++)
            {
                for (int col = 0; col < 3; col++)
                {
                    Box(keypad, "Key " + row + "-" + col,
                        new Vector3((col - 1) * 0.075f, -row * 0.06f, -0.058f),
                        new Vector3(0.05f, 0.04f, 0.014f), mats.Plastic);
                }
            }

            var led = Box(keypad, "Keypad Status", new Vector3(-0.14f, -0.01f, -0.06f),
                new Vector3(0.026f, 0.026f, 0.02f), mats.Led);
            led.GetComponent<MeshRenderer>().shadowCastingMode =
                UnityEngine.Rendering.ShadowCastingMode.Off;
            kit.DoorStatus = led.GetComponent<Renderer>();
        }

        private static void BuildFurniture(Transform env, RoomMaterials mats, RoomKit kit)
        {
            Box(env, "Desk Top", new Vector3(-3.98f, 0.77f, -0.4f),
                new Vector3(0.95f, 0.07f, 2f), mats.Desk);
            Box(env, "Desk Leg A", new Vector3(-4.36f, 0.36f, -1.32f),
                new Vector3(0.07f, 0.72f, 0.07f), mats.Metal);
            Box(env, "Desk Leg B", new Vector3(-4.36f, 0.36f, 0.52f),
                new Vector3(0.07f, 0.72f, 0.07f), mats.Metal);
            Box(env, "Desk Leg C", new Vector3(-3.64f, 0.36f, -1.32f),
                new Vector3(0.07f, 0.72f, 0.07f), mats.Metal);
            Box(env, "Desk Leg D", new Vector3(-3.64f, 0.36f, 0.52f),
                new Vector3(0.07f, 0.72f, 0.07f), mats.Metal);

            var note = Box(env, "Memo", new Vector3(-3.98f, 0.82f, -0.12f),
                new Vector3(0.34f, 0.012f, 0.24f), mats.Paper, Quaternion.Euler(0f, 8f, 0f));
            kit.NoteSurface = note.transform;
            kit.Note = note.AddComponent<NoteInteractable>();

            Box(env, "Chair Seat", new Vector3(-3.18f, 0.46f, -0.4f),
                new Vector3(0.46f, 0.06f, 0.46f), mats.Desk);
            Box(env, "Chair Back", new Vector3(-2.98f, 0.76f, -0.4f),
                new Vector3(0.06f, 0.54f, 0.46f), mats.Desk);
            Box(env, "Chair Leg A", new Vector3(-3.37f, 0.22f, -0.58f),
                new Vector3(0.04f, 0.44f, 0.04f), mats.Metal);
            Box(env, "Chair Leg B", new Vector3(-3.37f, 0.22f, -0.22f),
                new Vector3(0.04f, 0.44f, 0.04f), mats.Metal);
            Box(env, "Chair Leg C", new Vector3(-2.99f, 0.22f, -0.58f),
                new Vector3(0.04f, 0.44f, 0.04f), mats.Metal);
            Box(env, "Chair Leg D", new Vector3(-2.99f, 0.22f, -0.22f),
                new Vector3(0.04f, 0.44f, 0.04f), mats.Metal);

            Cylinder(env, "Lamp Base", new Vector3(-4.3f, 0.81f, 0.55f), 0.09f, 0.04f, mats.Metal);
            Cylinder(env, "Lamp Stem", new Vector3(-4.3f, 0.99f, 0.55f), 0.014f, 0.38f, mats.Metal);
            Cylinder(env, "Lamp Shade", new Vector3(-4.3f, 1.2f, 0.55f), 0.12f, 0.1f, mats.Metal);

            Box(env, "Shelf Back", new Vector3(4.51f, 1.1f, -1.6f),
                new Vector3(0.06f, 2f, 1.9f), mats.WallDark);
            for (int i = 0; i < 4; i++)
            {
                Box(env, "Shelf Board " + i, new Vector3(4.33f, 0.35f + i * 0.5f, -1.6f),
                    new Vector3(0.32f, 0.04f, 1.9f), mats.Metal);
            }

            Box(env, "Shelf Box 1", new Vector3(4.3f, 0.48f, -2.2f),
                new Vector3(0.24f, 0.22f, 0.3f), mats.WallDark);
            Box(env, "Shelf Box 2", new Vector3(4.3f, 0.48f, -1.75f),
                new Vector3(0.24f, 0.16f, 0.26f), mats.Paper);
            Box(env, "Shelf Box 3", new Vector3(4.3f, 0.98f, -1.95f),
                new Vector3(0.24f, 0.2f, 0.34f), mats.Desk);
            Box(env, "Shelf Box 4", new Vector3(4.3f, 1.48f, -2.15f),
                new Vector3(0.24f, 0.16f, 0.2f), mats.WallDark);

            Box(env, "Cabinet", new Vector3(-2.8f, 0.8f, -3.25f),
                new Vector3(1.2f, 1.6f, 0.55f), mats.Metal);
            Box(env, "Cabinet Handle", new Vector3(-2.8f, 1.05f, -2.96f),
                new Vector3(0.3f, 0.04f, 0.04f), mats.Plastic);

            Box(env, "Crate A", new Vector3(3.4f, 0.3f, -2.9f),
                new Vector3(0.6f, 0.6f, 0.6f), mats.Desk);
            Box(env, "Crate B", new Vector3(3.35f, 0.85f, -2.85f),
                new Vector3(0.45f, 0.45f, 0.45f), mats.Desk);

            Box(env, "CCTV Housing", new Vector3(4.35f, 2.85f, 3.25f),
                new Vector3(0.16f, 0.12f, 0.22f), mats.Metal, Quaternion.Euler(0f, 25f, 12f));
            Sphere(env, "CCTV Lens", new Vector3(4.34f, 2.83f, 3.33f), 0.05f, mats.Plastic);
        }

        private static void BuildSigns(Transform env, RoomMaterials mats)
        {
            UiFactory.WorldLabel(env, "Room Sign", "PHÒNG 01", new Vector3(2.2f, 2.55f, 3.585f),
                Quaternion.identity, 1.2f, 60, new Color(0.78f, 0.82f, 0.84f),
                TextAnchor.MiddleCenter, FontStyle.Bold);

            Box(env, "Poster Board", new Vector3(4.575f, 1.8f, 0.3f),
                new Vector3(0.03f, 1.02f, 1.46f), mats.WallDark);
            Box(env, "Poster Paper", new Vector3(4.555f, 1.8f, 0.3f),
                new Vector3(0.02f, 0.9f, 1.32f), mats.Paper);

            UiFactory.WorldLabel(env, "Poster Text", "CHỈ NHÂN VIÊN\nĐƯỢC PHÉP",
                new Vector3(4.538f, 1.83f, 0.3f), Quaternion.Euler(0f, 90f, 0f), 1.05f, 34,
                new Color(0.16f, 0.15f, 0.13f), TextAnchor.MiddleCenter, FontStyle.Bold);
        }

        private static void BuildLights(Transform env, RoomMaterials mats, RoomKit kit)
        {
            Box(env, "Fixture A", new Vector3(-0.8f, 3.17f, 0.4f),
                new Vector3(1.5f, 0.05f, 0.24f), mats.Lamp);
            Box(env, "Fixture B", new Vector3(2.6f, 3.17f, -1.8f),
                new Vector3(1.2f, 0.05f, 0.24f), mats.Lamp);

            kit.MainLight = PointLight(env, "Ceiling Light A", new Vector3(-0.8f, 2.9f, 0.4f),
                new Color(0.82f, 0.9f, 1f), 2.5f, 11f, LightShadows.Soft);
            kit.FlickerLight = PointLight(env, "Ceiling Light B", new Vector3(2.6f, 2.9f, -1.8f),
                new Color(0.8f, 0.88f, 1f), 1.8f, 9f, LightShadows.None);
            kit.DeskLight = PointLight(env, "Desk Lamp Light", new Vector3(-4.3f, 1.14f, 0.55f),
                new Color(1f, 0.78f, 0.55f), 1.5f, 4f, LightShadows.None);
            kit.CorridorLight = PointLight(env, "Corridor Light", new Vector3(2.2f, 2.35f, 5.4f),
                new Color(0.85f, 0.95f, 1f), 2.2f, 6f, LightShadows.None);

            var alarm = new GameObject("Alarm Light");
            alarm.transform.SetParent(env, false);
            alarm.transform.localPosition = new Vector3(2.2f, 2.98f, 2.9f);
            var light = alarm.AddComponent<Light>();
            light.type = LightType.Point;
            light.color = new Color(1f, 0.12f, 0.08f);
            light.intensity = 2f;
            light.range = 6f;
            light.shadows = LightShadows.None;
            light.enabled = false;
            kit.AlarmLight = light;

            var dome = Sphere(env, "Alarm Dome", new Vector3(2.2f, 2.94f, 2.9f), 0.09f, mats.AlarmDome);
            dome.GetComponent<MeshRenderer>().shadowCastingMode =
                UnityEngine.Rendering.ShadowCastingMode.Off;
            kit.AlarmDome = dome.GetComponent<Renderer>();

            var exitLight = PointLight(env, "Exit Light", new Vector3(2.2f, 2.1f, 6.6f),
                new Color(0.8f, 1f, 0.85f), 1.2f, 3.5f, LightShadows.None);
            exitLight.name = "Exit Light";
        }

        private static void BuildExit(Transform env, RoomMaterials mats, RoomKit kit)
        {
            Box(env, "Corridor Floor", new Vector3(2.2f, -0.05f, 5.3f),
                new Vector3(1.9f, 0.1f, 3.4f), mats.Floor);
            Box(env, "Corridor Ceiling", new Vector3(2.2f, 2.55f, 5.3f),
                new Vector3(1.9f, 0.1f, 3.4f), mats.Ceiling);
            Box(env, "Corridor Wall Left", new Vector3(1.27f, 1.25f, 5.3f),
                new Vector3(0.14f, 2.5f, 3.4f), mats.WallDark);
            Box(env, "Corridor Wall Right", new Vector3(3.13f, 1.25f, 5.3f),
                new Vector3(0.14f, 2.5f, 3.4f), mats.WallDark);
            Box(env, "Corridor End", new Vector3(2.2f, 1.25f, 6.95f),
                new Vector3(1.9f, 2.5f, 0.14f), mats.WallDark);

            var glow = Box(env, "Exit Glow", new Vector3(2.2f, 1.05f, 6.87f),
                new Vector3(1.1f, 2.1f, 0.02f), mats.ExitGlow);
            glow.GetComponent<MeshRenderer>().shadowCastingMode =
                UnityEngine.Rendering.ShadowCastingMode.Off;

            UiFactory.WorldLabel(env, "Exit Sign", "LỐI RA", new Vector3(2.2f, 2.28f, 6.84f),
                Quaternion.identity, 1f, 90, new Color(0.55f, 1f, 0.65f),
                TextAnchor.MiddleCenter, FontStyle.Bold);

            var exit = new GameObject("Exit Trigger");
            exit.transform.SetParent(env, false);
            exit.transform.localPosition = new Vector3(2.2f, 1f, 6.25f);
            var trigger = exit.AddComponent<BoxCollider>();
            trigger.size = new Vector3(1.5f, 2f, 0.7f);
            trigger.isTrigger = true;
            exit.AddComponent<ExitTrigger>();
            kit.ExitPoint = exit.transform;
        }

        private static GameObject Box(Transform parent, string name, Vector3 position, Vector3 size,
            Material material, Quaternion? rotation = null)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = position;
            go.transform.localRotation = rotation ?? Quaternion.identity;
            go.transform.localScale = size;
            ApplyMaterial(go, material);
            return go;
        }

        private static GameObject Cylinder(Transform parent, string name, Vector3 position, float radius,
            float height, Material material, Quaternion? rotation = null)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            go.name = name;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = position;
            go.transform.localRotation = rotation ?? Quaternion.identity;
            go.transform.localScale = new Vector3(radius * 2f, height * 0.5f, radius * 2f);
            ApplyMaterial(go, material);
            return go;
        }

        private static GameObject Sphere(Transform parent, string name, Vector3 position, float radius,
            Material material)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            go.name = name;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = position;
            go.transform.localScale = Vector3.one * (radius * 2f);
            ApplyMaterial(go, material);
            return go;
        }

        private static void ApplyMaterial(GameObject go, Material material)
        {
            if (material == null)
            {
                return;
            }

            var renderer = go.GetComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            renderer.receiveShadows = true;
        }

        private static Light PointLight(Transform parent, string name, Vector3 position, Color color,
            float intensity, float range, LightShadows shadows)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = position;

            var light = go.AddComponent<Light>();
            light.type = LightType.Point;
            light.color = color;
            light.intensity = intensity;
            light.range = range;
            light.shadows = shadows;
            light.shadowStrength = 0.65f;
            return light;
        }
    }
}
