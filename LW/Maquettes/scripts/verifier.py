# Vérifie la maquette sans la modifier : version de Blender, collections, emplacements et zones de dés de la version actuelle.
#   powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 verifier.py
import bpy, sys

out = ["Blender " + bpy.app.version_string]
for c in bpy.context.scene.collection.children:
    out.append("collection %s : %d objets" % (c.name, len(c.all_objects)))
for v in ("v5", "v4", "v3"):
    emp = bpy.data.collections.get("Emplacements_" + v)
    if not emp: continue
    nums = sorted(o["emplacement"] for o in emp.objects if "emplacement" in o)
    special = [o.name for o in emp.objects if "_D" in o.name or "_Pont" in o.name]
    des = bpy.data.collections.get("Zones_des_" + v)
    out.append("version actuelle : %s, %d emplacements (%d a %d)" % (v, len(nums), nums[0], nums[-1]))
    out.append("Departs et pont : " + ", ".join(sorted(special)))
    out.append("zones de des : " + ", ".join(sorted(o.name for o in des.objects)))
    break
open(sys.argv[-1], "w", encoding="utf-8").write("\n".join(out))
