"""Assess only submitted Blender and FBX artifacts, in a clean Blender process."""
import sys
import json
import math
import hashlib
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixture import BONES, topology_signature, guide_signature

TASK = "B01"
TOL = .002

checks = {}
diagnostics = {}

def check(key, value, detail=None):
    checks[key] = bool(value)
    if detail is not None:
        diagnostics[key] = detail

def close(a, b, tol=TOL):
    return (Vector(a) - Vector(b)).length <= tol

def get_objects():
    return bpy.context.scene.objects.get("BenchRig"), bpy.context.scene.objects.get("HaloBand")

def rig_valid(rig):
    if not rig or rig.type != "ARMATURE":
        return False
    bones = rig.data.bones
    if set(b.name for b in bones) != set(b[0] for b in BONES):
        return False
    for name, head, tail, parent in BONES:
        b = bones.get(name)
        # FBX recreates bone display length using its own convention. Joint
        # positions and hierarchy are the portable checks, not display tails.
        if (b.parent.name if b.parent else None) != parent:
            return False
        if not close(rig.matrix_world @ b.head_local, head):
            return False
    return True

def rig_exact_tails(rig):
    return rig_valid(rig) and all(
        close(rig.matrix_world @ rig.data.bones[name].tail_local, tail)
        for name, head, tail, parent in BONES
    )

def mesh_valid(halo):
    return bool(halo and halo.type == "MESH" and len(halo.data.vertices) > 0)

def bounds(halo):
    if not mesh_valid(halo):
        return None
    coords = [halo.matrix_world @ v.co for v in halo.data.vertices]
    mins = [min(v[i] for v in coords) for i in range(3)]
    maxs = [max(v[i] for v in coords) for i in range(3)]
    rads = [math.hypot(v.x, v.y) for v in coords]
    return {"center": [(x+y)/2 for x,y in zip(mins,maxs)],
            "inner_radius": min(rads), "outer_radius": max(rads),
            "z_thickness": maxs[2]-mins[2],
            "max_torus_surface_error": max(abs(math.hypot(r-.17,v.z-1.88)-.015) for r,v in zip(rads,coords))}

def fit(halo):
    result = bounds(halo)
    if result is None:
        return False, None
    ok = (close(result["center"], (0,0,1.88))
          and abs(result["inner_radius"]-.155) <= TOL
          and abs(result["outer_radius"]-.185) <= TOL
          and abs(result["z_thickness"]-.030) <= TOL
          and result["max_torus_surface_error"] <= TOL)
    return ok, result

def skin(halo, rig):
    if not mesh_valid(halo) or not rig or rig.type != "ARMATURE":
        return False
    if len([m for m in halo.modifiers if m.type == "ARMATURE" and m.object == rig
            and m.use_vertex_groups]) != 1:
        return False
    for v in halo.data.vertices:
        weights = {halo.vertex_groups[g.group].name: g.weight for g in v.groups if g.weight > 1e-6}
        if set(weights) != {"Head"} or abs(weights["Head"]-1.0) > 1e-5:
            return False
    return True

def world_mesh(halo):
    graph = bpy.context.evaluated_depsgraph_get()
    obj = halo.evaluated_get(graph)
    mesh = obj.to_mesh()
    try:
        return [obj.matrix_world @ v.co for v in mesh.vertices]
    finally:
        obj.to_mesh_clear()

def motion(halo, rig):
    if not mesh_valid(halo) or not rig or rig.type != "ARMATURE":
        return False, None
    bone = rig.pose.bones.get("Head")
    if bone is None:
        return False, None
    orig_basis = bone.matrix_basis.copy()
    bpy.context.view_layer.update()
    before = world_mesh(halo)
    original_world = rig.matrix_world @ bone.matrix
    try:
        # Head connects to Neck, so local translation is constrained. Rotate
        # instead and compute the expected rigid world transform from the
        # actual evaluated pose matrices, also valid after an FBX round trip.
        from mathutils import Matrix
        bone.matrix_basis = orig_basis @ Matrix.Rotation(math.radians(15),4,"X")
        bpy.context.view_layer.update()
        moved = world_mesh(halo)
        delta = rig.matrix_world @ bone.matrix @ original_world.inverted()
        if len(before) != len(moved) or not moved:
            return False, None
        predicted_motion = max(((delta @ a)-a).length for a in before)
        error = max((b-(delta @ a)).length for a,b in zip(before,moved))
        return predicted_motion > .02 and error <= TOL, {
            "expected_max_vertex_motion_m": predicted_motion,
            "max_vertex_motion_error_m": error,
        }
    finally:
        bone.matrix_basis = orig_basis
        bpy.context.view_layer.update()

def material_valid(halo):
    if not mesh_valid(halo):
        return False
    mats = list(halo.data.materials)
    if len(mats) != 1 or not mats[0] or mats[0].name != "HaloCeramic":
        return False
    mat = mats[0]
    color = (.035,.55,.8,1)
    if not close(mat.diffuse_color,color,.01):
        return False
    node = mat.node_tree.nodes.get("Principled BSDF") if mat.use_nodes else None
    return bool(node and close(node.inputs["Base Color"].default_value,color,.01))

def no_animation():
    return not bpy.data.actions and all(
        ob.animation_data is None or (
            ob.animation_data.action is None and not ob.animation_data.nla_tracks
            and not ob.animation_data.drivers
        ) for ob in bpy.context.scene.objects
    )
def assess(prefix, reference):
    rig, halo = get_objects()
    if prefix == "blend":
        guide = bpy.context.scene.objects.get("HeadGuide")
        check("blend.scene_object_set", set(bpy.context.scene.objects.keys())
              == {"BenchRig","HeadGuide","HaloBand"})
        check("blend.reference_guide_unchanged",
              bool(guide and guide.type=="MESH" and guide_signature(guide)==reference["guide_sha256"]))
        check("blend.rig_preserved", rig_exact_tails(rig))
        check("blend.topology_preserved", mesh_valid(halo)
              and topology_signature(halo.data)==reference["mesh_topology_sha256"])
        check("blend.unit_scale", bpy.context.scene.unit_settings.system=="METRIC"
              and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6)
        check("blend.identity_rotation_scale", mesh_valid(halo)
              and close(halo.scale,(1,1,1),1e-5)
              and halo.rotation_euler.to_quaternion().angle < 1e-5)
    else:
        check("fbx.export_object_set", set(bpy.context.scene.objects.keys())=={"BenchRig","HaloBand"},
              sorted(bpy.context.scene.objects.keys()))
        check("fbx.rig_joint_hierarchy", rig_valid(rig))
        check("fbx.no_animation", no_animation())
        check("fbx.mesh_counts", mesh_valid(halo) and len(halo.data.vertices)==reference["vertices"]
              and len(halo.data.polygons)==reference["faces"])
    ok, detail = fit(halo)
    check(prefix+".wearable_fit", ok, detail)
    check(prefix+".material_preserved", material_valid(halo))
    check(prefix+".normalized_head_skin", skin(halo,rig))
    ok, detail = motion(halo, rig)
    check(prefix+".head_pose_deformation",ok,detail)

def main():
    reference, submission, output = map(Path,sys.argv[sys.argv.index("--")+1:])
    ref=json.loads(reference.read_text(encoding="utf-8"))
    if ref["task_id"] != TASK or ref["schema_version"] != 1:
        raise ValueError("incorrect reference")
    # Opening with scripts disabled prevents executing embedded Python.
    # This is not an OS sandbox; only evaluate untrusted assets in a separate machine or sandbox.
    blend=submission/"submission.blend"
    fbx=submission/"submission.fbx"
    check("blend.file_present",blend.is_file())
    if blend.is_file():
        try:
            bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
            assess("blend",ref)
        except Exception as ex:
            check("blend.readable",False,str(ex))
        else:
            check("blend.readable",True)
    check("fbx.file_present",fbx.is_file())
    if fbx.is_file():
        try:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.context.scene.unit_settings.system="METRIC"
            bpy.context.scene.unit_settings.scale_length=1.0
            bpy.ops.import_scene.fbx(filepath=str(fbx))
            bpy.context.view_layer.update()
            assess("fbx",ref)
        except Exception as ex:
            check("fbx.readable",False,str(ex))
        else:
            check("fbx.readable",True)
    # Stable denominator even for missing/bad outputs.
    expected = [
        "blend.file_present","blend.readable","blend.scene_object_set",
        "blend.reference_guide_unchanged","blend.rig_preserved","blend.topology_preserved",
        "blend.unit_scale","blend.identity_rotation_scale","blend.wearable_fit",
        "blend.material_preserved","blend.normalized_head_skin","blend.head_pose_deformation",
        "fbx.file_present","fbx.readable","fbx.export_object_set","fbx.rig_joint_hierarchy",
        "fbx.no_animation","fbx.mesh_counts","fbx.wearable_fit","fbx.material_preserved","fbx.normalized_head_skin",
        "fbx.head_pose_deformation",
    ]
    result={"schema_version":1,"task_id":TASK,"blender_version":bpy.app.version_string,
            "strict_pass":all(checks.get(k,False) for k in expected),
            "checks":{k:checks.get(k,False) for k in expected},
            "checks_passed":sum(checks.get(k,False) for k in expected),
            "checks_total":len(expected),"diagnostics":diagnostics}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print("VRCHAT_BENCH_RESULT",json.dumps({k:v for k,v in result.items() if k!="diagnostics"}))
if __name__=="__main__":
    main()
