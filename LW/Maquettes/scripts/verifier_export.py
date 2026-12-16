# Vérifie l'export Unity d'une île : recharge les FBX et le JSON dans une scène vide (sans enregistrer),
# replace le décor d'après le JSON, compte les faces et fait une image de contrôle.
#   $env:JOUEURS="4"; powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 verifier_export.py -Dossier ..\Export_Unity
import bpy, sys, os, json
from mathutils import Vector, Quaternion, Matrix

OUT = os.path.normpath(sys.argv[-2]); JOURNAL = sys.argv[-1]; LOG = []
J = int(os.environ.get("JOUEURS", "4")); DIR = os.path.join(OUT, "%dJ" % J)
bpy.data.batch_remove(list(bpy.data.objects))
for c in list(bpy.context.scene.collection.children): bpy.context.scene.collection.children.unlink(c)
data = json.load(open(os.path.join(DIR, "ile_%dJ.json" % J), encoding="utf-8"))
def imp(path):
    avant = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path, bake_space_transform=True); return [o for o in bpy.data.objects if o not in avant]
faces = 0
for f in data["fichiers"]["sol"] + data["fichiers"]["autres"]:
    for o in imp(os.path.join(DIR, f)):
        if o.type == 'MESH': faces += len(o.data.polygons)
# Unity (x, y, z) -> Blender (-x, -z, y), et rotation inverse de celle de l'export
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, -1, 0)))
def b_mat(d):
    x, y, z, w = d["rotation"]; R = C.transposed() @ Quaternion((w, x, y, z)).to_matrix() @ C
    p = C.transposed() @ Vector(d["position"]); s = d["echelle"]
    return Matrix.Translation(p) @ R.to_4x4() @ Matrix.Diagonal((s, s, s, 1))
modeles = {}
for f in data["fichiers"]["modeles_decor"]:
    objs = imp(os.path.normpath(os.path.join(DIR, f))); nom = os.path.basename(f)[:-4]
    for o in objs:
        if o.name.startswith(nom + "_LOD1"): modeles[nom] = o.data     # niveau moyen, comme vu de la caméra du plateau
    for o in objs: o.hide_render = True; o.hide_viewport = True
nd = {}
for d in data["decor"]:
    o = bpy.data.objects.new("d", modeles[d["modele"]]); bpy.context.scene.collection.objects.link(o); o.matrix_world = b_mat(d)
    nd[d["modele"]] = nd.get(d["modele"], 0) + len(modeles[d["modele"]].polygons)
for d in data["emplacements"]:
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object
    o.matrix_world = b_mat(d) @ Matrix.Translation((0, 0, 0.12)) @ Matrix.Diagonal((2.3, 4.0, 0.25, 1))
    o.color = (0.2, 0.4, 1, 1) if d["depart"] else (0.95, 0.95, 0.9, 1)
for m in bpy.data.materials:
    h = data["couleurs"].get(m.name.split(".")[0])
    if h: m.diffuse_color = tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
LOG.append("ile %dJ: sol+chemin+eau+volcan %d faces, decor %d elements %d faces (LOD1), total %d" % (J, faces, len(data["decor"]), sum(nd.values()), faces + sum(nd.values())))
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = False
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); w.color = (0.42, 0.68, 0.95); sc.world = w
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
s = J / 4.0; cam.location = Vector((360, -470, 300)) * s; cam.data.lens = 35; cam.data.clip_start = 1.0; cam.data.clip_end = 6000
cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = os.path.join(OUT, "controle_%dJ.png" % J); bpy.ops.render.render(write_still=True)
LOG.append("image: " + sc.render.filepath)
open(JOURNAL, "w", encoding="utf-8").write("\n".join(LOG))
