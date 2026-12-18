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
            ReglerRendu.Regler();
            var couleurs = new Dictionary<string, Color>();
            foreach (var j in new[] { 4, 5, 6 }) LireCouleurs(j, couleurs);
            var mats = CreerMateriaux(couleurs);
            RemapperMateriaux(mats);
            var scenes = new List<EditorBuildSettingsScene>();
            foreach (var j in new[] { 4, 5, 6 })
            {
                string chemin = ConstruireScene(j, mats);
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

        // Matériaux de l'île : les couleurs sont dans les sommets (export Blender), donc un seul matériau « Ile_Couleurs »
        // pour le sol et tout le décor ; la lave et chaque sorte d'eau ont le leur. Les anciens matériaux par couleur sont retirés.
        static readonly string[] EAUX = { "Ile3_Mer_profonde", "Ile3_Lagon", "Ile3_Lagon_clair", "Ile3_Ecume", "Ile_Riviere", "Ile_Cascade" };

        static Dictionary<string, Material> CreerMateriaux(Dictionary<string, Color> couleurs)
        {
            Directory.CreateDirectory(MATERIAUX);
            var ile = Shader.Find("LW/Ile");
            var eau = Shader.Find("LW/Eau");
            if (ile == null || eau == null) throw new Exception("[LW] Shaders LW/Ile ou LW/Eau introuvables");
            var mats = new Dictionary<string, Material>();

            Material Mat(string nom, Shader s)
            {
                string chemin = MATERIAUX + "/" + nom + ".mat";
                var m = AssetDatabase.LoadAssetAtPath<Material>(chemin);
                if (m == null) { m = new Material(s); AssetDatabase.CreateAsset(m, chemin); }
                m.shader = s; m.enableInstancing = true;
                mats[nom] = m; EditorUtility.SetDirty(m); return m;
            }
            Color C(string nom, Color defaut) => couleurs.TryGetValue(nom, out var c) ? c : defaut;

            var coul = Mat("Ile_Couleurs", ile);
            coul.SetColor("_BaseColor", Color.white); coul.SetFloat("_VentForce", 0.35f); coul.SetFloat("_Emission", 0f);
            var lave = Mat("Ile_Lave", ile);
            lave.SetColor("_BaseColor", Color.white); lave.SetFloat("_VentForce", 0f);
            lave.SetFloat("_Emission", 1.6f); lave.SetFloat("_Pulsation", 0.35f);

            foreach (var nom in EAUX)
            {
                var m = Mat(nom, eau);
                var c = C(nom, new Color(0f, 0.6f, 0.8f));
                m.SetColor("_BaseColor", c);
                m.SetColor("_CouleurCreux", Color.Lerp(c, new Color(0f, 0.2f, 0.45f), 0.3f));
                m.SetFloat("_Echelle", nom == "Ile3_Mer_profonde" ? 40f : nom.StartsWith("Ile3_Lagon") ? 11f : 5f);
                m.SetFloat("_Vitesse", nom == "Ile3_Mer_profonde" ? 0.5f : 0.7f);
                m.SetFloat("_Reflets", nom == "Ile3_Ecume" ? 0f : 1.1f);
                m.SetFloat("_Courant", nom == "Ile_Riviere" ? 0.9f : nom == "Ile_Cascade" ? 2.2f : 0f);
                m.SetFloat("_SensCourant", nom == "Ile_Cascade" ? 1f : 0f);
                m.SetFloat("_Mousse", nom == "Ile3_Ecume" ? 0.85f : nom == "Ile_Cascade" ? 0.35f : 0f);
            }

            // anciens matériaux « une couleur = un matériau » (avant le 18/12) : plus utilisés
            foreach (var guid in AssetDatabase.FindAssets("t:Material", new[] { MATERIAUX }))
            {
                string chemin = AssetDatabase.GUIDToAssetPath(guid);
                string nom = Path.GetFileNameWithoutExtension(chemin);
                if (Path.GetDirectoryName(chemin).Replace('\\', '/') != MATERIAUX) continue;
                if (!mats.ContainsKey(nom) && nom.StartsWith("Ile")) AssetDatabase.DeleteAsset(chemin);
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
        static string ConstruireScene(int j, Dictionary<string, Material> mats)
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

            // la fumée du volcan ne projette pas d'ombre (sinon une grande tache sombre sur la mer)
            foreach (var r in reste.GetComponentsInChildren<Renderer>())
                if (r.name.StartsWith("Fumee")) r.shadowCastingMode = ShadowCastingMode.Off;

            // décor : dessiné par lots (GPU instancing) par le composant DecorInstancie, pas un objet par arbre
            var decor = Groupe(racine, "Decor").AddComponent<DecorInstancie>();
            int n = RemplirDecor(decor, d, mats);
            int ombres = 0; foreach (var m in decor.modeles) if (m.ombre) ombres++;
            Debug.Log("[LW] Décor " + j + "J : " + n + " éléments en " + decor.lots.Length + " lots (" + ombres + " modèles sur " + decor.modeles.Length + " projettent une ombre)");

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
            ReglerRendu.Ambiance(cam, soleil, s);     // ciel, brume, soleil, post-traitement

            Directory.CreateDirectory(SCENES);
            string chemin = SCENES + "/Ile_" + j + "_joueurs.unity";
            EditorSceneManager.SaveScene(scene, chemin);
            Debug.Log("[LW] " + chemin + " : " + d.emplacements.Length + " emplacements, " + n + " éléments de décor, "
                      + d.zones_des.Length + " zones de dés.");
            Capturer(cam, "LW/Maquettes/captures/unity/Ile_" + j + "_joueurs.png");
            // vue de près, à hauteur de Jeep, derrière la case 7 en regardant vers la case 11 (vérifie ombres, détail, vent)
            if (d.emplacements.Length > 11)
            {
                Vector3 P(Repere r) => new Vector3(r.position[0], r.position[1], r.position[2]);
                Vector3 a = P(d.emplacements[6]), b = P(d.emplacements[10]);
                var arriere = (a - b); arriere.y = 0; arriere.Normalize();
                var t0 = cam.transform.position; var r0 = cam.transform.rotation;
                cam.transform.position = a + arriere * 14f + Vector3.up * 8f;
                cam.transform.LookAt(b + Vector3.up * 1.5f);
                Capturer(cam, "LW/Maquettes/captures/unity/Ile_" + j + "_joueurs_proche.png");
                cam.transform.SetPositionAndRotation(t0, r0);
            }
            return chemin;
        }

        // ------------------------------------------------------------ décor par lots
        const float TAILLE_LOT = 100f;   // m : un lot par morceau d'île et par modèle
        static readonly HashSet<string> SANS_OMBRE = new HashSet<string> { "Fleurs_jaunes", "Fleurs_rouges", "Touffe", "Fougere" };

        static int RemplirDecor(DecorInstancie decor, DonneesIle d, Dictionary<string, Material> mats)
        {
            var modeles = new List<DecorInstancie.Modele>();
            var index = new Dictionary<string, int>();
            var racines = new Dictionary<string, Transform>();
            var enfants = new Dictionary<string, Matrix4x4>();
            foreach (var f in d.fichiers.modeles_decor)
            {
                string nom = Path.GetFileNameWithoutExtension(f);
                var go = AssetDatabase.LoadAssetAtPath<GameObject>(DOSSIER + "/Decor/" + Path.GetFileName(f));
                if (go == null) { Debug.LogWarning("[LW] Modèle introuvable : " + f); continue; }
                var m = new DecorInstancie.Modele { nom = nom, materiau = mats["Ile_Couleurs"], ombre = !SANS_OMBRE.Contains(nom) };
                Matrix4x4 rel = Matrix4x4.identity;
                for (int k = 0; k < 3; k++)
                {
                    var t = go.transform.Find(nom + "_LOD" + k);
                    var mf = t != null ? t.GetComponent<MeshFilter>() : null;
                    m.lods[k] = mf != null ? mf.sharedMesh : null;
                    if (k == 0 && t != null) rel = go.transform.worldToLocalMatrix * t.localToWorldMatrix;
                }
                if (m.lods[0] == null) { Debug.LogWarning("[LW] " + nom + " : pas de " + nom + "_LOD0"); continue; }
                for (int k = 1; k < 3; k++) if (m.lods[k] == null) m.lods[k] = m.lods[k - 1];
                index[nom] = modeles.Count; modeles.Add(m); racines[nom] = go.transform; enfants[nom] = rel;
            }

            var parLot = new Dictionary<(int, int, int), (List<Matrix4x4> mats, Bounds b)>();
            int n = 0;
            foreach (var e in d.decor)
            {
                if (!index.TryGetValue(e.modele, out int im)) continue;
                var r = racines[e.modele];
                var pos = new Vector3(e.position[0], e.position[1], e.position[2]);
                var q = new Quaternion(e.rotation[0], e.rotation[1], e.rotation[2], e.rotation[3]);
                var mat = Matrix4x4.TRS(pos, q * r.localRotation, r.localScale * e.echelle) * enfants[e.modele];
                var b = Transformer(modeles[im].lods[0].bounds, mat);
                var cle = (Mathf.FloorToInt(pos.x / TAILLE_LOT), Mathf.FloorToInt(pos.z / TAILLE_LOT), im);
                if (parLot.TryGetValue(cle, out var lot)) { lot.mats.Add(mat); lot.b.Encapsulate(b); parLot[cle] = lot; }
                else parLot[cle] = (new List<Matrix4x4> { mat }, b);
                n++;
            }
            var lots = new List<DecorInstancie.Lot>();
            foreach (var kv in parLot)
                lots.Add(new DecorInstancie.Lot { modele = kv.Key.Item3, bornes = kv.Value.b, matrices = kv.Value.mats.ToArray() });
            decor.modeles = modeles.ToArray();
            decor.lots = lots.ToArray();
            return n;
        }

        static Bounds Transformer(Bounds b, Matrix4x4 m)
        {
            var res = new Bounds(m.MultiplyPoint3x4(b.center), Vector3.zero);
            for (int i = 0; i < 8; i++)
            {
                var c = b.center + Vector3.Scale(b.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                res.Encapsulate(m.MultiplyPoint3x4(c));
            }
            res.Expand(1f);                 // marge pour le balancement du vent
            return res;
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
