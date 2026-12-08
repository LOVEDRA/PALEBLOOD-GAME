import bpy
import os
import math
from mathutils import Vector

OUT_DIR = "assets/models"
os.makedirs(OUT_DIR, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.75, metallic=0.0, emission=None, emission_strength=3.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
                bsdf.inputs["Emission Strength"].default_value = emission_strength
            elif "Emission" in bsdf.inputs:
                bsdf.inputs["Emission"].default_value = (*emission, 1.0)
    return mat


def add_box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj


def add_cyl(name, loc, radius, depth, mat, rot=(0, 0, 0), verts=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def add_cone(name, loc, r1, r2, depth, mat, rot=(0, 0, 0), verts=10):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def add_sphere(name, loc, radius, mat, scale=(1, 1, 1), segs=12, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj


def join_all_meshes(name="JoinedMesh"):
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def build_humanoid_rig(h):
    arm_data = bpy.data.armatures.new("PalebloodRig")
    arm_obj = bpy.data.objects.new("PalebloodRig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent:
            b.parent = eb[parent]
        return b

    sx = h * 0.14
    ex = h * 0.28
    wx = h * 0.40
    hx = h * 0.085

    add_bone("Hips",  (0, 0, h * 0.48), (0, 0, h * 0.56))
    add_bone("Spine", (0, 0, h * 0.56), (0, 0, h * 0.70), "Hips")
    add_bone("Chest", (0, 0, h * 0.70), (0, 0, h * 0.82), "Spine")
    add_bone("Neck",  (0, 0, h * 0.82), (0, 0, h * 0.87), "Chest")
    add_bone("Head",  (0, 0, h * 0.87), (0, 0, h * 1.00), "Neck")

    for side, s in [("L", 1.0), ("R", -1.0)]:
        add_bone(f"UpperArm.{side}", (s * sx, 0, h * 0.79), (s * ex, 0, h * 0.65), "Chest")
        add_bone(f"Forearm.{side}",  (s * ex, 0, h * 0.65), (s * wx, 0, h * 0.52), f"UpperArm.{side}")
        add_bone(f"Hand.{side}",     (s * wx, 0, h * 0.52), (s * (wx + h * 0.05), 0, h * 0.47), f"Forearm.{side}")

    for side, s in [("L", 1.0), ("R", -1.0)]:
        add_bone(f"Thigh.{side}", (s * hx, 0, h * 0.48), (s * hx, 0, h * 0.26), "Hips")
        add_bone(f"Shin.{side}",  (s * hx, 0, h * 0.26), (s * hx, 0, h * 0.05), f"Thigh.{side}")
        add_bone(f"Foot.{side}",  (s * hx, 0, h * 0.05), (s * hx, -h * 0.09, 0.0), f"Shin.{side}")

    bpy.ops.object.mode_set(mode='OBJECT')
    return arm_obj


def set_pose_key(arm_obj, frame, rotations_deg, hips_offset=(0, 0, 0)):
    pb = arm_obj.pose.bones
    for b in pb:
        b.rotation_mode = 'XYZ'
        b.rotation_euler = (0.0, 0.0, 0.0)
        b.location = (0.0, 0.0, 0.0)

    if "Hips" in pb:
        pb["Hips"].location = Vector(hips_offset)
        pb["Hips"].keyframe_insert(data_path="location", frame=frame)

    for bname, deg_xyz in rotations_deg.items():
        if bname in pb:
            pb[bname].rotation_euler = (
                math.radians(deg_xyz[0]),
                math.radians(deg_xyz[1]),
                math.radians(deg_xyz[2]),
            )

    for b in pb:
        b.keyframe_insert(data_path="rotation_euler", frame=frame)


def bake_action(arm_obj, name, keyframes):
    action = bpy.data.actions.new(name=name)
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()
    arm_obj.animation_data.action = action
    for frame, rots, offset in keyframes:
        set_pose_key(arm_obj, frame, rots, offset)
    track = arm_obj.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, int(keyframes[0][0]), action)
    strip.name = name
    arm_obj.animation_data.action = None


def bake_souls_moveset(arm_obj, heavy=1.0):
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='POSE')

    bake_action(arm_obj, "Idle", [
        (1,  {"Spine": (6, 0, 0), "UpperArm.R": (12, 0, -14), "UpperArm.L": (12, 0, 14)}, (0, 0, 0)),
        (15, {"Spine": (10, 0, 0), "Chest": (4, 0, 0), "UpperArm.R": (16, 0, -18), "UpperArm.L": (16, 0, 18)}, (0, 0, -0.03)),
        (30, {"Spine": (6, 0, 0), "UpperArm.R": (12, 0, -14), "UpperArm.L": (12, 0, 14)}, (0, 0, 0)),
    ])
    bake_action(arm_obj, "Walk", [
        (1,  {"Spine": (10, 0, 5), "Thigh.L": (28, 0, 0), "Shin.L": (-18, 0, 0), "Thigh.R": (-24, 0, 0), "UpperArm.R": (22, 0, -10), "UpperArm.L": (-20, 0, 10)}, (0, 0, 0.02)),
        (12, {"Spine": (10, 0, -5), "Thigh.L": (-24, 0, 0), "Thigh.R": (28, 0, 0), "Shin.R": (-18, 0, 0), "UpperArm.R": (-20, 0, -10), "UpperArm.L": (22, 0, 10)}, (0, 0, 0.02)),
        (24, {"Spine": (10, 0, 5), "Thigh.L": (28, 0, 0), "Shin.L": (-18, 0, 0), "Thigh.R": (-24, 0, 0), "UpperArm.R": (22, 0, -10), "UpperArm.L": (-20, 0, 10)}, (0, 0, 0.02)),
    ])
    bake_action(arm_obj, "Windup", [
        (1,  {"Spine": (6, 0, 0)}, (0, 0, 0)),
        (14, {"Spine": (-16 * heavy, 0, -16), "Chest": (-12, 0, -10), "UpperArm.R": (118, 0, -24), "Forearm.R": (34, 0, 0), "UpperArm.L": (85, 0, 20)}, (0, 0.08, 0.05)),
        (20, {"Spine": (-18 * heavy, 0, -20), "Chest": (-14, 0, -12), "UpperArm.R": (125, 0, -28), "Forearm.R": (38, 0, 0), "UpperArm.L": (92, 0, 22)}, (0, 0.10, 0.06)),
    ])
    bake_action(arm_obj, "AttackSlam", [
        (1,  {"Spine": (-18, 0, -15), "UpperArm.R": (120, 0, -25), "UpperArm.L": (85, 0, 20)}, (0, 0.08, 0.05)),
        (8,  {"Spine": (38 * heavy, 0, 14), "Chest": (22, 0, 10), "UpperArm.R": (-55, 0, -10), "Forearm.R": (15, 0, 0), "UpperArm.L": (-35, 0, 15), "Thigh.L": (22, 0, 0)}, (0, -0.22, -0.14)),
        (22, {"Spine": (8, 0, 0), "UpperArm.R": (12, 0, -14), "UpperArm.L": (12, 0, 14)}, (0, 0, 0)),
    ])
    bake_action(arm_obj, "AttackSweep", [
        (1,  {"Spine": (10, 0, -48), "Chest": (5, 0, -35), "UpperArm.R": (25, 0, -68), "Forearm.R": (25, 0, -20)}, (0, 0, -0.05)),
        (9,  {"Spine": (16, 0, 58), "Chest": (10, 0, 45), "UpperArm.R": (35, 0, 72), "Forearm.R": (15, 0, 25), "UpperArm.L": (-25, 0, 35)}, (0, -0.18, -0.08)),
        (22, {"Spine": (6, 0, 0), "UpperArm.R": (12, 0, -14), "UpperArm.L": (12, 0, 14)}, (0, 0, 0)),
    ])
    bake_action(arm_obj, "Quickstep", [
        (1,  {"Spine": (30, 0, 0), "Thigh.L": (42, 0, 0), "Shin.L": (-50, 0, 0), "Thigh.R": (-25, 0, 0), "UpperArm.R": (-35, 0, -15), "UpperArm.L": (-35, 0, 15)}, (0, 0, -0.24)),
        (12, {"Spine": (10, 0, 0), "UpperArm.R": (12, 0, -14), "UpperArm.L": (12, 0, 14)}, (0, 0, 0)),
    ])
    bake_action(arm_obj, "Stagger", [
        (1,  {"Spine": (15, 0, 0)}, (0, 0, 0)),
        (10, {"Spine": (34, 0, 0), "Neck": (24, 0, 0), "Head": (20, 0, 0), "Thigh.L": (75, 0, 0), "Shin.L": (-85, 0, 0), "Thigh.R": (15, 0, 0), "Shin.R": (-85, 0, 0), "UpperArm.R": (-25, 0, -25), "UpperArm.L": (-25, 0, 25)}, (0, 0, -0.42)),
        (36, {"Spine": (38, 0, 0), "Neck": (26, 0, 0), "Head": (22, 0, 0), "Thigh.L": (75, 0, 0), "Shin.L": (-85, 0, 0), "Thigh.R": (15, 0, 0), "Shin.R": (-85, 0, 0), "UpperArm.R": (-28, 0, -25), "UpperArm.L": (-28, 0, 25)}, (0, 0, -0.44)),
    ])
    bake_action(arm_obj, "Death", [
        (1,  {"Spine": (10, 0, 0)}, (0, 0, 0)),
        (12, {"Spine": (-35, 0, 15), "UpperArm.R": (45, 0, -40), "UpperArm.L": (45, 0, 40)}, (0, 0.2, -0.35)),
        (26, {"Hips": (-85, 0, 12), "Spine": (-10, 0, 0), "UpperArm.R": (20, 0, -60), "UpperArm.L": (20, 0, 60)}, (0, 0.45, -0.82)),
    ])

    bpy.ops.object.mode_set(mode='OBJECT')


def bind_and_export(mesh_obj, arm_obj, out_path):
    bpy.ops.object.select_all(action='DESELECT')
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    try:
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        if not any(len(v.groups) > 0 for v in mesh_obj.data.vertices):
            raise RuntimeError("Empty weights")
    except Exception:
        bpy.ops.object.parent_set(type='ARMATURE_ENVELOPE')

    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        export_animations=True,
        export_nla_strips=True,
    )
    print(f"Built & exported rigged character -> {out_path}")


def build_gothic_character(char_type, out_path):
    """Builds a stylized Bloodborne PSX gothic hunter or Father Gascoigne."""
    reset_scene()
    is_boss = (char_type == "gascoigne")
    h = 2.15 if is_boss else 1.85
    s = h / 1.85

    mat_coat    = make_mat("Coat", (0.09, 0.08, 0.08) if not is_boss else (0.14, 0.11, 0.09), roughness=0.82)
    mat_cape    = make_mat("Cape", (0.12, 0.10, 0.10) if not is_boss else (0.17, 0.13, 0.10), roughness=0.88)
    mat_leather = make_mat("Leather", (0.16, 0.10, 0.07), roughness=0.65)
    mat_metal   = make_mat("Metal", (0.45, 0.42, 0.36), roughness=0.35, metallic=0.85)
    mat_skin    = make_mat("Skin", (0.55, 0.44, 0.38), roughness=0.75)
    mat_cloth   = make_mat("Cloth", (0.68, 0.62, 0.56), roughness=0.9)
    mat_blood   = make_mat("Blood", (0.38, 0.03, 0.03), roughness=0.45)

    # Legs & Tall Hunter Boots
    for side in [-1.0, 1.0]:
        lx = side * 0.15 * s
        add_cyl(f"Thigh_{side}", (lx, 0, 0.68 * s), 0.095 * s, 0.44 * s, mat_coat)
        add_cyl(f"Boot_{side}",  (lx, 0, 0.25 * s), 0.085 * s, 0.46 * s, mat_leather)
        add_box(f"Foot_{side}",  (lx, -0.05 * s, 0.05 * s), (0.13 * s, 0.26 * s, 0.10 * s), mat_leather)

    # Long Gothic Trench Coat Skirt (flared)
    add_cone("CoatSkirt", (0, 0.02 * s, 0.58 * s), 0.34 * s, 0.20 * s, 0.72 * s, mat_coat, verts=12)

    # Torso & Waist Belt
    add_cone("Torso", (0, 0, 1.15 * s), 0.19 * s, 0.25 * s, 0.54 * s, mat_coat, verts=10)
    add_cyl("WaistBelt", (0, 0, 0.94 * s), 0.21 * s, 0.08 * s, mat_leather, verts=12)
    add_box("BeltBuckle", (0, -0.21 * s, 0.94 * s), (0.09 * s, 0.04 * s, 0.09 * s), mat_metal)

    # Crisscrossed Leather Straps on Chest
    add_box("Strap1", (0, -0.18 * s, 1.18 * s), (0.07 * s, 0.12 * s, 0.48 * s), mat_leather, rot=(0, 0.65, 0))
    add_box("Strap2", (0, -0.18 * s, 1.18 * s), (0.07 * s, 0.12 * s, 0.48 * s), mat_leather, rot=(0, -0.65, 0))

    # Shoulder Cape / Mantle
    add_cone("ShoulderCape", (0, 0.02 * s, 1.32 * s), 0.42 * s, 0.18 * s, 0.34 * s, mat_cape, verts=12)

    # High Collar or Clerical Collar
    if is_boss:
        add_cyl("ClericalCollar", (0, 0, 1.48 * s), 0.12 * s, 0.07 * s, mat_cloth, verts=10)
        add_box("Pendant", (0, -0.21 * s, 1.30 * s), (0.07 * s, 0.03 * s, 0.11 * s), mat_metal)
    else:
        add_cone("ScarfCollar", (0, -0.02 * s, 1.49 * s), 0.18 * s, 0.15 * s, 0.16 * s, mat_cape, verts=10)

    # Head & Face
    add_sphere("Head", (0, 0, 1.62 * s), 0.135 * s, mat_skin, scale=(0.92, 1.0, 1.12))
    if is_boss:
        # Bloodstained White Blindfold
        add_cyl("Blindfold", (0, -0.01 * s, 1.65 * s), 0.138 * s, 0.075 * s, mat_cloth, verts=12)
        add_box("BlindfoldBlood", (0, -0.135 * s, 1.65 * s), (0.14 * s, 0.03 * s, 0.05 * s), mat_blood)
        # Wide-brimmed Priest Hunter Hat
        add_cyl("HatBrim", (0, 0, 1.74 * s), 0.34 * s, 0.03 * s, mat_leather, verts=14)
        add_cone("HatCrown", (0, 0, 1.84 * s), 0.15 * s, 0.11 * s, 0.19 * s, mat_leather, verts=12)
    else:
        # Iconic Pointed Hunter Tricorn Hat
        add_cone("TricornBrim", (0, -0.02 * s, 1.74 * s), 0.30 * s, 0.14 * s, 0.07 * s, mat_coat, verts=3)
        add_cone("TricornCrown", (0, 0, 1.83 * s), 0.14 * s, 0.09 * s, 0.18 * s, mat_coat, verts=10)

    # Arms (A-pose diagonal to match rig)
    for side in [-1.0, 1.0]:
        rot_y = -0.78 * side
        add_cyl(f"UpperArm_{side}", (side * 0.38 * s, 0, 1.32 * s), 0.075 * s, 0.36 * s, mat_coat, rot=(0, rot_y, 0))
        add_cyl(f"Forearm_{side}",  (side * 0.60 * s, 0, 1.10 * s), 0.068 * s, 0.32 * s, mat_leather, rot=(0, rot_y, 0))
        add_sphere(f"Hand_{side}",  (side * 0.74 * s, 0, 0.96 * s), 0.062 * s, mat_leather)

    mesh_obj = join_all_meshes("BossMesh" if is_boss else "HunterMesh")
    arm_obj = build_humanoid_rig(h)
    bake_souls_moveset(arm_obj, heavy=1.3 if is_boss else 1.0)
    bind_and_export(mesh_obj, arm_obj, out_path)


def build_fire_boltzer_short(out_path):
    """Builds the Bolt Knuckle Dusters (short form of Fire Boltzer)."""
    reset_scene()
    mat_iron  = make_mat("DarkIron", (0.14, 0.14, 0.16), roughness=0.4, metallic=0.85)
    mat_brass = make_mat("Brass", (0.62, 0.46, 0.20), roughness=0.35, metallic=0.85)
    mat_bolt  = make_mat("BoltGlow", (0.3, 0.75, 1.0), roughness=0.2, emission=(0.25, 0.75, 1.0), emission_strength=4.5)

    add_box("Grip", (0, 0, 0), (0.06, 0.22, 0.06), mat_brass)
    add_box("GuardBar", (0, 0, 0.10), (0.07, 0.28, 0.06), mat_iron)
    for y in [-0.10, -0.03, 0.04, 0.11]:
        add_cone(f"Spike_{y}", (0, y, 0.19), 0.025, 0.002, 0.12, mat_iron)
    add_cyl("TeslaCoil", (0, 0, 0.14), 0.025, 0.22, mat_bolt, rot=(math.pi / 2, 0, 0))

    join_all_meshes("FireBoltzerShort")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB')
    print(f"Built weapon -> {out_path}")


def build_fire_boltzer_long(out_path):
    """Builds the Blazing Great Axe (tricked long form of Fire Boltzer)."""
    reset_scene()
    mat_iron  = make_mat("DarkIron", (0.14, 0.14, 0.16), roughness=0.42, metallic=0.85)
    mat_wood  = make_mat("GripWood", (0.18, 0.11, 0.07), roughness=0.8)
    mat_brass = make_mat("Brass", (0.62, 0.46, 0.20), roughness=0.35, metallic=0.85)
    mat_fire  = make_mat("EmberGlow", (1.0, 0.35, 0.08), roughness=0.2, emission=(1.0, 0.32, 0.05), emission_strength=5.0)

    # Long polearm shaft
    add_cyl("Shaft", (0, 0, 0.85), 0.038, 1.85, mat_wood)
    add_cyl("Pommel", (0, 0, -0.08), 0.06, 0.12, mat_iron)
    # Brass gear hinge & furnace canister
    add_cyl("GearHinge", (0, 0, 1.50), 0.13, 0.09, mat_brass, rot=(0, math.pi / 2, 0))
    add_cyl("Furnace", (0, 0.14, 1.54), 0.08, 0.24, mat_fire)
    # Heavy notched cleaver axe head
    add_box("AxeBladeMain", (0, -0.22, 1.52), (0.06, 0.38, 0.56), mat_iron)
    add_box("AxeEdgeGlow",  (0, -0.41, 1.52), (0.03, 0.05, 0.52), mat_fire)

    join_all_meshes("FireBoltzerLong")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB')
    print(f"Built weapon -> {out_path}")


def build_tomb_of_oedon(out_path):
    """Builds the full Tomb of Oedon gothic graveyard boss arena."""
    reset_scene()
    mat_cobble = make_mat("Cobble", (0.12, 0.12, 0.14), roughness=0.88)
    mat_stone  = make_mat("GraveStone", (0.20, 0.20, 0.22), roughness=0.92)
    mat_iron   = make_mat("WroughtIron", (0.08, 0.08, 0.10), roughness=0.45, metallic=0.85)
    mat_tree   = make_mat("DeadWood", (0.11, 0.08, 0.07), roughness=0.95)
    mat_flame  = make_mat("LanternGlow", (1.0, 0.62, 0.22), roughness=0.1, emission=(1.0, 0.58, 0.18), emission_strength=4.5)

    # Cobblestone Arena Floor + Raised Central Stone Circle
    add_box("Ground", (0, 0, -0.5), (42, 42, 1.0), mat_cobble)
    add_cyl("CenterPlinth", (0, 0, 0.03), 6.5, 0.08, mat_stone, verts=20)

    # Perimeter Stone Pillars & Wrought-Iron Graveyard Fence (34m x 34m ring)
    half = 16.5
    for i in range(-3, 4):
        pos = i * 5.5
        for side in [-1, 1]:
            # North/South pillars & fence bars
            add_box(f"Pillar_NS_{side}_{i}", (pos, side * half, 2.2), (1.0, 1.0, 4.4), mat_stone)
            add_cone(f"Cap_NS_{side}_{i}", (pos, side * half, 4.65), 0.65, 0.1, 0.6, mat_stone, verts=4)
            # East/West pillars
            add_box(f"Pillar_EW_{side}_{i}", (side * half, pos, 2.2), (1.0, 1.0, 4.4), mat_stone)
            add_cone(f"Cap_EW_{side}_{i}", (side * half, pos, 4.65), 0.65, 0.1, 0.6, mat_stone, verts=4)

        # Horizontal iron fence rails
        add_box(f"Rail_N_{i}", (0, half, 2.8), (33, 0.12, 0.12), mat_iron)
        add_box(f"Rail_S_{i}", (0, -half, 2.8), (33, 0.12, 0.12), mat_iron)
        add_box(f"Rail_E_{i}", (half, 0, 2.8), (0.12, 33, 0.12), mat_iron)
        add_box(f"Rail_W_{i}", (-half, 0, 2.8), (0.12, 33, 0.12), mat_iron)

    # Vertical Iron Spikes along fence
    for k in range(-15, 16, 2):
        add_cyl(f"BarN_{k}", (k, half, 1.6), 0.05, 3.2, mat_iron, verts=6)
        add_cyl(f"BarS_{k}", (k, -half, 1.6), 0.05, 3.2, mat_iron, verts=6)
        add_cyl(f"BarE_{k}", (half, k, 1.6), 0.05, 3.2, mat_iron, verts=6)
        add_cyl(f"BarW_{k}", (-half, k, 1.6), 0.05, 3.2, mat_iron, verts=6)

    # Gothic Tombstone Clusters (Iconic Father Gascoigne Arena Cover)
    tomb_clusters = [
        (-6.5, -4.5, 0.1), (-5.2, -4.8, -0.08), (-6.0, -3.0, 0.15),
        (6.5, -4.5, -0.1), (5.3, -4.2, 0.12), (6.2, -2.8, -0.05),
        (-7.5, 4.5, 0.08), (-6.0, 5.2, -0.12),
        (7.5, 4.5, -0.1), (6.0, 5.0, 0.06),
        (-11.0, 0.0, 0.05), (11.0, 0.0, -0.05),
    ]
    for idx, (tx, ty, trot) in enumerate(tomb_clusters):
        add_box(f"TombBase_{idx}", (tx, ty, 0.15), (1.15, 0.65, 0.3), mat_stone, rot=(0, 0, trot))
        add_box(f"TombSlab_{idx}", (tx, ty, 0.95), (0.88, 0.32, 1.4), mat_stone, rot=(0.04, 0, trot))
        add_cone(f"TombArch_{idx}", (tx, ty, 1.85), 0.48, 0.05, 0.45, mat_stone, rot=(0, 0, trot), verts=4)

    # Four Tall Gothic Streetlamp Lanterns around the Arena
    lantern_spots = [(-8.5, -8.5), (8.5, -8.5), (-8.5, 8.5), (8.5, 8.5)]
    for idx, (lx, ly) in enumerate(lantern_spots):
        add_cyl(f"LampBase_{idx}", (lx, ly, 0.3), 0.35, 0.6, mat_iron, verts=8)
        add_cyl(f"LampPole_{idx}", (lx, ly, 2.2), 0.09, 3.8, mat_iron, verts=8)
        add_box(f"LampGlass_{idx}", (lx, ly, 4.3), (0.34, 0.34, 0.48), mat_flame)
        add_cone(f"LampCap_{idx}", (lx, ly, 4.72), 0.32, 0.04, 0.36, mat_iron, verts=6)

    # Dead Twisted Gothic Trees outside the fence for silhouette
    for idx, (tx, ty) in enumerate([(-19, -12), (19, -10), (-18, 13), (19, 12)]):
        add_cone(f"TreeTrunk_{idx}", (tx, ty, 3.2), 0.65, 0.22, 6.4, mat_tree, verts=7)
        add_cone(f"Branch1_{idx}", (tx + 1.0, ty, 5.2), 0.22, 0.05, 3.0, mat_tree, rot=(0, 0.8, 0.3), verts=6)
        add_cone(f"Branch2_{idx}", (tx - 1.0, ty, 5.6), 0.20, 0.05, 2.8, mat_tree, rot=(0.3, -0.8, 0), verts=6)

    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB')
    print(f"Built arena -> {out_path}")


def main():
    build_gothic_character("hunter", os.path.join(OUT_DIR, "hunter.glb"))
    build_gothic_character("gascoigne", os.path.join(OUT_DIR, "father_gascoigne.glb"))
    build_fire_boltzer_short(os.path.join(OUT_DIR, "fire_boltzer_short.glb"))
    build_fire_boltzer_long(os.path.join(OUT_DIR, "fire_boltzer_long.glb"))
    build_tomb_of_oedon(os.path.join(OUT_DIR, "tomb_of_oedon.glb"))

    # Also ensure Iosefka's Clinic exists
    if not os.path.exists(os.path.join(OUT_DIR, "iosefka_clinic.glb")) and os.path.exists("tools/generate_clinic.py"):
        exec(open("tools/generate_clinic.py").read(), {})


if __name__ == "__main__":
    main()
