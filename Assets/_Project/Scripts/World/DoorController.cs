using System.Collections;
using UnityEngine;

namespace TheLastRoom.World
{
    public sealed class DoorController : MonoBehaviour
    {
        public float openAngle = -102f;
        public float openDuration = 1.1f;

        private Transform pivot;
        private Renderer statusLight;
        private Material statusMaterial;
        private float closedYaw;
        private float openYaw;
        private bool configured;

        public bool IsUnlocked { get; private set; }
        public bool IsOpen { get; private set; }

        public void Configure(Transform doorPivot, Renderer status)
        {
            pivot = doorPivot;
            statusLight = status;
            closedYaw = pivot.localEulerAngles.y;
            openYaw = closedYaw + openAngle;
            configured = true;

            if (statusLight != null)
            {
                statusMaterial = statusLight.material;
                ApplyStatus(false);
            }
        }

        public void Unlock()
        {
            if (!configured || IsUnlocked)
            {
                return;
            }

            IsUnlocked = true;
            ApplyStatus(true);
            StartCoroutine(OpenRoutine());
        }

        private IEnumerator OpenRoutine()
        {
            float elapsed = 0f;

            while (elapsed < 1f)
            {
                elapsed += Time.deltaTime / Mathf.Max(0.05f, openDuration);
                float eased = 1f - Mathf.Pow(1f - Mathf.Clamp01(elapsed), 3f);
                Vector3 euler = pivot.localEulerAngles;
                euler.y = Mathf.LerpAngle(closedYaw, openYaw, eased);
                pivot.localEulerAngles = euler;
                yield return null;
            }

            IsOpen = true;
        }

        private void ApplyStatus(bool unlocked)
        {
            if (statusMaterial == null)
            {
                return;
            }

            Color color = unlocked ? new Color(0.35f, 0.95f, 0.55f) : new Color(1f, 0.25f, 0.2f);
            statusMaterial.color = color;

            if (statusMaterial.HasProperty("_EmissionColor"))
            {
                statusMaterial.EnableKeyword("_EMISSION");
                statusMaterial.SetColor("_EmissionColor", color * 1.8f);
            }
        }
    }
}
