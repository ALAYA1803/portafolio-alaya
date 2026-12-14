# Genera el modelo voxel de Rodrigo en Blender (ejecutar desde el MCP de Blender o Scripting).
# Exporta a assets/models/rodrigo-voxel.glb
# Voxel scene generator for Rodrigo's island. Pure python (runs in Blender too).
# Grid units: 1 voxel. x right, y back, z up. Front faces -y.
import math

def H(*a):
    h = 2166136261
    for v in a:
        h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    return h / 0xffffffff

def hexc(s):
    s = s.lstrip('#'); return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))

def jit(c, x, y, z, amt=0.08, salt=0):
    r = (H(x, y, z, salt) - 0.5) * 2 * amt
    return tuple(max(0, min(255, int(v * (1 + r)))) for v in c)

G = {}   # group -> {(x,y,z): (rgb, mat)}

def put(g, x, y, z, c, mat='voxel', j=0.06, salt=0):
    G.setdefault(g, {})[(x, y, z)] = (jit(hexc(c) if isinstance(c, str) else c, x, y, z, j, salt), mat)

def box(g, x0, x1, y0, y1, z0, z1, c, mat='voxel', j=0.06):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                put(g, x, y, z, c, mat, j)

def rm(g, x, y, z):
    G.get(g, {}).pop((x, y, z), None)

def build():
    G.clear()
    I = 'island'
    # ---------------- island ----------------
    greens = ['#5fae3a', '#6cbd43', '#4f9a31', '#79c94d', '#58a536']
    for x in range(-22, 22):
        for y in range(-22, 22):
            k = int(H(x, y, 7) * 5)
            put(I, x, y, -1, greens[k], j=0.05)
            edge = x in (-22, 21) or y in (-22, 21)
            # grass drips on the sides
            d = 1 + (1 if H(x, y, 3) > 0.45 else 0) + (1 if H(x, y, 4) > 0.8 else 0)
            for z in range(-11, -1):
                inset = 0
                if z <= -9: inset = 3
                if z <= -11: inset = 6
                if x < -22 + inset or x > 21 - inset or y < -22 + inset or y > 21 - inset:
                    continue
                if edge and z >= -1 - d:
                    put(I, x, y, z, greens[(k + z) % 5], j=0.05)
                else:
                    r = H(x, y, z, 9)
                    c = '#8a5a34' if r < 0.35 else '#7a4e2c' if r < 0.7 else '#6b4426' if r < 0.95 else '#9a948a'
                    put(I, x, y, z, c, j=0.05)
    # grass tufts
    for i in range(26):
        x = int(H(i, 1) * 40) - 20; y = int(H(i, 2) * 40) - 20
        if abs(x) < 9 and -8 < y < 6: continue
        put(I, x, y, 0, '#4f9a31'); put(I, x, y, 1, '#6cbd43')
        if H(i, 3) > 0.5: put(I, x + 1, y, 0, '#58a536')
    # flowers
    for (x, y, petal) in [(-20, -14, '#f4f4f0'), (-19, -19, '#f4f4f0'), (-13, -18, '#f4f4f0'), (-8, -3, '#f2a8c8'), (-5, -8, '#f4f4f0'), (-21, -6, '#f4f4f0')]:
        box(I, x, x, y, y, 0, 2, '#3f8a2a')
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            put(I, x + dx, y + dy, 3, petal, j=0.02)
        put(I, x, y, 3, '#f2c230', j=0.02)
    # trees
    def tree(cx, cy, h, r):
        box(I, cx - 1, cx + 1, cy - 1, cy + 1, 0, h, '#6b4a2b', j=0.08)
        box(I, cx - 2, cx - 2, cy - 1, cy, h - 3, h - 2, '#6b4a2b')  # branch
        for (ox, oy, oz, s) in [(0, 0, 0, r), (-r + 1, 0, -2, r - 1), (r - 1, 1, -1, r - 1), (0, -r + 2, 2, r - 1), (0, 1, r, r - 1)]:
            box(I, cx + ox - s, cx + ox + s, cy + oy - s, cy + oy + s, h + oz, h + oz + s + 1,
                '#4f9a31', j=0.12)
        # lighter top
        for x in range(cx - r, cx + r + 1):
            for y in range(cy - r, cy + r + 1):
                for z in range(h + 12, h - 4, -1):
                    if (x, y, z) in G[I]:
                        put(I, x, y, z, '#6cbd43' if H(x, y) > .4 else '#5fae3a', j=0.1)
                        break
    tree(-17, 10, 13, 4)
    tree(14, 17, 10, 3)
    # crate + laptop
    box(I, -18, -10, -15, -8, 0, 6, '#9a6a3c', j=0.06)
    for x in range(-18, -9):
        for z in range(0, 7):
            if x in (-18, -10) or z in (0, 6) or (x - (-18)) == z or (x - (-18)) == z + 1:
                put(I, x, -15, z, '#6e4726', j=0.05)
    for y in range(-15, -7):
        for z in range(0, 7):
            if y in (-15, -8) or z in (0, 6) or (y + 15) == z:
                put(I, -18, y, z, '#6e4726', j=0.05)
    box(I, -17, -11, -14, -10, 7, 7, '#9aa0a8', j=0.02)       # laptop base
    for x in range(-16, -11):
        for y in range(-13, -11):
            put(I, x, y, 7, '#3a3f48', j=0.03)              # keys
    box(I, -17, -11, -9, -9, 8, 13, '#9aa0a8', j=0.02)        # lid
    box(I, -16, -12, -10, -10, 9, 12, '#5ec8f5', mat='glow_screen', j=0.0)
    for (x, z) in [(-15, 11), (-14, 10), (-13, 11), (-12, 12)]:
        put(I, x, -10, z, '#ffffff', mat='glow_screen', j=0)
    # server
    box(I, 7, 13, 5, 11, 0, 8, '#9298a2', j=0.03)
    for x in range(8, 13):
        for z in range(1, 8):
            put(I, x, 4, z, '#23272e', j=0.04)
    for z in (2, 4, 6):
        for x in (8, 9, 10):
            put(I, x, 4, z, '#f3c73a', mat='glow_amber', j=0)
        for x in (11, 12):
            put(I, x, 4, z, '#5fd7f7', mat='glow_cyan', j=0)
    for x in range(8, 13):
        for y in range(6, 11):
            put(I, x, y, 9, '#5fd7f7' if 9 <= x <= 11 and 7 <= y <= 9 else '#9298a2',
                mat='glow_cyan' if 9 <= x <= 11 and 7 <= y <= 9 else 'voxel', j=0.02)
    for (x, y) in [(7, 5), (13, 5), (7, 11), (13, 11)]:
        for z in (0, 8):
            put(I, x, y, z, '#7fe6ff', mat='glow_cyan', j=0)
    # backpack
    box(I, 14, 18, -3, 1, 0, 5, '#9b7a4a', j=0.06)
    box(I, 15, 17, -4, -4, 1, 3, '#7a5c34', j=0.05)
    box(I, 14, 18, -3, 1, 6, 6, '#7a5c34')
    put(I, 16, -4, 2, '#e09a3a')
    box(I, 19, 19, -2, 0, 2, 6, '#3a3f48')
    # fence
    for y in (4, 11, 18):
        box(I, 19, 20, y, y + 1, 0, 9, '#8a5f36', j=0.06)
    for z in (3, 7):
        box(I, 19, 19, 4, 19, z, z + 1, '#a2723f', j=0.06)
    # wifi (pixel art, floating)
    wifi = ["0011111100", "0100000010", "1001111001", "0010000100", "0000110000", "0000110000"]
    for r_, row in enumerate(wifi):
        for c_, ch in enumerate(row):
            if ch == '1':
                put(I, 13 + c_, -9, 36 - r_, '#4aa8e8', mat='glow_wifi', j=0)
    # ---------------- clouds ----------------
    C = 'clouds'
    def cloud(cx, cy, cz, s):
        box(C, cx - 3 * s, cx + 3 * s, cy - s, cy + s, cz, cz + s, '#f3f5f8', mat='cloud', j=0.03)
        box(C, cx - 2 * s, cx + s, cy - s, cy + s, cz + s + 1, cz + 2 * s, '#ffffff', mat='cloud', j=0.03)
        box(C, cx + s, cx + 2 * s, cy - s, cy + s, cz + s, cz + s + max(1, s // 2), '#eef1f5', mat='cloud', j=0.03)
    cloud(-23, 2, 44, 2)
    cloud(-19, -6, 35, 1)
    cloud(22, 2, 46, 2)

    # ---------------- heart ----------------
    HG = 'heart'
    heart = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
    for r, row in enumerate(heart):
        for c, ch in enumerate(row):
            if ch == '1':
                col = '#ff6b6b' if (r == 1 and c in (1, 2)) else '#e0383f'
                put(HG, 14 + c, -7, 47 - r, col, j=0.03)
                put(HG, 14 + c, -6, 47 - r, '#b8262e', j=0.03)

    # ---------------- rodrigo ----------------
    R = 'rodrigo'
    SK, SKD = '#f1c49b', '#e0a982'
    SH, SHD, SHL = '#5b3a26', '#472c1c', '#6e4a33'
    PA, PAL = '#2f3644', '#414a5a'
    HA, HAD = '#1d1714', '#2b221d'
    # shoes
    for sx in (-1, 1):
        x0, x1 = (1, 7) if sx > 0 else (-7, -1)
        box(R, x0, x1, -6, 2, 0, 0, '#d9dbe0', j=0.02)
        box(R, x0, x1, -6, 2, 1, 2, '#f7f7f5', j=0.02)
        box(R, x0, x1, -6, -6, 1, 1, '#e6e8ec', j=0.02)
        put(R, (x0 + x1) // 2, -5, 3, '#ececec', j=0)
        put(R, (x0 + x1) // 2, -4, 3, '#ececec', j=0)
        # pants
        box(R, x0, x1, -3, 2, 3, 4, PAL, j=0.04)          # rolled cuff
        box(R, x0 + (1 if sx > 0 else 0), x1 - (0 if sx > 0 else 1), -3, 2, 5, 12, PA, j=0.05)
    box(R, -5, 5, -3, 2, 9, 12, PA, j=0.05)
    # torso / shirt
    box(R, -7, 7, -4, 3, 13, 26, SH, j=0.06)
    box(R, -7, 7, -5, -5, 13, 14, SHD)                      # hem front
    for z in range(13, 27):                                   # placket
        put(R, 0, -5, z, SHD, j=0.03)
    for z in (15, 18, 21, 24):
        put(R, 0, -6, z, '#b89a80', j=0.02)
    box(R, 2, 5, -5, -5, 20, 23, SHL)                       # pocket
    box(R, 2, 5, -5, -5, 23, 23, SHD)
    # open collar: skin V
    for z, w in ((26, 2), (25, 1), (24, 0)):
        for x in range(-w, w + 1):
            put(R, x, -4, z, SK, j=0.03)
            rm(R, x, -5, z)
    box(R, -4, -2, -5, -5, 25, 27, SHD); box(R, 2, 4, -5, -5, 25, 27, SHD)
    box(R, -3, 3, -3, 2, 27, 27, SK)                         # neck
    # arms (rock sign both hands)
    for sx in (-1, 1):
        xa = (8, 10) if sx > 0 else (-10, -8)
        box(R, xa[0], xa[1], -3, 1, 19, 26, SH, j=0.05)           # upper sleeve
        box(R, xa[0], xa[1], -3, 1, 18, 19, SHD)                  # rolled cuff
        box(R, xa[0], xa[1], -4, 0, 15, 17, SK)                   # elbow/forearm down
        # forearm rising forward
        xf = (xa[0] + 1, xa[1] + 2) if sx > 0 else (xa[0] - 2, xa[1] - 1)
        for i in range(4):
            y = -4 - i // 2; z = 14 + i
            box(R, xf[0], xf[1], y - 1, y, z, z + 1, SK)
        # hand
        hx = (10, 14) if sx > 0 else (-14, -10)
        box(R, hx[0], hx[1], -9, -7, 18, 22, SK)
        # fingers: index + pinky up, middle/ring folded, thumb across
        fi = hx[0] if sx < 0 else hx[1]
        fp = hx[1] if sx < 0 else hx[0]
        fi0 = fi - 1 if sx > 0 else fi; fp0 = fp if sx > 0 else fp - 1
        box(R, fi0, fi0 + 1, -9, -8, 23, 28, SK); box(R, fp0, fp0 + 1, -9, -8, 23, 27, SK)
        box(R, hx[0] + 1, hx[1] - 1, -10, -10, 20, 22, SKD)   # folded fingers
        box(R, hx[0] + 1, hx[1] - 1, -10, -10, 19, 19, SK)    # thumb
        if sx < 0:  # watch (viewer left = his right)
            box(R, -14, -10, -8, -5, 16, 17, '#c99a3c', j=0.03)
            box(R, -13, -11, -9, -9, 16, 17, '#20242c', mat='glow_watch', j=0)
        else:       # bracelets
            box(R, 10, 14, -8, -5, 17, 17, '#f2f2ee', j=0.02)
            box(R, 10, 14, -8, -5, 16, 16, '#d33a32', j=0.02)
            box(R, 10, 14, -7, -4, 15, 15, '#f0c23a', j=0.02)
    # head
    box(R, -10, 10, -10, 8, 28, 45, SK, j=0.03)
    # ears
    box(R, -11, -11, -2, 1, 32, 36, SKD); box(R, 11, 11, -2, 1, 32, 36, SKD)
    # face features on y=-10 plane
    F = -10
    def fp(x, z, c, mat='voxel'):
        put(R, x, F, z, c, mat, j=0.0)
    for ex in (-7, 3):
        for dx in range(5):
            for dz in range(6):
                fp(ex + dx, 33 + dz, '#3a2216')
        for dx in range(5):
            fp(ex + dx, 33, '#6a4128'); fp(ex + dx, 34, '#5a3520')
        fp(ex + 1, 37, '#ffffff'); fp(ex + 1, 36, '#ffffff'); fp(ex + 2, 37, '#ffffff')
        fp(ex + 3, 34, '#ffffff')
        for dx in range(5):
            fp(ex + dx, 39, HA)                    # brow
    for bx in (-9, -8, 8, 9):
        fp(bx, 31, '#f19a92'); fp(bx, 32, '#f3a59a')
    # nose
    put(R, 0, F - 1, 32, SKD, j=0); put(R, 0, F - 1, 31, SKD, j=0)
    # mouth open
    for x in range(-4, 5):
        fp(x, 29, '#ffffff' if -3 <= x <= 3 else '#7a2a24')
        fp(x, 28, '#5a1414')
        if -3 <= x <= 3: fp(x, 27, '#e0605a')
    fp(-4, 28, '#7a2a24'); fp(4, 28, '#7a2a24'); fp(-4, 27, SK); fp(4, 27, SK)
    for x in range(-2, 3): fp(x, 26, '#7a2a24') if False else None
    # hair: puffy noisy volume around the top/back/sides
    clumps = []
    for i in range(40):
        th = H(i, 21) * 2 * math.pi; ph = H(i, 22) * math.pi * 0.62
        cx = 14.2 * math.cos(th) * math.sin(ph + 0.35); cy = -0.5 + 12.6 * math.sin(th) * math.sin(ph + 0.35)
        cz = 41 + 12.5 * math.cos(ph + 0.35)
        clumps.append((cx, cy, cz, 2.4 + H(i, 23) * 2.2))
    def bang(x):
        return 40 + int(H(x // 2, 5) * 3) - (1 if abs(x) > 7 else 0)
    for x in range(-17, 18):
        for y in range(-15, 15):
            for z in range(31, 58):
                nx = x / 14.0; ny = (y + 0.5) / 12.4; nz = (z - 41.5) / 12.8
                inn = nx * nx + ny * ny + nz * nz <= 1 + (H(x, y, z, 12) - .5) * 0.12
                if not inn:
                    inn = any((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= r * r for cx, cy, cz, r in clumps)
                if not inn: continue
                if z < 33: continue
                # face window
                if y <= -7 and abs(x) <= 10 and z < bang(x): continue
                if y <= -9 and z < bang(x) + 1 and abs(x) <= 11: continue
                # ears visible
                if abs(x) >= 10 and -4 <= y <= 2 and z < 37: continue
                # under the chin/sides keep the face sides clear at front-bottom
                if y < -3 and z < 37 - (0 if abs(x) > 11 else 0) and abs(x) <= 11: continue
                inside_head = -10 < x < 10 and -10 < y < 8 and 28 <= z < 45
                if inside_head: continue
                put(R, x, y, z, HA if H(x, y, z, 2) > 0.3 else HAD, j=0.12)
    # a few strands hanging over the forehead
    for (x, l) in [(-6, 2), (-3, 3), (1, 2), (4, 3), (7, 2), (-9, 2)]:
        b0 = bang(x)
        for k in range(l):
            put(R, x, -11, b0 - k, HA, j=0.1); put(R, x, -10, b0 - k, HA, j=0.1)
    # side-burn locks over the cheeks
    for (x, z0) in [(-11, 34), (-12, 36), (11, 34), (12, 36)]:
        box(R, x, x, -9, -5, z0, 41, HA)
    # back of neck hair
    box(R, -9, 9, 9, 10, 33, 44, HA)
    # antenna tufts
    for (x, y, h) in [(-2, -2, 3), (1, -3, 2), (-5, 0, 2)]:
        top = max(z for (xx, yy, z) in G[R] if xx == x and yy == y) if any(xx == x and yy == y for (xx, yy, z) in G[R]) else 52
        box(R, x, x, y, y, top + 1, top + h, HA)
        put(R, x + 1, y, top + h, HA)
    # sunglasses resting on top of the hair (front-top)
    for sx in (-1, 1):
        x0 = 1 if sx > 0 else -11
        for x in range(x0, x0 + 10):
            for y in range(-10, -4):
                top = 0
                for z in range(55, 30, -1):
                    if (x, y, z) in G[R]: top = z; break
                zz = max(top + 1, 49 + (y + 10) // 2)
                for z in range(zz, zz + 1):
                    shine = (x - x0) - (y + 10) in (4, 5)
                    put(R, x, y, z, '#5d6068' if shine else '#121316', j=0.02)
    for y in range(-10, -4):
        put(R, 0, y, 50 + (y + 10) // 2, '#121316', j=0)
    return G


FACES = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
         ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
         ((0, 1, 0), [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]),
         ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
         ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
         ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)])]
AO = [1.0, 0.86, 0.74, 0.62]


def quads(G):
    """Returns {group: {mat: [ (verts4, colors4) ]}} with exposed faces only and voxel AO."""
    occ = set()
    for g in G.values(): occ.update(g.keys())
    out = {}
    for gname, vox in G.items():
        for (x, y, z), (c, mat) in vox.items():
            for n, corners in FACES:
                nb = (x + n[0], y + n[1], z + n[2])
                if nb in vox: continue
                vs = []; cs = []
                for cx, cy, cz in corners:
                    vs.append((x + cx, y + cy, z + cz))
                    # AO: neighbours in the layer in front of the face
                    ax = [i for i in range(3) if n[i] == 0]
                    s = [0, 0, 0]
                    p = [x + n[0], y + n[1], z + n[2]]
                    o1 = list(p); o1[ax[0]] += (1 if (cx, cy, cz)[ax[0]] else -1)
                    o2 = list(p); o2[ax[1]] += (1 if (cx, cy, cz)[ax[1]] else -1)
                    o3 = list(o1); o3[ax[1]] = o2[ax[1]]
                    a1 = tuple(o1) in occ; a2 = tuple(o2) in occ; a3 = tuple(o3) in occ
                    lvl = 3 if (a1 and a2) else (a1 + a2 + a3)
                    k = AO[lvl] if mat == 'voxel' or mat == 'cloud' else 1.0
                    cs.append(tuple(int(v * k) for v in c))
                out.setdefault(gname, {}).setdefault(mat, []).append((vs, cs, n))
    return out

import bpy, bmesh
V = 0.025
# clean previous
for o in list(bpy.data.objects):
    if o.get('rodrigo_vox'): bpy.data.objects.remove(o, do_unlink=True)
col = bpy.data.collections.get('RodrigoVoxel') or bpy.data.collections.new('RodrigoVoxel')
if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)

def mkmat(name, emis=None, rough=0.85):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
    nt.links.new(ca.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = 0.0
    if emis:
        bs.inputs['Emission Color'].default_value = (*emis, 1)
        bs.inputs['Emission Strength'].default_value = 1.0
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    return m

MATS = {
 'voxel': mkmat('voxel'), 'cloud': mkmat('cloud', rough=0.95),
 'glow_screen': mkmat('glow_screen', (0.25, 0.6, 0.9)), 'glow_cyan': mkmat('glow_cyan', (0.2, 0.75, 0.95)),
 'glow_amber': mkmat('glow_amber', (0.95, 0.65, 0.1)), 'glow_wifi': mkmat('glow_wifi', (0.15, 0.5, 0.9)),
 'glow_watch': mkmat('glow_watch', (0.05, 0.08, 0.12)),
}
G = build(); Q = quads(G)
PIV = {'rodrigo': (0, 0, 0)}
made = {}
for gname, mats in Q.items():
    me = bpy.data.meshes.new(gname)
    verts = []; faces = []; cols = []; mids = []
    vidx = {}
    mlist = list(mats.keys())
    px, py, pz = PIV.get(gname, (0, 0, 0))
    for mi, m in enumerate(mlist):
        for vs, cs, n in mats[m]:
            f = []
            for v in vs:
                key = (v, m)
                if key not in vidx:
                    vidx[key] = len(verts); verts.append(((v[0] - px) * V, (v[1] - py) * V, (v[2] - pz) * V))
                f.append(vidx[key])
            faces.append(f); cols.append(cs); mids.append(mi)
    me.from_pydata(verts, [], faces)
    ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    i = 0
    for fi, poly in enumerate(me.polygons):
        for k, li in enumerate(poly.loop_indices):
            c = cols[fi][k]
            ca.data[li].color_srgb = (c[0] / 255, c[1] / 255, c[2] / 255, 1)
    for m in mlist: me.materials.append(MATS[m])
    me.polygons.foreach_set('material_index', mids)
    me.update()
    ob = bpy.data.objects.new(gname, me); ob['rodrigo_vox'] = 1
    col.objects.link(ob); made[gname] = ob
    print(gname, len(verts), 'verts', len(faces), 'quads')
made['rodrigo'].rotation_euler[2] = 0.33
