using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace TheLastRoom.EditorTools
{
    /// <summary>Batch entry point: builds the Windows player used for smoke checks.</summary>
    public static class BatchVerification
    {
        private const string BuildFolder = "Builds/Windows";
        private const string BuildPath = BuildFolder + "/TheLastRoom.exe";

        public static void BuildWindowsPlayer()
        {
            Phase1SceneBuilder.EnsureScene();
            Directory.CreateDirectory(BuildFolder);

            var options = new BuildPlayerOptions
            {
                scenes = new[] { Phase1SceneBuilder.ScenePath },
                locationPathName = BuildPath,
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None
            };

            BuildReport report = BuildPipeline.BuildPlayer(options);
            BuildSummary summary = report.summary;

            if (summary.result == BuildResult.Succeeded)
            {
                Debug.Log("BUILD_RESULT Succeeded bytes=" + summary.totalSize +
                          " seconds=" + summary.totalTime.TotalSeconds.ToString("F1"));
                EditorApplication.Exit(0);
                return;
            }

            Debug.LogError("BUILD_RESULT " + summary.result + " errors=" + summary.totalErrors);
            EditorApplication.Exit(1);
        }
    }
}
