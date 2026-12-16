# Génère l'île v5 (hautes terres partout, volcan décalé) pour 4, 5 ou 6 joueurs.
# Lancement (en arrière-plan), depuis le dossier du projet :
#   powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 ile_v5.py              (4 joueurs)
#   $env:JOUEURS="5"; powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 ile_v5.py
# - 4 joueurs : refait la collection Ile_4J_v5 dans Ile_maquette.blend (les anciennes versions restent, désactivées).
# - 5 ou 6 joueurs : part de Ile_maquette.blend, retire les îles à 4 joueurs et enregistre Ile_maquette_5J.blend
#   ou Ile_maquette_6J.blend (Ile_maquette.blend n'est pas modifié).
#
# Toutes les positions sont écrites « en plan » (unités de dessin), puis multipliées par K
# pour que la boucle mesure L_CIBLE (13 cases par joueur avec environ 12 m de chemin entre deux cases).
# Les 3 îles ont donc le même plan, à 3 tailles ; les hauteurs grandissent moitié moins vite (HS).
import bpy, bmesh, math, random, sys, bisect, os
from mathutils import Vector, Matrix, noise
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print(s)

def ss(a, b, x):
    if x <= a: return 0.0
    if x >= b: return 1.0
    t = (x - a) / (b - a); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

J = int(os.environ.get("JOUEURS", "4"))
assert J in (4, 5, 6), "JOUEURS doit valoir 4, 5 ou 6"
N_CASES = 13 * J
ECART = 12.0                       # chemin entre deux cases (m)
L_CIBLE = N_CASES * (ECART + 4.0)  # longueur de la boucle visée
GRADE = 0.095                      # pente max visée (10 % au plus)
HS = 1.0 + 0.5 * (J / 4.0 - 1.0)   # hauteurs : x1 (4 joueurs), x1,125 (5), x1,25 (6)
SJ = J / 4.0                       # taille par rapport à l'île à 4 joueurs
V = "v5"
ROOT = "Ile_%dJ_v5" % J
scene = bpy.context.scene
log("ile a %d joueurs : %d emplacements, hauteurs x%.3f" % (J, N_CASES, HS))

# ---------------------------------------------------------------- nettoyage
cam = bpy.data.objects.get("Camera_maquette")
if cam:
    for c in list(cam.users_collection): c.objects.unlink(cam)
    scene.collection.objects.link(cam)

def remove_tree(c):
    for ch in list(c.children): remove_tree(ch)
    for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)
if bpy.data.collections.get(ROOT): remove_tree(bpy.data.collections[ROOT])
if J != 4:   # fichier à part : on ne garde des îles à 4 joueurs que la v2 (formes provisoires des dinosaures et des cartes)
    for n in ("Ile_4J_v1", "Ile_4J_v3", "Ile_4J_v4", "Ile_4J_v5"):
        if bpy.data.collections.get(n): remove_tree(bpy.data.collections[n])
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
for me in list(bpy.data.meshes):
    if me.users == 0: bpy.data.meshes.remove(me)

OLD = (("v1", "Ile_4J_v1"), ("v2", "Ile_4J_v2"), ("v3", "Ile_4J_v3"), ("v4", "Ile_4J_v4"))
for ver, cname in OLD:   # les anciennes versions laissent les noms propres à la v5
    c = bpy.data.collections.get(cname)
    if not c: continue
    for o in c.all_objects:
        base = o.name.split(".")[0]
        if base.startswith(("Emplacement_", "Zone_des_", "Provisoire_")):
            o.name = ver + "_" + base

def find_lc(lc, name):
    if lc.name == name: return lc
    for ch in lc.children:
        r = find_lc(ch, name)
        if r: return r

root = bpy.data.collections.new(ROOT); scene.collection.children.link(root)
for _, n in OLD:
    lc = find_lc(bpy.context.view_layer.layer_collection, n)
    if lc: lc.exclude = True
def sub(name):
    c = bpy.data.collections.new(name + "_" + V); root.children.link(c); return c
C_SOL, C_CHEMIN, C_EMP, C_VOLC, C_EAU = sub("Sol"), sub("Chemin"), sub("Emplacements"), sub("Volcan"), sub("Eau")
C_PONT, C_DES, C_VEG, C_VIE, C_MOTU, C_PROTO = sub("Pont"), sub("Zones_des"), sub("Vegetation"), sub("Vie"), sub("Petite_ile"), sub("Prototypes")
if cam:
    scene.collection.objects.unlink(cam); root.objects.link(cam)

# ---------------------------------------------------------------- matériaux
def mat(name, rgba=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if rgba is not None and name.startswith(("Ile3_", "Ile5_")): m.diffuse_color = rgba
    return m
M_SABLE = mat("Ile_Sable"); M_HERBE = mat("Ile_Herbe"); M_HCLAIRE = mat("Ile_Herbe_claire")
M_HBASSE = mat("Ile_Herbe_basse"); M_ROCHE = mat("Ile_Roche"); M_VOLC = mat("Ile_Volcan")
M_FOND = mat("Ile_Fond_marin"); M_RIV = mat("Ile_Riviere")
M_CASC = mat("Ile_Cascade"); M_LAVE = mat("Ile_Lave"); M_FUMEE = mat("Ile_Fumee"); M_BOIS = mat("Ile_Bois")
M_SNOIR = mat("Ile3_Sable_noir", (0.045, 0.04, 0.04, 1))
M_HFONCE = mat("Ile3_Herbe_foncee", (0.018, 0.10, 0.025, 1))
M_FALAISE = mat("Ile3_Falaise", (0.20, 0.15, 0.11, 1))
M_CHEMIN = mat("Ile3_Chemin", (0.36, 0.23, 0.11, 1))
M_LAGON = mat("Ile3_Lagon", (0.02, 0.40, 0.40, 1))
M_LAGON2 = mat("Ile3_Lagon_clair", (0.16, 0.66, 0.56, 1))
M_MER = mat("Ile3_Mer_profonde", (0.006, 0.06, 0.15, 1))
M_ECUME = mat("Ile3_Ecume", (0.85, 0.92, 0.92, 1))
M_TOUFFE = mat("Ile3_Touffe", (0.22, 0.36, 0.07, 1))
M_SOMMET = mat("Ile5_Roche_sommet", (0.30, 0.27, 0.22, 1))

# ---------------------------------------------------------------- plan (unités de dessin)
# Chemin : points de passage dans le sens horaire, depuis le Départ 1 au nord.
CP_D = [(-20, 104), (25, 112), (65, 116), (105, 110), (140, 86), (156, 46), (146, 4), (118, -36),
        (86, -86), (48, -142), (0, -170), (-44, -166), (-86, -136), (-120, -96), (-142, -50),
        (-150, -5), (-140, 40), (-116, 80), (-70, 102)]
VOLC_D = (85, 40)                       # centre du volcan (décalé au nord-est)
COAST_A, COAST_B = 245.0, 192.0         # demi-axes de la côte (ellipse déformée)
# Montagnes (x, y, hauteur, rayon, forme) : toutes plus basses que le volcan (120 m)
#   chaque montagne est un massif : un sommet principal et des sommets secondaires autour
MTN_D = [(-70, 12, 86, 62, 1.0), (-92, 40, 66, 40, 1.0), (-44, -14, 70, 42, 1.0),            # massif central-ouest
         (-22, -58, 62, 46, 1.0), (8, -76, 48, 34, 1.0),                                    # massif sud
         (-12, 52, 56, 40, 1.0), (22, 70, 44, 30, 1.0),                                     # massif nord
         (42, -54, 46, 32, 1.0),
         (-158, 124, 72, 46, 1.0), (-128, 146, 54, 34, 1.0),                                # montagne de la côte nord-ouest
         (30, 160, 42, 32, 1.0), (206, -14, 44, 30, 1.0), (196, 52, 40, 28, 1.0),
         (-202, 20, 48, 30, 1.0), (-190, -84, 56, 34, 1.0), (-160, -132, 46, 30, 1.0)]
# Crêtes (départ, arrivée, hauteur au départ, à l'arrivée, demi-largeur)
RIDGE_D = [((-70, 12), (-22, -58), 58, 50, 26), ((-12, 50), (40, 46), 44, 52, 22),
           ((-194, -60), (-150, -128), 60, 48, 28), ((-158, 124), (-110, 150), 64, 38, 24),
           ((176, 96), (210, 40), 34, 42, 20)]
# Falaises de la côte : (angle en degrés, largeur en degrés, hauteur)
CLIFFS = [(-15, 22, 17), (145, 24, 34), (212, 18, 24), (35, 14, 20)]
BRIDGE_D = (133, -11)                   # endroit visé pour le pont (où la rivière coupe le chemin)
CASC2_D = (-176, 113)                   # haut de la seconde cascade (nord-ouest)

def spline(cp, per=60):
    raw = []; n = len(cp)
    for i in range(n):
        p0, p1, p2, p3 = [Vector(cp[(i + j) % n]) for j in (-1, 0, 1, 2)]
        for s in range(per):
            t = s / per
            raw.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return raw
def loop_len(pts): return sum((pts[i] - pts[i - 1]).length for i in range(len(pts)))
K = L_CIBLE / loop_len(spline(CP_D))
log("echelle du plan K = %.3f" % K)
def k2(p): return (p[0] * K, p[1] * K)
CP = [k2(p) for p in CP_D]
VX, VY = k2(VOLC_D)
CA, CB = COAST_A * K, COAST_B * K
MTN = [(x * K, y * K, h * HS, R * K, p) for x, y, h, R, p in MTN_D]
RIDGES = [(k2(a), k2(b), h0 * HS, h1 * HS, w * K) for a, b, h0, h1, w in RIDGE_D]

# ---------------------------------------------------------------- côte
def coast_r(th):
    c, s = math.cos(th), math.sin(th)
    r = 1.0 / math.sqrt((c / CA) ** 2 + (s / CB) ** 2)
    return r * (1 + 0.035 * math.sin(3 * th + 0.7) + 0.022 * math.sin(5 * th + 2.0) + 0.010 * math.sin(11 * th))
def cliff(th):
    deg = math.degrees(th); best = (0.0, 0.0)
    for a, w, hgt in CLIFFS:
        d = (deg - a + 180) % 360 - 180; g = math.exp(-(d / w) ** 2)
        if g > best[0]: best = (g, hgt * HS)
    return best

# ---------------------------------------------------------------- chemin (plan)
raw = spline(CP)
cum = [0.0]
for i in range(1, len(raw) + 1): cum.append(cum[-1] + (raw[i % len(raw)] - raw[i - 1]).length)
L = cum[-1]
def at(s):
    s %= L; i = bisect.bisect_right(cum, s) - 1
    seg = cum[i + 1] - cum[i]; t = (s - cum[i]) / seg if seg > 0 else 0.0
    return raw[i].lerp(raw[(i + 1) % len(raw)], t)
NP = int(L / 0.5); DS = L / NP
P = [at(i * DS) for i in range(NP)]
def tan(i): return (P[(i + 1) % NP] - P[i - 1]).normalized()
def cdist(i, j): d = abs(i - j) % NP; return min(d, NP - d)
kd = KDTree(NP)
for i, p in enumerate(P): kd.insert((p.x, p.y, 0.0), i)
kd.balance()

# ---------------------------------------------------------------- relief
def h_volcano(r):
    if r < 12: return (108.0 + 10.0 * (r / 12.0) ** 2) * HS
    t = max(0.0, 1.0 - (r - 12.0) / (95.0 * K)); return 120.0 * HS * t * t
def mountain(x, y, cx, cy, h, R, p):
    d = math.hypot(x - cx, y - cy)
    if d >= R * 1.3: return 0.0
    d *= 1.0 + 0.28 * noise.noise(Vector((x / 30.0, y / 30.0, cx / 50.0)))
    if d >= R: return 0.0
    t = 1 - d / R
    prof = ss(0.0, 1.0, t) ** 0.75 * (0.75 + 0.25 * t)      # pied évasé, flancs, sommet arrondi
    rg = 1.0 - abs(noise.noise(Vector((x / 17.0, y / 17.0, 3.1 + cy / 40.0))))
    rg2 = 1.0 - abs(noise.noise(Vector((x / 8.0, y / 8.0, 6.7))))
    return h * prof ** p * (0.70 + 0.30 * rg + 0.10 * rg2 * t)
def ridge(x, y, p0, p1, h0, h1, w):
    ax, ay = p0; vx, vy = p1[0] - ax, p1[1] - ay; L2 = vx * vx + vy * vy
    t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / L2))
    d = math.hypot(x - (ax + vx * t), y - (ay + vy * t))
    d *= 1.0 + 0.25 * noise.noise(Vector((x / 24.0, y / 24.0, 8.0)))
    return 0.0 if d >= w else lerp(h0, h1, t) * (1 - d / w) ** 1.4
def relief(x, y):
    f = 0.0
    for m in MTN: f = max(f, mountain(x, y, *m))
    for rd in RIDGES: f = max(f, ridge(x, y, *rd))
    return f

def h_nat(x, y):
    r = math.hypot(x, y); th = math.atan2(y, x)
    d = coast_r(th) - r
    cg, chh = cliff(th)
    hb = -3.5 + 5.3 * ss(-16, 14, d) + 0.04 * max(0.0, d - 14)
    hc = -3.5 + (3.5 + chh) * ss(-4, 4, d)
    h = lerp(hb, hc, cg)
    # hautes terres : plateau ondulé et crêtes, plus bas près du chemin (vallées)
    _, _, dp = kd.find((x, y, 0.0))
    val = 0.35 + 0.65 * ss(10, 60, dp)
    n1 = noise.noise(Vector((x / 70.0, y / 70.0, 1.7)))
    rg = (1.0 - abs(noise.noise(Vector((x / 45.0, y / 45.0, 5.3))))) ** 2
    rg3 = (1.0 - abs(noise.noise(Vector((x / 22.0, y / 22.0, 9.1))))) ** 3
    hl = (20.0 + 10.0 * n1 + 22.0 * rg + 8.0 * rg3) * HS * ss(18, 75, d) * val
    h += max(0.0, hl - max(0.0, h - 3.0) * 0.5)
    h = max(h, h_volcano(math.hypot(x - VX, y - VY)), relief(x, y))
    h += 1.2 * noise.noise(Vector((x / 16.0, y / 16.0, 0.5))) * ss(10, 30, d)
    return h

# ---------------------------------------------------------------- altitude du chemin
def csmooth(z, h):
    n = len(z); ext = z[-h:] + z + z[:h]; ps = [0.0]
    for v in ext: ps.append(ps[-1] + v)
    w = 2 * h + 1
    return [(ps[i + w] - ps[i]) / w for i in range(n)]
def lipschitz(z, g):
    n = len(z); st = g * DS; lo = z[:]; hi = z[:]
    for _ in range(3):
        for i in range(n): lo[i] = min(lo[i], lo[i - 1] + st)
        for i in range(n - 1, -1, -1): lo[i] = min(lo[i], lo[(i + 1) % n] + st)
        for i in range(n): hi[i] = max(hi[i], hi[i - 1] - st)
        for i in range(n - 1, -1, -1): hi[i] = max(hi[i], hi[(i + 1) % n] - st)
    return [(a + b) / 2 for a, b in zip(lo, hi)]

ZN = [h_nat(p.x, p.y) for p in P]
Z = csmooth(csmooth(ZN, 40), 40)
Z = [max(1.7, z) for z in Z]
Z = csmooth(lipschitz(Z, GRADE), 10)
Z = [max(1.7, z) for z in Z]
grades = [abs(Z[(i + 4) % NP] - Z[i]) / (4 * DS) for i in range(NP)]
log("chemin: longueur %.1f m, ecart entre cases %.2f m (centre a centre %.2f m)" % (L, L / N_CASES - 4.0, L / N_CASES))
log("chemin: altitude min %.1f max %.1f, pente max %.1f %%" % (min(Z), max(Z), 100 * max(grades)))
cutfill = [a - b for a, b in zip(Z, ZN)]
log("chemin: tranchee max %.1f m, remblai max %.1f m" % (-min(cutfill), max(cutfill)))
marg = [coast_r(math.atan2(p.y, p.x)) - p.length for p in P]
log("chemin: distance mini a la cote %.1f m" % min(marg))
log("chemin: distance mini au volcan %.1f m" % min(math.hypot(p.x - VX, p.y - VY) for p in P))
for j, p in enumerate(CP):
    _, i, _ = kd.find((p[0], p[1], 0.0))
    log("  point %d (%.0f, %.0f): altitude %.1f, terrain %.1f, cote a %.0f m" % (j, p[0], p[1], Z[i], ZN[i], marg[i]))

# emplacements
S = L / N_CASES
EI = [int(round(k * S / DS)) % NP for k in range(N_CASES)]
target = Vector(k2(BRIDGE_D))
kb = min((k for k in range(N_CASES) if k % 13), key=lambda k: (P[EI[k]] - target).length)
ib = EI[kb]; PB = P[ib]; ZB = Z[ib]
log("pont: emplacement %d en (%.1f, %.1f), altitude %.1f" % (kb + 1, PB.x, PB.y, ZB))

# ---------------------------------------------------------------- rivière
tb = tan(ib); nb = Vector((tb.y, -tb.x))            # vers l'extérieur de la boucle (côté mer)
if (PB + nb * 10 - Vector((VX, VY))).length < (PB - Vector((VX, VY))).length: nb = -nb
src = PB - nb * 24.0     # source au pied du volcan
zr = ZB - 6.0
pts = [(src.x, src.y, h_nat(src.x, src.y) - 0.8, 1.5), (PB.x - nb.x * 14, PB.y - nb.y * 14, None, 2.0),
       (PB.x, PB.y, zr, 2.4), (PB.x + nb.x * 10, PB.y + nb.y * 10, zr - 0.4, 2.5)]
# vers la côte : on suit la direction nb en tournant doucement, jusqu'à 3 m du bord
q = Vector(pts[-1][:2]); dirv = nb.copy(); zq = pts[-1][2]
for k in range(200):
    dirv = (dirv + Vector((1.0, -0.35)).normalized() * 0.08).normalized()
    q = q + dirv * 6.0
    side = Vector((-dirv.y, dirv.x)) * (7.0 * math.sin(k * 0.55) * min(1.0, k / 3))   # méandres
    qq = q + side
    zq = max(3.0, min(zq - 0.12, h_nat(qq.x, qq.y) - 0.6))
    if coast_r(math.atan2(qq.y, qq.x)) - qq.length < 3.0: break
    pts.append((qq.x, qq.y, zq, 2.6 + 0.4 * min(1.0, len(pts) / 12)))
nside = Vector((-nb.y, nb.x))
pts[1] = (pts[1][0] + nside.x * 5, pts[1][1] + nside.y * 5, lerp(pts[0][2], zr, 0.6), 2.0)
pts[0] = (pts[0][0] - nside.x * 4, pts[0][1] - nside.y * 4, pts[0][2], pts[0][3])
RKEY = pts
RP, RZ, RW, RSEG = [], [], [], []
for a in range(len(RKEY) - 1):
    x0, y0, z0, w0 = RKEY[a]; x1, y1, z1, w1 = RKEY[a + 1]
    m = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.5))
    for s in range(m):
        t = s / m
        RP.append(Vector((lerp(x0, x1, t), lerp(y0, y1, t)))); RZ.append(lerp(z0, z1, t)); RW.append(lerp(w0, w1, t)); RSEG.append(a)
RP.append(Vector(RKEY[-1][:2])); RZ.append(RKEY[-1][2]); RW.append(RKEY[-1][3]); RSEG.append(len(RKEY) - 2)
kdr = KDTree(len(RP))
for i, p in enumerate(RP): kdr.insert((p.x, p.y, 0.0), i)
kdr.balance()
log("riviere: source %.1f m, sous le pont %.1f m (%.1f m sous le chemin), arrivee sur la falaise %.1f m" % (RKEY[0][2], zr, ZB - zr, RKEY[-1][2]))

# clairières à dés
CLR = []
for j, k in enumerate([6 + 13 * n for n in range(J)]):
    best = None
    for kk in (k, k + 1, k - 1, k + 2, k - 2):
        i = EI[kk % N_CASES]; t = tan(i); nrm = Vector((-t.y, t.x))
        for side in (1, -1):
            c = P[i] + nrm * side * 10.0
            sc = abs(h_nat(c.x, c.y) - Z[i]) + abs(kk - k) * 0.5
            if coast_r(math.atan2(c.y, c.x)) - c.length < 20: sc += 100
            if (c - PB).length < 25: sc += 100
            _, ri, dr = kdr.find((c.x, c.y, 0))
            if dr < 12: sc += 100
            if best is None or sc < best[0]: best = (sc, c, Z[i], kk)
    CLR.append((best[1].x, best[1].y, best[2]))
    log("zone de des %d: pres de l'emplacement %d, (%.1f, %.1f), altitude %.1f, ecart terrain %.1f" % (j + 1, best[3] % N_CASES + 1, best[1].x, best[1].y, best[2], best[0]))

def h_final(x, y):
    h = h_nat(x, y)
    _, i, d = kd.find((x, y, 0.0)); zp = Z[i]
    if d < 3.2: h = zp - 0.15
    elif d < 27.2:
        F = min(24.0, max(6.0, abs(h - zp) * 1.6))
        if d < 3.2 + F: h = lerp(zp - 0.15, h, ss(3.2, 3.2 + F, d))
    for cx, cy, cz in CLR:
        d = math.hypot(x - cx, y - cy)
        if d < 6.0: h = cz - 0.12
        elif d < 16.0:
            F = min(10.0, max(4.0, abs(h - cz) * 1.4))
            if d < 6.0 + F: h = lerp(cz - 0.12, h, ss(6.0, 6.0 + F, d))
    _, i, d = kdr.find((x, y, 0.0)); zs = RZ[i]; W = RW[i]
    if d < W: h = min(h, zs - 0.25 - 0.9 * (1 - (d / W) ** 2))
    elif d < W + 4.0: h = min(h, lerp(zs + 0.15, h, ss(W, W + 4.0, d)))
    return h

# ---------------------------------------------------------------- sol
STEP = 1.8; EXT = max(CA, CB) + 45.0     # grille du sol plus fine (v5 : 2,5 m avant)
ng = int(2 * EXT / STEP) + 1
rnd = random.Random(5)
bm = bmesh.new(); G = []
for j in range(ng):
    row = []
    for i in range(ng):
        x = -EXT + i * STEP; y = -EXT + j * STEP
        if 0 < i < ng - 1 and 0 < j < ng - 1:
            x += rnd.uniform(-0.55, 0.55); y += rnd.uniform(-0.55, 0.55)
        r = math.hypot(x, y)
        z = -4.0 if r > coast_r(math.atan2(y, x)) + 30 else h_final(x, y)
        row.append(bm.verts.new((x, y, z)))
    G.append(row)
for j in range(ng - 1):
    for i in range(ng - 1):
        a, b, c, d = G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]
        if max(a.co.z, b.co.z, c.co.z, d.co.z) < -1.8: continue
        tris = ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))
        for t in tris: bm.faces.new(t)
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
SOL_MATS = [M_SABLE, M_SNOIR, M_HERBE, M_HFONCE, M_HCLAIRE, M_FALAISE, M_VOLC, M_CHEMIN, M_HBASSE, M_FOND, M_SOMMET]
bm.faces.ensure_lookup_table(); bm.faces.index_update()
FACE_MAT = []
RV_ROCK, RV_GRASS = 50.0 * K, 64.0 * K
for f in bm.faces:
    f.normal_update(); c = f.calc_center_median(); nz = f.normal.z
    r = math.hypot(c.x, c.y); th = math.atan2(c.y, c.x); dco = coast_r(th) - r
    rv = math.hypot(c.x - VX, c.y - VY)
    _, _, dp = kd.find((c.x, c.y, 0.0))
    if c.z < -0.3: mi = 9
    elif dp < 3.6: mi = 7
    elif rv < RV_GRASS and nz < 0.55 and c.z > 25 * HS: mi = 6
    elif nz < 0.40: mi = 5
    elif c.z > 62 * HS: mi = 10
    elif nz < 0.62: mi = 3
    elif (dco < 15 and c.z < 3.0) or c.z < 0.9: mi = 1 if 1.0 < th < 2.1 else 0
    elif rv < RV_ROCK: mi = 6
    elif rv < RV_GRASS: mi = 8
    elif relief(c.x, c.y) > 30 * HS: mi = 4
    elif any(math.hypot(c.x - a, c.y - b) < 6.5 for a, b, _ in CLR): mi = 4
    else: mi = 3 if noise.noise(Vector((c.x / 35, c.y / 35, 2.0))) > 0.12 else 2
    f.material_index = mi; FACE_MAT.append(mi)
bvh = BVHTree.FromBMesh(bm)
me = bpy.data.meshes.new("Sol_ile_v5"); bm.to_mesh(me); bm.free()
for m in SOL_MATS: me.materials.append(m)
sol = bpy.data.objects.new("Sol_ile_v5", me); C_SOL.objects.link(sol)
log("sol: %d sommets, %d faces, altitude max %.1f m" % (len(me.vertices), len(me.polygons), max(v.co.z for v in me.vertices)))
log("ile: %.0f x %.0f m environ" % (2 * CA, 2 * CB))
def ground(x, y):
    hit = bvh.ray_cast(Vector((x, y, 400.0)), Vector((0, 0, -1)))
    return hit if hit[0] is not None else None
# plus hautes montagnes (hors volcan)
tops = []
for (x, y, h, R, p) in MTN:
    g = ground(x, y); tops.append(g[0].z if g else 0)
log("montagnes: sommets " + ", ".join("%.0f" % t for t in sorted(tops, reverse=True)) + " m ; volcan %.0f m" % max(v.co.z for v in me.vertices))

# ---------------------------------------------------------------- chemin, cases, pont
bm = bmesh.new(); rows = []
for i in range(0, NP, 4):
    p = P[i]; t = tan(i); nrm = Vector((-t.y, t.x)); z = Z[i] + 0.06
    rows.append((bm.verts.new((p.x + nrm.x * 1.9, p.y + nrm.y * 1.9, z)), bm.verts.new((p.x - nrm.x * 1.9, p.y - nrm.y * 1.9, z)), i))
for a in range(len(rows)):
    l1, r1, i1 = rows[a]; l2, r2, i2 = rows[(a + 1) % len(rows)]
    if cdist(i1, ib) * DS < 7.2 and cdist(i2, ib) * DS < 7.2: continue
    bm.faces.new((l1, r1, r2, l2))
me = bpy.data.meshes.new("Chemin_v5"); bm.to_mesh(me); bm.free(); me.materials.append(M_CHEMIN)
C_CHEMIN.objects.link(bpy.data.objects.new("Chemin_v5", me))

def boxes_mesh(name, boxes, m):
    bm = bmesh.new()
    for (x0, x1, y0, y1, z0, z1) in boxes:
        res = bmesh.ops.create_cube(bm, size=1.0)
        for v in res["verts"]:
            v.co.x = x0 if v.co.x < 0 else x1; v.co.y = y0 if v.co.y < 0 else y1; v.co.z = z0 if v.co.z < 0 else z1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); return me
ME_CASE = boxes_mesh("Case_v5", [(-1.15, 1.15, -2.0, 2.0, 0.0, 0.25)], mat("Ile_Case_Neutre"))
ME_DEP = boxes_mesh("Case_depart_v5", [(-1.15, 1.15, -2.0, 2.0, 0.0, 0.25)], mat("Ile_Case_Depart_Bleu"))
def orient(i):
    t = tan(i); g = (Z[(i + 2) % NP] - Z[i - 2]) / (4 * DS)
    return (math.atan(g), 0.0, math.atan2(t.y, t.x) - math.pi / 2)
for k in range(N_CASES):
    i = EI[k]; nm = "Emplacement_%02d" % (k + 1)
    if k % 13 == 0: nm += "_D%d" % (k // 13 + 1)
    if k == kb: nm += "_Pont"
    ob = bpy.data.objects.new(nm, ME_DEP if k % 13 == 0 else ME_CASE)
    ob.location = (P[i].x, P[i].y, Z[i] + 0.06); ob.rotation_euler = orient(i); ob["emplacement"] = k + 1
    C_EMP.objects.link(ob)
me = boxes_mesh("Pont_v5", [(-3.25, 3.25, -7.0, 7.0, -0.7, 0.0), (-3.25, -2.95, -7.0, 7.0, 0.0, 0.9), (2.95, 3.25, -7.0, 7.0, 0.0, 0.9),
                            (-3.4, -2.8, -7.4, -6.6, -7.0, 1.2), (2.8, 3.4, -7.4, -6.6, -7.0, 1.2), (-3.4, -2.8, 6.6, 7.4, -7.0, 1.2), (2.8, 3.4, 6.6, 7.4, -7.0, 1.2)], M_BOIS)
pont = bpy.data.objects.new("Pont_v5", me); pont.location = (PB.x, PB.y, ZB + 0.06); pont.rotation_euler = orient(ib); C_PONT.objects.link(pont)
for j, (cx, cy, cz) in enumerate(CLR):
    e = bpy.data.objects.new("Zone_des_%d" % (j + 1), None); e.empty_display_type = 'PLAIN_AXES'; e.empty_display_size = 3.0
    e.location = (cx, cy, cz); C_DES.objects.link(e)

# ---------------------------------------------------------------- eau
def ring_mesh(name, rin, rout, z, m, seg=180, gaps=(), jit=0.0):
    bm = bmesh.new(); vs = []; rj = random.Random(11)
    for s in range(seg):
        th = 2 * math.pi * s / seg; u = (math.cos(th), math.sin(th)); e = rj.uniform(-jit, jit)
        vs.append((bm.verts.new((u[0] * (rin(th) - e), u[1] * (rin(th) - e), z)), bm.verts.new((u[0] * (rout(th) + e), u[1] * (rout(th) + e), z)), th))
    for s in range(seg):
        a, b, th = vs[s]; c, d, _ = vs[(s + 1) % seg]
        deg = math.degrees(th) % 360
        if any(g0 <= deg <= g1 for g0, g1 in gaps): continue
        bm.faces.new((a, c, d, b))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); C_EAU.objects.link(ob); return ob
def reef_r(th): return coast_r(th) + 40 + 5 * math.sin(3 * th + 0.7)
ring_mesh("Mer_v5", lambda t: reef_r(t) - 3.0, lambda t: 2000.0, 0.0, M_MER, seg=160)
ring_mesh("Lagon_v5", lambda t: 0.0, reef_r, 0.12, M_LAGON, seg=160)
ring_mesh("Lagon_clair_v5", lambda t: coast_r(t) - 8, lambda t: coast_r(t) + 13, 0.22, M_LAGON2, seg=160)
ring_mesh("Recif_v5", lambda t: reef_r(t) - 1.5, lambda t: reef_r(t) + 2.0, 0.4, M_ECUME, seg=220, gaps=((90, 100), (176, 185)), jit=0.7)

def ribbon(name, pts, m_of_seg, mats, coll):
    bm = bmesh.new(); rows = []
    for a, (p, z, w) in enumerate(pts):
        q = pts[min(a + 1, len(pts) - 1)][0] - pts[max(a - 1, 0)][0]
        q = q.normalized() if q.length > 0 else Vector((1, 0)); nrm = Vector((-q.y, q.x))
        rows.append((bm.verts.new((p.x + nrm.x * w, p.y + nrm.y * w, z)), bm.verts.new((p.x - nrm.x * w, p.y - nrm.y * w, z))))
    for a in range(len(rows) - 1):
        f = bm.faces.new((rows[a][0], rows[a][1], rows[a + 1][1], rows[a + 1][0])); f.material_index = m_of_seg(a)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob); return ob
def disc(name, x, y, z, r, m, coll, seg=10):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=seg, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); ob.location = (x, y, z); coll.objects.link(ob); return ob
def falls(start, u, w, name):
    """Cascade : ruban qui suit la paroi depuis start dans la direction u, jusqu'à la mer."""
    cpts = []; p = Vector(start)
    for s in range(80):
        g = ground(p.x, p.y)
        if g is None: break
        cpts.append((p.copy(), max(g[0].z, -0.2) + 0.45, w))
        if g[0].z < -0.2: break
        p = p + u * 1.0
    ribbon(name, cpts, lambda a: 0, [M_CASC], C_EAU)
    disc("Ecume_" + name, cpts[-1][0].x + u.x, cpts[-1][0].y + u.y, 0.1, w * 2.4, M_ECUME, C_EAU)
    return cpts[0][1]

# rivière : torrent depuis le volcan, gorge sous le pont, puis cascade dans la mer
idx = list(range(0, len(RP), 3)) + [len(RP) - 1]
rpts = [(RP[i], RZ[i], RW[i] * 0.9) for i in idx]
ribbon("Riviere_v5", rpts, lambda a: 0, [M_RIV], C_EAU)
u = (RP[-1] - RP[-8]).normalized()
h1 = falls(RP[-1], u, 2.3, "Cascade_riviere_v5")
log("cascade de la riviere: %.1f m" % h1)
st2 = Vector(k2(CASC2_D)); u2 = Vector((math.cos(math.atan2(st2.y, st2.x)), math.sin(math.atan2(st2.y, st2.x))))
# petit torrent qui descend de la montagne nord-ouest jusqu'au bord de la falaise
tp = []
for s in range(0, 30, 2):
    p = st2 - u2 * (30 - s); g = ground(p.x, p.y)
    if g: tp.append((p, g[0].z + 0.35, 1.1))
if len(tp) > 2: ribbon("Torrent_nord_ouest_v5", tp, lambda a: 0, [M_RIV], C_EAU)
h2 = falls(st2, u2, 1.5, "Cascade_nord_ouest_v5")
log("cascade nord-ouest: %.1f m" % h2)

# ---------------------------------------------------------------- volcan
disc("Lave_cratere_v5", VX, VY, 108.0 * HS + 1.3, 8.5, M_LAVE, C_VOLC, seg=24)
for j, ang in enumerate((25, 150)):
    pts = []; a0 = math.radians(ang)
    for s in range(0, 22):
        r = 11.5 + s * 2.0; a = a0 + 0.08 * math.sin(s / 2.0)
        x, y = VX + r * math.cos(a), VY + r * math.sin(a); g = ground(x, y)
        pts.append((Vector((x, y)), (g[0].z if g else h_nat(x, y)) + 0.3, lerp(1.9, 0.7, s / 21)))
    ribbon("Coulee_lave_%d_v5" % (j + 1), pts, lambda a: 0, [M_LAVE], C_VOLC)
bm = bmesh.new(); rf = random.Random(3)
for s in range(70):
    t = (s / 69.0) ** 0.8
    spread = 2.0 + 9.0 * t
    cx = VX + 55 * t * t + rf.uniform(-spread, spread); cy = VY + 16 * t * t + rf.uniform(-spread, spread) * 0.6
    cz = 113 * HS + t * 75 + rf.uniform(-spread, spread) * 0.4
    rad = (1.6 + t * 5.5) * rf.uniform(0.6, 1.2)
    mtx = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((1.0, rf.uniform(0.8, 1.1), rf.uniform(0.6, 0.85), 1.0))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad, matrix=mtx)
me = bpy.data.meshes.new("Fumee_v5"); bm.to_mesh(me); bm.free(); me.materials.append(M_FUMEE)
C_VOLC.objects.link(bpy.data.objects.new("Fumee_v5", me))

# ---------------------------------------------------------------- végétation
# Modèles de décor plus détaillés (v5) : environ 5 à 10 fois plus de polygones que les formes de la v2,
# mêmes tailles et mêmes couleurs. Ils restent en facettes (low poly), sans dégradé.
M_TRONC = mat("Ile_Tronc"); M_FEU = mat("Ile_Feuillage"); M_FEU2 = mat("Ile_Feuillage2"); M_PALME = mat("Ile_Palme")
M_FJ = mat("Ile_Fleur_jaune"); M_FR = mat("Ile_Fleur_rouge")
rp = random.Random(21)
def tube(bm, pts, radii, seg, mi):
    rings = []
    for k, (p, r) in enumerate(zip(pts, radii)):
        p = Vector(p); d = (Vector(pts[min(k + 1, len(pts) - 1)]) - Vector(pts[max(k - 1, 0)])).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * s / seg) + b * math.sin(2 * math.pi * s / seg)) * r) for s in range(seg)])
    for k in range(len(rings) - 1):
        for s in range(seg):
            f = bm.faces.new((rings[k][s], rings[k][(s + 1) % seg], rings[k + 1][(s + 1) % seg], rings[k + 1][s])); f.material_index = mi
    f = bm.faces.new(rings[-1]); f.material_index = mi
def blob(bm, c, r, mi, sub=2, sc=(1, 1, 1), jit=0.10):
    res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*sc, 1.0)))
    for v in res["verts"]:
        v.co += Vector((rp.uniform(-1, 1), rp.uniform(-1, 1), rp.uniform(-1, 1))) * r * jit
    for f in {f for v in res["verts"] for f in v.link_faces}: f.material_index = mi
def leaf(bm, base, ang, L, rise, droop, w, segs, mi, fold=0.10):
    d = Vector((math.cos(ang), math.sin(ang), 0.0)); n = Vector((-d.y, d.x, 0.0)); rows = []
    for i in range(segs + 1):
        t = i / segs
        c = Vector(base) + d * L * t + Vector((0, 0, L * (rise * t - droop * t * t)))
        ww = w * (math.sin(math.pi * min(1.0, t * 1.15)) ** 0.6 if t > 0 else 0.15) + 0.02
        rows.append((bm.verts.new(c + n * ww - Vector((0, 0, fold * ww))), bm.verts.new(c), bm.verts.new(c - n * ww - Vector((0, 0, fold * ww)))))
    for i in range(segs):
        for a, b in ((0, 1), (1, 2)):
            f = bm.faces.new((rows[i][a], rows[i][b], rows[i + 1][b], rows[i + 1][a])); f.material_index = mi
def proto(name, mats, build):
    bm = bmesh.new(); build(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); C_PROTO.objects.link(ob); return ob

def b_rond(bm):
    tube(bm, [(0, 0, -0.4), (0.12, 0.0, 1.6), (0.10, 0.12, 3.2), (0.0, 0.05, 4.6)], [0.40, 0.33, 0.28, 0.22], 8, 0)
    for c, r in (((0, 0, 5.7), 2.1), ((1.0, 0.6, 5.0), 1.5), ((-0.9, -0.5, 5.2), 1.6), ((0.2, -0.5, 6.7), 1.4), ((-0.4, 0.8, 6.3), 1.3)):
        blob(bm, c, r, 1)
def b_haut(bm):
    tube(bm, [(0, 0, -0.4), (0.1, 0.05, 2.5), (0.0, 0.15, 5.0), (-0.1, 0.1, 7.2), (0.0, 0.0, 9.0)], [0.44, 0.36, 0.30, 0.25, 0.18], 8, 0)
    tube(bm, [(0.05, 0.1, 6.0), (0.9, 0.3, 7.0)], [0.14, 0.08], 6, 0)
    for c, r in (((0, 0, 8.3), 1.9), ((0, 0.1, 9.9), 1.6), ((0, 0, 11.2), 1.1), ((1.1, 0.3, 7.3), 1.2), ((-0.9, -0.4, 7.7), 1.1)):
        blob(bm, c, r, 1)
def b_parasol(bm):
    tube(bm, [(0, 0, -0.4), (0.15, 0.05, 2.0), (0.45, 0.15, 4.0), (0.75, 0.3, 5.6)], [0.40, 0.33, 0.27, 0.22], 8, 0)
    top = Vector((0.75, 0.3, 5.6))
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.4; e = top + Vector((1.9 * math.cos(a), 1.9 * math.sin(a), 1.0))
        tube(bm, [top, e], [0.16, 0.09], 6, 0)
        blob(bm, e + Vector((0, 0, 0.4)), 1.5, 1, sc=(1, 1, 0.45))
    blob(bm, top + Vector((0, 0, 1.6)), 2.9, 1, sc=(1, 1, 0.42))
def b_palmier(bm):
    pts = [(0.9 * (k / 7) ** 2, 0.0, 6.4 * k / 7 - 0.4) for k in range(8)]
    tube(bm, pts, [0.30 - 0.012 * k + (0.03 if k % 2 else 0) for k in range(8)], 7, 0)
    tp = Vector(pts[-1])
    for k in range(9):
        a = 2 * math.pi * k / 9 + rp.uniform(-0.15, 0.15)
        leaf(bm, tp, a, rp.uniform(3.2, 3.8), 0.55, 1.15, 0.42, 6, 1, fold=0.25)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        blob(bm, tp + Vector((0.28 * math.cos(a), 0.28 * math.sin(a), -0.3)), 0.2, 0, sub=1, jit=0.05)
def b_fougere(bm):
    for k in range(11):
        a = 2 * math.pi * k / 11 + rp.uniform(-0.2, 0.2)
        leaf(bm, (0, 0, 0), a, rp.uniform(1.2, 1.5), 1.6, 1.7, 0.24, 4, 0, fold=0.15)
def b_rocher(bm):
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.35)
    for v in res["verts"]:
        k = 1.0 + 0.22 * noise.noise(v.co * 0.9 + Vector((3.3, 1.1, 0.7)))
        v.co = Vector((v.co.x * k, v.co.y * k * 0.92, max(-0.5, v.co.z * k * 0.78)))
def b_fleurs(bm):
    for c in ((0, 0, 0.45), (0.35, 0.2, 0.4), (-0.3, 0.25, 0.38), (0.05, -0.35, 0.42)):
        blob(bm, c, 0.5, 0, sub=1, jit=0.12)
    for k in range(10):
        a = 2 * math.pi * k / 10 + rp.uniform(-0.2, 0.2); r = rp.uniform(0.25, 0.6)
        blob(bm, (r * math.cos(a), r * math.sin(a), 0.75 + rp.uniform(0, 0.25)), 0.13, 1, sub=1, jit=0.05)
def b_touffe(bm):
    for k in range(14):
        a = 2 * math.pi * k / 14 + rp.uniform(-0.2, 0.2)
        leaf(bm, (0.1 * math.cos(a), 0.1 * math.sin(a), 0), a, rp.uniform(0.6, 0.9), 2.2, 1.1, 0.07, 3, 0, fold=0.0)

PR = {"Proto2_Arbre_rond": proto("Proto6_Arbre_rond", [M_TRONC, M_FEU], b_rond),
      "Proto2_Arbre_haut": proto("Proto6_Arbre_haut", [M_TRONC, M_FEU2], b_haut),
      "Proto2_Arbre_parasol": proto("Proto6_Arbre_parasol", [M_TRONC, M_FEU], b_parasol),
      "Proto2_Palmier": proto("Proto6_Palmier", [M_TRONC, M_PALME], b_palmier),
      "Proto2_Fougere": proto("Proto6_Fougere", [M_PALME], b_fougere),
      "Proto2_Rocher": proto("Proto6_Rocher", [M_ROCHE], b_rocher),
      "Proto2_Fleurs_rouges": proto("Proto6_Fleurs_rouges", [M_FEU2, M_FR], b_fleurs),
      "Proto2_Fleurs_jaunes": proto("Proto6_Fleurs_jaunes", [M_FEU2, M_FJ], b_fleurs),
      "Proto5_Touffe": proto("Proto6_Touffe", [M_TOUFFE], b_touffe)}
log("modeles de decor: " + ", ".join("%s=%d faces" % (o.name.split("_", 1)[1], len(o.data.polygons)) for o in PR.values()))
C_PROTO.hide_render = True; C_PROTO.hide_viewport = True
PMIN = {n: min(v.co.z for v in o.data.vertices) * o.scale.z for n, o in PR.items()}
BIG = {"Proto2_Arbre_rond", "Proto2_Arbre_haut", "Proto2_Arbre_parasol", "Proto2_Palmier"}
COUNT = {}
def place(pn, x, y, z, s, yaw, tilt=0.0, u=None, coll=C_VEG):
    pr = PR[pn]; nm = pn.split("_", 1)[1] + "_v5"
    ob = bpy.data.objects.new(nm, pr.data)
    R = Matrix.Rotation(yaw, 4, 'Z')
    if tilt and u: R = Matrix.Rotation(tilt, 4, Vector((-u[1], u[0], 0.0))) @ R
    sc = Vector(pr.scale) * s
    ob.matrix_world = Matrix.Translation((x, y, z - PMIN[pn] * s - 0.15 * s)) @ R @ Matrix.Diagonal(sc.to_4d())
    coll.objects.link(ob); COUNT[pn] = COUNT.get(pn, 0) + 1; return ob

cascades = [Vector(RP[-1]), st2]
rv_ = random.Random(77)
NG = int(EXT / 3.0)
for gx in range(-NG, NG + 1):
    for gy in range(-NG, NG + 1):
        x = gx * 3.0 + rv_.uniform(-1.3, 1.3); y = gy * 3.0 + rv_.uniform(-1.3, 1.3)
        r = math.hypot(x, y); th = math.atan2(y, x); dco = coast_r(th) - r
        a = rv_.random(); b = rv_.random(); yaw = rv_.uniform(0, 6.283)
        if dco < -25: continue
        g = ground(x, y)
        if g is None: continue
        loc, nor, fi, _ = g; z = loc.z
        if z < 0.6 or FACE_MAT[fi] == 7: continue
        _, _, dp = kd.find((x, y, 0.0))
        if dp < 4.2: continue
        _, ri, dr = kdr.find((x, y, 0.0))
        if dr < RW[ri] + 2.5: continue
        if any(math.hypot(x - cx, y - cy) < 8.5 for cx, cy, _ in CLR): continue
        if (Vector((x, y)) - PB).length < 11: continue
        if any((Vector((x, y)) - c).length < 9 for c in cascades): continue
        u = (math.cos(th), math.sin(th))
        rvv = math.hypot(x - VX, y - VY)
        if dco < 17 and z < 4.5:
            p = 0.10 if FACE_MAT[fi] == 1 else 0.27
            if a < p: place("Proto2_Palmier", x, y, z, rv_.uniform(0.85, 1.25), yaw, rv_.uniform(0.15, 0.45), u)
            elif a < p + 0.03: place("Proto2_Rocher", x, y, z, rv_.uniform(0.4, 1.0), yaw)
            continue
        if nor.z < 0.6:
            if a < 0.05: place("Proto2_Rocher", x, y, z, rv_.uniform(0.5, 1.3), yaw)
            continue
        if rvv < RV_ROCK or z > 62 * HS:
            if a < 0.03: place("Proto2_Rocher", x, y, z, rv_.uniform(0.6, 1.4), yaw)
            elif z > 62 * HS and a < 0.10: place("Proto5_Touffe", x, y, z, rv_.uniform(0.8, 1.3), yaw)
            continue
        if rvv < RV_GRASS:
            if a < 0.10: place("Proto5_Touffe", x, y, z, rv_.uniform(0.8, 1.4), yaw)
            elif a < 0.14: place("Proto2_Fougere", x, y, z, rv_.uniform(0.7, 1.1), yaw)
            continue
        if relief(x, y) > 30 * HS:      # flancs et crêtes des montagnes : herbes, fougères, quelques arbres
            if a < 0.22: place("Proto5_Touffe", x, y, z, rv_.uniform(0.8, 1.5), yaw)
            elif a < 0.32: place("Proto2_Fougere", x, y, z, rv_.uniform(0.8, 1.2), yaw)
            elif a < 0.40 and dp > 6.5: place("Proto2_Arbre_haut", x, y, z, rv_.uniform(0.8, 1.1), yaw)
            continue
        n1 = noise.noise(Vector((x / 40.0, y / 40.0, 7.3)))
        dens = 0.30 + 0.32 * n1
        if n1 < -0.22: dens *= 0.25
        if a > dens: continue
        pn = ("Proto2_Arbre_rond" if b < 0.22 else "Proto2_Arbre_haut" if b < 0.40 else "Proto2_Arbre_parasol" if b < 0.55 else
              "Proto2_Palmier" if b < 0.63 else "Proto2_Fougere" if b < 0.83 else "Proto2_Fleurs_rouges" if b < 0.90 else
              "Proto2_Fleurs_jaunes" if b < 0.96 else "Proto2_Rocher")
        if pn in BIG and dp < 6.5: pn = "Proto2_Fougere"
        place(pn, x, y, z, rv_.uniform(0.8, 1.25) if pn in BIG else rv_.uniform(0.8, 1.3), yaw)
for k in range(16):
    th = rv_.uniform(0, 6.283); rr = coast_r(th) + rv_.uniform(4, 30)
    place("Proto2_Rocher", rr * math.cos(th), rr * math.sin(th), -0.6, rv_.uniform(1.5, 3.0), rv_.uniform(0, 6.283))
log("vegetation:", ", ".join("%s=%d" % (k.split("_", 1)[1], v) for k, v in sorted(COUNT.items())), "total", sum(COUNT.values()))

# ---------------------------------------------------------------- motu (petite île)
tm = math.radians(300); rm = reef_r(tm) + 10.0; MC = Vector((rm * math.cos(tm), rm * math.sin(tm)))
ang = tm + math.pi / 2
bm = bmesh.new(); top, low = [], []
for s in range(32):
    a = 2 * math.pi * s / 32; j = 1.0 + 0.06 * math.sin(3 * a)
    top.append(bm.verts.new((36 * j * math.cos(a), 20 * j * math.sin(a), 1.0)))
    low.append(bm.verts.new((44 * j * math.cos(a), 27 * j * math.sin(a), -0.6)))
bm.faces.new(top)
for s in range(32): bm.faces.new((low[s], low[(s + 1) % 32], top[(s + 1) % 32], top[s]))
me = bpy.data.meshes.new("Petite_ile_v5"); bm.to_mesh(me); bm.free(); me.materials.append(M_SABLE)
motu = bpy.data.objects.new("Petite_ile_v5", me); motu.location = (MC.x, MC.y, 0.0); motu.rotation_euler = (0, 0, ang); C_MOTU.objects.link(motu)
old = bpy.data.objects.get("Petite_ile.001")
if old:
    old_top = max((old.matrix_world @ v.co).z for v in old.data.vertices)
    for o in bpy.data.collections["Petite_ile_v2"].objects:
        if o.name.startswith("v2_Provisoire_"):
            c = o.copy(); c.name = o.name[3:] + "_v5"
            dxy = Vector((o.location.x - old.location.x, o.location.y - old.location.y)); dxy.rotate(Matrix.Rotation(ang, 2))
            c.location = (MC.x + dxy.x, MC.y + dxy.y, o.location.z - old_top + 1.0); c.rotation_euler.z += ang
            C_MOTU.objects.link(c)
for s in range(18):
    a = 2 * math.pi * s / 18 + rv_.uniform(-0.12, 0.12); f = rv_.uniform(0.55, 0.88)
    lx, ly = 36 * f * math.cos(a), 20 * f * math.sin(a)
    v = Vector((lx, ly)); v.rotate(Matrix.Rotation(ang, 2))
    w = Vector((math.cos(a), math.sin(a))); w.rotate(Matrix.Rotation(ang, 2))
    place("Proto2_Palmier", MC.x + v.x, MC.y + v.y, 1.0, rv_.uniform(0.8, 1.1), rv_.uniform(0, 6.28), rv_.uniform(0.2, 0.4), (w.x, w.y), C_MOTU)

# ---------------------------------------------------------------- vie (formes provisoires)
def copy_obj(src, nm, x, y, z, yaw=None):
    o = bpy.data.objects.get(src)
    if not o: return
    c = o.copy(); c.name = nm; c.location = (x, y, z)
    if yaw is not None: c.rotation_euler.z = yaw
    C_VIE.objects.link(c)
for j, (x, y) in enumerate(((10, -120), (-40, -125), (120, -95))):
    x, y = k2((x, y)); g = ground(x, y)
    copy_obj("v2_Provisoire_Brachiosaure_%d" % (j + 1), "Provisoire_Brachiosaure_%d_v5" % (j + 1), x, y, g[0].z if g else 2.0, rv_.uniform(0, 6.28))
for j, (x, y, z) in enumerate(((VX - 50, VY - 30, 100), (VX + 20, VY + 40, 125), (-70 * K, 12 * K, 110), (VX - 10, VY - 60, 90), (-150 * K, 110 * K, 95))):
    copy_obj("v2_Provisoire_Pterodactyle_%d" % (j + 1), "Provisoire_Pterodactyle_%d_v5" % (j + 1), x, y, z, rv_.uniform(0, 6.28))

# ---------------------------------------------------------------- caméra et vue
if cam:
    cam.location = (360 * SJ, -470 * SJ, 300 * SJ)
    cam.rotation_euler = (Vector((0, -20, 0)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'; cam.data.lens = 30; cam.data.clip_start = 1.0; cam.data.clip_end = 6000; scene.camera = cam
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == 'VIEW_3D':
            for sp in area.spaces:
                if sp.type == 'VIEW_3D':
                    sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.clip_start = 0.5; sp.clip_end = 6000
                    sp.region_3d.view_perspective = 'CAMERA'

if J == 4:
    bpy.ops.wm.save_mainfile()
    log("fichier enregistre : " + bpy.data.filepath)
else:
    dest = os.path.join(os.path.dirname(bpy.data.filepath), "Ile_maquette_%dJ.blend" % J)
    bpy.ops.wm.save_as_mainfile(filepath=dest, compress=True)
    log("fichier enregistre : " + dest)
if sys.argv[-1].endswith(".txt"):
    open(sys.argv[-1], "w", encoding="utf-8").write("\n".join(LOG))
