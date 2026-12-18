# Captures de présentation de la v4 (1920 x 1080, rendu Workbench) dans le dossier donné en argument.
#   blender-launcher.exe -b Ile_maquette.blend --python scripts/presentation_v4.py -- <dossier> <journal.txt>
# Ne modifie pas le fichier .blend (pas d'enregistrement).
import bpy, sys, os, math
from mathutils import Vector

out = sys.argv[-2]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; cam = bpy.data.objects["Camera_maquette"]; sc.camera = cam
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
sc.display.render_aa = '16'
sh = sc.display.shading
sh.show_cavity = True; sh.cavity_type = 'WORLD'; sh.cavity_ridge_factor = 0.6; sh.cavity_valley_factor = 0.8
sh.show_shadows = True; sh.shadow_intensity = 0.45
cam.data.clip_start = 0.5; cam.data.clip_end = 5000
EMP = {o["emplacement"]: o for o in bpy.data.collections["Emplacements_v4"].objects}
def pos(n): return EMP[(n - 1) % 52 + 1].location.copy()

def look(loc, tgt, lens=35, ortho=None):
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale = ortho
    cam.data.lens = lens
def jeep(n, ahead=2, back=6.0, lens=22, up=2.6):
    a, b = pos(n), pos(n + ahead); d = b - a; d.z = 0; d.normalize()
    look(a - d * back + Vector((0, 0, up)), b + Vector((0, 0, 1.2)), lens)
done = []
def shot(name):
    r.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True); done.append(name)

pont = next(n for n, o in EMP.items() if o.name.endswith("_Pont"))
motu = bpy.data.objects["Petite_ile_v4"].location.copy()
plage = min(EMP, key=lambda n: EMP[n].location.z + (0 if EMP[n].location.y < -90 else 100))
col = min(EMP, key=lambda n: (EMP[n].location.xy - Vector((88, 25))).length)
u = Vector((motu.x, motu.y, 0)).normalized()

look((250, -300, 130), (0, -10, 22), 32); shot("01_ile_vue_d_ensemble.png")
look(motu + u * 70 + Vector((0, 0, 14)), (0, 0, 30), 30); shot("02_depuis_le_motu.png")
look((0, -5, 600), (0, -4.99, 0), ortho=430); shot("03_plan_du_parcours.png")
look((-270, -250, 210), (0, -10, 0), 30); shot("04_parcours_vu_du_sud_ouest.png")
jeep(plage - 1); shot("05_plage_a_hauteur_de_jeep.png")
p = pos(pont); look((p.x - 78, p.y - 36, 30), (p.x - 10, p.y - 1, 11), 30); shot("06_falaise_et_cascade.png")
jeep(pont - 3, ahead=3, back=4.0); shot("07_vers_le_pont.png")
c = pos(col); look(c + Vector((-38, 30, 26)), c + Vector((10, -10, 6)), 28); shot("08_col_entre_les_collines.png")
look((-190, 190, 115), (0, 0, 50), 32); shot("09_volcan_et_cretes.png")
look((230, 45, 42), (145, 30, 20), 30); shot("10_cascade_de_la_cote_est.png")

open(sys.argv[-1], "w").write("rendus: " + ", ".join(done))
