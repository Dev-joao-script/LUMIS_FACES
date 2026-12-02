#if UNITY_EDITOR
namespace SfNL.Editor
{
    using System;
    using System.IO;
    using System.Collections.Generic;
    using UnityEditor;
    using UnityEditor.Build.Reporting;
    using UnityEngine;

    /// <summary>
    /// Pipeline de Compilação Multiplataforma Oficial (Mobile Android APK & PC Windows EXE).
    /// Permite acionamento via Menu do Unity Editor ou via linha de comando headless.
    /// </summary>
    public static class CrossPlatformBuildPipeline
    {
        public const string APP_NAME = "SangueDeFera_NomeDeLenda";
        public const string BUILDS_DIR = "Builds";

        private static string[] GetBuildScenes()
        {
            List<string> scenes = new List<string>();
            foreach (EditorBuildSettingsScene s in EditorBuildSettings.scenes)
            {
                if (s.enabled) scenes.Add(s.path);
            }
            if (scenes.Count == 0)
            {
                // Fallback: procura todas as cenas na pasta Assets
                string[] guids = AssetDatabase.FindAssets("t:Scene", new string[] { "Assets" });
                foreach (string guid in guids)
                {
                    scenes.Add(AssetDatabase.GUIDToAssetPath(guid));
                }
            }
            return scenes.ToArray();
        }

        [MenuItem("Sangue de Fera/Build/1. Gerar Windows 64-bit EXE", false, 10)]
        public static void BuildWindows64()
        {
            string outDir = Path.Combine(Directory.GetCurrentDirectory(), BUILDS_DIR, "Windows");
            Directory.CreateDirectory(outDir);
            string exePath = Path.Combine(outDir, string.Format("{0}.exe", APP_NAME));

            Debug.Log(string.Format("[BuildPipeline] Iniciando compilação do executável PC: {0}", exePath));

            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Standalone, ScriptingImplementation.IL2CPP);
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;

            BuildPlayerOptions opt = new BuildPlayerOptions();
            opt.scenes = GetBuildScenes();
            opt.locationPathName = exePath;
            opt.target = BuildTarget.StandaloneWindows64;
            opt.options = BuildOptions.None;

            BuildReport report = BuildPipeline.BuildPlayer(opt);
            PrintReport(report, "Windows 64-bit EXE");
        }

        [MenuItem("Sangue de Fera/Build/2. Gerar Android APK", false, 11)]
        public static void BuildAndroidAPK()
        {
            string outDir = Path.Combine(Directory.GetCurrentDirectory(), BUILDS_DIR, "Android");
            Directory.CreateDirectory(outDir);
            string apkPath = Path.Combine(outDir, string.Format("{0}.apk", APP_NAME));

            Debug.Log(string.Format("[BuildPipeline] Iniciando compilação do pacote Mobile APK: {0}", apkPath));

            EditorUserBuildSettings.buildAppBundle = false; // Gera .apk direto
            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64 | AndroidArchitecture.ARMv7;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;

            BuildPlayerOptions opt = new BuildPlayerOptions();
            opt.scenes = GetBuildScenes();
            opt.locationPathName = apkPath;
            opt.target = BuildTarget.Android;
            opt.options = BuildOptions.None;

            BuildReport report = BuildPipeline.BuildPlayer(opt);
            PrintReport(report, "Android APK");
        }

        [MenuItem("Sangue de Fera/Build/3. Gerar Ambos (Release Package)", false, 12)]
        public static void BuildAll()
        {
            BuildWindows64();
            BuildAndroidAPK();
        }

        // Métodos de linha de comando para automação CI/CD ou scripts
        public static void BuildWindowsCLI()
        {
            BuildWindows64();
        }

        public static void BuildAndroidCLI()
        {
            BuildAndroidAPK();
        }

        private static void PrintReport(BuildReport report, string platformName)
        {
            BuildSummary summary = report.summary;
            if (summary.result == BuildResult.Succeeded)
            {
                Debug.Log(string.Format("<color=green>[Build Sucesso]</color> {0} gerado com sucesso! Tamanho: {1} MB",
                    platformName, summary.totalSize / (1024 * 1024)));
            }
            else
            {
                Debug.LogError(string.Format("<color=red>[Build Falhou]</color> {0} falhou com {1} erros.",
                    platformName, summary.totalErrors));
            }
        }
    }
}
#endif
