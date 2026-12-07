import bmesh
import bpy
import sys
from pathlib import Path

PARTS = [
    "stator",
    "rotor_azimuth",
    "foundation",
    "left_col",
    "right_col",
    "rotor_elevation",
    "left_col_upper",
    "right_col_upper",
    "platform",
]


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    args = {
        "blend": "reference_model/improved_model.blend",
        "out": "sim2blender/meshes",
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


def write_stl(obj, path):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()

    with path.open("w", encoding="ascii") as handle:
        handle.write(f"solid {obj.name}\n")
        for face in bm.faces:
            normal = face.normal
            handle.write(
                f"facet normal {normal.x:.9f} {normal.y:.9f} {normal.z:.9f}\n"
            )
            handle.write("  outer loop\n")
            for vert in face.verts:
                co = vert.co
                handle.write(f"    vertex {co.x:.9f} {co.y:.9f} {co.z:.9f}\n")
            handle.write("  endloop\n")
            handle.write("endfacet\n")
        handle.write(f"endsolid {obj.name}\n")

    bm.free()
    evaluated.to_mesh_clear()


def main():
    args = parse_args()
    blend = Path(args["blend"]).resolve()
    out_dir = Path(args["out"]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(blend))
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()

    for name in PARTS:
        obj = bpy.data.objects.get(name)
        if obj is None:
            raise KeyError(f"Object {name!r} not found in {blend}")
        path = out_dir / f"{name}.stl"
        write_stl(obj, path)
        print(f"MESH {path}")

    print(f"MESHES_OK {len(PARTS)}")


if __name__ == "__main__":
    main()
