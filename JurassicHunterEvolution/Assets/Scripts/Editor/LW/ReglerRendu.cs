// Outil d'éditeur de LW : règle la qualité du rendu pour que l'île ressemble à la maquette Blender.
// Menu : LW > Régler le rendu (aussi appelé par LW > Construire les îles). Rien ne tourne pendant le jeu.
// - la plateforme Web utilise le niveau de qualité « PC » (au lieu de « Mobile ») ;
// - ce niveau : résolution 100 %, anticrénelage 4x, ombres jusqu'à 700 m, arbres détaillés plus loin ;
// - rendu Forward, SSAO coupé (ombrage des creux déjà dans les couleurs des sommets) ;
// - Ambiance(...) : ciel, brume, soleil et post-traitement d'une scène d'île.
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LW
{
    public static class ReglerRendu
    {
        const string NIVEAU = "PC";
        const string MATERIAUX = "Assets/Materials/Ile";

        [MenuItem("LW/Régler le rendu")]
        public static void Regler()
        {
            int niveau = System.Array.IndexOf(QualitySettings.names, NIVEAU);
            if (niveau < 0) { Debug.LogWarning("[LW] Niveau de qualité « " + NIVEAU + " » introuvable"); return; }

            // 1. niveau de qualité utilisé par le Web, et détail des arbres (LOD) de ce niveau
            var qs = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset")[0]);
            var parPlateforme = qs.FindProperty("m_PerPlatformDefaultQuality");
            for (int i = 0; i < parPlateforme.arraySize; i++)
            {
                var paire = parPlateforme.GetArrayElementAtIndex(i);
                if (paire.FindPropertyRelative("first").stringValue == "WebGL") paire.FindPropertyRelative("second").intValue = niveau;
            }
            var niveaux = qs.FindProperty("m_QualitySettings");
            var nv = niveaux.GetArrayElementAtIndex(niveau);
            nv.FindPropertyRelative("lodBias").floatValue = 3f;          // les arbres gardent leur pleine forme plus loin
            nv.FindPropertyRelative("shadowDistance").floatValue = 700f;
            qs.ApplyModifiedPropertiesWithoutUndo();
            QualitySettings.SetQualityLevel(niveau, true);

            // 2. réglages URP de ce niveau
            var urp = QualitySettings.GetRenderPipelineAssetAt(niveau) as UniversalRenderPipelineAsset;
            if (urp == null) { Debug.LogWarning("[LW] Pas d'URP pour le niveau " + NIVEAU); return; }
            var so = new SerializedObject(urp);
            so.FindProperty("m_RenderScale").floatValue = 1f;
            so.FindProperty("m_MSAA").intValue = 4;
            so.FindProperty("m_ShadowDistance").floatValue = 700f;       // l'île fait 450 à 650 m de large
            so.FindProperty("m_ShadowCascadeCount").intValue = 2;
            so.FindProperty("m_Cascade2Split").floatValue = 0.2f;
            so.FindProperty("m_SoftShadowsSupported").boolValue = true;
            so.FindProperty("m_MainLightShadowmapResolution").intValue = 2048;
            so.FindProperty("m_RequireDepthTexture").boolValue = false;   // rien n'en a besoin : évite une passe en plus
            so.FindProperty("m_RequireOpaqueTexture").boolValue = false;
            so.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(urp);

            // 3. renderer : rendu « Forward » simple (le Forward+ n'existe pas en WebGL) et SSAO coupé :
            //    l'ombrage des creux est maintenant calculé une fois pour toutes dans Blender (couleurs des sommets).
            var liste = so.FindProperty("m_RendererDataList");
            var renderer = liste.arraySize > 0 ? liste.GetArrayElementAtIndex(0).objectReferenceValue as ScriptableRendererData : null;
            if (renderer != null)
            {
                var sr = new SerializedObject(renderer);
                var mode = sr.FindProperty("m_RenderingMode");
                if (mode != null) mode.intValue = 0;
                sr.ApplyModifiedPropertiesWithoutUndo();
                foreach (var f in renderer.rendererFeatures)
                    if (f is ScreenSpaceAmbientOcclusion) { f.SetActive(false); EditorUtility.SetDirty(f); }
                EditorUtility.SetDirty(renderer);
            }

            AssetDatabase.SaveAssets();
            Debug.Log("[LW] Rendu réglé : Web -> niveau " + NIVEAU + ", Forward, MSAA 4x, ombres 700 m, SSAO coupé (ombrage dans les sommets)");
        }

        // ------------------------------------------------------------ ambiance d'une scène d'île (appelée par ConstruireIles)
        public static void Ambiance(Camera cam, Light soleil, float s)
        {
            soleil.transform.rotation = Quaternion.Euler(42f, -40f, 0f);
            soleil.intensity = 1.5f; soleil.shadowStrength = 0.8f; soleil.shadows = LightShadows.Soft;

            // ciel en dégradé
            string cheminCiel = MATERIAUX + "/Ciel.mat";
            var ciel = AssetDatabase.LoadAssetAtPath<Material>(cheminCiel);
            if (ciel == null) { ciel = new Material(Shader.Find("Skybox/Procedural")); AssetDatabase.CreateAsset(ciel, cheminCiel); }
            ciel.SetFloat("_SunSize", 0.03f);
            ciel.SetFloat("_AtmosphereThickness", 0.75f);
            ciel.SetColor("_SkyTint", new Color(0.45f, 0.68f, 1f));
            ciel.SetColor("_GroundColor", new Color(0.0f, 0.35f, 0.6f));
            ciel.SetFloat("_Exposure", 1.25f);
            EditorUtility.SetDirty(ciel);
            RenderSettings.skybox = ciel;
            RenderSettings.sun = soleil;
            cam.clearFlags = CameraClearFlags.Skybox;

            // lumière d'ambiance un peu plus claire, brume légère au loin
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.70f, 0.82f, 0.98f);
            RenderSettings.ambientEquatorColor = new Color(0.58f, 0.66f, 0.58f);
            RenderSettings.ambientGroundColor = new Color(0.32f, 0.30f, 0.24f);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.72f, 0.85f, 0.98f);
            RenderSettings.fogStartDistance = 900f * s;
            RenderSettings.fogEndDistance = 3000f * s;

            // post-traitement : couleurs un peu plus vives et contrastées
            var donnees = cam.GetUniversalAdditionalCameraData();
            donnees.renderPostProcessing = true;
            donnees.renderShadows = true;
            cam.allowMSAA = true;
            var vol = new GameObject("Ambiance").AddComponent<Volume>();
            vol.isGlobal = true;
            vol.sharedProfile = Profil();
        }

        static VolumeProfile Profil()
        {
            string chemin = MATERIAUX + "/Ambiance_ile.asset";
            var p = AssetDatabase.LoadAssetAtPath<VolumeProfile>(chemin);
            if (p == null) { p = ScriptableObject.CreateInstance<VolumeProfile>(); AssetDatabase.CreateAsset(p, chemin); }
            if (!p.TryGet<ColorAdjustments>(out var ca)) { ca = p.Add<ColorAdjustments>(true); AssetDatabase.AddObjectToAsset(ca, p); }
            ca.postExposure.Override(0.1f);
            ca.contrast.Override(12f);
            ca.saturation.Override(15f);
            if (!p.TryGet<Vignette>(out var vi)) { vi = p.Add<Vignette>(true); AssetDatabase.AddObjectToAsset(vi, p); }
            vi.intensity.Override(0.15f);
            vi.smoothness.Override(0.5f);
            EditorUtility.SetDirty(p);
            AssetDatabase.SaveAssets();
            return p;
        }
    }
}
