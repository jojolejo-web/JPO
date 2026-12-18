# Génère l'île à 4 joueurs v4 (plus de relief) dans Ile_maquette.blend (collection Ile_4J_v4).
# Lancement (en arrière-plan) :
#   blender-launcher.exe -b Ile_maquette.blend --python scripts/ile_v4.py -- journal.txt
# Le script refait toute la collection Ile_4J_v4 à chaque lancement.
import bpy, bmesh, math, random, sys, bisect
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

N_CASES = 52
GRADE = 0.095          # pente max visée (10 % au plus)
scene = bpy.context.scene

# ---------------------------------------------------------------- nettoyage
cam = bpy.data.objects.get("Camera_maquette")
if cam:
    for c in list(cam.users_collection): c.objects.unlink(cam)
    scene.collection.objects.link(cam)

def remove_tree(c):
    for ch in list(c.children): remove_tree(ch)
    for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)
if bpy.data.collections.get("Ile_4J_v4"): remove_tree(bpy.data.collections["Ile_4J_v4"])
for me in list(bpy.data.meshes):
    if me.users == 0: bpy.data.meshes.remove(me)

# Les anciennes versions laissent les noms propres à la v4
for ver, cname in (("v1", "Ile_4J_v1"), ("v2", "Ile_4J_v2"), ("v3", "Ile_4J_v3")):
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

root = bpy.data.collections.new("Ile_4J_v4"); scene.collection.children.link(root)
for n in ("Ile_4J_v1", "Ile_4J_v2", "Ile_4J_v3"):
    lc = find_lc(bpy.context.view_layer.layer_collection, n)
    if lc: lc.exclude = True
def sub(name):
    c = bpy.data.collections.new(name); root.children.link(c); return c
C_SOL, C_CHEMIN, C_EMP, C_VOLC, C_EAU = sub("Sol_v4"), sub("Chemin_v4"), sub("Emplacements_v4"), sub("Volcan_v4"), sub("Eau_v4")
C_PONT, C_DES, C_VEG, C_VIE, C_MOTU, C_PROTO = sub("Pont_v4"), sub("Zones_des_v4"), sub("Vegetation_v4"), sub("Vie_v4"), sub("Petite_ile_v4"), sub("Prototypes_v4")
if cam:
    scene.collection.objects.unlink(cam); root.objects.link(cam)

# ---------------------------------------------------------------- matériaux
def mat(name, rgba=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if rgba is not None and name.startswith("Ile3_"): m.diffuse_color = rgba
    return m
M_SABLE = mat("Ile_Sable"); M_HERBE = mat("Ile_Herbe"); M_HCLAIRE = mat("Ile_Herbe_claire")
M_HBASSE = mat("Ile_Herbe_basse"); M_ROCHE = mat("Ile_Roche"); M_VOLC = mat("Ile_Volcan")
M_TERRE = mat("Ile_Terre"); M_FOND = mat("Ile_Fond_marin"); M_RIV = mat("Ile_Riviere")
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
for m in (M_HERBE, M_SABLE, M_LAGON):
    log("couleur", m.name, tuple(round(c, 3) for c in m.diffuse_color))

# ---------------------------------------------------------------- relief
RK = [155, 150, 141, 138, 150, 160, 168, 160, 136, 124, 133, 150]   # rayon de côte tous les 30°
def coast_r(th):
    deg = math.degrees(th) % 360.0
    i = int(deg // 30) % 12; t = (deg - 30 * i) / 30
    p0, p1, p2, p3 = RK[(i - 1) % 12], RK[i], RK[(i + 1) % 12], RK[(i + 2) % 12]
    r = 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    return r + 3.5 * math.sin(7 * th + 1.3) + 2.0 * math.sin(11 * th + 0.4)

def h_volcano(r):
    if r < 12: return 108.0 + 10.0 * (r / 12.0) ** 2
    t = max(0.0, 1.0 - (r - 12.0) / 100.0); return 118.0 * t * t

CONES = [(118, 20, 55, 32, 1.4), (62, 6, 38, 22, 1.4), (140, 28, 42, 20, 1.1), (-35, -66, 30, 24, 1.3),
         (8, 128, 38, 30, 1.4), (22, -70, 22, 18, 1.3), (-140, -70, 22, 18, 1.3)]
def cone(x, y, cx, cy, h, R, p):
    d = math.hypot(x - cx, y - cy)
    return 0.0 if d >= R else h * (1 - d / R) ** p

RIDGES = [((86, 98), (114, 126), 52, 14, 18), ((-62, 72), (-108, 112), 55, 14, 18),
          ((98, -64), (132, -96), 40, 10, 16), ((62, 6), (118, 20), 16, 16, 12)]
def ridge(x, y, p0, p1, h0, h1, w):
    ax, ay = p0; vx, vy = p1[0] - ax, p1[1] - ay; L2 = vx * vx + vy * vy
    t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / L2))
    d = math.hypot(x - (ax + vx * t), y - (ay + vy * t))
    return 0.0 if d >= w else lerp(h0, h1, t) * (0.6 + 0.4 * ss(0.0, 0.3, t)) * (1 - d / w) ** 1.4
def ridge_max(x, y): return max(ridge(x, y, *r) for r in RIDGES[:3])

def xc(y): return -108.0 + 2.5 * math.sin(y / 11.0) + 1.2 * math.sin(y / 4.7 + 1.0)
def tableland(x, y):
    m = ss(-110, -25, y) * (1 - ss(30, 55, y)) * (1 - ss(-70, -45, x))
    if m <= 0: return -99.0
    c = xc(y); e = ss(c - 1.0, c + 1.0, x)
    if e <= 0: return -99.0
    return (21.0 + 0.05 * (x - c)) * m * e

def h_nat(x, y):
    r = math.hypot(x, y); th = math.atan2(y, x)
    d = coast_r(th) - r
    k = lerp(0.035, 0.005, ss(2.45, 2.75, abs(th)))
    h = -3.5 + 5.3 * ss(-16, 14, d) + k * max(0.0, d - 14)
    f = h_volcano(r)
    for c in CONES: f = max(f, cone(x, y, *c))
    for rd in RIDGES: f = max(f, ridge(x, y, *rd))
    h += f + 1.2 * noise.noise(Vector((x / 16.0, y / 16.0, 0.5))) * ss(14, 30, d)
    h += 5.0 * max(-0.3, noise.noise(Vector((x / 42.0, y / 42.0, 4.2)))) * ss(20, 45, d)   # collines ondulées
    return max(h, tableland(x, y))

# ---------------------------------------------------------------- chemin
CP = [(0, 92), (32, 93), (60, 78), (82, 52), (90, 20), (80, -18), (70, -54), (48, -90), (15, -112),
      (-30, -116), (-62, -104), (-86, -78), (-100, -46), (-102, -18), (-99, 10), (-86, 30), (-60, 42), (-38, 58), (-17, 78)]
raw = []
n = len(CP)
for i in range(n):
    p0, p1, p2, p3 = [Vector(CP[(i + j) % n]) for j in (-1, 0, 1, 2)]
    for s in range(60):
        t = s / 60
        raw.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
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
log("chemin: deblai/remblai max %.1f m" % max(abs(a - b) for a, b in zip(Z, ZN)))
marg = min(coast_r(math.atan2(p.y, p.x)) - p.length for p in P)
log("chemin: distance mini a la cote %.1f m" % marg)

kd = KDTree(NP)
for i, p in enumerate(P): kd.insert((p.x, p.y, 0.0), i)
kd.balance()

# emplacements
S = L / N_CASES
EI = [int(round(k * S / DS)) % NP for k in range(N_CASES)]
target = Vector((-101, -4))
kb = min((k for k in range(N_CASES) if k % 13), key=lambda k: (P[EI[k]] - target).length)
ib = EI[kb]; PB = P[ib]; ZB = Z[ib]
log("pont: emplacement %d en (%.1f, %.1f), altitude %.1f" % (kb + 1, PB.x, PB.y, ZB))

# rivière (points clés : x, y, surface, demi-largeur)
yb = PB.y; cx_b = xc(yb)
src = (-60.0, yb + 2.0)
RKEY = [(src[0], src[1], h_nat(*src) - 0.8, 1.6), (-78.0, yb - 1.0, None, 2.0),
        (PB.x, PB.y, ZB - 2.1, 2.4), (cx_b + 0.8, yb - 0.6, ZB - 2.5, 2.4),
        (cx_b - 2.6, yb - 1.2, 1.9, 4.0), (-128.0, yb - 5, 1.5, 3.0),
        (-150.0, yb - 9, 0.8, 3.2), (-185.0, yb - 12, -0.4, 3.6)]
RKEY[1] = (RKEY[1][0], RKEY[1][1], lerp(RKEY[0][2], RKEY[2][2], 0.45), 2.0)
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
log("riviere: source %.1f m, sous le pont %.1f m, chute de la cascade %.1f m" % (RKEY[0][2], RKEY[2][2], RKEY[3][2] - RKEY[4][2]))

# clairières à dés
CLR = []
for j, k in enumerate((6, 19, 32, 45)):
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
        F = min(24.0, max(6.0, abs(h - zp) * 2.0))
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
STEP, EXT = 2.5, 250.0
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
        z = -4.0 if r > coast_r(math.atan2(y, x)) + 30 and r > 175 else h_final(x, y)
        row.append(bm.verts.new((x, y, z)))
    G.append(row)
for j in range(ng - 1):
    for i in range(ng - 1):
        a, b, c, d = G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]
        if max(a.co.z, b.co.z, c.co.z, d.co.z) < -1.8: continue
        tris = ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))
        for t in tris: bm.faces.new(t)
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
SOL_MATS = [M_SABLE, M_SNOIR, M_HERBE, M_HFONCE, M_HCLAIRE, M_FALAISE, M_VOLC, M_CHEMIN, M_HBASSE, M_FOND]
bm.faces.ensure_lookup_table(); bm.faces.index_update()
FACE_MAT = []
for f in bm.faces:
    f.normal_update(); c = f.calc_center_median(); nz = f.normal.z
    r = math.hypot(c.x, c.y); th = math.atan2(c.y, c.x); dco = coast_r(th) - r
    _, _, dp = kd.find((c.x, c.y, 0.0))
    if c.z < -0.3: mi = 9
    elif dp < 3.6: mi = 7
    elif r < 60 and nz < 0.55: mi = 6
    elif nz < 0.35: mi = 5
    elif nz < 0.6: mi = 3
    elif (dco < 15 and c.z < 3.0) or c.z < 0.9: mi = 1 if 1.22 < th < 1.95 else 0
    elif r < 42: mi = 6
    elif r < 56: mi = 8
    elif ridge_max(c.x, c.y) > 6: mi = 4
    elif any(math.hypot(c.x - a, c.y - b) < 6.5 for a, b, _ in CLR): mi = 4
    else: mi = 3 if noise.noise(Vector((c.x / 35, c.y / 35, 2.0))) > 0.12 else 2
    f.material_index = mi; FACE_MAT.append(mi)
bvh = BVHTree.FromBMesh(bm)
me = bpy.data.meshes.new("Sol_ile_v4"); bm.to_mesh(me); bm.free()
for m in SOL_MATS: me.materials.append(m)
sol = bpy.data.objects.new("Sol_ile_v4", me); C_SOL.objects.link(sol)
log("sol: %d sommets, %d faces" % (len(me.vertices), len(me.polygons)))
def ground(x, y):
    hit = bvh.ray_cast(Vector((x, y, 400.0)), Vector((0, 0, -1)))
    return hit if hit[0] is not None else None

# ---------------------------------------------------------------- chemin, cases, pont
bm = bmesh.new(); rows = []
for i in range(0, NP, 4):
    p = P[i]; t = tan(i); nrm = Vector((-t.y, t.x)); z = Z[i] + 0.06
    rows.append((bm.verts.new((p.x + nrm.x * 1.9, p.y + nrm.y * 1.9, z)), bm.verts.new((p.x - nrm.x * 1.9, p.y - nrm.y * 1.9, z)), i))
for a in range(len(rows)):
    l1, r1, i1 = rows[a]; l2, r2, i2 = rows[(a + 1) % len(rows)]
    if cdist(i1, ib) * DS < 7.2 and cdist(i2, ib) * DS < 7.2: continue
    bm.faces.new((l1, r1, r2, l2))
me = bpy.data.meshes.new("Chemin_v4"); bm.to_mesh(me); bm.free(); me.materials.append(M_CHEMIN)
C_CHEMIN.objects.link(bpy.data.objects.new("Chemin_v4", me))

def boxes_mesh(name, boxes, m):
    bm = bmesh.new()
    for (x0, x1, y0, y1, z0, z1) in boxes:
        res = bmesh.ops.create_cube(bm, size=1.0)
        for v in res["verts"]:
            v.co.x = x0 if v.co.x < 0 else x1; v.co.y = y0 if v.co.y < 0 else y1; v.co.z = z0 if v.co.z < 0 else z1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); return me
ME_CASE = boxes_mesh("Case_v4", [(-1.15, 1.15, -2.0, 2.0, 0.0, 0.25)], mat("Ile_Case_Neutre"))
ME_DEP = boxes_mesh("Case_depart_v4", [(-1.15, 1.15, -2.0, 2.0, 0.0, 0.25)], mat("Ile_Case_Depart_Bleu"))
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
me = boxes_mesh("Pont_v4", [(-3.25, 3.25, -7.0, 7.0, -0.7, 0.0), (-3.25, -2.95, -7.0, 7.0, 0.0, 0.9), (2.95, 3.25, -7.0, 7.0, 0.0, 0.9),
                            (-3.4, -2.8, -7.4, -6.6, -4.0, 1.2), (2.8, 3.4, -7.4, -6.6, -4.0, 1.2), (-3.4, -2.8, 6.6, 7.4, -4.0, 1.2), (2.8, 3.4, 6.6, 7.4, -4.0, 1.2)], M_BOIS)
pont = bpy.data.objects.new("Pont_v4", me); pont.location = (PB.x, PB.y, ZB + 0.06); pont.rotation_euler = orient(ib); C_PONT.objects.link(pont)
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
def reef_r(th): return coast_r(th) + 38 + 5 * math.sin(3 * th + 0.7)
ring_mesh("Mer_v4", lambda t: reef_r(t) - 3.0, lambda t: 1500.0, 0.0, M_MER, seg=120)
ring_mesh("Lagon_v4", lambda t: 0.0, reef_r, 0.12, M_LAGON, seg=120)
ring_mesh("Lagon_clair_v4", lambda t: coast_r(t) - 8, lambda t: coast_r(t) + 13, 0.22, M_LAGON2, seg=120)
ring_mesh("Recif_v4", lambda t: reef_r(t) - 1.5, lambda t: reef_r(t) + 2.0, 0.4, M_ECUME, seg=180, gaps=((90, 101), (176, 187)), jit=0.7)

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

idx = list(range(0, len(RP), 3)) + [len(RP) - 1]
rpts = [(RP[i], RZ[i] + (0.0 if RSEG[i] != 3 else 0.15), RW[i] * 0.9) for i in idx]
ribbon("Riviere_et_cascade_v4", rpts, lambda a: 1 if RSEG[idx[a]] == 3 else 0, [M_RIV, M_CASC], C_EAU)
disc("Ecume_cascade_v4", RKEY[4][0] - 1.0, RKEY[4][1], RKEY[4][2] + 0.12, 3.8, M_ECUME, C_EAU)
# seconde cascade : falaise de la côte est
cpts = []
for s in range(0, 40):
    x = 133.0 + s; y = 29.0 + s * 0.05 + 0.8 * math.sin(s / 3.0)
    g = ground(x, y)
    if g is None: break
    cpts.append((Vector((x, y)), max(g[0].z, -0.2) + 0.45, 1.3))
    if g[0].z < -0.2: break
ribbon("Cascade_est_v4", cpts, lambda a: 0, [M_CASC], C_EAU)
disc("Ecume_cascade_est_v4", cpts[-1][0].x + 1.0, cpts[-1][0].y, 0.1, 3.2, M_ECUME, C_EAU)
log("cascade est: haut %.1f m" % cpts[0][1])

# ---------------------------------------------------------------- volcan
disc("Lave_cratere_v4", 0, 0, 109.3, 8.5, M_LAVE, C_VOLC, seg=12)
for j, ang in enumerate((200, 330)):
    pts = []; a0 = math.radians(ang)
    for s in range(0, 18):
        r = 11.5 + s * 2.0; a = a0 + 0.08 * math.sin(s / 2.0)
        x, y = r * math.cos(a), r * math.sin(a); g = ground(x, y)
        pts.append((Vector((x, y)), (g[0].z if g else h_nat(x, y)) + 0.3, lerp(1.9, 0.7, s / 17)))
    ribbon("Coulee_lave_%d_v4" % (j + 1), pts, lambda a: 0, [M_LAVE], C_VOLC)
bm = bmesh.new(); rf = random.Random(3)
for s in range(70):
    t = (s / 69.0) ** 0.8
    spread = 2.0 + 9.0 * t
    cx = 55 * t * t + rf.uniform(-spread, spread); cy = 16 * t * t + rf.uniform(-spread, spread) * 0.6
    cz = 113 + t * 75 + rf.uniform(-spread, spread) * 0.4
    rad = (1.6 + t * 5.5) * rf.uniform(0.6, 1.2)
    mtx = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((1.0, rf.uniform(0.8, 1.1), rf.uniform(0.6, 0.85), 1.0))
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rad, matrix=mtx)
me = bpy.data.meshes.new("Fumee_v4"); bm.to_mesh(me); bm.free(); me.materials.append(M_FUMEE)
C_VOLC.objects.link(bpy.data.objects.new("Fumee_v4", me))

# ---------------------------------------------------------------- végétation
PN = ["Proto2_Arbre_rond", "Proto2_Arbre_haut", "Proto2_Arbre_parasol", "Proto2_Palmier", "Proto2_Fougere", "Proto2_Rocher", "Proto2_Fleurs_rouges", "Proto2_Fleurs_jaunes"]
PR = {n: bpy.data.objects[n] for n in PN}
bm = bmesh.new(); rt = random.Random(9)
for s in range(6):
    a = 2 * math.pi * s / 6 + rt.uniform(-0.3, 0.3); lx, ly = 0.25 * math.cos(a), 0.25 * math.sin(a)
    v1 = bm.verts.new((lx - 0.12 * math.sin(a), ly + 0.12 * math.cos(a), 0)); v2 = bm.verts.new((lx + 0.12 * math.sin(a), ly - 0.12 * math.cos(a), 0))
    v3 = bm.verts.new((lx * 3.2, ly * 3.2, rt.uniform(0.8, 1.3))); bm.faces.new((v1, v2, v3))
me = bpy.data.meshes.new("Proto3_Touffe"); bm.to_mesh(me); bm.free(); me.materials.append(M_TOUFFE)
tf = bpy.data.objects.new("Proto3_Touffe", me); C_PROTO.objects.link(tf); PR["Proto3_Touffe"] = tf
C_PROTO.hide_render = True; C_PROTO.hide_viewport = True
PMIN = {n: min(v.co.z for v in o.data.vertices) * o.scale.z for n, o in PR.items()}
BIG = {"Proto2_Arbre_rond", "Proto2_Arbre_haut", "Proto2_Arbre_parasol", "Proto2_Palmier"}
COUNT = {}
def place(pn, x, y, z, s, yaw, tilt=0.0, u=None, coll=C_VEG):
    pr = PR[pn]; nm = pn.split("_", 1)[1] + "_v4"
    ob = bpy.data.objects.new(nm, pr.data)
    R = Matrix.Rotation(yaw, 4, 'Z')
    if tilt and u: R = Matrix.Rotation(tilt, 4, Vector((-u[1], u[0], 0.0))) @ R
    sc = Vector(pr.scale) * s
    ob.matrix_world = Matrix.Translation((x, y, z - PMIN[pn] * s - 0.15 * s)) @ R @ Matrix.Diagonal(sc.to_4d())
    coll.objects.link(ob); COUNT[pn] = COUNT.get(pn, 0) + 1; return ob

rv = random.Random(77)
for gx in range(-70, 71):
    for gy in range(-70, 71):
        x = gx * 3.0 + rv.uniform(-1.3, 1.3); y = gy * 3.0 + rv.uniform(-1.3, 1.3)
        r = math.hypot(x, y); th = math.atan2(y, x); dco = coast_r(th) - r
        a = rv.random(); b = rv.random(); yaw = rv.uniform(0, 6.283)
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
        if math.hypot(x - RKEY[4][0], y - RKEY[4][1]) < 16: continue      # pied de la cascade dégagé
        u = (math.cos(th), math.sin(th))
        if dco < 17 and z < 4.5:
            p = 0.10 if FACE_MAT[fi] == 1 else 0.27
            if a < p: place("Proto2_Palmier", x, y, z, rv.uniform(0.85, 1.25), yaw, rv.uniform(0.15, 0.45), u)
            elif a < p + 0.03: place("Proto2_Rocher", x, y, z, rv.uniform(0.4, 1.0), yaw)
            continue
        if nor.z < 0.6:
            if a < 0.05: place("Proto2_Rocher", x, y, z, rv.uniform(0.5, 1.3), yaw)
            continue
        if r < 44:
            if a < 0.03: place("Proto2_Rocher", x, y, z, rv.uniform(0.6, 1.4), yaw)
            continue
        if r < 58:
            if a < 0.10: place("Proto3_Touffe", x, y, z, rv.uniform(0.8, 1.4), yaw)
            elif a < 0.14: place("Proto2_Fougere", x, y, z, rv.uniform(0.7, 1.1), yaw)
            continue
        if ridge_max(x, y) > 7:
            if a < 0.22: place("Proto3_Touffe", x, y, z, rv.uniform(0.8, 1.5), yaw)
            elif a < 0.32: place("Proto2_Fougere", x, y, z, rv.uniform(0.8, 1.2), yaw)
            elif a < 0.36 and dp > 6.5: place("Proto2_Arbre_haut", x, y, z, rv.uniform(0.8, 1.1), yaw)
            continue
        n1 = noise.noise(Vector((x / 40.0, y / 40.0, 7.3)))
        dens = 0.34 + 0.32 * n1
        if n1 < -0.22: dens *= 0.25
        if a > dens: continue
        pn = ("Proto2_Arbre_rond" if b < 0.22 else "Proto2_Arbre_haut" if b < 0.40 else "Proto2_Arbre_parasol" if b < 0.55 else
              "Proto2_Palmier" if b < 0.63 else "Proto2_Fougere" if b < 0.83 else "Proto2_Fleurs_rouges" if b < 0.90 else
              "Proto2_Fleurs_jaunes" if b < 0.96 else "Proto2_Rocher")
        if pn in BIG and dp < 6.5: pn = "Proto2_Fougere"
        place(pn, x, y, z, rv.uniform(0.8, 1.25) if pn in BIG else rv.uniform(0.8, 1.3), yaw)
for k in range(12):
    th = rv.uniform(0, 6.283); rr = coast_r(th) + rv.uniform(4, 30)
    place("Proto2_Rocher", rr * math.cos(th), rr * math.sin(th), -0.6, rv.uniform(1.5, 3.0), rv.uniform(0, 6.283))
log("vegetation:", ", ".join("%s=%d" % (k.split("_", 1)[1], v) for k, v in sorted(COUNT.items())), "total", sum(COUNT.values()))

# ---------------------------------------------------------------- motu (petite île)
tm = math.radians(300); rm = reef_r(tm); MC = Vector((rm * math.cos(tm), rm * math.sin(tm)))
ang = tm + math.pi / 2
bm = bmesh.new(); top, low = [], []
for s in range(16):
    a = 2 * math.pi * s / 16; j = 1.0 + 0.06 * math.sin(3 * a)
    top.append(bm.verts.new((18 * j * math.cos(a), 10 * j * math.sin(a), 1.0)))
    low.append(bm.verts.new((23 * j * math.cos(a), 14 * j * math.sin(a), -0.6)))
bm.faces.new(top)
for s in range(16): bm.faces.new((low[s], low[(s + 1) % 16], top[(s + 1) % 16], top[s]))
me = bpy.data.meshes.new("Petite_ile_v4"); bm.to_mesh(me); bm.free(); me.materials.append(M_SABLE)
motu = bpy.data.objects.new("Petite_ile_v4", me); motu.location = (MC.x, MC.y, 0.0); motu.rotation_euler = (0, 0, ang); C_MOTU.objects.link(motu)
old = bpy.data.objects.get("Petite_ile.001")
if old:
    old_top = max((old.matrix_world @ v.co).z for v in old.data.vertices)
    for o in bpy.data.collections["Petite_ile_v2"].objects:
        if o.name.startswith("v2_Provisoire_"):
            c = o.copy(); c.name = o.name[3:] + "_v4"
            dxy = Vector((o.location.x - old.location.x, o.location.y - old.location.y)); dxy.rotate(Matrix.Rotation(ang, 2))
            c.location = (MC.x + dxy.x, MC.y + dxy.y, o.location.z - old_top + 1.0); c.rotation_euler.z += ang
            C_MOTU.objects.link(c)
for s in range(8):
    a = 2 * math.pi * s / 8 + rv.uniform(-0.25, 0.25); f = rv.uniform(0.62, 0.85)
    lx, ly = 18 * f * math.cos(a), 10 * f * math.sin(a)
    v = Vector((lx, ly)); v.rotate(Matrix.Rotation(ang, 2))
    w = Vector((math.cos(a), math.sin(a))); w.rotate(Matrix.Rotation(ang, 2))
    place("Proto2_Palmier", MC.x + v.x, MC.y + v.y, 1.0, rv.uniform(0.8, 1.1), rv.uniform(0, 6.28), rv.uniform(0.2, 0.4), (w.x, w.y), C_MOTU)

# ---------------------------------------------------------------- vie (formes provisoires)
def copy_obj(src, nm, x, y, z, yaw=None):
    o = bpy.data.objects.get(src)
    if not o: return
    c = o.copy(); c.name = nm; c.location = (x, y, z)
    if yaw is not None: c.rotation_euler.z = yaw
    C_VIE.objects.link(c)
for j, (x, y) in enumerate(((-136, -40), (-142, 22), (-124, -62))):
    g = ground(x, y); copy_obj("v2_Provisoire_Brachiosaure_%d" % (j + 1), "Provisoire_Brachiosaure_%d_v4" % (j + 1), x, y, g[0].z if g else 2.0, rv.uniform(0, 6.28))
for j, (x, y, z) in enumerate(((-60, -40, 90), (30, 60, 110), (-125, 8, 50), (60, -20, 120), (10, -90, 75))):
    copy_obj("v2_Provisoire_Pterodactyle_%d" % (j + 1), "Provisoire_Pterodactyle_%d_v4" % (j + 1), x, y, z, rv.uniform(0, 6.28))

# ---------------------------------------------------------------- caméra et vue
if cam:
    cam.location = (300, -360, 250)
    cam.rotation_euler = (Vector((0, -20, 0)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 30; cam.data.clip_start = 1.0; cam.data.clip_end = 5000; scene.camera = cam
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == 'VIEW_3D':
            for sp in area.spaces:
                if sp.type == 'VIEW_3D':
                    sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.clip_start = 0.5; sp.clip_end = 5000
                    sp.region_3d.view_perspective = 'CAMERA'

bpy.ops.wm.save_mainfile()
log("fichier enregistre")
if sys.argv[-1].endswith(".txt"):
    open(sys.argv[-1], "w", encoding="utf-8").write("\n".join(LOG))
