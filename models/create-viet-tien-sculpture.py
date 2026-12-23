import array
import math
import os

import bpy


ROOT = r"D:\UEH\gab-trading"
OUTPUT = os.path.join(ROOT, "models")
PORTRAIT_PATH = os.path.join(ROOT, "record", "evidence", "doan-viet-tien-avatar.webp")
BLEND_PATH = os.path.join(OUTPUT, "doan-viet-tien-sculpture.blend")
GLB_PATH = os.path.join(OUTPUT, "doan-viet-tien-sculpture.glb")


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for datablock in list(datablocks):
            if datablock.users == 0:
                datablocks.remove(datablock)


def make_material(name, color, roughness=0.65, metallic=0.0):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return material


def make_smooth_sphere(name, location, scale, material, segments=40, rings=28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def make_loft(name, rings, material, segments=64, texture_uv=False):
    vertices = []
    faces = []
    uv_layer_values = []
    for ring_index, ring in enumerate(rings):
        for segment in range(segments):
            angle = segment / segments * math.tau
            vertices.append((
                math.sin(angle) * ring["width"],
                -math.cos(angle) * ring["depth"],
                ring["height"],
            ))
            if texture_uv:
                uv_layer_values.append(((segment / segments + 0.5) % 1.0, ring_index / (len(rings) - 1)))

    for ring_index in range(len(rings) - 1):
        for segment in range(segments):
            next_segment = (segment + 1) % segments
            a = ring_index * segments + segment
            b = ring_index * segments + next_segment
            c = (ring_index + 1) * segments + segment
            d = (ring_index + 1) * segments + next_segment
            faces.extend(((a, b, c), (b, d, c)))

    mesh = bpy.data.meshes.new(name + " Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    if texture_uv:
        uv_layer = mesh.uv_layers.new(name="Portrait UV")
        for polygon in mesh.polygons:
            for loop_index in polygon.loop_indices:
                vertex_index = mesh.loops[loop_index].vertex_index
                uv_layer.data[loop_index].uv = uv_layer_values[vertex_index]
    return obj


def make_panel(name, points, material):
    mesh = bpy.data.meshes.new(name + " Mesh")
    mesh.from_pydata(points, [], [tuple(range(len(points)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def make_curve(name, points, material, radius=0.012, resolution=3):
    curve = bpy.data.curves.new(name + " Curve", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 16
    curve.bevel_depth = radius
    curve.bevel_resolution = resolution
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bezier_point, point in zip(spline.bezier_points, points):
        bezier_point.co = point
        bezier_point.handle_left_type = "AUTO"
        bezier_point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def build_face_texture():
    source = bpy.data.images.load(PORTRAIT_PATH, check_existing=True)
    source_width, source_height = source.size
    source_pixels = array.array("f", source.pixels[:])
    size = 512
    output_pixels = array.array("f")
    base_skin = (0.58, 0.34, 0.24, 1.0)

    for y in range(size):
        source_y = int(108 + y / (size - 1) * 292)
        for x in range(size):
            if 128 <= x < 384:
                source_x = int(70 + (x - 128) / 255 * 260)
                index = (source_y * source_width + source_x) * 4
                red, green, blue, alpha = source_pixels[index:index + 4]
                is_yellow_background = red > 0.72 and green > 0.54 and blue < 0.56 and red - green < 0.4
                if is_yellow_background:
                    output_pixels.extend(base_skin)
                else:
                    output_pixels.extend((red, green, blue, alpha))
            else:
                output_pixels.extend(base_skin)

    image = bpy.data.images.new("Viet Tien Portrait Diffuse", width=size, height=size, alpha=True)
    image.pixels.foreach_set(output_pixels)
    image.pack()
    return image


def add_face_texture(material, image):
    nodes = material.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.72
    shader.inputs["Subsurface Weight"].default_value = 0.035
    image_node = nodes.new("ShaderNodeTexImage")
    image_node.name = "Portrait Texture"
    image_node.label = "Portrait projected onto sculpted head"
    image_node.image = image
    image_node.interpolation = "Linear"
    material.node_tree.links.new(image_node.outputs["Color"], shader.inputs["Base Color"])


def build_model():
    os.makedirs(OUTPUT, exist_ok=True)
    clear_scene()
    bpy.context.scene.unit_settings.system = "METRIC"

    skin = make_material("Skin | warm natural", (0.58, 0.34, 0.24), 0.72)
    face = make_material("Face | portrait sculpt", (1.0, 1.0, 1.0), 0.72)
    add_face_texture(face, build_face_texture())
    suit = make_material("Suit | midnight navy", (0.025, 0.035, 0.075), 0.78)
    lapel = make_material("Lapel | tailored navy", (0.06, 0.075, 0.14), 0.7)
    shirt = make_material("Shirt | warm ivory", (0.9, 0.87, 0.8), 0.52)
    tie = make_material("Tie | deep blue", (0.035, 0.07, 0.15), 0.48)
    hair = make_material("Hair | natural black", (0.018, 0.013, 0.012), 0.42)
    hair_ridge = make_material("Hair | soft highlights", (0.055, 0.038, 0.03), 0.44)
    shadow = make_material("Facial creases", (0.18, 0.105, 0.078), 0.82)
    gold = make_material("Tailoring details", (0.46, 0.31, 0.12), 0.34, 0.48)

    model_objects = []
    body = make_loft("Tailored shoulders and chest", [
        {"height": 0.05, "width": 0.54, "depth": 0.3},
        {"height": 0.28, "width": 0.75, "depth": 0.38},
        {"height": 0.56, "width": 0.9, "depth": 0.46},
        {"height": 0.98, "width": 1.0, "depth": 0.49},
        {"height": 1.34, "width": 1.03, "depth": 0.47},
        {"height": 1.67, "width": 0.9, "depth": 0.4},
        {"height": 1.9, "width": 0.6, "depth": 0.29},
        {"height": 1.98, "width": 0.33, "depth": 0.2},
    ], suit)
    model_objects.append(body)

    neck = make_loft("Neck", [
        {"height": 1.82, "width": 0.22, "depth": 0.2},
        {"height": 2.08, "width": 0.24, "depth": 0.22},
        {"height": 2.34, "width": 0.22, "depth": 0.2},
        {"height": 2.55, "width": 0.19, "depth": 0.17},
    ], skin, 48)
    model_objects.append(neck)

    head = make_loft("Sculpted portrait head", [
        {"height": 2.42, "width": 0.09, "depth": 0.13},
        {"height": 2.5, "width": 0.21, "depth": 0.23},
        {"height": 2.64, "width": 0.34, "depth": 0.32},
        {"height": 2.84, "width": 0.45, "depth": 0.39},
        {"height": 3.04, "width": 0.49, "depth": 0.42},
        {"height": 3.25, "width": 0.5, "depth": 0.43},
        {"height": 3.45, "width": 0.47, "depth": 0.41},
        {"height": 3.65, "width": 0.42, "depth": 0.37},
        {"height": 3.82, "width": 0.3, "depth": 0.28},
        {"height": 3.91, "width": 0.12, "depth": 0.13},
        {"height": 3.93, "width": 0.015, "depth": 0.02},
    ], face, 72, texture_uv=True)
    model_objects.append(head)

    for side in (-1, 1):
        model_objects.append(make_smooth_sphere(
            "Ear " + str(side), (side * 0.49, -0.015, 3.1), (0.15, 0.105, 0.22), skin
        ))
        model_objects.append(make_smooth_sphere(
            "Ear fold " + str(side), (side * 0.515, -0.102, 3.1), (0.065, 0.035, 0.13), shadow, 24, 16
        ))

    model_objects.append(make_smooth_sphere("Nose bridge", (0, -0.425, 3.05), (0.09, 0.12, 0.22), skin))
    model_objects.append(make_smooth_sphere("Nose tip", (0, -0.535, 2.94), (0.105, 0.105, 0.08), skin, 32, 20))
    for side in (-1, 1):
        model_objects.append(make_smooth_sphere(
            "Nostril " + str(side), (side * 0.065, -0.515, 2.895), (0.028, 0.018, 0.016), shadow, 20, 12
        ))

    model_objects.append(make_smooth_sphere("Combed hair cap", (0, 0.025, 3.82), (0.51, 0.48, 0.34), hair))
    for side in (-1, 1):
        model_objects.append(make_smooth_sphere(
            "Sideburn " + str(side), (side * 0.425, -0.015, 3.57), (0.1, 0.16, 0.23), hair, 28, 20
        ))

    model_objects.append(make_smooth_sphere(
        "Swept fringe", (-0.12, -0.32, 4.01), (0.32, 0.16, 0.1), hair_ridge, 32, 20
    ))
    for strand in range(9):
        x = -0.36 + strand * 0.09
        remaining = math.sqrt(max(0.08, 1 - (x / 0.51) ** 2))
        points = []
        for step in range(7):
            angle = -math.pi / 2 + step / 6 * math.pi
            points.append((
                x,
                -0.48 * remaining * math.cos(angle) - 0.008,
                3.82 + 0.34 * remaining * math.sin(angle),
            ))
        model_objects.append(make_curve("Combed hair groove " + str(strand), points, hair_ridge, 0.006, 2))

    model_objects.extend([
        make_panel("Ivory shirt front", [
            (-0.29, -0.425, 1.91), (0.29, -0.425, 1.91),
            (0.23, -0.42, 0.22), (-0.23, -0.42, 0.22),
        ], shirt),
        make_panel("Left jacket lapel", [
            (-0.31, -0.49, 1.94), (-0.62, -0.51, 1.72),
            (-0.26, -0.52, 0.5), (0.02, -0.53, 1.35), (-0.04, -0.52, 1.78),
        ], lapel),
        make_panel("Right jacket lapel", [
            (0.31, -0.49, 1.94), (0.62, -0.51, 1.72),
            (0.26, -0.52, 0.5), (-0.02, -0.53, 1.35), (0.04, -0.52, 1.78),
        ], lapel),
        make_panel("Tie knot", [
            (-0.12, -0.55, 1.85), (0, -0.56, 1.95),
            (0.12, -0.55, 1.85), (0, -0.57, 1.63),
        ], tie),
        make_panel("Tie body", [
            (-0.1, -0.54, 1.63), (0.1, -0.54, 1.63),
            (0.2, -0.52, 0.33), (0, -0.55, 0.2), (-0.2, -0.52, 0.33),
        ], tie),
    ])

    for side in (-1, 1):
        model_objects.append(make_curve("Jacket seam " + str(side), [
            (side * 0.78, -0.36, 1.72),
            (side * 0.94, -0.43, 1.27),
            (side * 0.86, -0.41, 0.72),
        ], lapel, 0.012, 2))
    for index in range(5):
        z = 1.43 - index * 0.22
        model_objects.append(make_smooth_sphere(
            "Tie stitch " + str(index), (0, -0.565, z), (0.018, 0.012, 0.018), gold, 12, 8
        ))

    root = bpy.data.objects.new("Doan Viet Tien | Bust Root", None)
    bpy.context.collection.objects.link(root)
    for obj in model_objects:
        obj.parent = root
    root["artist_id"] = "doan-viet-tien"
    root["artist_name"] = "Đoàn Việt Tiến"
    root["asset_type"] = "custom portrait-textured 3D bust"
    root["model_height"] = 4.1

    bpy.context.view_layer.objects.active = root
    bpy.ops.object.select_all(action="DESELECT")
    for obj in model_objects:
        obj.select_set(True)
    root.select_set(True)
    bpy.context.scene.render.engine = "BLENDER_EEVEE_NEXT"
    bpy.context.scene.render.resolution_x = 1200
    bpy.context.scene.render.resolution_y = 1200
    bpy.context.scene.render.resolution_percentage = 100

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in model_objects:
        obj.select_set(True)
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_image_format="AUTO",
    )
    print("Saved Blender sculpture:", BLEND_PATH)
    print("Exported web model:", GLB_PATH)


build_model()
