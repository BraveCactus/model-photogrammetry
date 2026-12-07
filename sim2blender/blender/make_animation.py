import bpy
import csv
import os
import sys


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    args = {
        "blend": "blends/opu_improved_scene.blend",
        "angles": "ground_truth/rotor_angles_true.csv",
        "out": "blends/opu_scene_animated.blend",
        "camera": "cam1",
    }
    i = 0
    while i < len(argv):
        key = argv[i].lstrip("-")
        if key in args and i + 1 < len(argv):
            args[key] = argv[i + 1]
            i += 2
        else:
            i += 1
    return args


def load_angles(path):
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def linearize(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    action = ad.action
    try:
        fcurves = list(action.fcurves)
    except AttributeError:
        fcurves = []
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcurves.extend(bag.fcurves)
    if not fcurves:
        raise RuntimeError(f"F-curves not found for {obj.name}")
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def main():
    args = parse_args()
    blend = os.path.abspath(args["blend"])
    angles = os.path.abspath(args["angles"])
    out = os.path.abspath(args["out"])

    bpy.ops.wm.open_mainfile(filepath=blend)
    scene = bpy.context.scene
    rows = load_angles(angles)
    if not rows:
        raise RuntimeError(f"No angle rows in {angles}")

    frame_ids = [int(r["frame"]) for r in rows]
    az = bpy.data.objects.get("rotor_azimuth")
    el = bpy.data.objects.get("rotor_elevation")
    if az is None or el is None:
        raise KeyError("rotor_azimuth/rotor_elevation not found in blend")

    for obj in (az, el):
        obj.animation_data_clear()
        obj.rotation_mode = "XYZ"

    for row in rows:
        frame = int(row["frame"])
        phi = float(row["phi_rad"])
        theta = float(row["theta_rad"])

        az.rotation_euler[2] = phi
        el.rotation_euler[1] = -theta

        az.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)
        el.keyframe_insert(data_path="rotation_euler", index=1, frame=frame)

    linearize(az)
    linearize(el)

    scene.frame_start = frame_ids[0]
    scene.frame_end = frame_ids[-1]
    scene.render.fps = 30
    scene.frame_set(frame_ids[0])

    cam = bpy.data.objects.get(args["camera"])
    if cam is not None:
        scene.camera = cam

    bpy.context.view_layer.update()
    for obj in (az, el):
        p = obj.matrix_world.translation
        print(f"FRAME0 {obj.name} [{p.x:.4f} {p.y:.4f} {p.z:.4f}]")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"BAKED={out}")
    print(f"FRAMES={frame_ids[0]}..{frame_ids[-1]}")


if __name__ == "__main__":
    main()
