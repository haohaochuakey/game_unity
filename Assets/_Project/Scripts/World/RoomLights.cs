using System.Collections;
using UnityEngine;

namespace TheLastRoom.World
{
    public sealed class RoomLights : MonoBehaviour
    {
        private Light flickerLight;
        private Light alarmLight;
        private Material alarmMaterial;
        private float flickerBaseIntensity;
        private float nextFlicker;
        private bool alarmActive;

        public void Configure(Light flickering, Light alarm, Renderer alarmDome)
        {
            flickerLight = flickering;
            alarmLight = alarm;

            if (flickerLight != null)
            {
                flickerBaseIntensity = flickerLight.intensity;
                nextFlicker = Time.time + Random.Range(2.5f, 6f);
            }

            if (alarmDome != null)
            {
                alarmMaterial = alarmDome.material;
                SetDomeEmission(Color.black);
            }
        }

        public void SetAlarm(bool active)
        {
            alarmActive = active;

            if (alarmLight != null)
            {
                alarmLight.enabled = active;
            }
        }

        private void Update()
        {
            if (flickerLight != null && Time.time >= nextFlicker)
            {
                nextFlicker = Time.time + Random.Range(3f, 7f);
                StartCoroutine(FlickerOnce());
            }

            if (alarmActive && alarmLight != null)
            {
                float pulse = 1.6f + Mathf.Sin(Time.time * 9f) * 1.1f;
                alarmLight.intensity = pulse;
                SetDomeEmission(new Color(1f, 0.08f, 0.06f) * Mathf.Max(0.3f, pulse * 0.7f));
            }
        }

        private IEnumerator FlickerOnce()
        {
            for (int i = 0; i < 2; i++)
            {
                flickerLight.intensity = flickerBaseIntensity * 0.12f;
                yield return new WaitForSeconds(0.04f);
                flickerLight.intensity = flickerBaseIntensity;
                yield return new WaitForSeconds(0.06f);
            }
        }

        private void SetDomeEmission(Color color)
        {
            if (alarmMaterial == null || !alarmMaterial.HasProperty("_EmissionColor"))
            {
                return;
            }

            alarmMaterial.EnableKeyword("_EMISSION");
            alarmMaterial.SetColor("_EmissionColor", color);
        }
    }
}
