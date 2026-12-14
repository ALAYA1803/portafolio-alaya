# =============================================================================
#  Rodrigo · versión final pintada → .glb ligero para el portafolio (Blender bpy)
# -----------------------------------------------------------------------------
#  Ejecutar con "verison final.blend" abierto (Scripting o MCP de Blender):
#      ns = {"__name__": "web"}
#      exec(open(r"...\src\blender\optimizar_para_web.py", encoding="utf-8").read(), ns)
#      ns["main"](carpeta=r"D:\pc_alaya\compualaya\portafolio\assets\models")
#
#  1. Duplica la malla pintada (el original no se toca) y la reduce con Decimate.
#  2. Hace un UV nuevo sin solapes en la copia ligera.
#  3. Hornea (Cycles) el color de TODOS tus materiales —planos y con textura— en una
#     sola textura de color + una de rugosidad, del modelo original a la copia ligera.
#  4. Deja la copia con un único material y la exporta a .glb (Y arriba, metros).
#  Al final NO guarda tu .blend: guarda una copia aparte (rodrigo-final-web.blend).
# =============================================================================
import os
import time
import bpy

OBJETO = None              # None = la malla con más caras de la escena activa
PROPORCION = 0.14          # 500 k caras → ~70 k
TEXTURA = 2048             # lado de las texturas horneadas
NOMBRE = "rodrigo-final"


def malla_principal():
    if OBJETO:
        return bpy.data.objects[OBJETO]
    mallas = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get()]
    return max(mallas, key=lambda o: len(o.data.polygons))


def _activar(o):
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def crear_version_ligera(alta):
    """Copia de la malla con Decimate aplicado y UV nuevo sin solapes."""
    vieja = bpy.data.objects.get(NOMBRE + "_web")
    if vieja:
        bpy.data.objects.remove(vieja, do_unlink=True)
    baja = alta.copy()
    baja.data = alta.data.copy()
    baja.name = baja.data.name = NOMBRE + "_web"
    for c in alta.users_collection:
        c.objects.link(baja)
    _activar(baja)
    dec = baja.modifiers.new("Decimate", "DECIMATE")
    dec.decimate_type, dec.ratio, dec.use_collapse_triangulate = "COLLAPSE", PROPORCION, True
    bpy.ops.object.modifier_apply(modifier=dec.name)
    # UV nuevo: proyección inteligente + empaquetado
    uv = baja.data.uv_layers.new(name="UV_Web")
    baja.data.uv_layers.active = uv
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004, area_weight=0.0, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    for capa in [u for u in baja.data.uv_layers if u.name != "UV_Web"]:
        baja.data.uv_layers.remove(capa)
    bpy.ops.object.shade_smooth()
    print(f"Versión ligera: {len(alta.data.polygons)} → {len(baja.data.polygons)} caras")
    return baja


def _imagen(nombre, color=True):
    img = bpy.data.images.get(nombre)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(nombre, TEXTURA, TEXTURA, alpha=False)
    img.colorspace_settings.name = "sRGB" if color else "Non-Color"
    return img


def hornear(alta, baja, carpeta):
    """Hornea color base y rugosidad de 'alta' (todos sus materiales) en 'baja'."""
    sc = bpy.context.scene
    motor = sc.render.engine
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 4
    img_color, img_rug = _imagen(NOMBRE + "_color"), _imagen(NOMBRE + "_rugosidad", color=False)
    # material temporal en la versión ligera con el nodo de imagen activo como destino
    mat = bpy.data.materials.new(NOMBRE + "_web")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    destino = nt.nodes.new("ShaderNodeTexImage")
    # nodos de imagen vacíos (p. ej. en el reloj) hornean magenta: se desconectan mientras tanto
    sueltos = []
    for m in {s.material for s in alta.material_slots if s.material and s.material.use_nodes}:
        for l in list(m.node_tree.links):
            if l.from_node.type == "TEX_IMAGE" and l.from_node.image is None:
                sueltos.append((m, l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier))
                m.node_tree.links.remove(l)
    baja.data.materials.clear()
    baja.data.materials.append(mat)
    ajustes = sc.render.bake
    ajustes.use_selected_to_active = True
    ajustes.cage_extrusion = 0.01
    ajustes.max_ray_distance = 0.03
    ajustes.margin = 6
    ajustes.use_pass_direct = ajustes.use_pass_indirect = False
    ajustes.use_pass_color = True
    bpy.ops.object.select_all(action="DESELECT")
    alta.select_set(True)
    baja.select_set(True)
    bpy.context.view_layer.objects.active = baja
    for img, tipo in ((img_color, "DIFFUSE"), (img_rug, "ROUGHNESS")):
        destino.image = img
        nt.nodes.active = destino
        t = time.time()
        bpy.ops.object.bake(type=tipo, pass_filter={"COLOR"} if tipo == "DIFFUSE" else set())
        img.filepath_raw = os.path.join(carpeta, img.name + ".png")
        img.file_format = "PNG"
        img.save()
        print(f"Horneado {tipo}: {time.time() - t:.1f} s → {img.filepath_raw}")
    for m, a, sa, b, sb in sueltos:   # se restauran tal como estaban
        nodos = m.node_tree.nodes
        salida = next(o for o in nodos[a].outputs if o.identifier == sa)
        entrada = next(i for i in nodos[b].inputs if i.identifier == sb)
        m.node_tree.links.new(salida, entrada)
    # material final: un solo Principled con las dos texturas
    nt.nodes.remove(destino)
    tex_c = nt.nodes.new("ShaderNodeTexImage"); tex_c.image = img_color
    tex_r = nt.nodes.new("ShaderNodeTexImage"); tex_r.image = img_rug
    nt.links.new(tex_c.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = 0.0
    sc.render.engine = motor
    return mat


def exportar(baja, ruta):
    _activar(baja)
    bpy.ops.export_scene.gltf(filepath=ruta, use_selection=True, use_active_scene=True, export_format="GLB", export_yup=True,
                              export_apply=True, export_materials="EXPORT", export_normals=True,
                              export_texcoords=True, export_image_format="JPEG", export_jpeg_quality=90,
                              export_animations=False, export_cameras=False, export_lights=False)
    print("GLB:", ruta, os.path.getsize(ruta) // 1024, "KB")


def main(carpeta, guardar_copia=True):
    t = time.time()
    os.makedirs(carpeta, exist_ok=True)
    alta = malla_principal()
    baja = crear_version_ligera(alta)
    hornear(alta, baja, carpeta)
    exportar(baja, os.path.join(carpeta, NOMBRE + ".glb"))
    if guardar_copia:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(carpeta, NOMBRE + "-web.blend"), copy=True)
    print(f"Listo en {time.time() - t:.1f} s")
    return baja


if __name__ == "__main__":
    main(os.path.join(os.path.dirname(bpy.data.filepath), "web"))
