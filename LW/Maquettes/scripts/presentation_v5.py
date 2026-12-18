# Captures de présentation de la v5 (1920 x 1080, rendu Workbench) dans le dossier donné en argument.
# Marche pour les 3 îles : ouvrir le bon fichier avec -Fichier (Ile_maquette.blend, Ile_maquette_5J.blend, Ile_maquette_6J.blend).
#   powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 presentation_v5.py -Dossier captures\v5\presentation
# Ne modifie pas le fichier .blend (pas d'enregistrement).
import bpy, sys, os, math
from mathutils import Vector

out = sys.argv[-2]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; cam = bpy.data.objects["Camera_maquette"]; sc.camera = cam
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
sc.display.render_aa = os.environ.get("AA", "16")   # anticrénelage (baisser à 8 si le rendu plante)
sh = sc.display.shading
sh.show_cavity = True; sh.cavity_type = 'WORLD'; sh.cavity_ridge_factor = 0.6; sh.cavity_valley_factor = 0.8
sh.show_shadows = os.environ.get("OMBRES", "1") == "1"; sh.shadow_intensity = 0.45
r.resolution_percentage = int(os.environ.get("TAILLE", "100"))
sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = 0.1   # couleurs franches
sh.light = "STUDIO"; sh.color_type = "MATERIAL"
cam.data.clip_start = 0.5; cam.data.clip_end = 6000
EMP = {o["emplacement"]: o for o in bpy.data.collections["Emplacements_v5"].objects}
NE = len(EMP); s = NE / 52.0       # taille par rapport à l'île à 4 joueurs
def pos(n): return EMP[(n - 1) % NE + 1].location.copy()
lave = bpy.data.objects["Lave_cratere_v5"].location.copy()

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
only = os.environ.get("SEULES", "")
def shot(name):
    if only and not any(name.startswith(s) for s in only.split(",")): return
    r.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True); done.append(name)

pont = next(n for n, o in EMP.items() if o.name.endswith("_Pont"))
motu = bpy.data.objects["Petite_ile_v5"].location.copy()
plage = min(EMP, key=lambda n: EMP[n].location.z + (0 if EMP[n].location.y < -100 * s else 100))
haut = max(EMP, key=lambda n: EMP[n].location.z)
u = Vector((motu.x, motu.y, 0)).normalized()
c2 = bpy.data.objects["Cascade_nord_ouest_v5"]
c2p = c2.matrix_world @ c2.data.vertices[0].co

look((330 * s, -400 * s, 190 * s), (0, -10 * s, 25), 30); shot("01_ile_vue_d_ensemble.png")
look(motu + u * 120 + Vector((0, 0, 18)), (0, 0, 35), 30); shot("02_depuis_le_motu.png")
look((0, 0, 700), (0, 0.01, 0), ortho=700 * s); shot("03_plan_du_parcours.png")
look((-360 * s, -330 * s, 260 * s), (0, -10 * s, 10), 30); shot("04_parcours_vu_du_sud_ouest.png")
jeep(plage - 1); shot("05_plage_a_hauteur_de_jeep.png")
p = pos(pont); look((p.x + 40, p.y - 50, p.z + 48), (p.x - 2, p.y + 2, p.z - 2), 32); shot("06_pont_et_gorge.png")
jeep(pont - 3, ahead=3, back=4.0); shot("07_vers_le_pont.png")
jeep(haut - 2, ahead=3, back=5.0); shot("08_dans_les_hautes_terres.png")
look((lave.x - 300 * s, lave.y + 260 * s, 150 * s), (lave.x - 60 * s, lave.y - 20 * s, 50), 30); shot("09_volcan_et_montagnes.png")
look((c2p.x - 115, c2p.y + 85, 22), (c2p.x, c2p.y, c2p.z - 20), 30); shot("10_cascade_nord_ouest.png")

open(sys.argv[-1], "w").write("rendus: " + ", ".join(done))
