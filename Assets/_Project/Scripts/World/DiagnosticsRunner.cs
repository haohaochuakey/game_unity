using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace TheLastRoom.World
{
    /// <summary>
    /// Batch-mode helpers: drive the room through its states for screenshots,
    /// or measure frame pacing. Both paths quit the player when finished.
    /// </summary>
    public sealed class DiagnosticsRunner : MonoBehaviour
    {
        private const int CaptureWidth = 1600;
        private const int CaptureHeight = 900;

        private GameManager game;
        private string captureDirectory;
        private bool benchmark;
        private bool started;

        private int frames;
        private float measuredSeconds;
        private float worstDelta;

        public void Begin(GameManager manager, string directory, bool runBenchmark)
        {
            if (started)
            {
                return;
            }

            started = true;
            game = manager;
            captureDirectory = directory;
            benchmark = runBenchmark;

            if (!string.IsNullOrEmpty(captureDirectory))
            {
                Directory.CreateDirectory(captureDirectory);
                StartCoroutine(CaptureSequence());
            }
            else if (benchmark)
            {
                StartCoroutine(BenchmarkSequence());
            }
        }

        private IEnumerator CaptureSequence()
        {
            yield return new WaitForSecondsRealtime(0.6f);
            Capture("01-room.png");

            game.PulseArms();
            yield return new WaitForSecondsRealtime(0.25f);
            Capture("07-arms.png");
            yield return new WaitForSecondsRealtime(0.4f);

            game.CycleHint();
            yield return new WaitForSecondsRealtime(0.25f);
            Capture("08-hint.png");
            game.CycleHint();
            game.CycleHint();
            game.CycleHint();
            yield return new WaitForSecondsRealtime(0.15f);

            Debug.Log("FOCUS keypad_offcentre=" +
                      game.ProbeFocus(new Vector3(3.18f, 0.02f, 2f), 0f, 0f));
            yield return new WaitForSecondsRealtime(0.2f);
            Capture("09-focus-keypad.png");

            Debug.Log("FOCUS keypad_centred=" +
                      game.ProbeFocus(new Vector3(3.18f, 0.02f, 2f), 0f, 4f));
            Debug.Log("FOCUS memo=" +
                      game.ProbeFocus(new Vector3(-3.98f, 0.02f, 1f), 180f, 34f));
            Debug.Log("FOCUS empty=" +
                      game.ProbeFocus(new Vector3(3.18f, 0.02f, 2f), 180f, 0f));

            game.ProbeFocus(new Vector3(0f, 0.02f, -2.35f), 10f, 0f);
            yield return new WaitForSecondsRealtime(0.15f);

            game.OpenNote();
            yield return new WaitForSecondsRealtime(0.5f);
            Capture("02-note.png");

            game.CloseNote();
            yield return new WaitForSecondsRealtime(0.25f);

            game.OpenKeypad();
            game.PressDigit(1);
            game.PressDigit(7);
            yield return new WaitForSecondsRealtime(0.4f);
            Capture("03-keypad.png");

            game.ClearEntry();
            game.ClearEntry();
            game.PressDigit(4);
            game.PressDigit(7);
            game.PressDigit(1);
            game.PressDigit(2);
            game.SubmitCode();
            yield return new WaitForSecondsRealtime(1.5f);
            Capture("04-door.png");

            game.HandleExitReached();
            yield return new WaitForSecondsRealtime(0.5f);
            Capture("05-win.png");

            game.RestartGame();
            yield return new WaitForSecondsRealtime(0.9f);

            var fresh = FindFirstObjectByType<GameManager>();
            if (fresh == null)
            {
                Debug.LogError("CAPTURE_FAIL restart produced no GameManager");
                Application.Quit(1);
                yield break;
            }

            game = fresh;
            fresh.OpenKeypad();
            yield return new WaitForSecondsRealtime(0.2f);

            for (int attempt = 0; attempt < 3; attempt++)
            {
                fresh.PressDigit(0);
                fresh.PressDigit(0);
                fresh.PressDigit(0);
                fresh.PressDigit(0);
                fresh.SubmitCode();
                yield return new WaitForSecondsRealtime(0.4f);
            }

            yield return new WaitForSecondsRealtime(3.2f);
            Capture("06-lockdown.png");

            Debug.Log("CAPTURE_DONE");
            yield return new WaitForSecondsRealtime(0.2f);
            Application.Quit();
        }

        private void Capture(string fileName)
        {
            var camera = game.PlayerCamera;
            if (camera == null)
            {
                Debug.LogError("CAPTURE_FAIL no player camera for " + fileName);
                return;
            }

            var target = new RenderTexture(CaptureWidth, CaptureHeight, 24, RenderTextureFormat.ARGB32);
            var texture = new Texture2D(CaptureWidth, CaptureHeight, TextureFormat.RGB24, false);
            RenderTexture previous = RenderTexture.active;
            RenderTexture previousTarget = camera.targetTexture;

            try
            {
                camera.targetTexture = target;
                camera.Render();
                RenderTexture.active = target;
                texture.ReadPixels(new Rect(0f, 0f, CaptureWidth, CaptureHeight), 0, 0);
                texture.Apply();
                File.WriteAllBytes(Path.Combine(captureDirectory, fileName), texture.EncodeToPNG());
                Debug.Log("CAPTURE_OK " + fileName);
            }
            catch (Exception error)
            {
                Debug.LogError("CAPTURE_FAIL " + fileName + ": " + error.Message);
            }
            finally
            {
                RenderTexture.active = previous;
                camera.targetTexture = previousTarget;
                Destroy(target);
                Destroy(texture);
            }
        }

        private IEnumerator BenchmarkSequence()
        {
            yield return new WaitForSecondsRealtime(2f);
            frames = 0;
            measuredSeconds = 0f;
            worstDelta = 0f;

            while (measuredSeconds < 10f)
            {
                float delta = Time.unscaledDeltaTime;
                frames++;
                measuredSeconds += delta;

                if (delta > worstDelta)
                {
                    worstDelta = delta;
                }

                yield return null;
            }

            float average = frames / Mathf.Max(0.0001f, measuredSeconds);
            float minimum = 1f / Mathf.Max(0.0001f, worstDelta);
            Debug.Log("BENCHMARK_OK frames=" + frames +
                      " seconds=" + measuredSeconds.ToString("F1") +
                      " avgFps=" + average.ToString("F1") +
                      " minFps=" + minimum.ToString("F1"));
            Application.Quit();
        }
    }
}
