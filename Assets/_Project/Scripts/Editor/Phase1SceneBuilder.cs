using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using TheLastRoom.World;

namespace TheLastRoom.EditorTools
{
    /// <summary>
    /// Creates the single playable scene. The room itself is built at runtime,
    /// so the scene only carries the GameManager root.
    /// </summary>
    public static class Phase1SceneBuilder
    {
        public const string ScenesFolder = "Assets/_Project/Scenes";
        public const string ScenePath = ScenesFolder + "/Gameplay.unity";

        [MenuItem("THE LAST ROOM/Setup/Build Playable Scene")]
        public static void BuildScene()
        {
            Directory.CreateDirectory(ScenesFolder);

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var root = new GameObject(GameManager.RootName);
            root.AddComponent<GameManager>();

            EditorSceneManager.SaveScene(scene, ScenePath);

            AddToBuildSettings();
            EnsureAlwaysIncludedShaders();
            ApplyPlayerSettings();

            Debug.Log("THE LAST ROOM: playable scene written to " + ScenePath);

            if (!Application.isBatchMode)
            {
                EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            }
        }

        public static void EnsureScene()
        {
            if (!File.Exists(ScenePath))
            {
                BuildScene();
            }
        }

        public static void AddToBuildSettings()
        {
            var scenes = new List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);

            foreach (var entry in scenes)
            {
                if (entry.path == ScenePath)
                {
                    entry.enabled = true;
                    EditorBuildSettings.scenes = scenes.ToArray();
                    return;
                }
            }

            scenes.Add(new EditorBuildSettingsScene(ScenePath, true));
            EditorBuildSettings.scenes = scenes.ToArray();
        }

        public static void EnsureAlwaysIncludedShaders()
        {
            var graphicsSetting = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset");
            if (graphicsSetting == null || graphicsSetting.Length == 0)
            {
                Debug.LogWarning("THE LAST ROOM: GraphicsSettings.asset could not be opened.");
                return;
            }

            var serialized = new SerializedObject(graphicsSetting[0]);
            var shaders = serialized.FindProperty("m_AlwaysIncludedShaders");
            if (shaders == null)
            {
                Debug.LogWarning("THE LAST ROOM: m_AlwaysIncludedShaders not found.");
                return;
            }

            string[] required = { "Standard", "UI/Default", "Sprites/Default" };

            foreach (string shaderName in required)
            {
                var shader = Shader.Find(shaderName);
                if (shader == null)
                {
                    Debug.LogWarning("THE LAST ROOM: shader not found: " + shaderName);
                    continue;
                }

                bool present = false;
                for (int i = 0; i < shaders.arraySize; i++)
                {
                    if (shaders.GetArrayElementAtIndex(i).objectReferenceValue == shader)
                    {
                        present = true;
                        break;
                    }
                }

                if (present)
                {
                    continue;
                }

                shaders.InsertArrayElementAtIndex(shaders.arraySize);
                shaders.GetArrayElementAtIndex(shaders.arraySize - 1).objectReferenceValue = shader;
            }

            serialized.ApplyModifiedProperties();
            AssetDatabase.SaveAssets();
        }

        public static void ApplyPlayerSettings()
        {
            PlayerSettings.companyName = "Academic Project";
            PlayerSettings.productName = "THE LAST ROOM";
            PlayerSettings.defaultScreenWidth = 1600;
            PlayerSettings.defaultScreenHeight = 900;
            PlayerSettings.defaultIsNativeResolution = false;
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            PlayerSettings.resizableWindow = true;
            PlayerSettings.runInBackground = true;
        }
    }

    [InitializeOnLoad]
    public static class Phase1SceneBootstrap
    {
        static Phase1SceneBootstrap()
        {
            if (Application.isBatchMode)
            {
                return;
            }

            EditorApplication.delayCall += () =>
            {
                if (!File.Exists(Phase1SceneBuilder.ScenePath))
                {
                    Phase1SceneBuilder.BuildScene();
                }
            };
        }
    }
}
