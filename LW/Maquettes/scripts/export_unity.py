# Export « version jeu » d'une île v5 pour Unity (décidé avec LW le 16/12/2026, optimisé le 18/12/2026).
# Ne modifie pas le fichier .blend (pas d'enregistrement). À lancer sur chaque île :
#   powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 export_unity.py -Dossier ..\Export_Unity
#   ...\lancer_blender.ps1 export_unity.py -Fichier Ile_maquette_5J.blend -Dossier ..\Export_Unity
# Écrit dans Export_Unity\<N>J\ : Sol_XX_YY.fbx (sol découpé), Chemin.fbx, Pont.fbx, Volcan_effets.fbx, Eau.fbx, Motu.fbx,
# ile_<N>J.json (emplacements, zones de dés, cartes, décor, couleurs) ; et dans Export_Unity\Decor\ un FBX par modèle de décor
# avec 3 niveaux de détail (_LOD0, _LOD1, _LOD2).
#
# Optimisation (18/12) : les couleurs ne sont plus des matériaux mais des COULEURS DE SOMMETS (attribut « Col ») :
#   RVB = couleur du matériau x ombrage des creux (occlusion ambiante calculée ici par lancer de rayons, île + arbres),
#   A   = poids du vent (0 = fixe, 1 = bouge le plus ; utilisé par le shader LW/Ile de Unity).
# Tout le sol et le décor n'utilisent donc qu'un matériau « Ile_Couleurs » : un seul appel de dessin par morceau.
# Restent à part : la lave (« Ile_Lave », lumineuse) et l'eau (ses propres matériaux, shader LW/Eau).
import bpy, bmesh, sys, os, json, math
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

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
# Unity = (-x, z, -y). Vérifié à l'importation dans Unity le 17/12/2026.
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
                             colors_type='SRGB', path_mode='AUTO')
    return sum(len(o.data.polygons) for o in objs if o.type == 'MESH')

def copie(o, nom, data=None):
    c = bpy.data.objects.new(nom, data if data is not None else o.data.copy()); c.matrix_world = o.matrix_world.copy()
    TMP.objects.link(c); return c

def decimee(o, ratio, nom):
    """Copie simplifiée (Decimate « Collapse ») d'un objet, modificateur appliqué."""
    c = copie(o, nom + "_tmp"); md = c.modifiers.new("dec", 'DECIMATE'); md.ratio = ratio; md.use_collapse_triangulate = False
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg))
    bpy.data.objects.remove(c); d = bpy.data.objects.new(nom, me); d.matrix_world = o.matrix_world.copy(); TMP.objects.link(d); return d

# ---------------------------------------------------------------- couleurs de sommets : occlusion ambiante et vent
MAT = bpy.data.materials.get("Ile_Couleurs") or bpy.data.materials.new("Ile_Couleurs")
MAT.diffuse_color = (1, 1, 1, 1)
LAVE = ("Coulee_lave", "Lave_cratere")

def _dirs(n):
    """n directions réparties sur l'hémisphère (z > 0), plus denses près du zénith (pondération cosinus)."""
    out = []
    for k in range(n):
        u = (k + 0.5) / n; phi = k * 2.399963; r = math.sqrt(u)
        out.append(Vector((r * math.cos(phi), r * math.sin(phi), math.sqrt(max(0.0, 1 - u)))))
    return out
DIRS = _dirs(12)

def occlusion(bvh, p, n, dist, force):
    """1 = à découvert, plus petit = dans un creux ou sous un arbre."""
    if n.length < 1e-6: return 1.0
    n = n.normalized(); t = n.orthogonal().normalized(); b = n.cross(t); o = p + n * 0.05; occ = 0.0
    for d in DIRS:
        hit = bvh.ray_cast(o, t * d.x + b * d.y + n * d.z, dist)
        if hit[0] is not None: occ += 1.0 - hit[3] / dist
    return max(0.0, 1.0 - force * occ / len(DIRS))

def couleur_mat(me, i):
    m = me.materials[i] if i < len(me.materials) else None
    return tuple(m.diffuse_color[:3]) if m else (0.8, 0.8, 0.8)

def peindre(me, ao_sommets, vent_sommets, materiau=MAT):
    """Écrit l'attribut « Col » (coin de face, couleurs linéaires ; l'export FBX les convertit en sRVB) puis met un seul matériau."""
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    col = me.color_attributes.new("Col", 'FLOAT_COLOR', 'CORNER')
    vals = [0.0] * (len(me.loops) * 4)
    for p in me.polygons:
        r, g, b = couleur_mat(me, p.material_index)
        for li in p.loop_indices:
            v = me.loops[li].vertex_index; a = ao_sommets[v]
            vals[li * 4:li * 4 + 4] = (r * a, g * a, b * a, vent_sommets[v])
    col.data.foreach_set("color", vals)
    me.color_attributes.active_color = col; me.color_attributes.render_color_index = 0
    me.materials.clear(); me.materials.append(materiau)
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))

def peindre_objet(o, bvh, dist, force, vent=0.0, materiau=MAT):
    me = o.data; mw = o.matrix_world; m3 = mw.to_3x3()
    ao = [occlusion(bvh, mw @ v.co, m3 @ v.normal, dist, force) if bvh else 1.0 for v in me.vertices]
    peindre(me, ao, [vent] * len(me.vertices), materiau)

# ---------------------------------------------------------------- décor : 3 niveaux de détail par modèle
protos = {o.data: o.name.replace("Proto6_", "") for o in coll("Prototypes_v5").objects}
VENT = {"Arbre_rond": 1.0, "Arbre_haut": 1.0, "Arbre_parasol": 0.8, "Palmier": 1.0,
        "Fougere": 0.7, "Fleurs_jaunes": 0.6, "Fleurs_rouges": 0.6, "Touffe": 0.6, "Rocher": 0.0}
modeles = {}   # nom -> (vide, [LOD0, LOD1, LOD2])
for o in coll("Prototypes_v5").objects:
    nom = protos[o.data]; vide = bpy.data.objects.new(nom, None); TMP.objects.link(vide); lods = []
    for k, r in enumerate(LOD_RATIOS):
        c = copie(o, nom + "_LOD%d" % k) if r == 1.0 else decimee(o, r, nom + "_LOD%d" % k)
        c.matrix_world = Matrix.Identity(4); c.parent = vide; lods.append(c)
    modeles[nom] = (vide, lods)

instances = []   # (nom du modèle, objet) de l'île et du motu
for cn in ("Vegetation_v5", "Petite_ile_v5"):
    for o in coll(cn).objects:
        if o.type == 'MESH' and o.data in protos: instances.append((protos[o.data], o))

# ---------------------------------------------------------------- sol : re-mesuré sur une grille régulière
sol = coll("Sol_v5").objects[0]
n0 = len(sol.data.polygons)
xs = [v.co.x for v in sol.data.vertices]; ys = [v.co.y for v in sol.data.vertices]
# Le sol jeu est re-mesuré sur une grille régulière plus large que celle de la maquette : la hauteur de chaque point et la
# couleur de chaque face sont lues sur le sol détaillé. Pas de longs triangles qui traverseraient la surface de l'eau.
dg = bpy.context.evaluated_depsgraph_get(); bvh_sol = BVHTree.FromObject(sol, dg)
X0, X1, Y0, Y1 = min(xs), max(xs), min(ys), max(ys)
pas = math.sqrt((X1 - X0) * (Y1 - Y0) / (SOL_CIBLE * J / 4.0))
nx, ny = int((X1 - X0) / pas), int((Y1 - Y0) / pas)
def hauteur(x, y): return bvh_sol.ray_cast(Vector((x, y, 1000.0)), Vector((0, 0, -1)))
mw_sol = sol.matrix_world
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
bm0.normal_update()
log("sol: grille de %.2f m, %d -> %d faces" % (pas, n0, len(bm0.faces)))

# BVH de l'île pour l'ombrage des creux : sol jeu + arbres (niveau LOD2, en place)
bm0.verts.index_update()
verts = [mw_sol @ v.co for v in bm0.verts]; polys = [[v.index for v in f.verts] for f in bm0.faces]
for nom, o in instances:
    if VENT.get(nom, 0) == 0 and nom != "Rocher": continue
    me = modeles[nom][1][2].data; mw = o.matrix_world; base = len(verts)
    verts += [mw @ v.co for v in me.vertices]; polys += [[base + i for i in p.vertices] for p in me.polygons]
BVH_ILE = BVHTree.FromPolygons(verts, polys)
log("occlusion: %d triangles/faces dans l'ile (sol + %d elements de decor)" % (len(polys), len(instances)))

# couleurs du sol : couleur de la face x occlusion du sommet (12 m de portée : vallées et sous les arbres)
ao_sol = {v: occlusion(BVH_ILE, mw_sol @ v.co, (mw_sol.to_3x3() @ v.normal), 12.0, 0.85) for v in bm0.verts}
col = bm0.loops.layers.float_color.new("Col")
mat_cols = [tuple(m.diffuse_color[:3]) if m else (0.8, 0.8, 0.8) for m in sol.data.materials]
for f in bm0.faces:
    r, g, b = mat_cols[f.material_index] if f.material_index < len(mat_cols) else (0.8, 0.8, 0.8)
    for l in f.loops:
        a = ao_sol[l.vert]; l[col] = (r * a, g * a, b * a, 0.0)
    f.material_index = 0
log("sol: occlusion moyenne %.2f" % (sum(ao_sol.values()) / max(1, len(ao_sol))))

x0 = math.floor(min(xs) / CASE); x1 = math.floor(max(xs) / CASE); y0 = math.floor(min(ys) / CASE); y1 = math.floor(max(ys) / CASE)
morceaux = []; FACES = {}
for i in range(x0, x1 + 1):
    for j in range(y0, y1 + 1):
        bm = bm0.copy()
        hors = [f for f in bm.faces if not (i * CASE <= f.calc_center_median().x < (i + 1) * CASE and j * CASE <= f.calc_center_median().y < (j + 1) * CASE)]
        bmesh.ops.delete(bm, geom=hors, context='FACES')
        if not bm.faces: bm.free(); continue
        nom = "Sol_%+d_%+d" % (i, j); me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
        me.materials.append(MAT)
        if me.color_attributes.get("Col"):
            me.color_attributes.active_color = me.color_attributes["Col"]; me.color_attributes.render_color_index = 0
        o = bpy.data.objects.new(nom, me); o.matrix_world = mw_sol.copy(); TMP.objects.link(o)
        FACES[nom] = export(os.path.join(DIR, nom + ".fbx"), [o]); morceaux.append(nom)
bm0.free()
log("sol: %d morceaux, %d faces" % (len(morceaux), sum(FACES[n] for n in morceaux)))

# ---------------------------------------------------------------- chemin, pont, volcan, eau, motu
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
def groupe(nom_fbx, objs, eau=False, ao=(6.0, 0.6)):
    objs = [copie(o, o.name.replace("_v5", "")) for o in objs if o.type == 'MESH']
    for o in objs:
        nettoie(o)
        if eau:
            n = vers_le_haut(o)
            if n: log("  %s : %d faces retournees vers le haut" % (o.name, n))
            continue
        if o.name.startswith(LAVE):
            peindre_objet(o, None, 1, 0, 0.0, o.data.materials[0])           # lave : couleur pure, matériau lumineux à part
        elif o.name.startswith("Fumee"):
            peindre_objet(o, None, 1, 0, 0.5)                                # fumée : ondule doucement
        else:
            peindre_objet(o, BVH_ILE, ao[0], ao[1])
    FACES[nom_fbx] = export(os.path.join(DIR, nom_fbx + ".fbx"), objs); log("%s: %d objets, %d faces" % (nom_fbx, len(objs), FACES[nom_fbx]))
groupe("Chemin", list(coll("Chemin_v5").objects))
groupe("Pont", list(coll("Pont_v5").objects), ao=(3.0, 0.5))
groupe("Volcan_effets", list(coll("Volcan_v5").objects))
groupe("Eau", list(coll("Eau_v5").objects), eau=True)

# ---------------------------------------------------------------- décor : couleurs, occlusion propre au modèle, vent
if not os.path.exists(os.path.join(DECOR, "Arbre_rond.fbx")) or J == 4:
    for nom, (vide, lods) in modeles.items():
        l0 = lods[0].data; h = max(0.3, max(v.co.z for v in l0.vertices))
        bvh_m = BVHTree.FromPolygons([v.co.copy() for v in l0.vertices], [list(p.vertices) for p in l0.polygons])
        force_vent = VENT.get(nom, 0.0)
        for c in lods:
            me = c.data; ao, vent = [], []
            for v in me.vertices:
                a = occlusion(bvh_m, v.co, v.normal, max(1.0, 0.5 * h), 0.7)
                a *= 0.72 + 0.28 * min(1.0, v.co.z / (0.15 * h))                   # pied du modèle plus sombre
                ao.append(a)
                z = max(0.0, v.co.z / h)
                if nom in ("Arbre_rond", "Arbre_haut", "Arbre_parasol", "Palmier"):
                    w = max(0.0, (z - 0.3) / 0.7) ** 1.5                              # le tronc reste fixe, la cime bouge
                else:
                    w = z
                vent.append(min(1.0, w) * force_vent)
            peindre(me, ao, vent)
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
groupe("Motu", [o for o in motu if not o.name.startswith("Provisoire_")], ao=(4.0, 0.6))

# ---------------------------------------------------------------- fichier de positions
def num(o): return int(o.name.split("_")[1])
emp = sorted(coll("Emplacements_v5").objects, key=num)
data = {
    "ile": "%d joueurs" % J, "version": "v5", "unites": "1 unite = 1 m",
    "reperes": "positions en coordonnees Unity (Y vers le haut), rotations en quaternion x,y,z,w",
    "couleurs_sommets": "sol, chemin, pont, motu, fumee et decor : couleurs dans les sommets (RVB = couleur x ombrage des creux, A = vent), materiau Ile_Couleurs",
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
