// Décor de l'île (LW) dessiné par lots avec le GPU instancing, au lieu d'un GameObject par arbre.
// Pourquoi : l'île à 6 joueurs a 5 570 éléments de décor ; en objets séparés, cela fait des milliers d'appels de dessin
// (trop pour un navigateur). Ici : un lot par morceau de 100 m et par modèle, soit une centaine d'appels pour toute l'île.
// Rempli par l'outil d'éditeur LW > Construire les îles (ne pas remplir à la main). Fonctionne aussi dans l'éditeur.
// Niveau de détail : chaque lot choisit LOD0, LOD1 ou LOD2 selon sa distance à la caméra.
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace LW
{
    [ExecuteAlways]
    public class DecorInstancie : MonoBehaviour
    {
        [Serializable]
        public class Modele
        {
            public string nom;
            public Mesh[] lods = new Mesh[3];        // du plus détaillé au plus simple
            public Material materiau;
            public bool ombre = true;                // projette une ombre (les arbres oui, les fleurs et touffes non)
        }

        [Serializable]
        public class Lot
        {
            public int modele;
            public Bounds bornes;
            public Matrix4x4[] matrices;
        }

        public Modele[] modeles = new Modele[0];
        public Lot[] lots = new Lot[0];
        [Tooltip("Distances (m) de passage au LOD1 puis au LOD2, multipliées par le réglage « LOD Bias » de la qualité")]
        public Vector2 distancesLod = new Vector2(90f, 220f);
        [Tooltip("Au-delà, les petits éléments (fleurs, touffes, fougères) ne sont plus dessinés")]
        public float distancePetits = 260f;

        static readonly HashSet<string> Petits = new HashSet<string> { "Fleurs_jaunes", "Fleurs_rouges", "Touffe", "Fougere" };

        void OnEnable() { RenderPipelineManager.beginCameraRendering += Dessiner; }
        void OnDisable() { RenderPipelineManager.beginCameraRendering -= Dessiner; }

        void Dessiner(ScriptableRenderContext ctx, Camera cam)
        {
            if (cam.cameraType == CameraType.Preview || cam.cameraType == CameraType.Reflection) return;
            if (modeles == null || lots == null) return;
            var pos = cam.transform.position;
            float biais = Mathf.Max(0.25f, QualitySettings.lodBias);
            float d1 = distancesLod.x * biais, d2 = distancesLod.y * biais, dp = distancePetits * biais;
            int calque = gameObject.layer;

            foreach (var lot in lots)
            {
                if (lot.matrices == null || lot.matrices.Length == 0) continue;
                var m = modeles[lot.modele];
                if (m.materiau == null) continue;
                float d = Mathf.Sqrt(lot.bornes.SqrDistance(pos));
                if (Petits.Contains(m.nom) && d > dp) continue;
                int niveau = d < d1 ? 0 : d < d2 ? 1 : 2;
                var mesh = m.lods[Mathf.Min(niveau, m.lods.Length - 1)];
                if (mesh == null) continue;
                var rp = new RenderParams(m.materiau)
                {
                    camera = cam,
                    layer = calque,
                    worldBounds = lot.bornes,
                    shadowCastingMode = m.ombre ? ShadowCastingMode.On : ShadowCastingMode.Off,
                    receiveShadows = true,
                };
                Graphics.RenderMeshInstanced(rp, mesh, 0, lot.matrices);
            }
        }

        // nombre d'éléments, pour les journaux
        public int Total()
        {
            int n = 0;
            foreach (var l in lots) n += l.matrices != null ? l.matrices.Length : 0;
            return n;
        }
    }
}
