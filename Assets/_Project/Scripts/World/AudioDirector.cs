using UnityEngine;

namespace TheLastRoom.World
{
    /// <summary>Synthesised clips keep the project asset-free and license-safe.</summary>
    public sealed class AudioDirector : MonoBehaviour
    {
        private const int SampleRate = 44100;

        private AudioSource ambient;
        private AudioSource sfx;
        private AudioSource alarm;

        private AudioClip hum;
        private AudioClip keyBeep;
        private AudioClip errorBuzz;
        private AudioClip unlockChime;
        private AudioClip winSting;
        private AudioClip paperRustle;
        private AudioClip doorCreak;
        private AudioClip alarmLoop;

        private void Awake()
        {
            ambient = CreateSource("Ambient", true);
            sfx = CreateSource("SFX", false);
            alarm = CreateSource("Alarm", true);

            hum = BuildHum();
            keyBeep = BuildTone("Keypad beep", 0.06f, 900f, 900f, 0.22f, false);
            errorBuzz = BuildTone("Keypad error", 0.32f, 220f, 140f, 0.2f, true);
            unlockChime = BuildTone("Door unlock", 0.36f, 620f, 1040f, 0.2f, false);
            winSting = BuildWinSting();
            paperRustle = BuildNoise("Paper", 0.18f, 0.09f);
            doorCreak = BuildCreak();
            alarmLoop = BuildAlarm();
        }

        private void Start()
        {
            ambient.clip = hum;
            ambient.volume = 0.16f;
            ambient.loop = true;
            ambient.Play();
        }

        public void PlayKey()
        {
            sfx.PlayOneShot(keyBeep, 0.7f);
        }

        public void PlayError()
        {
            sfx.PlayOneShot(errorBuzz, 0.75f);
        }

        public void PlayUnlock()
        {
            sfx.PlayOneShot(unlockChime, 0.8f);
            sfx.PlayOneShot(doorCreak, 0.55f);
        }

        public void PlayPaper()
        {
            sfx.PlayOneShot(paperRustle, 0.7f);
        }

        public void PlayWin()
        {
            sfx.PlayOneShot(winSting, 0.8f);
        }

        public void SetAlarm(bool active)
        {
            if (active)
            {
                if (!alarm.isPlaying)
                {
                    alarm.clip = alarmLoop;
                    alarm.loop = true;
                    alarm.volume = 0.28f;
                    alarm.Play();
                }
            }
            else
            {
                alarm.Stop();
            }
        }

        private AudioSource CreateSource(string sourceName, bool looping)
        {
            var go = new GameObject(sourceName);
            go.transform.SetParent(transform, false);
            var source = go.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.loop = looping;
            source.spatialBlend = 0f;
            return source;
        }

        private static AudioClip BuildTone(string name, float duration, float startHz, float endHz,
            float amplitude, bool square)
        {
            int count = Mathf.Max(16, Mathf.RoundToInt(duration * SampleRate));
            var data = new float[count];
            double phase = 0.0;

            for (int i = 0; i < count; i++)
            {
                float t = (float)i / count;
                float hz = Mathf.Lerp(startHz, endHz, t);
                phase += 2.0 * System.Math.PI * hz / SampleRate;

                float wave = Mathf.Sin((float)phase);
                if (square)
                {
                    wave = Mathf.Sign(wave);
                }

                float attack = Mathf.Clamp01(i / (0.004f * SampleRate));
                float release = Mathf.Clamp01((count - i) / (0.05f * SampleRate));
                data[i] = wave * amplitude * attack * release;
            }

            var clip = AudioClip.Create(name, count, 1, SampleRate, false);
            clip.SetData(data, 0);
            return clip;
        }

        private static AudioClip BuildHum()
        {
            int count = SampleRate * 6;
            var data = new float[count];

            for (int i = 0; i < count; i++)
            {
                double t = (double)i / SampleRate;
                double sample = 0.05 * System.Math.Sin(2 * System.Math.PI * 55 * t)
                                + 0.022 * System.Math.Sin(2 * System.Math.PI * 110 * t)
                                + 0.012 * System.Math.Sin(2 * System.Math.PI * 165 * t + 0.7)
                                + 0.006 * System.Math.Sin(2 * System.Math.PI * 330 * t);
                double tremolo = 0.85 + 0.15 * System.Math.Sin(2 * System.Math.PI * 0.25 * t);
                data[i] = (float)(sample * tremolo);
            }

            var clip = AudioClip.Create("Room hum", count, 1, SampleRate, false);
            clip.SetData(data, 0);
            return clip;
        }

        private static AudioClip BuildNoise(string name, float duration, float amplitude)
        {
            int count = Mathf.Max(16, Mathf.RoundToInt(duration * SampleRate));
            var data = new float[count];
            var random = new System.Random(4712);
            float smooth = 0f;

            for (int i = 0; i < count; i++)
            {
                float white = (float)(random.NextDouble() * 2.0 - 1.0);
                smooth = Mathf.Lerp(smooth, white, 0.35f);
                float envelope = Mathf.Sin(Mathf.PI * i / count);
                data[i] = smooth * amplitude * envelope;
            }

            var clip = AudioClip.Create(name, count, 1, SampleRate, false);
            clip.SetData(data, 0);
            return clip;
        }

        private static AudioClip BuildCreak()
        {
            int count = Mathf.RoundToInt(0.9f * SampleRate);
            var data = new float[count];
            var random = new System.Random(99);
            double phase = 0.0;

            for (int i = 0; i < count; i++)
            {
                float t = (float)i / count;
                float hz = Mathf.Lerp(95f, 55f, t);
                phase += 2.0 * System.Math.PI * hz / SampleRate;
                float squeak = Mathf.Sin((float)phase) * 0.35f;
                float grit = (float)(random.NextDouble() * 2.0 - 1.0) * 0.12f;
                float envelope = Mathf.Sin(Mathf.PI * t);
                data[i] = (squeak + grit) * envelope * 0.4f;
            }

            var clip = AudioClip.Create("Door creak", count, 1, SampleRate, false);
            clip.SetData(data, 0);
            return clip;
        }

        private static AudioClip BuildWinSting()
        {
            int count = Mathf.RoundToInt(1.1f * SampleRate);
            var data = new float[count];
            float[] notes = { 523.25f, 659.25f, 783.99f, 1046.5f };

            for (int i = 0; i < count; i++)
            {
                float t = (float)i / SampleRate;
                float envelope = Mathf.Exp(-2.1f * t);
                float sample = 0f;

                for (int n = 0; n < notes.Length; n++)
                {
                    float delay = n * 0.09f;
                    if (t < delay)
                    {
                        continue;
                    }

                    sample += Mathf.Sin(2f * Mathf.PI * notes[n] * (t - delay)) * 0.09f;
                }

                data[i] = sample * envelope;
            }

            var clip = AudioClip.Create("Win sting", count, 1, SampleRate, false);
            clip.SetData(data, 0);
            return clip;
        }

        private static AudioClip BuildAlarm()
        {
            int count = Mathf.RoundToInt(1.6f * SampleRate);
            var data = new float[count];
            double phase = 0.0;

            for (int i = 0; i < count; i++)
            {
                float t = (float)i / SampleRate;
                bool high = (t % 0.8f) < 0.4f;
                float hz = high ? 620f : 430f;
                phase += 2.0 * System.Math.PI * hz / SampleRate;

                float gate = (t % 0.8f) < 0.36f || ((t % 0.8f) > 0.4f && (t % 0.8f) < 0.76f) ? 1f : 0f;
                data[i] = Mathf.Sign(Mathf.Sin((float)phase)) * 0.12f * gate;
            }

            var clip = AudioClip.Create("Alarm", count, 1, SampleRate, false);
            clip.SetData(data, 0);
            return clip;
        }
    }
}
