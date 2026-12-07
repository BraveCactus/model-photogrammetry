import bpy
import json
import os
import sys
from mathutils import Matrix, Vector


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    args = {
        "scene": "scene.json",
        "blend": "blends/opu_improved_scene.blend",
        "lighting": "lighting.json",
        "template": "",
    }
    i = 0
    while i < len(argv):
        if argv[i] == "--scene":
            args["scene"] = argv[i + 1]
            i += 2
        elif argv[i] == "--blend":
            args["blend"] = argv[i + 1]
            i += 2
        elif argv[i] == "--lighting":
            args["lighting"] = argv[i + 1]
            i += 2
        elif argv[i] == "--template":
            args["template"] = argv[i + 1]
            i += 2
        else:
            i += 1
    return args


def make_texture_material(name, image_path):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.8

    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(image_path)
    tex.interpolation = "Closest"
    tex.extension = "EXTEND"

    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def add_marker(marker, parent, scene_dir):
    size = marker["plane_size"]
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = f"Marker_{marker['id']:02d}"

    transform = marker["T_RM"] if marker["body"] == "platform" else marker["T_SM"]

    obj.parent = parent
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_world = parent.matrix_world @ Matrix(transform)

    texture = os.path.join(scene_dir, marker["texture"])
    if not os.path.isfile(texture):
        raise FileNotFoundError(texture)
    mat = make_texture_material(f"ArUco_{marker['id']:02d}", texture)
    obj.data.materials.append(mat)
    return obj


def apply_camera(obj, cam):
    data = obj.data
    data.display_size = 0.25
    obj.matrix_world = Matrix(cam["T_WC"])
    width = cam["resolution"][0]
    fx = cam["K"][0][0]
    sensor_width = 36.0
    data.sensor_width = sensor_width
    data.sensor_fit = "HORIZONTAL"
    data.lens = fx * sensor_width / width
    data.shift_x = 0.0
    data.shift_y = 0.0
    obj["res_x"] = cam["resolution"][0]
    obj["res_y"] = cam["resolution"][1]
    return obj


def add_camera(cam):
    data = bpy.data.cameras.new(cam["name"])
    obj = bpy.data.objects.new(cam["name"], data)
    bpy.context.scene.collection.objects.link(obj)
    return apply_camera(obj, cam)


def add_lights(spec):
    for item in spec["lights"]:
        light = bpy.data.objects.get(item["name"])
        if light is None:
            bpy.ops.object.light_add(type="AREA", location=item["location"])
            light = bpy.context.object
            light.name = item["name"]
        light.location = item["location"]
        light.data.energy = item["energy"]
        light.data.size = item["size"]
        direction = Vector((0.0, 0.0, 0.0)) - light.location
        light.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = tuple(spec["world"]["color"])
    bg.inputs["Strength"].default_value = spec["world"]["strength"]


def setup_render(scene):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.view_settings.view_transform = "Standard"
    scene.eevee.taa_render_samples = 32


def main():
    args = parse_args()
    scene_path = os.path.abspath(args["scene"])
    blend_path = os.path.abspath(args["blend"])
    lighting_path = os.path.abspath(args["lighting"])
    template = os.path.abspath(args["template"])
    if not template:
        raise ValueError("--template is required")

    with open(scene_path, "r", encoding="utf-8") as f:
        spec = json.load(f)
    with open(lighting_path, "r", encoding="utf-8") as f:
        lighting = json.load(f)

    bpy.ops.wm.open_mainfile(filepath=template)
    scene = bpy.context.scene
    setup_render(scene)

    for o in list(bpy.data.objects):
        if o.name.startswith("Marker_"):
            bpy.data.objects.remove(o, do_unlink=True)

    for marker in spec["markers"]:
        parent = bpy.data.objects.get(marker["body"])
        if parent is None:
            raise KeyError(f"Marker {marker['id']}: object {marker['body']!r} not found")
        add_marker(marker, parent, os.path.dirname(scene_path))

    for cam in spec["cameras"]:
        obj = bpy.data.objects.get(cam["name"])
        if obj is None:
            add_camera(cam)
        else:
            apply_camera(obj, cam)

    add_lights(lighting)

    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"SCENE_OK markers={len(spec['markers'])} cameras={len(spec['cameras'])}")
    print(f"BLEND={blend_path}")


if __name__ == "__main__":
    main()
