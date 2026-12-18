// Outil d'éditeur de LW : fabrique une version Web de test d'une île, pour mesurer les images par seconde dans un navigateur.
// Menu : LW > Version Web de test (île à 6 joueurs, la plus lourde). La version est écrite HORS du projet (dossier donné
// par -sortieWeb en ligne de commande, sinon Builds_test à côté du projet), sans compression pour être servie simplement.
// Les réglages du projet sont remis comme avant après la compilation.
using System;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace LW
{
    public static class TestWeb
    {
        [MenuItem("LW/Version Web de test")]
        public static void Fabriquer()
        {
            string sortie = null;
            var args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++) if (args[i] == "-sortieWeb") sortie = args[i + 1];
            if (string.IsNullOrEmpty(sortie)) sortie = System.IO.Path.GetFullPath(System.IO.Path.Combine(Application.dataPath, "..", "..", "Builds_test", "Web_6J"));

            var compression = PlayerSettings.WebGL.compressionFormat;
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Disabled;
            try
            {
                var options = new BuildPlayerOptions
                {
                    scenes = new[] { "Assets/Scenes/Ile_6_joueurs.unity" },
                    locationPathName = sortie,
                    target = BuildTarget.WebGL,
                    options = BuildOptions.None,
                };
                var rapport = BuildPipeline.BuildPlayer(options);
                var s = rapport.summary;
                Debug.Log("[LW] Version Web : " + s.result + ", " + (s.totalSize / 1048576f).ToString("F1") + " Mo, " + s.totalTime + " -> " + sortie);
                if (s.result != BuildResult.Succeeded && Application.isBatchMode) EditorApplication.Exit(1);
            }
            finally
            {
                PlayerSettings.WebGL.compressionFormat = compression;
                AssetDatabase.SaveAssetIfDirty(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]);   // remet la compression dans le fichier
                AssetDatabase.SaveAssets();
            }
        }
    }
}
