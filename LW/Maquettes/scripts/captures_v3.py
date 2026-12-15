# Fait les captures de la v3 (rendu Workbench) dans le dossier donné en argument.
#   blender-launcher.exe -b Ile_maquette.blend --python scripts/captures_v3.py -- <dossier> <journal.txt>
# Ne modifie pas le fichier .blend (pas d'enregistrement).
import bpy, sys, os
from mathutils import Vector

out = sys.argv[-2]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; cam = bpy.data.objects["Camera_maquette"]; sc.camera = cam
cam.data.clip_start = 0.5; cam.data.clip_end = 5000
EMP = {o["emplacement"]: o for o in bpy.data.collections["Emplacements_v3"].objects}
def pos(n): return EMP[(n - 1) % 52 + 1].location.copy()

def look(loc, tgt, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
def jeep(n, ahead=2, back=6.0, lens=22):
    a, b = pos(n), pos(n + ahead); d = (b - a); d.z = 0; d.normalize()
    look(a - d * back + Vector((0, 0, 2.6)), b + Vector((0, 0, 1.2)), lens)
def shot(name):
    sc.render.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True)

pont = next(n for n, o in EMP.items() if o.name.endswith("_Pont"))
motu = bpy.data.objects["Petite_ile_v3"].location
low = min(EMP, key=lambda n: EMP[n].location.z + (0 if EMP[n].location.y < -90 else 100))

look((300, -360, 250), (0, -20, 0), 30); shot("1_ensemble.png")
look((0, -12, 640), (0, -11.9, 0), 30); shot("2_dessus.png")
jeep(low - 1); shot("3_hauteur_jeep_plage.png")
p = pos(pont); look((p.x - 80, p.y - 45, 32), (p.x - 10, p.y, 6), 30); shot("4_falaise_cascade.png")
jeep(pont - 3, ahead=3, back=4.0); shot("5_hauteur_jeep_pont.png")
col = min(EMP, key=lambda n: (EMP[n].location.xy - Vector((86, 40))).length)
jeep(col, ahead=2); shot("6_col.png")
b = pos(low); look(b + Vector((0, 0, 3.0)), motu + Vector((0, 0, 2.0)), 30); shot("7_plage_lagon_motu.png")
look((-175, 175, 95), (0, 0, 40), 32); shot("8_volcan_et_cretes.png")

look((300, -360, 250), (0, -20, 0), 30)   # vue d'ensemble remise en place
open(sys.argv[-1], "w").write("captures ok: pont=%d plage=%d" % (pont, low))
