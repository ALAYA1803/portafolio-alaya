# =============================================================================
#  Rodrigo · Modelo de Tripo 3D → materiales limpios de vinilo (Blender bpy)
# -----------------------------------------------------------------------------
#  Ejecutar en Blender 4.2+ / 5.x (pestaña Scripting o MCP de Blender):
#      ns = {"__name__": "tripo"}
#      exec(open(r"...\src\blender\rodrigo_tripo_materiales.py", encoding="utf-8").read(), ns)
#      ns["main"]()                                   # usa RUTA_GLB
#      ns["main"](ruta=r"D:\otra\ruta.glb", blend=r"...\salida.blend", vistas=r"...\carpeta_renders")
#
#  Qué hace:
#   1. Importa el .glb de Tripo en la colección "Tripo_Rodrigo" (si ya existía, la reemplaza).
#   2. Lee la textura original (color + mapa rugosidad/metal) SOLO para saber qué es cada cara.
#   3. Clasifica cada cara por zona + color en 26 zonas del JSON del personaje: piel, rubor,
#      cabello (+ sombras), iris, esclera, brillos, boca, lengua, dientes, gafas, lentes,
#      camisa, puños, botones, camiseta, pantalón, zapatos, correa y caja del reloj,
#      4 pulseras, dije y peana.
#      Si el modelo no trae textura, clasifica solo por posición (nunca falla).
#   4. Borra TODOS los materiales del archivo y crea materiales Principled BSDF con tu paleta.
#   5. Fusiona los vértices partidos por las costuras UV, quita las normales importadas,
#      corrige normales (normals_make_consistent) y aplica shade_smooth.
#
#   6. (Opcional) arma un estudio como la hoja de referencia y renderiza 4 vistas.
#
#  Ajustes rápidos: PALETA (colores), MATERIALES (rugosidad, SSS, etc.) y los umbrales de
#  altura dentro de clasificar() (en fracciones de la altura total del modelo).
# =============================================================================
import os
import time
import bpy
import numpy as np
from mathutils import Vector

RUTA_GLB = r"D:\windows\Descargas\version 1.glb"
COLECCION = "Tripo_Rodrigo"
FUSIONAR_VERTICES = True        # suelda las costuras UV para que el suavizado no muestre cortes
SUAVIZAR_ETIQUETAS = 2          # pasadas de "voto por mayoría" para limpiar puntos sueltos

# Paleta del JSON de Rodrigo (Chibi Vinyl Art Toy). Clave = zona del modelo.
PALETA = {
    "Piel": "#F7D3BA", "Rubor": "#EE9B82",
    "Cabello": "#3B312B", "Cabello_Sombra": "#28201C",
    "Iris": "#3D2B24", "Esclera": "#FFFFFF", "Brillo": "#FFFFFF",
    "Boca": "#A84A48", "Lengua": "#E57F7B", "Dientes": "#F4F4F4",
    "Gafas": "#232325", "Lentes": "#161618",
    "Camisa": "#7D5A44", "Punos": "#96735B", "Botones": "#96735B", "Camiseta": "#E6E4E1",
    "Pantalon": "#36393F", "Zapatos": "#F2F2F4",
    "Correa": "#9E7856", "Reloj": "#2C2E33",
    "Pulsera_Vino": "#8B2635", "Pulsera_Oro": "#E5C158", "Pulsera_Blanca": "#F4F4F4",
    "Pulsera_Cafe": "#6E473B", "Dije": "#C3C7CC",
    "Base": "#CFD6DC",
}
RUBOR_OPACIDAD = 0.45           # el rubor del JSON va al 45 % sobre la piel
CLASES = [c for c in PALETA if c != "Cabello_Sombra"]   # la sombra del pelo va en el material (AO)


def hex_rgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])


def srgb_a_lab(c):
    c = np.asarray(c, np.float64)
    l = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = l @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def clasificar(cen, nor, rgb, rugo, metal, log=print):
    """Etiqueta cada cara con una zona de PALETA.
    cen/nor: centros y normales (N,3) con Z arriba y el frente hacia -Y.
    rgb: color sRGB de la textura original; rugo/metal: mapa de rugosidad/metal (0-1).
    Todas las medidas son fracciones de la altura del modelo, así funciona a cualquier escala."""
    N = len(cen)
    mn, mx = cen.min(0), cen.max(0)
    H = max(mx[2] - mn[2], 1e-6)
    x = (cen[:, 0] - (mn[0] + mx[0]) / 2) / H
    y = (cen[:, 1] - (mn[1] + mx[1]) / 2) / H
    z = (cen[:, 2] - mn[2]) / H
    lab = srgb_a_lab(rgb)
    L, A, B = lab[:, 0], lab[:, 1], lab[:, 2]
    croma = np.hypot(A, B)
    K = {c: i for i, c in enumerate(CLASES)}
    et = np.full(N, -1, np.int32)
    libre = lambda: et < 0

    # --- 1) Peana: disco plano bajo los pies (geométrico; su textura trae reflejos) ---------
    bajo = (z < 0.15) & (nor[:, 2] > 0.95)
    zb = 0.0
    if bajo.any():
        hist, bordes = np.histogram(z[bajo], bins=150, range=(0, 0.15))
        zb = bordes[hist.argmax() + 1]
    rad = np.hypot(x, y)
    R = rad[z < 0.01].max() if (z < 0.01).any() else 0.3
    base = (z <= zb + 0.004) | ((rad > R * 0.93) & (z < zb + 0.012))
    et[base] = K["Base"]

    # --- 2) Ejes del personaje: la cabeza puede no estar centrada en X -------------------
    alto = (z > 0.8) & ~base
    cx = (np.percentile(x[alto], 2) + np.percentile(x[alto], 98)) / 2 if alto.sum() > 100 else 0.0
    tronco = (z > 0.3) & (z < 0.45) & (np.abs(x - cx) < 0.15) & (nor[:, 1] < -0.3)
    cxt = np.median(x[tronco]) if tronco.sum() > 100 else cx
    xr, xt = x - cx, x - cxt                       # X relativa a la cabeza y al torso
    log(f"peana z={zb:.3f} R={R:.3f} | centro cabeza x={cx:+.3f} torso x={cxt:+.3f}")

    # --- 3) Referencias de color tomadas de zonas seguras de la textura -----------------
    def ref(nombre, m, minimo=50):
        return np.median(lab[m], 0) if m.sum() >= minimo else srgb_a_lab(hex_rgb(PALETA[nombre]))
    REF = {
        "Piel": ref("Piel", (np.abs(xr) > 0.05) & (np.abs(xr) < 0.14) & (z > 0.61) & (z < 0.67)
                    & (nor[:, 1] < -0.5) & (L > 50)),
        "Camisa": ref("Camisa", (z > 0.35) & (z < 0.45) & (y > 0.03) & (np.abs(xt) < 0.08)),
        "Pantalon": ref("Pantalon", (z > 0.12) & (z < 0.2) & (np.abs(xt) < 0.15) & ~base),
        "Cabello": ref("Cabello", (z > 0.9) & (y > 0.05) & (metal < 0.2)),
        "Zapatos": ref("Zapatos", (z > zb) & (z < zb + 0.06) & (L > 65) & ~base),
    }
    REF["Punos"] = ref("Punos", (np.abs(xt) > 0.17) & (z > 0.3) & (z < 0.65) & (L > REF["Camisa"][0] + 6)
                       & (L < REF["Piel"][0] - 8) & (croma > 8) & (croma < 22))

    # --- 4) Gafas: plano de los lentes (zona brillante/metálica arriba al frente) -------
    sem = (z > 0.8) & (y < -0.05) & (metal > 0.6) & (L < 55) & ~base
    if sem.sum() > 30:
        P = np.c_[x, y, z]
        c0 = P[sem].mean(0)
        n = np.linalg.svd(P[sem] - c0, full_matrices=False)[2][2]
        e1 = np.array([1.0, 0, 0]) - n * n[0]; e1 /= np.linalg.norm(e1)
        e2 = np.cross(n, e1)
        q = P - c0
        u, v, d = q @ e1, q @ e2, q @ n
        borde = 0.024
        u0, u1 = np.percentile(u[sem], 0.5) - borde, np.percentile(u[sem], 99.5) + borde
        v0, v1 = np.percentile(v[sem], 0.5) - borde, np.percentile(v[sem], 99.5) + borde
        gafas = (u > u0) & (u < u1) & (v > v0) & (v < v1) & (np.abs(d) < 0.035) & (L < 45) & ~base
        # patillas: piezas oscuras con algo de brillo metálico que van hacia atrás sobre el pelo
        yc = np.median(y[(z > 0.6) & ~base])            # mitad delantera / trasera de la cabeza
        patillas = ((z > 0.78) & (z < 0.97) & (metal > 0.1) & (metal < 0.65) & (L < 40) & ~gafas & ~base
                    & (y < yc + 0.06) & (np.abs(x - np.median(x[sem])) > 0.1))
        et[gafas & (metal > 0.5)] = K["Lentes"]
        et[(gafas & (metal <= 0.5)) | patillas] = K["Gafas"]

    # --- 5) Cara: ojos, boca y dientes (respecto al centro de la cabeza) ----------------
    cara = (z > 0.56) & (z < 0.8) & (y < -0.08) & (np.abs(xr) < 0.17) & libre()
    ojo = cara & (z > 0.64) & (z < 0.77) & (np.abs(xr) > 0.02)
    et[ojo & (L > 80) & (croma < 10) & (rugo < 0.6)] = K["Brillo"]
    et[ojo & libre() & (rugo > 0.6) & (L > 55)] = K["Esclera"]
    et[ojo & libre() & (rugo > 0.6) & (L <= 55)] = K["Iris"]
    et[ojo & libre() & (L > 82) & (croma < 10)] = K["Brillo"]
    boca = cara & libre() & (z > 0.58) & (z < 0.67) & (np.abs(xr) < 0.1)
    et[boca & (L > 76) & (croma < 14)] = K["Dientes"]
    roja = boca & libre() & (A > 26)
    if roja.sum() > 50:
        # sonrisa en "D": fila de dientes arriba, lengua abajo al centro, interior oscuro
        z_sup, z_inf = np.percentile(z[roja], 98), np.percentile(z[roja], 2)
        alto_boca = max(z_sup - z_inf, 1e-3)
        dientes = roja & (z > z_sup - 0.22 * alto_boca) & (np.abs(xr) < 0.06)
        lengua = roja & ~dientes & (z < z_inf + 0.45 * alto_boca) & (np.abs(xr) < 0.045)
        et[dientes] = K["Dientes"]
        et[lengua] = K["Lengua"]
        et[roja & ~dientes & ~lengua] = K["Boca"]

    # --- 6) Reloj (muñeca de la izquierda de la imagen) y pulseras (mano que saluda) ----
    lado = np.sign(np.median(x[(z > 0.25) & (z < 0.42) & (np.abs(xt) > 0.18)]) or -1)
    reloj = (xt * lado > 0.13) & (z > 0.24) & (z < 0.42) & libre()
    if (reloj & (B > 26) & (A > 9)).sum() > 20:          # altura de la correa = altura del reloj
        zc = np.median(z[reloj & (B > 26) & (A > 9) & (L > 34) & (L < 58)])
    else:
        zc = 0.345
    en_munieca = reloj & (np.abs(z - zc) < 0.035)
    et[reloj & ~en_munieca & (metal > 0.3)] = K["Piel"]   # brillos sueltos en la mano: piel
    reloj = en_munieca
    et[reloj & (metal > 0.3)] = K["Reloj"]
    et[reloj & libre() & (B > 26) & (L > 34) & (L < 58) & (A > 9)] = K["Correa"]
    pul = (xt * -lado > 0.13) & (z > 0.52) & (z < 0.7) & (metal > 0.3) & libre()
    mano = np.zeros(N, bool)
    if pul.sum() > 20:                                    # la mano que saluda nace de las pulseras
        w = np.median(np.c_[x, y, z][pul], 0)
        mano = np.linalg.norm(np.c_[x, y, z] - (w + np.array([0.03 * -lado, 0, 0.07])), axis=1) < 0.12
    et[pul & (A > 16)] = K["Pulsera_Vino"]
    et[pul & libre() & (B > 12) & (L > 44)] = K["Pulsera_Oro"]
    et[pul & libre() & (L >= 48) & (croma < 9)] = K["Pulsera_Blanca"]
    et[pul & libre() & (L < 36)] = K["Pulsera_Cafe"]
    et[pul & libre()] = K["Dije"]

    # --- 7) Botones, camiseta interior y otros metales -----------------------------------
    met_libre = (metal > 0.5) & libre() & (z > zb + 0.06)
    et[met_libre & (z > 0.24) & (z < 0.56) & (np.abs(xt) < 0.06) & (y < 0)] = K["Botones"]
    cuello = (z > 0.47) & (z < 0.57) & (np.abs(xt) < 0.07) & (y < -0.02) & libre()
    et[cuello & (croma < 8) & (L > 55)] = K["Camiseta"]
    et[(metal > 0.5) & libre() & (z > zb + 0.06) & (z < 0.7) & (L < 35)] = K["Gafas"]
    et[(metal > 0.5) & libre() & (z > zb + 0.06) & (z < 0.7)] = K["Dije"]   # arriba: se decide por color

    # --- 8) Resto: color más cercano entre las zonas posibles a esa altura ---------------
    resto = libre()
    cand = ["Piel", "Camisa", "Punos", "Pantalon", "Zapatos", "Cabello"]
    peso = np.array([1.0, 1.4, 1.4])
    D = np.stack([np.linalg.norm((lab[resto] - REF[c]) * peso, axis=1) for c in cand], 1)
    zr, xa, xh = z[resto], np.abs(xt[resto]), np.abs(xr[resto])
    BIG = 1e3
    D[:, 0] += np.where(zr < 0.2, BIG, 0)                              # piel: manos desde ~0.22
    D[:, 1] += np.where((zr < 0.2) | ((zr > 0.62) & (xh < 0.17)), BIG, 0)   # camisa: ni piernas ni cabeza
    D[:, 2] += np.where((xa < 0.15) | (zr < 0.28) | (zr > 0.66) | (croma[resto] > 21), BIG, 0)  # puños: brazos
    D[:, 3] += np.where(zr > 0.34, BIG, 0)                             # pantalón: sólo abajo
    D[:, 4] += np.where(zr > zb + 0.085, BIG, 0)                       # zapatos: sólo en los pies
    D[:, 5] += np.where((zr < 0.52) | mano[resto], BIG, 0)              # cabello: arriba y no en la mano
    et[resto] = np.array([K[c] for c in cand])[D.argmin(1)]

    # --- 9) Rubor en las mejillas (la sombra del pelo la pone el material con AO) --------
    piel = et == K["Piel"]
    for s in (-1, 1):                                              # óvalo bajo cada ojo
        dx = (xr - s * 0.112) / 0.032
        dz = (z - 0.648) / 0.018
        et[piel & (dx * dx + dz * dz < 1.0) & (y < -0.06) & (nor[:, 1] < -0.2)] = K["Rubor"]

    log("zonas: " + ", ".join(f"{c}={int((et == i).sum())}" for i, c in enumerate(CLASES) if (et == i).any()))
    return et


# =============================================================================
#  MATERIALES (Principled BSDF)
# =============================================================================
MATERIALES = {   # acabados del JSON
    "Piel":           dict(rug=0.62, sss=0.15),                # vinilo mate aterciopelado
    "Rubor":          dict(rug=0.62, sss=0.15, mezcla=("Piel", RUBOR_OPACIDAD)),
    "Cabello":        dict(rug=0.72, sombra="Cabello_Sombra"),   # huecos más oscuros con AO
    "Iris":           dict(rug=0.25, coat=0.45),              # brillante (sin espejo)
    "Esclera":        dict(rug=0.3, coat=0.45),
    "Brillo":         dict(rug=0.1, coat=1.0, emision=0.8),
    "Boca":           dict(rug=0.5),                          # semi-mate
    "Lengua":         dict(rug=0.5),
    "Dientes":        dict(rug=0.35),
    "Gafas":          dict(rug=0.45),                         # satinado mate
    "Lentes":         dict(rug=0.04, coat=1.0, alfa=0.85, spec=0.8),   # tinte oscuro translúcido
    "Camisa":         dict(rug=0.88, sheen=0.3, tela=0.05),   # tela mate
    "Punos":          dict(rug=0.88, sheen=0.3, tela=0.05),
    "Botones":        dict(rug=0.7),
    "Camiseta":       dict(rug=0.9, sheen=0.2),
    "Pantalon":       dict(rug=0.85, sheen=0.2, tela=0.04),
    "Zapatos":        dict(rug=0.45),                         # liso semi-mate
    "Correa":         dict(rug=0.65),                         # cuero
    "Reloj":          dict(rug=0.25, metal=0.85),             # metálico brillante
    "Pulsera_Vino":   dict(rug=0.75), "Pulsera_Oro": dict(rug=0.5, metal=0.4),
    "Pulsera_Blanca": dict(rug=0.6), "Pulsera_Cafe": dict(rug=0.75),
    "Dije":           dict(rug=0.25, metal=1.0),
    "Base":           dict(rug=0.5),                          # satinado mate
}


def _lineal(h):
    c = hex_rgb(h)
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1.0,)


def _poner(b, nombre, valor):
    if nombre in b.inputs:
        b.inputs[nombre].default_value = valor


def crear_material(nombre):
    p = MATERIALES.get(nombre, {})
    m = bpy.data.materials.new("Tripo_" + nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    color = _lineal(PALETA[nombre])
    if p.get("mezcla"):                          # p. ej. rubor al 45 % sobre la piel
        otro, op = p["mezcla"]
        fondo = _lineal(PALETA[otro])
        color = tuple(op * c + (1 - op) * f for c, f in zip(color[:3], fondo[:3])) + (1.0,)
    _poner(b, "Base Color", color)
    _poner(b, "Roughness", p.get("rug", 0.8))
    _poner(b, "Metallic", p.get("metal", 0.0))
    _poner(b, "Specular IOR Level", p.get("spec", 0.4))
    if p.get("sss"):
        _poner(b, "Subsurface Weight", p["sss"])
        _poner(b, "Subsurface Radius", (1.0, 0.45, 0.28))
        _poner(b, "Subsurface Scale", 0.03)
    if p.get("sheen"):
        _poner(b, "Sheen Weight", p["sheen"])
    if p.get("coat"):
        _poner(b, "Coat Weight", p["coat"])
        _poner(b, "Coat Roughness", 0.05)
    if p.get("emision"):
        _poner(b, "Emission Color", color)
        _poner(b, "Emission Strength", p["emision"])
    if p.get("alfa"):
        _poner(b, "Alpha", p["alfa"])
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        elif hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    if p.get("sombra"):                          # oclusión ambiental: huecos con el color de sombra
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = 0.03
        mezcla = nt.nodes.new("ShaderNodeMix")
        mezcla.data_type = "RGBA"
        mezcla.inputs[6].default_value = _lineal(PALETA[p["sombra"]])
        mezcla.inputs[7].default_value = color
        rampa = nt.nodes.new("ShaderNodeMapRange")
        rampa.inputs["From Min"].default_value, rampa.inputs["From Max"].default_value = 0.35, 0.95
        nt.links.new(ao.outputs["AO"], rampa.inputs["Value"])
        nt.links.new(rampa.outputs["Result"], mezcla.inputs[0])
        nt.links.new(mezcla.outputs[2], b.inputs["Base Color"])
    if p.get("tela"):                            # relieve fino de tela (sin texturas externas)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ruido = nt.nodes.new("ShaderNodeTexNoise")
        ruido.inputs["Scale"].default_value = 900.0
        ruido.inputs["Detail"].default_value = 4.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = p["tela"]
        bump.inputs["Distance"].default_value = 0.0005
        nt.links.new(tc.outputs["Object"], ruido.inputs["Vector"])
        nt.links.new(ruido.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = color
    return m


# =============================================================================
#  PASOS
# =============================================================================
def importar_glb(ruta):
    if not os.path.isfile(ruta):
        raise FileNotFoundError(f"No encuentro el archivo: {ruta}")
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    col = bpy.data.collections.get(COLECCION)
    if col:                                     # re-ejecución: borra la importación anterior
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        col = bpy.data.collections.new(COLECCION)
        bpy.context.scene.collection.children.link(col)
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ruta)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    for o in nuevos:                            # todo a nuestra colección
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    mallas = [o for o in nuevos if o.type == "MESH" and len(o.data.polygons)]
    if not mallas:
        raise RuntimeError("El .glb no contiene mallas.")
    print(f"Importado: {len(mallas)} malla(s), {sum(len(o.data.polygons) for o in mallas)} caras")
    return mallas


def _imagen_aguas_arriba(socket, visitados=None):
    """Primer nodo de imagen conectado (directa o indirectamente) a un socket."""
    visitados = visitados or set()
    for link in socket.links:
        n = link.from_node
        if n.name in visitados:
            continue
        visitados.add(n.name)
        if n.type == "TEX_IMAGE" and n.image:
            return n.image, link.from_socket.name
        for s in n.inputs:
            r = _imagen_aguas_arriba(s, visitados)
            if r:
                return r
    return None


def _pixeles(img):
    w, h = img.size
    if w == 0 or h == 0:
        return None
    px = np.empty(w * h * img.channels, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, img.channels)


def muestrear_textura(o):
    """Color sRGB, rugosidad y metal de la textura original en cada cara (antes de borrarla)."""
    me = o.data
    n = len(me.polygons)
    rgb = np.full((n, 3), 0.5, np.float32)
    rugo = np.full(n, 0.5, np.float32)
    metal = np.zeros(n, np.float32)
    if not me.uv_layers.active:
        print("  Sin UV: se clasifica solo por posición.")
        return rgb, rugo, metal, False
    nl = len(me.loops)
    uv = np.empty(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2) % 1.0
    ls = np.empty(n, np.int32); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(n, np.int32); me.polygons.foreach_get("loop_total", lt)
    mi = np.empty(n, np.int32); me.polygons.foreach_get("material_index", mi)
    # 4 muestras por cara (centro + 3 esquinas hacia el centro) para evitar bordes de isla
    c0, c1, c2 = uv[ls], uv[ls + 1], uv[ls + np.minimum(2, lt - 1)]
    cen = (c0 + c1 + c2) / 3
    muestras = [cen, (c0 + cen) / 2, (c1 + cen) / 2, (c2 + cen) / 2]
    hubo_textura = False
    for idx, slot in enumerate(o.material_slots):
        m = slot.material
        caras = mi == idx
        if not caras.any() or not m or not m.use_nodes:
            continue
        b = next((nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        col_img = _imagen_aguas_arriba(b.inputs["Base Color"])
        if col_img:
            px = _pixeles(col_img[0])
            if px is not None:
                h, w = px.shape[:2]
                acc = np.zeros((caras.sum(), 3), np.float32)
                for s in muestras:
                    u, v = s[caras, 0], s[caras, 1]
                    acc += px[np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1), :3]
                rgb[caras] = acc / len(muestras)
                hubo_textura = True
        else:
            rgb[caras] = b.inputs["Base Color"].default_value[:3]
        rm_img = _imagen_aguas_arriba(b.inputs["Roughness"]) or _imagen_aguas_arriba(b.inputs["Metallic"])
        if rm_img:
            px = _pixeles(rm_img[0])
            if px is not None:
                h, w = px.shape[:2]
                u, v = cen[caras, 0], cen[caras, 1]
                p = px[np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1)]
                rugo[caras] = p[:, 1]           # glTF: G = rugosidad, B = metal
                metal[caras] = p[:, 2]
    print(f"  Textura leída: {'sí' if hubo_textura else 'no (solo posición)'}")
    return rgb, rugo, metal, hubo_textura


def _datos_geometricos(mallas):
    cens, nors = [], []
    for o in mallas:
        me = o.data
        n = len(me.polygons)
        c = np.empty(n * 3, np.float32); me.polygons.foreach_get("center", c)
        d = np.empty(n * 3, np.float32); me.polygons.foreach_get("normal", d)
        M = np.array(o.matrix_world)
        cens.append(c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        nn = d.reshape(-1, 3) @ np.linalg.inv(M[:3, :3])
        nors.append(nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9))
    return cens, nors


def suavizar_etiquetas(o, et, pasadas=2):
    """Voto por mayoría entre caras vecinas para quitar puntos sueltos en las zonas grandes."""
    if pasadas <= 0:
        return et
    me = o.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    _, soldado = np.unique(np.round(co.reshape(-1, 3) / 1e-5).astype(np.int64), axis=0, return_inverse=True)
    soldado = soldado.ravel()
    fv = np.empty(len(me.polygons) * 3, np.int64)
    if all(len(p.vertices) == 3 for p in me.polygons[:1000]) and len(me.loops) == 3 * len(me.polygons):
        me.polygons.foreach_get("vertices", fv)
        fv = soldado[fv.reshape(-1, 3)]
    else:
        return et                                # sólo para mallas trianguladas (Tripo lo es)
    grandes = np.array([CLASES.index(c) for c in ("Piel", "Camisa", "Punos", "Pantalon", "Zapatos", "Cabello")])
    es_grande = np.isin(np.arange(len(CLASES)), grandes)
    for _ in range(pasadas):
        votos = np.zeros((soldado.max() + 1, len(CLASES)), np.int32)
        np.add.at(votos, (fv.ravel(), np.repeat(et, 3)), 1)
        suma = votos[fv[:, 0]] + votos[fv[:, 1]] + votos[fv[:, 2]]
        nuevo = suma.argmax(1)
        fuerte = suma[np.arange(len(et)), nuevo] >= 0.6 * suma.sum(1)
        cambia = fuerte & es_grande[et] & es_grande[nuevo] & (nuevo != et)
        et = np.where(cambia, nuevo, et)
    return et


def limpiar_materiales(mallas):
    viejos = {s.material for o in mallas for s in o.material_slots if s.material}
    for o in mallas:
        o.data.materials.clear()
    for m in viejos:
        if m.users == 0:
            bpy.data.materials.remove(m)
    for img in list(bpy.data.images):          # texturas de Tripo que ya nadie usa
        if img.users == 0:
            bpy.data.images.remove(img)
    print(f"  Materiales originales eliminados: {len(viejos)}")


def asignar_materiales(o, et):
    usados = [c for i, c in enumerate(CLASES) if (et == i).any()]
    for c in usados:
        m = bpy.data.materials.get("Tripo_" + c)
        if m:
            bpy.data.materials.remove(m)
    mats = {c: crear_material(c) for c in usados}
    for c in usados:
        o.data.materials.append(mats[c])
    remap = np.full(len(CLASES), 0, np.int32)
    for k, c in enumerate(usados):
        remap[CLASES.index(c)] = k
    o.data.polygons.foreach_set("material_index", remap[et].astype(np.int32))
    o.data.update()


def corregir_normales_y_suavizar(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    if FUSIONAR_VERTICES:
        bpy.ops.mesh.remove_doubles(threshold=1e-5)     # suelda costuras UV (los UV se conservan)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if o.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bpy.ops.object.shade_smooth()
    o.select_set(False)


# =============================================================================
#  ESTUDIO Y RENDER DE VISTAS (opcional): fondo gris azulado, 3 softboxes, 85 mm
# =============================================================================
def preparar_estudio(mallas):
    """Estudio parecido a la hoja de referencia. Todo va en la colección 'Tripo_Estudio'."""
    col = bpy.data.collections.get("Tripo_Estudio")
    if col:
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        col = bpy.data.collections.new("Tripo_Estudio")
        bpy.context.scene.collection.children.link(col)
    esquinas = np.array([o.matrix_world @ Vector(c) for o in mallas for c in o.bound_box])
    mn, mx = esquinas.min(0), esquinas.max(0)
    H = mx[2] - mn[2]
    centro = Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2] + H * 0.5))

    # Ciclorama (fondo infinito) con degradado por emisión para que se vea parejo
    import bmesh
    bm = bmesh.new()
    piso, Rc, y0 = mn[2], 1.2 * H, mx[1] + 0.8 * H
    perfil = [(mn[1] - 6 * H, piso), (y0, piso)]
    perfil += [(y0 + Rc * np.sin(a), piso + Rc - Rc * np.cos(a)) for a in np.linspace(0, np.pi / 2, 14)[1:]]
    perfil.append((y0 + Rc, piso + 6 * H))
    filas = [[bm.verts.new((xx, yy, zz)) for yy, zz in perfil] for xx in (centro.x - 7 * H, centro.x + 7 * H)]
    for i in range(len(perfil) - 1):
        bm.faces.new((filas[0][i], filas[1][i], filas[1][i + 1], filas[0][i + 1]))
    me = bpy.data.meshes.new("Tripo_Ciclorama")
    bm.to_mesh(me); bm.free()
    cic = bpy.data.objects.new("Tripo_Ciclorama", me)
    col.objects.link(cic)
    cic.modifiers.new("Subdivision", "SUBSURF").levels = 2
    for pgn in me.polygons:
        pgn.use_smooth = True
    m = bpy.data.materials.get("Tripo_Fondo") or bpy.data.materials.new("Tripo_Fondo")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mapa = nt.nodes.new("ShaderNodeMapRange"); rampa = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mapa.inputs["Value"])
    mapa.inputs["From Min"].default_value, mapa.inputs["From Max"].default_value = piso, piso + 2.5 * H
    nt.links.new(mapa.outputs["Result"], rampa.inputs["Fac"])
    rampa.color_ramp.elements[0].color = _lineal("#AEB9C2")
    rampa.color_ramp.elements[1].color = _lineal("#DCE3E8")
    bs.inputs["Base Color"].default_value = _lineal("#6C757D")
    bs.inputs["Roughness"].default_value = 1.0
    nt.links.new(rampa.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.8
    cic.data.materials.append(m)

    def softbox(nombre, desde, energia, tam, color, apunta):
        d = bpy.data.lights.new(nombre, "AREA")
        d.energy, d.size, d.color = energia * H * H, tam * H, color
        o = bpy.data.objects.new(nombre, d)
        o.location = centro + Vector(desde) * H
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (Vector(apunta) - o.location).to_track_quat("-Z", "Y")
        col.objects.link(o)
    softbox("Tripo_Key", (-1.7, -2.2, 1.7), 120, 1.4, (1.0, 0.97, 0.93), centro)
    softbox("Tripo_Fill", (2.3, -1.7, 0.4), 35, 1.6, (0.92, 0.95, 1.0), centro)
    softbox("Tripo_Rim", (0.8, 1.0, 1.9), 170, 0.8, (1.0, 0.97, 0.94), centro + Vector((0, 0, 0.3 * H)))

    dcam = bpy.data.cameras.new("Tripo_Camara_85mm")
    dcam.lens, dcam.sensor_width = 85, 36
    cam = bpy.data.objects.new("Tripo_Camara_85mm", dcam)
    col.objects.link(cam)
    cam.location = centro + Vector((-0.12, -3.3, 0.3)) * H
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (centro - Vector((0, 0, 0.02 * H)) - cam.location).to_track_quat("-Z", "Y")
    sc = bpy.context.scene
    sc.camera = cam
    motores = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in motores else "BLENDER_EEVEE"
    for attr, val in (("taa_render_samples", 96), ("use_raytracing", True), ("use_gtao", True)):
        if hasattr(sc.eevee, attr):
            setattr(sc.eevee, attr, val)
    sc.render.resolution_x, sc.render.resolution_y = 1200, 1500
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = sc.world or bpy.data.worlds.new("Tripo_Mundo")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = _lineal("#DDE3E9")
    bg.inputs[1].default_value = 0.25
    return cam


VISTAS = {"frente": 0, "tres_cuartos": 35, "perfil": 90, "espalda": 180}


def render_vistas(mallas, carpeta, prefijo="rodrigo-tripo"):
    """Gira el modelo y guarda un PNG por vista (frente, 3/4, perfil, espalda)."""
    os.makedirs(carpeta, exist_ok=True)
    giros = {o: o.rotation_euler[2] for o in mallas}
    sc = bpy.context.scene
    rutas = []
    for nombre, grados in VISTAS.items():
        for o in mallas:
            o.rotation_mode = "XYZ"
            o.rotation_euler[2] = giros[o] - np.radians(grados)
        sc.render.filepath = os.path.join(carpeta, f"{prefijo}-{nombre}.png")
        bpy.ops.render.render(write_still=True)
        rutas.append(sc.render.filepath)
    for o, g in giros.items():
        o.rotation_euler[2] = g
    print("Vistas:", rutas)
    return rutas


def main(ruta=RUTA_GLB, blend=None, estudio=True, vistas=None):
    """vistas: carpeta donde guardar los renders de frente/3-4/perfil/espalda (opcional)."""
    t = time.time()
    mallas = importar_glb(ruta)
    cens, nors = _datos_geometricos(mallas)
    datos = [muestrear_textura(o) for o in mallas]
    # Clasificación conjunta (las alturas se miden sobre el modelo completo)
    cen = np.concatenate(cens); nor = np.concatenate(nors)
    rgb = np.concatenate([d[0] for d in datos]); rugo = np.concatenate([d[1] for d in datos])
    metal = np.concatenate([d[2] for d in datos])
    et_total = clasificar(cen, nor, rgb, rugo, metal)
    limpiar_materiales(mallas)
    ini = 0
    for o in mallas:
        n = len(o.data.polygons)
        et = suavizar_etiquetas(o, et_total[ini:ini + n].copy(), SUAVIZAR_ETIQUETAS)
        ini += n
        asignar_materiales(o, et)
        corregir_normales_y_suavizar(o)
    if estudio:
        preparar_estudio(mallas)
    if blend:
        bpy.ops.wm.save_as_mainfile(filepath=blend, copy=True)
        print("BLEND:", blend)
    if vistas:
        render_vistas(mallas, vistas)
    print(f"Listo en {time.time() - t:.1f} s")
    return mallas

if __name__ == "__main__":
    main()
