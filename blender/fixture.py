"""Generate a synthetic B01 fixture or one of its evaluator controls in Blender."""
import sys
import json
import hashlib
from pathlib import Path

import bpy
from mathutils import Vector

RIG = "BenchRig"
HALO = "HaloBand"
GUIDE = "HeadGuide"
BONES = [
    ("Root", (0, 0, 0), (0, 0, .20), None),
    ("Neck", (0, 0, 1.40), (0, 0, 1.57), "Root"),
    ("Head", (0, 0, 1.57), (0, 0, 1.80), "Neck"),
]

def rounded(values):
    return [round(float(x), 6) for x in values]

def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def topology_signature(mesh):
    return fingerprint({
        "vertices": len(mesh.vertices),
        "edges": sorted(sorted(list(e.vertices)) for e in mesh.edges),
        "faces": sorted(sorted(list(f.vertices)) for f in mesh.polygons),
    })

def guide_signature(guide):
    return fingerprint({
        "vertices": [rounded(v.co) for v in guide.data.vertices],
        "topology": topology_signature(guide.data),
        "matrix": [rounded(row) for row in guide.matrix_world],
        "materials": [m.name if m else None for m in guide.data.materials],
    })

def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = color
    return mat

def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    bpy.context.preferences.filepaths.save_version = 0

def fixture():
    clean()
    arm = bpy.data.armatures.new(RIG + "Data")
    rig = bpy.data.objects.new(RIG, arm)
    bpy.context.collection.objects.link(rig)
    rig.show_in_front = True
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, tail, parent in BONES:
        b = arm.edit_bones.new(name)
        b.head = head
        b.tail = tail
        if parent:
            b.parent = arm.edit_bones[parent]
            if name == "Head":
                b.use_connect = True
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1,
                                        location=(0, 0, 1.68))
    guide = bpy.context.object
    guide.name = GUIDE
    guide.scale = (.145, .125, .15)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    guide.data.materials.append(material("GuideGray", (.45, .48, .52, 1)))
    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12,
                                     major_radius=.17, minor_radius=.015,
                                     location=(.42, -.23, 1.10),
                                     rotation=(.4, .24, .5))
    halo = bpy.context.object
    halo.name = HALO
    halo.scale = (1.3, 1.3, 1.3)
    halo.data.materials.append(material("HaloCeramic", (.035, .55, .8, 1)))
    bpy.context.view_layer.update()
    return rig, guide, halo

def bind_control(rig, halo, wrong=False):
    halo.location = (0, 0, 1.88)
    halo.rotation_euler = (0, 0, 0)
    halo.scale = (1, 1, 1)
    halo.parent = rig
    group = halo.vertex_groups.new(name="Root" if wrong else "Head")
    group.add(list(range(len(halo.data.vertices))), 1.0, "REPLACE")
    modifier = halo.modifiers.new(name="Wearable Skin", type="ARMATURE")
    modifier.object = rig
    modifier.use_vertex_groups = True
    bpy.context.view_layer.update()

def export_control(path, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True,
        object_types={"MESH", "ARMATURE"}, apply_unit_scale=True,
        add_leaf_bones=False, bake_anim=False)

def main():
    mode, directory = sys.argv[sys.argv.index("--") + 1:]
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    rig, guide, halo = fixture()
    if mode == "fixture":
        reference = {
            "task_id": "B01",
            "schema_version": 1,
            "guide_sha256": guide_signature(guide),
            "mesh_topology_sha256": topology_signature(halo.data),
            "vertices": len(halo.data.vertices),
            "faces": len(halo.data.polygons),
        }
        (folder / "reference.json").write_text(json.dumps(reference, indent=2) + "\n", encoding="utf-8")
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / "start.blend"))
        return
    if mode not in {"positive", "noop", "faulty"}:
        raise ValueError("unknown control")
    if mode != "noop":
        bind_control(rig, halo, wrong=(mode == "faulty"))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "submission.blend"))
    export_control(folder / "submission.fbx",
                   [rig, halo, guide] if mode == "faulty" else [rig, halo])

if __name__ == "__main__":
    main()
