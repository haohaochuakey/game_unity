using UnityEngine;
using UnityEngine.Rendering;

namespace TheLastRoom.Player
{
    /// <summary>
    /// First-person hands. They idle and sway with the camera, bob while walking, and reach
    /// for the focused object on interaction so the use action has a visible anchor point.
    /// Everything lives on the Ignore Raycast layer and casts no shadow.
    /// </summary>
    public sealed class PlayerArms : MonoBehaviour
    {
        private const int IgnoreRaycastLayer = 2;
        private const float ReachSeconds = 0.55f;

        private PlayerInteractor interactor;
        private Transform rig;
        private Transform rightHand;
        private Transform leftHand;
        private Material skinMaterial;
        private Material sleeveMaterial;

        private Vector3 rightHome;
        private Vector3 leftHome;
        private Quaternion rightHomeRotation;
        private Quaternion leftHomeRotation;

        private float walkPhase;
        private float reachTimer;
        private Vector3 reachPoint;
        private Vector3 lastBodyPosition;
        private float swayYaw;
        private float swayPitch;
        private float lastYaw;
        private float lastPitch;

        public bool IsShown => rig != null && rig.gameObject.activeSelf;

        public void Configure(PlayerInteractor source)
        {
            interactor = source;

            rig = new GameObject("Arms").transform;
            rig.SetParent(transform, false);

            skinMaterial = MakeMaterial(new Color(0.66f, 0.47f, 0.38f), 0.14f);
            sleeveMaterial = MakeMaterial(new Color(0.16f, 0.19f, 0.23f), 0.06f);

            rightHand = BuildHand(rig, "Right Hand", 1f, skinMaterial, sleeveMaterial);
            leftHand = BuildHand(rig, "Left Hand", -1f, skinMaterial, sleeveMaterial);

            rightHome = new Vector3(0.22f, -0.17f, 0.44f);
            rightHomeRotation = Quaternion.Euler(42f, -12f, -6f);
            leftHome = new Vector3(-0.22f, -0.17f, 0.44f);
            leftHomeRotation = Quaternion.Euler(42f, 12f, 6f);

            rightHand.localPosition = rightHome;
            rightHand.localRotation = rightHomeRotation;
            leftHand.localPosition = leftHome;
            leftHand.localRotation = leftHomeRotation;

            lastYaw = transform.eulerAngles.y;
            lastPitch = transform.localEulerAngles.x;
            lastBodyPosition = BodyPosition();
            rig.gameObject.SetActive(false);
        }

        /// <summary>Plays the reach toward the object currently under the reticle.</summary>
        public void PlayReach()
        {
            if (interactor == null)
            {
                return;
            }

            reachPoint = interactor.Current != null
                ? interactor.FocusPoint
                : transform.position + transform.forward * 0.6f;
            reachTimer = ReachSeconds;
        }

        private void LateUpdate()
        {
            if (rig == null)
            {
                return;
            }

            bool shown = interactor != null && interactor.enabled;
            if (rig.gameObject.activeSelf != shown)
            {
                rig.gameObject.SetActive(shown);
            }

            if (!shown)
            {
                return;
            }

            Animate(Mathf.Max(Time.deltaTime, 0.0001f));
        }

        private void Animate(float deltaTime)
        {
            float yaw = transform.eulerAngles.y;
            float pitch = transform.localEulerAngles.x;
            float deltaYaw = Mathf.DeltaAngle(lastYaw, yaw);
            float deltaPitch = Mathf.DeltaAngle(lastPitch, pitch);
            lastYaw = yaw;
            lastPitch = pitch;

            swayYaw = Mathf.Lerp(swayYaw, Mathf.Clamp(-deltaYaw * 6f, -4.5f, 4.5f), deltaTime * 9f);
            swayPitch = Mathf.Lerp(swayPitch, Mathf.Clamp(deltaPitch * 4f, -3f, 3f), deltaTime * 9f);

            Vector3 body = BodyPosition();
            float speed = Vector3.Distance(body, lastBodyPosition) / deltaTime;
            lastBodyPosition = body;

            float stride = Mathf.Clamp01(speed / 3.2f);
            walkPhase += speed * deltaTime * 2.1f;
            Vector3 bob = new Vector3(Mathf.Sin(walkPhase) * 0.012f,
                -Mathf.Abs(Mathf.Sin(walkPhase)) * 0.008f, 0f) * stride;
            Vector3 sway = new Vector3(-swayYaw * 0.0025f, swayPitch * 0.003f, 0f);
            float breathe = Mathf.Sin(Time.time * 1.4f) * 0.0035f;

            Vector3 rightIdle = rightHome + bob + sway + new Vector3(0f, breathe, 0f);
            Vector3 leftIdle = leftHome + bob + sway - new Vector3(0f, breathe, 0f);
            Quaternion swayRotation = Quaternion.Euler(swayPitch, swayYaw, 0f);
            Quaternion rightRotation = rightHomeRotation * swayRotation;
            Quaternion leftRotation = leftHomeRotation * swayRotation;

            float blend = 0f;
            if (reachTimer > 0f)
            {
                reachTimer = Mathf.Max(0f, reachTimer - deltaTime);
                blend = Mathf.Sin(Mathf.Clamp01(1f - reachTimer / ReachSeconds) * Mathf.PI);
            }

            if (blend > 0f)
            {
                Vector3 local = transform.InverseTransformPoint(reachPoint);
                local.z = Mathf.Clamp(local.z, 0.35f, 0.7f);
                local.x = Mathf.Clamp(local.x, 0.08f, 0.42f);
                local.y = Mathf.Clamp(local.y, -0.4f, -0.12f);
                Vector3 target = local + new Vector3(0f, -0.02f, 0.04f);

                Quaternion reachRotation = rightHomeRotation * Quaternion.Euler(-28f, 14f, 0f);

                rightHand.localPosition = Vector3.Lerp(rightIdle, target, blend);
                rightHand.localRotation = Quaternion.Slerp(rightRotation, reachRotation, blend);
            }
            else
            {
                rightHand.localPosition = rightIdle;
                rightHand.localRotation = rightRotation;
            }

            leftHand.localPosition = leftIdle;
            leftHand.localRotation = leftRotation;
        }

        private Vector3 BodyPosition()
        {
            return transform.parent != null ? transform.parent.position : transform.position;
        }

        private void OnDestroy()
        {
            if (skinMaterial != null)
            {
                Destroy(skinMaterial);
            }

            if (sleeveMaterial != null)
            {
                Destroy(sleeveMaterial);
            }
        }

        private static Transform BuildHand(Transform parent, string name, float side, Material skin,
            Material sleeve)
        {
            var root = new GameObject(name).transform;
            root.SetParent(parent, false);

            Transform forearm = Capsule(root, "Forearm", new Vector3(0f, -0.072f, -0.096f),
                new Vector3(0.06f, 0.12f, 0.06f), sleeve);
            forearm.localRotation = Quaternion.Euler(-127f, 0f, 0f);

            Box(root, "Palm", new Vector3(0f, 0f, 0.04f), new Vector3(0.075f, 0.028f, 0.1f), skin);

            for (int i = 0; i < 4; i++)
            {
                Transform finger = Box(root, "Finger " + (i + 1),
                    new Vector3(-0.027f + i * 0.018f, 0.002f, 0.112f),
                    new Vector3(0.015f, 0.018f, 0.065f), skin);
                finger.localRotation = Quaternion.Euler(16f, 0f, 0f);
            }

            Transform thumb = Box(root, "Thumb", new Vector3(-side * 0.048f, 0.002f, 0.055f),
                new Vector3(0.021f, 0.021f, 0.058f), skin);
            thumb.localRotation = Quaternion.Euler(12f, -side * 40f, 0f);

            return root;
        }

        private static Transform Box(Transform parent, string name, Vector3 position, Vector3 size,
            Material material)
        {
            return Part(PrimitiveType.Cube, parent, name, position, size, material);
        }

        private static Transform Capsule(Transform parent, string name, Vector3 position, Vector3 size,
            Material material)
        {
            return Part(PrimitiveType.Capsule, parent, name, position, size, material);
        }

        private static Transform Part(PrimitiveType type, Transform parent, string name, Vector3 position,
            Vector3 size, Material material)
        {
            GameObject go = GameObject.CreatePrimitive(type);
            go.name = name;
            go.layer = IgnoreRaycastLayer;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = position;
            go.transform.localScale = size;

            Collider collider = go.GetComponent<Collider>();
            if (collider != null)
            {
                collider.enabled = false;
                Destroy(collider);
            }

            var mesh = go.GetComponent<MeshRenderer>();
            mesh.sharedMaterial = material;
            mesh.shadowCastingMode = ShadowCastingMode.Off;
            mesh.receiveShadows = false;
            mesh.lightProbeUsage = LightProbeUsage.Off;
            mesh.reflectionProbeUsage = ReflectionProbeUsage.Off;

            return go.transform;
        }

        private static Material MakeMaterial(Color color, float emission)
        {
            Shader shader = Shader.Find("Standard");
            if (shader == null)
            {
                shader = Shader.Find("Unlit/Color");
            }

            var material = new Material(shader) { color = color };

            if (material.HasProperty("_Glossiness"))
            {
                material.SetFloat("_Glossiness", 0.18f);
            }

            if (emission > 0f && material.HasProperty("_EmissionColor"))
            {
                material.EnableKeyword("_EMISSION");
                material.SetColor("_EmissionColor", color * emission);
            }

            return material;
        }
    }
}
