import bpy
import os
import glob
from mathutils import Vector

RAW_DIR = "assets/models/raw"
OUT_DIR = "assets/models"
os.makedirs(OUT_DIR, exist_ok=True)

for raw_glb in glob.glob(os.path.join(RAW_DIR, "*.glb")):
    name = os.path.basename(raw_glb)
    final_path = os.path.join(OUT_DIR, name)
    if os.path.exists(final_path):
        continue

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=raw_glb)

    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if not meshes:
        continue

    bpy.context.view_layer.objects.active = meshes[0]
    for m in meshes:
        m.select_set(True)
    if len(meshes) > 1:
        bpy.ops.object.join()

    obj = bpy.context.active_object
    bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    min_z = min(v.z for v in bbox)
    max_z = max(v.z for v in bbox)
    height = max(max_z - min_z, 0.001)

    # Normalize height to 2.0 meters and snap feet to Z = 0
    scale_factor = 2.0 / height
    obj.scale *= scale_factor
    bpy.ops.object.transform_apply(scale=True)

    bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    obj.location.z -= min(v.z for v in bbox)
    bpy.ops.object.transform_apply(location=True)

    bpy.ops.export_scene.gltf(filepath=final_path, export_format='GLB')
    print(f"Cleaned & exported {final_path}")
