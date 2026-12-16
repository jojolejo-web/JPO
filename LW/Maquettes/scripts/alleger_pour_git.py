# Enregistre la maquette ouverte sans l'herbe au sol détaillée (Sol_herbe_v5, Sol_herbe_haute_v5, Sol_buisson_v5,
# Sol_fougere_v5), pour que le .blend passe sur GitHub (limite de 100 Mo par fichier).
# Pour retrouver l'herbe : relancer ile_v5.py (avec $env:JOUEURS pour 5 et 6 joueurs).
#   powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 alleger_pour_git.py -Fichier Ile_maquette_6J.blend
import bpy, sys, os
noms = [o.name for o in bpy.data.objects if o.name.startswith(("Sol_herbe", "Sol_buisson", "Sol_fougere"))]
for n in noms:
    o = bpy.data.objects[n]; me = o.data; bpy.data.objects.remove(o)
    if me.users == 0: bpy.data.meshes.remove(me)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(compress=True)
open(sys.argv[-1], "w", encoding="utf-8").write("retires: %s ; %s : %.1f Mo" % (", ".join(noms), os.path.basename(bpy.data.filepath), os.path.getsize(bpy.data.filepath) / 2**20))
