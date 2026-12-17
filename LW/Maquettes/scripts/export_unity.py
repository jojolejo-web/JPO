# Export « version jeu » d'une île v5 pour Unity (décidé avec LW le 16/12/2026).
# Ne modifie pas le fichier .blend (pas d'enregistrement). À lancer sur chaque île :
#   powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 export_unity.py -Dossier ..\Export_Unity
#   ...\lancer_blender.ps1 export_unity.py -Fichier Ile_maquette_5J.blend -Dossier ..\Export_Unity
# Écrit dans Export_Unity\<N>J\ : Sol_XX_YY.fbx (sol découpé), Chemin.fbx, Pont.fbx, Volcan_effets.fbx, Eau.fbx, Motu.fbx,
# ile_<N>J.json (emplacements, zones de dés, cartes, décor, couleurs) ; et dans Export_Unity\Decor\ un FBX par modèle de décor
# avec 3 niveaux de détail (_LOD0, _LOD1, _LOD2 : Unity crée le LOD Group tout seul).
import bpy, bmesh, sys, os, json, math
from mathutils import Matrix, Vector

OUT = os.path.normpath(sys.argv[-2]); JOURNAL = sys.argv[-1]; LOG = []
def log(*a): LOG.append(" ".join(str(x) for x in a))

SOL_CIBLE = 90000          # faces visées pour tout le sol de l'île à 4 joueurs (x J/4 pour 5 et 6) ; le sol détaillé en a environ 260 000
CASE = 100.0               # taille des morceaux de sol (m)
LOD_RATIOS = (1.0, 0.45, 0.15)

root = next(c for c in bpy.data.collections if c.name.startswith("Ile_") and c.name.endswith("_v5"))
J = int(root.name.split("_")[1][:-1]); DIR = os.path.join(OUT, "%dJ" % J); DECOR = os.path.join(OUT, "Decor")
os.makedirs(DIR, exist_ok=True); os.makedirs(DECOR, exist_ok=True)
for f in os.listdir(DIR):
    if f.endswith((".fbx", ".json")): os.remove(os.path.join(DIR, f))
coll = lambda n: bpy.data.collections[n]
scene = bpy.context.scene
TMP = bpy.data.collections.new("Export_tmp"); scene.collection.children.link(TMP)

# Blender (Z vers le haut, main droite) -> Unity (Y vers le haut, main gauche), tel que l'export FBX ci-dessous le fait :
# Unity = (-x, z, -y). À vérifier à la première importation dans Unity.
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, -1, 0)))
def u_pos(v): v = C @ Vector(v); return [round(v.x, 3), round(v.y, 3), round(v.z, 3)]
def u_rot(m):
    q = (C @ m.to_3x3().normalized() @ C.transposed()).to_quaternion()
    return [round(q.x, 5), round(q.y, 5), round(q.z, 5), round(q.w, 5)]   # ordre Unity : x, y, z, w
def tr(o, extra=None):
    m = o.matrix_world; d = {"nom": o.name, "position": u_pos(m.translation), "rotation": u_rot(m)}
    s = m.to_scale(); d["echelle"] = round((s.x + s.y + s.z) / 3, 4)
    if extra: d.update(extra)
    return d

def export(path, objs):
    for o in bpy.data.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'}, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', bake_space_transform=True,
                             use_mesh_modifiers=True, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False,
                             path_mode='AUTO')
    return sum(len(o.data.polygons) for o in objs if o.type == 'MESH')

def copie(o, nom, data=None):
    c = bpy.data.objects.new(nom, data if data is not None else o.data.copy()); c.matrix_world = o.matrix_world.copy()
    TMP.objects.link(c); return c

def decimee(o, ratio, nom, rivage=False):
    """Copie simplifiée (Decimate « Collapse ») d'un objet, modificateur appliqué.
    rivage=True : la bande entre -3 m et +1,5 m (plage et fond du lagon) est protégée, pour que de longs triangles
    ne relient pas la plage au fond du lagon en passant au-dessus de l'eau."""
    c = copie(o, nom + "_tmp"); md = c.modifiers.new("dec", 'DECIMATE'); md.ratio = ratio; md.use_collapse_triangulate = False
    if rivage:
        vg = c.vertex_groups.new(name="rivage")
        vg.add([v.index for v in c.data.vertices if -3.0 < v.co.z < 1.5], 1.0, 'REPLACE')
        vg.add([v.index for v in c.data.vertices if not -3.0 < v.co.z < 1.5], 0.0, 'REPLACE')
        md.vertex_group = "rivage"; md.invert_vertex_group = False; md.vertex_group_factor = 1000.0
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg))
    bpy.data.objects.remove(c); d = bpy.data.objects.new(nom, me); d.matrix_world = o.matrix_world.copy(); TMP.objects.link(d); return d

FACES = {}
# ---------------------------------------------------------------- sol : simplifié puis découpé en morceaux de 100 m
sol = coll("Sol_v5").objects[0]
n0 = len(sol.data.polygons)
xs = [v.co.x for v in sol.data.vertices]; ys = [v.co.y for v in sol.data.vertices]
# Le sol jeu est re-mesuré sur une grille régulière plus large que celle de la maquette (pas calculé pour viser SOL_CIBLE faces) :
# la hauteur de chaque point et la couleur de chaque face sont lues sur le sol détaillé. Pas de longs triangles,
# donc le fond du lagon ne traverse jamais la surface de l'eau (la simplification automatique le faisait).
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(sol, dg)
mw = sol.matrix_world; mwi = mw.inverted()
X0, X1, Y0, Y1 = min(xs), max(xs), min(ys), max(ys)
pas = math.sqrt((X1 - X0) * (Y1 - Y0) / (SOL_CIBLE * J / 4.0))
nx, ny = int((X1 - X0) / pas), int((Y1 - Y0) / pas)
def hauteur(x, y):
    h = bvh.ray_cast(Vector((x, y, 1000.0)), Vector((0, 0, -1)))
    return h
bm0 = bmesh.new(); grille = {}
for i in range(nx + 1):
    for j in range(ny + 1):
        x, y = X0 + i * pas, Y0 + j * pas; h = hauteur(x, y)
        if h[0] is not None: grille[i, j] = bm0.verts.new((x, y, h[0].z))
mats = sol.data.polygons
for i in range(nx):
    for j in range(ny):
        q = [grille.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
        if None in q: continue
        f = bm0.faces.new(q); c = f.calc_center_median(); h = hauteur(c.x, c.y)
        if h[2] is not None: f.material_index = mats[h[2]].material_index
log("sol: grille de %.2f m, %d -> %d faces" % (pas, n0, len(bm0.faces)))
class _Sd: pass
sd = _Sd(); sd.data = sol.data
x0 = math.floor(min(xs) / CASE); x1 = math.floor(max(xs) / CASE); y0 = math.floor(min(ys) / CASE); y1 = math.floor(max(ys) / CASE)
morceaux = []
for i in range(x0, x1 + 1):
    for j in range(y0, y1 + 1):
        bm = bm0.copy()
        hors = [f for f in bm.faces if not (i * CASE <= f.calc_center_median().x < (i + 1) * CASE and j * CASE <= f.calc_center_median().y < (j + 1) * CASE)]
        bmesh.ops.delete(bm, geom=hors, context='FACES')
        if not bm.faces: bm.free(); continue
        nom = "Sol_%+d_%+d" % (i, j); me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
        for m in sd.data.materials: me.materials.append(m)
        o = bpy.data.objects.new(nom, me); o.matrix_world = sol.matrix_world.copy(); TMP.objects.link(o)
        FACES[nom] = export(os.path.join(DIR, nom + ".fbx"), [o]); morceaux.append(nom)
bm0.free()
log("sol: %d morceaux, %d faces" % (len(morceaux), sum(FACES[n] for n in morceaux)))

# ---------------------------------------------------------------- chemin, pont, volcan, eau, motu (tels quels)
def nettoie(o):
    """Fusionne les sommets confondus (le lagon est un anneau qui part du centre : ses faces du centre ont 2 sommets au même endroit)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.001); bm.to_mesh(o.data); bm.free()
def vers_le_haut(o):
    """Eau : Unity n'affiche qu'une face ; les plans d'eau tournés vers le bas (mer, lagon, récif) sont retournés vers le ciel."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bas = [f for f in bm.faces if f.normal.z < -0.1]
    if bas: bmesh.ops.reverse_faces(bm, faces=bas)
    bm.to_mesh(o.data); bm.free()
    return len(bas)
def groupe(nom_fbx, objs, haut=False):
    objs = [copie(o, o.name.replace("_v5", "")) for o in objs if o.type == 'MESH']
    for o in objs:
        nettoie(o)
        if haut:
            n = vers_le_haut(o)
            if n: log("  %s : %d faces retournees vers le haut" % (o.name, n))
    FACES[nom_fbx] = export(os.path.join(DIR, nom_fbx + ".fbx"), objs); log("%s: %d objets, %d faces" % (nom_fbx, len(objs), FACES[nom_fbx]))
groupe("Chemin", list(coll("Chemin_v5").objects))
groupe("Pont", list(coll("Pont_v5").objects))
groupe("Volcan_effets", list(coll("Volcan_v5").objects))
groupe("Eau", list(coll("Eau_v5").objects), haut=True)

# ---------------------------------------------------------------- décor : un FBX par modèle, 3 niveaux de détail
protos = {o.data: o.name.replace("Proto6_", "") for o in coll("Prototypes_v5").objects}
if not os.path.exists(os.path.join(DECOR, "Arbre_rond.fbx")) or J == 4:
    for o in coll("Prototypes_v5").objects:
        nom = protos[o.data]; vide = bpy.data.objects.new(nom, None); TMP.objects.link(vide); lods = []
        for k, r in enumerate(LOD_RATIOS):
            c = copie(o, nom + "_LOD%d" % k) if r == 1.0 else decimee(o, r, nom + "_LOD%d" % k)
            c.matrix_world = Matrix.Identity(4); c.parent = vide; lods.append(c)
        export(os.path.join(DECOR, nom + ".fbx"), [vide] + lods)
        log("decor %s: LOD %s faces" % (nom, "/".join(str(len(c.data.polygons)) for c in lods)))

decor, ignores, motu = [], {}, []
for cn in ("Vegetation_v5", "Petite_ile_v5"):
    for o in coll(cn).objects:
        if o.type == 'MESH' and o.data in protos:
            decor.append(tr(o, {"modele": protos[o.data], "zone": "motu" if cn == "Petite_ile_v5" else "ile"}))
            decor[-1].pop("nom")
        elif cn == "Petite_ile_v5": motu.append(o)
        else: ignores[o.name] = len(o.data.polygons) if o.type == 'MESH' else 0
log("decor: %d elements places, laisses de cote (couvert au sol de la maquette): %s" % (len(decor), ", ".join(ignores)))
cartes = [o for o in motu if o.name.startswith("Provisoire_")]
groupe("Motu", [o for o in motu if not o.name.startswith("Provisoire_")])

# ---------------------------------------------------------------- fichier de positions
def num(o): return int(o.name.split("_")[1])
emp = sorted(coll("Emplacements_v5").objects, key=num)
data = {
    "ile": "%d joueurs" % J, "version": "v5", "unites": "1 unite = 1 m",
    "reperes": "positions en coordonnees Unity (Y vers le haut), rotations en quaternion x,y,z,w ; a verifier a la premiere importation",
    "emplacements": [tr(o, {"numero": num(o), "depart": "_D" in o.name, "pont": "Pont" in o.name,
                            "taille_case_m": [2.3, 4.0]}) for o in emp],
    "zones_des": [tr(o) for o in sorted(coll("Zones_des_v5").objects, key=lambda o: o.name)],
    "cartes_motu": [tr(o) for o in cartes],
    "decor": decor,
    "fichiers": {"sol": [n + ".fbx" for n in morceaux], "autres": ["Chemin.fbx", "Pont.fbx", "Volcan_effets.fbx", "Eau.fbx", "Motu.fbx"],
                 "modeles_decor": ["../Decor/%s.fbx" % n for n in sorted(set(protos.values()))]},
    "couleurs": {m.name: "#%02X%02X%02X" % tuple(round(max(0, min(1, c)) ** (1 / 2.2) * 255) for c in m.diffuse_color[:3])
                 for m in bpy.data.materials if m.users and m.name.startswith(("Ile", "Ile3", "Ile5"))},
}
with open(os.path.join(DIR, "ile_%dJ.json" % J), "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=1)
log("json: %d emplacements, %d zones de des, %d cartes, %d decor" % (len(emp), len(data["zones_des"]), len(cartes), len(decor)))
log("faces exportees hors decor: %d" % sum(FACES.values()))
open(JOURNAL, "w", encoding="utf-8").write("\n".join(LOG))
