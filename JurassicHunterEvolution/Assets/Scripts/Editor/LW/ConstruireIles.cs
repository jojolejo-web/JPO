// Outil d'éditeur de LW : construit les scènes des îles à partir de l'export Blender (Assets/Models/Ile).
// Menu : LW > Construire les îles. Rien de ce script ne tourne pendant le jeu (dossier Editor).
// Il peut être relancé sans risque : il remplace les scènes Ile_4_joueurs, Ile_5_joueurs et Ile_6_joueurs.
// Source : LW/Maquettes/scripts/export_unity.py (Blender) ; détails dans Assets/Models/Ile/LISEZ_MOI.md.
using System;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace LW
{
    public static class ConstruireIles
    {
        const string DOSSIER = "Assets/Models/Ile";
        const string MATERIAUX = "Assets/Materials/Ile";
        const string SCENES = "Assets/Scenes";

        [Serializable] class Repere { public string nom; public float[] position; public float[] rotation; public float echelle = 1f; }
        [Serializable] class Emplacement : Repere { public int numero; public bool depart; public bool pont; }
        [Serializable] class Decor : Repere { public string modele; public string zone; }
        [Serializable] class Fichiers { public string[] sol; public string[] autres; public string[] modeles_decor; }
        [Serializable] class DonneesIle
        {
            public string ile; public Emplacement[] emplacements; public Repere[] zones_des; public Repere[] cartes_motu;
            public Decor[] decor; public Fichiers fichiers;
        }

        [MenuItem("LW/Construire les îles")]
        public static void ToutConstruire()
        {
            var couleurs = new Dictionary<string, Color>();
            foreach (var j in new[] { 4, 5, 6 }) LireCouleurs(j, couleurs);
            var mats = CreerMateriaux(couleurs);
            RemapperMateriaux(mats);
            var scenes = new List<EditorBuildSettingsScene>();
            foreach (var j in new[] { 4, 5, 6 })
            {
                string chemin = ConstruireScene(j);
                if (chemin != null) scenes.Add(new EditorBuildSettingsScene(chemin, true));
            }
            EditorBuildSettings.scenes = scenes.ToArray();
            AssetDatabase.SaveAssets();
            Debug.Log("[LW] Îles construites : " + scenes.Count + " scènes.");
        }

        // ------------------------------------------------------------ couleurs et matériaux
        static void LireCouleurs(int j, Dictionary<string, Color> couleurs)
        {
            string json = Path.Combine(DOSSIER, j + "J", "ile_" + j + "J.json");
            if (!File.Exists(json)) return;
            string texte = File.ReadAllText(json);
            int debut = texte.IndexOf("\"couleurs\"", StringComparison.Ordinal);
            if (debut < 0) return;
            foreach (Match m in Regex.Matches(texte.Substring(debut), "\"([^\"]+)\"\\s*:\\s*\"(#[0-9A-Fa-f]{6})\""))
                if (ColorUtility.TryParseHtmlString(m.Groups[2].Value, out var c)) couleurs[m.Groups[1].Value] = c;
        }

        static Dictionary<string, Material> CreerMateriaux(Dictionary<string, Color> couleurs)
        {
            Directory.CreateDirectory(MATERIAUX);
            var shader = Shader.Find("Universal Render Pipeline/Simple Lit") ?? Shader.Find("Universal Render Pipeline/Lit");
            var mats = new Dictionary<string, Material>();
            foreach (var kv in couleurs)
            {
                string chemin = MATERIAUX + "/" + kv.Key + ".mat";
                var m = AssetDatabase.LoadAssetAtPath<Material>(chemin);
                if (m == null) { m = new Material(shader); AssetDatabase.CreateAsset(m, chemin); }
                m.shader = shader;
                m.SetColor("_BaseColor", kv.Value);
                if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.05f);
                m.enableInstancing = true;     // le décor revient des milliers de fois
                EditorUtility.SetDirty(m);
                mats[kv.Key] = m;
            }
            return mats;
        }

        // Les FBX gardent leurs propres matériaux à l'import : on les remplace par ceux de Assets/Materials/Ile (même nom).
        static void RemapperMateriaux(Dictionary<string, Material> mats)
        {
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { DOSSIER }))
            {
                string chemin = AssetDatabase.GUIDToAssetPath(guid);
                var imp = AssetImporter.GetAtPath(chemin) as ModelImporter;
                if (imp == null) continue;
                bool change = false;
                if (imp.materialImportMode != ModelImporterMaterialImportMode.ImportStandard) { imp.materialImportMode = ModelImporterMaterialImportMode.ImportStandard; change = true; }
                if (imp.importAnimation) { imp.importAnimation = false; change = true; }
                if (imp.animationType != ModelImporterAnimationType.None) { imp.animationType = ModelImporterAnimationType.None; change = true; }
                if (imp.importCameras || imp.importLights) { imp.importCameras = false; imp.importLights = false; change = true; }
                var existants = new HashSet<string>();
                foreach (var kv in imp.GetExternalObjectMap()) existants.Add(kv.Key.name);
                foreach (var r in AssetDatabase.LoadAllAssetsAtPath(chemin))
                {
                    if (!(r is Material src)) continue;
                    string nom = Regex.Replace(src.name, "\\.\\d{3}$", "");
                    if (mats.TryGetValue(nom, out var m) && !existants.Contains(src.name))
                    {
                        imp.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), src.name), m); change = true;
                    }
                }
                if (change) imp.SaveAndReimport();
            }
        }

        // ------------------------------------------------------------ scène
        static string ConstruireScene(int j)
        {
            string dossierIle = DOSSIER + "/" + j + "J";
            string json = Path.Combine(dossierIle, "ile_" + j + "J.json");
            if (!File.Exists(json)) { Debug.LogWarning("[LW] Pas de " + json); return null; }
            var d = JsonUtility.FromJson<DonneesIle>(File.ReadAllText(json));

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var racine = new GameObject("Ile_" + j + "J");

            // sol, chemin, pont, volcan, eau, motu : déjà à leur place, on les pose à l'origine
            var sol = Groupe(racine, "Sol");
            foreach (var f in d.fichiers.sol) Poser(dossierIle + "/" + f, sol, true);
            var reste = Groupe(racine, "Paysage");
            foreach (var f in d.fichiers.autres) Poser(dossierIle + "/" + f, reste, !f.StartsWith("Eau") && !f.StartsWith("Volcan"));

            // décor : un modèle par élément, placé d'après le JSON (LOD Group créé par Unity à l'import)
            var modeles = new Dictionary<string, GameObject>();
            foreach (var f in d.fichiers.modeles_decor)
            {
                string cheminModele = DOSSIER + "/Decor/" + Path.GetFileName(f);
                var go = AssetDatabase.LoadAssetAtPath<GameObject>(cheminModele);
                if (go != null)
                {
                    modeles[Path.GetFileNameWithoutExtension(f)] = go;
                    if (j == 4) Debug.Log("[LW] Modèle " + go.name + " : rotation " + go.transform.localRotation.eulerAngles + ", échelle " + go.transform.localScale
                                          + ", LOD Group " + (go.GetComponent<LODGroup>() != null));
                }
                else Debug.LogWarning("[LW] Modèle introuvable : " + cheminModele);
            }
            var decor = Groupe(racine, "Decor");
            var parZone = new Dictionary<string, Transform>();
            int n = 0;
            foreach (var e in d.decor)
            {
                if (!modeles.TryGetValue(e.modele, out var prefab)) continue;
                string cle = e.zone + "/" + e.modele;
                if (!parZone.TryGetValue(cle, out var parent))
                {
                    var z = parZone.ContainsKey(e.zone) ? parZone[e.zone] : (parZone[e.zone] = Groupe(decor, e.zone == "motu" ? "Motu" : "Ile").transform);
                    parent = parZone[cle] = Groupe(z, e.modele);
                }
                var o = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent);
                Placer(o.transform, e, prefab.transform);
                Statique(o);
                n++;
            }

            // emplacements de cases (le jeu y pose les cases) ; un bloc provisoire montre chaque case
            var emp = Groupe(racine, "Emplacements");
            var matCase = AssetDatabase.LoadAssetAtPath<Material>(MATERIAUX + "/Provisoire_case.mat") ?? CreerProvisoire("Provisoire_case", new Color(0.95f, 0.93f, 0.85f));
            var matDep = AssetDatabase.LoadAssetAtPath<Material>(MATERIAUX + "/Provisoire_depart.mat") ?? CreerProvisoire("Provisoire_depart", new Color(0.15f, 0.45f, 1f));
            foreach (var e in d.emplacements)
            {
                var o = new GameObject(e.nom); o.transform.SetParent(emp.transform, false); Placer(o.transform, e, null);
                var cube = GameObject.CreatePrimitive(PrimitiveType.Cube);
                cube.name = "Provisoire_case"; cube.transform.SetParent(o.transform, false);
                cube.transform.localScale = new Vector3(2.3f, 0.25f, 4f); cube.transform.localPosition = new Vector3(0, 0.125f, 0);
                cube.GetComponent<Renderer>().sharedMaterial = e.depart ? matDep : matCase;
                UnityEngine.Object.DestroyImmediate(cube.GetComponent<Collider>());
            }
            var des = Groupe(racine, "Zones_des");
            foreach (var e in d.zones_des) { var o = new GameObject(e.nom); o.transform.SetParent(des.transform, false); Placer(o.transform, e, null); }
            var cartes = Groupe(racine, "Cartes_motu");
            foreach (var e in d.cartes_motu) { var o = new GameObject(e.nom.Replace("Provisoire_", "").Replace("_v5", "")); o.transform.SetParent(cartes.transform, false); Placer(o.transform, e, null); }

            // lumière, ambiance, caméra d'ensemble
            var soleil = new GameObject("Soleil").AddComponent<Light>();
            soleil.type = LightType.Directional; soleil.color = new Color(1f, 0.96f, 0.88f); soleil.intensity = 1.3f;
            soleil.shadows = LightShadows.Soft; soleil.transform.rotation = Quaternion.Euler(50f, -35f, 0f);
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.62f, 0.78f, 0.95f);
            RenderSettings.ambientEquatorColor = new Color(0.55f, 0.62f, 0.55f);
            RenderSettings.ambientGroundColor = new Color(0.30f, 0.28f, 0.22f);
            var cam = new GameObject("Camera_ensemble").AddComponent<Camera>();
            cam.tag = "MainCamera"; cam.nearClipPlane = 0.5f; cam.farClipPlane = 3000f; cam.fieldOfView = 40f;
            cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.68f, 0.84f, 1f);
            float s = j / 4f;
            cam.transform.position = new Vector3(-360f, 300f, 470f) * s;     // vue du sud-est, comme les images de la maquette
            cam.transform.LookAt(Vector3.zero);
            cam.gameObject.AddComponent<AudioListener>();

            Directory.CreateDirectory(SCENES);
            string chemin = SCENES + "/Ile_" + j + "_joueurs.unity";
            EditorSceneManager.SaveScene(scene, chemin);
            Debug.Log("[LW] " + chemin + " : " + d.emplacements.Length + " emplacements, " + n + " éléments de décor, "
                      + d.zones_des.Length + " zones de dés.");
            Capturer(cam, "LW/Maquettes/captures/unity/Ile_" + j + "_joueurs.png");
            return chemin;
        }

        static GameObject Groupe(GameObject parent, string nom)
        {
            var g = new GameObject(nom); g.transform.SetParent(parent.transform, false); return g;
        }
        static Transform Groupe(Transform parent, string nom) => Groupe(parent.gameObject, nom).transform;

        static void Poser(string chemin, GameObject parent, bool statique)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(chemin);
            if (prefab == null) { Debug.LogWarning("[LW] Introuvable : " + chemin); return; }
            var o = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent.transform);
            if (statique) Statique(o);
        }

        // position et rotation du JSON (déjà en repère Unity) ; la rotation propre au modèle importé est gardée
        static void Placer(Transform t, Repere r, Transform modele)
        {
            t.position = new Vector3(r.position[0], r.position[1], r.position[2]);
            var q = new Quaternion(r.rotation[0], r.rotation[1], r.rotation[2], r.rotation[3]);
            t.rotation = modele != null ? q * modele.localRotation : q;
            if (modele != null) t.localScale = modele.localScale * r.echelle;
        }

        static void Statique(GameObject o)
        {
            foreach (var t in o.GetComponentsInChildren<Transform>(true))
                GameObjectUtility.SetStaticEditorFlags(t.gameObject, StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic);
        }

        static Material CreerProvisoire(string nom, Color c)
        {
            var m = new Material(Shader.Find("Universal Render Pipeline/Simple Lit") ?? Shader.Find("Universal Render Pipeline/Lit"));
            m.SetColor("_BaseColor", c); AssetDatabase.CreateAsset(m, MATERIAUX + "/" + nom + ".mat"); return m;
        }

        // image de contrôle (dossier LW, hors du projet Unity)
        static void Capturer(Camera cam, string relatif)
        {
            try
            {
                // le dossier LW est à côté du projet Unity (ou au-dessus) : on remonte jusqu'à le trouver
                var dossier = new DirectoryInfo(Path.Combine(Application.dataPath, ".."));
                while (dossier != null && !Directory.Exists(Path.Combine(dossier.FullName, "LW"))) dossier = dossier.Parent;
                if (dossier == null) { Debug.LogWarning("[LW] Dossier LW introuvable, pas de capture"); return; }
                string chemin = Path.GetFullPath(Path.Combine(dossier.FullName, relatif));
                Directory.CreateDirectory(Path.GetDirectoryName(chemin));
                var rt = new RenderTexture(1600, 900, 24); cam.targetTexture = rt;
                for (int i = 0; i < 3; i++) cam.Render();     // le 1er rendu en mode batch a de mauvaises couleurs
                RenderTexture.active = rt;
                var tex = new Texture2D(1600, 900, TextureFormat.RGB24, false); tex.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0); tex.Apply();
                File.WriteAllBytes(chemin, tex.EncodeToPNG());
                cam.targetTexture = null; RenderTexture.active = null;
                UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex);
                Debug.Log("[LW] Capture : " + chemin);
            }
            catch (Exception ex) { Debug.LogWarning("[LW] Capture impossible : " + ex.Message); }
        }
    }
}
