import bpy
import math
import os

os.makedirs("assets/models", exist_ok=True)
OUT_PATH = "assets/models/iosefka_clinic.glb"

# Reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)

def make_mat(name, color, roughness=0.8, metallic=0.0, emission=None):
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
                bsdf.inputs["Emission Strength"].default_value = 3.5
            elif "Emission" in bsdf.inputs:
                bsdf.inputs["Emission"].default_value = (*emission, 1.0)
    return mat

mat_stone_floor = make_mat("StoneFloor", (0.11, 0.11, 0.13), roughness=0.75)
mat_wood_dark   = make_mat("DarkWood", (0.12, 0.08, 0.06), roughness=0.85)
mat_plaster     = make_mat("AgedPlaster", (0.18, 0.17, 0.16), roughness=0.9)
mat_iron        = make_mat("WroughtIron", (0.09, 0.09, 0.11), roughness=0.45, metallic=0.85)
mat_linen       = make_mat("BloodyLinen", (0.55, 0.50, 0.46), roughness=0.95)
mat_blood       = make_mat("DriedBlood", (0.28, 0.02, 0.02), roughness=0.35)
mat_glass_glow  = make_mat("MoonWindow", (0.35, 0.48, 0.78), roughness=0.2, emission=(0.30, 0.45, 0.85))
mat_candle      = make_mat("CandleWax", (0.78, 0.72, 0.58), roughness=0.6)
mat_flame       = make_mat("CandleFlame", (1.0, 0.65, 0.2), roughness=0.1, emission=(1.0, 0.55, 0.12))

def add_box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    return obj

def add_cyl(name, loc, radius, depth, mat, rot=(0, 0, 0), verts=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj

# --- 1. ROOM SHELL (14m wide x 18m long x 6m tall) ---
# Floor
add_box("Floor", (0, 0, -0.25), (14.4, 18.4, 0.5), mat_stone_floor)
# Ceiling
add_box("Ceiling", (0, 0, 6.2), (14.4, 18.4, 0.4), mat_wood_dark)

# Walls (Left, Right, Back behind gurney, Front with exit doorway)
add_box("Wall_Left", (-7.0, 0, 3.0), (0.4, 18.0, 6.0), mat_plaster)
add_box("Wall_Right", (7.0, 0, 3.0), (0.4, 18.0, 6.0), mat_plaster)
add_box("Wall_Back", (0, -9.0, 3.0), (14.0, 0.4, 6.0), mat_plaster)

# Front Wall with centered Gothic Doorway (gap from x=-1.4 to x=1.4, height 3.4)
add_box("Wall_Front_L", (-4.2, 9.0, 3.0), (5.6, 0.4, 6.0), mat_plaster)
add_box("Wall_Front_R", (4.2, 9.0, 3.0), (5.6, 0.4, 6.0), mat_plaster)
add_box("Wall_Front_Top", (0, 9.0, 4.7), (2.8, 0.4, 2.6), mat_plaster)

# Dark Wood Wainscoting Trim around lower walls
add_box("Wainscot_L", (-6.75, 0, 0.8), (0.12, 18.0, 1.6), mat_wood_dark)
add_box("Wainscot_R", (6.75, 0, 0.8), (0.12, 18.0, 1.6), mat_wood_dark)
add_box("Wainscot_B", (0, -8.75, 0.8), (14.0, 0.12, 1.6), mat_wood_dark)

# Heavy Gothic Ceiling Beams & Wall Pillars
for y in [-6.5, -2.5, 1.5, 5.5]:
    add_box(f"Pillar_L_{y}", (-6.55, y, 3.0), (0.55, 0.55, 6.0), mat_wood_dark)
    add_box(f"Pillar_R_{y}", (6.55, y, 3.0), (0.55, 0.55, 6.0), mat_wood_dark)
    add_box(f"Beam_{y}", (0, y, 5.7), (13.6, 0.45, 0.55), mat_wood_dark)

# --- 2. TALL MOONLIT GOTHIC WINDOWS (Left & Right Walls) ---
for side, x in [("L", -6.78), ("R", 6.78)]:
    for y in [-4.5, -0.5, 3.5]:
        add_box(f"WinGlow_{side}_{y}", (x, y, 3.4), (0.08, 1.8, 3.2), mat_glass_glow)
        # Iron mullions (crossbars)
        add_box(f"WinBarV_{side}_{y}", (x * 0.99, y, 3.4), (0.12, 0.1, 3.2), mat_iron)
        add_box(f"WinBarH1_{side}_{y}", (x * 0.99, y, 2.8), (0.12, 1.8, 0.1), mat_iron)
        add_box(f"WinBarH2_{side}_{y}", (x * 0.99, y, 4.0), (0.12, 1.8, 0.1), mat_iron)

# --- 3. CENTRAL BLOOD MINISTRATION GURNEY (Where the Hunter Wakes Up) ---
# Iron frame & legs
add_box("Gurney_Frame", (0, -4.5, 0.85), (1.4, 2.6, 0.12), mat_iron)
for lx in [-0.62, 0.62]:
    for ly in [-5.7, -3.3]:
        add_cyl(f"Gurney_Leg_{lx}_{ly}", (lx, ly, 0.42), 0.05, 0.85, mat_iron)
# Mattress & bloodstain
add_box("Gurney_Mattress", (0, -4.5, 0.98), (1.3, 2.45, 0.18), mat_linen)
add_box("Gurney_Pillow", (0, -5.4, 1.12), (0.9, 0.45, 0.14), mat_linen)
add_box("Gurney_Bloodstain", (0.1, -4.4, 1.08), (0.7, 0.9, 0.02), mat_blood)
# Leather restraint straps
add_box("Gurney_Strap1", (0, -4.8, 1.09), (1.34, 0.14, 0.04), mat_wood_dark)
add_box("Gurney_Strap2", (0, -3.9, 1.09), (1.34, 0.14, 0.04), mat_wood_dark)

# IV Blood Ministration Stand beside Gurney
add_cyl("IV_Pole", (1.25, -4.8, 1.15), 0.03, 2.3, mat_iron)
add_cyl("IV_Base", (1.25, -4.8, 0.04), 0.35, 0.08, mat_iron)
add_cyl("IV_BloodBottle", (1.05, -4.8, 2.0), 0.12, 0.32, mat_blood)

# --- 4. APOTHECARY SHELVES, CRATES & MEDICAL TABLES ---
# Left & Right Tall Shelves
for sx, name in [(-5.9, "Shelf_L"), (5.9, "Shelf_R")]:
    add_box(f"{name}_Back", (sx, -6.5, 1.5), (0.7, 2.8, 3.0), mat_wood_dark)
    for sz in [0.6, 1.3, 2.0, 2.6]:
        add_box(f"{name}_Board_{sz}", (sx, -6.5, sz), (0.8, 2.8, 0.08), mat_wood_dark)

# Side Operating Table with Candlesticks
add_box("SideTable_Top", (-4.8, 0.5, 0.9), (1.2, 2.2, 0.1), mat_wood_dark)
for tx in [-5.3, -4.3]:
    for ty in [-0.5, 1.5]:
        add_box(f"SideTable_Leg_{tx}_{ty}", (tx, ty, 0.45), (0.1, 0.1, 0.9), mat_wood_dark)

# Stacked Wooden Crates in Corner
add_box("Crate_1", (5.2, 4.5, 0.55), (1.1, 1.1, 1.1), mat_wood_dark, rot=(0, 0, 0.15))
add_box("Crate_2", (5.4, 3.2, 0.45), (0.9, 0.9, 0.9), mat_wood_dark, rot=(0, 0, -0.25))
add_box("Crate_3", (5.25, 4.4, 1.45), (0.75, 0.75, 0.75), mat_wood_dark, rot=(0, 0, 0.4))

# --- 5. WROUGHT-IRON CANDELABRAS & CANDLES ---
candle_spots = [(-3.2, -5.5), (3.2, -5.5), (-3.2, 6.2), (3.2, 6.2)]
for idx, (cx, cy) in enumerate(candle_spots):
    add_cyl(f"Candelabra_Base_{idx}", (cx, cy, 0.08), 0.3, 0.16, mat_iron)
    add_cyl(f"Candelabra_Pole_{idx}", (cx, cy, 0.9), 0.05, 1.6, mat_iron)
    add_cyl(f"Candle_{idx}", (cx, cy, 1.85), 0.07, 0.35, mat_candle)
    add_cyl(f"Flame_{idx}", (cx, cy, 2.1), 0.05, 0.14, mat_flame)

# --- 6. HEAVY GOTHIC EXIT DOUBLE DOORS (Leads to Boss Hunt Arena) ---
add_box("Door_Frame_L", (-1.45, 8.85, 1.75), (0.28, 0.55, 3.5), mat_wood_dark)
add_box("Door_Frame_R", (1.45, 8.85, 1.75), (0.28, 0.55, 3.5), mat_wood_dark)
add_box("Door_Frame_Top", (0, 8.85, 3.55), (3.18, 0.55, 0.3), mat_wood_dark)
add_box("Door_Leaf_L", (-0.65, 8.95, 1.7), (1.28, 0.16, 3.35), mat_wood_dark)
add_box("Door_Leaf_R", (0.65, 8.95, 1.7), (1.28, 0.16, 3.35), mat_wood_dark)
# Iron Door Hinges & Handles
add_box("Door_Handle_L", (-0.18, 8.8, 1.45), (0.08, 0.18, 0.45), mat_iron)
add_box("Door_Handle_R", (0.18, 8.8, 1.45), (0.08, 0.18, 0.45), mat_iron)

# Export single clean GLB
bpy.ops.export_scene.gltf(filepath=OUT_PATH, export_format='GLB')
print(f"Successfully generated 1st Floor Sickroom -> {OUT_PATH}")
