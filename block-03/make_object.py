import os
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BLEND_PATH = os.path.join(HERE, "object.blend")
PNG_PATH = os.path.join(HERE, "object.png")

# Reset scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for block in bpy.data.meshes:
    bpy.data.meshes.remove(block)
for mat in bpy.data.materials:
    bpy.data.materials.remove(mat)

def make_material(name, color, roughness=0.4):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

def add_cube(name, location, scale, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(material)
    return obj

def add_cylinder(name, location, radius, depth, material, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(material)
    return obj

def add_sphere(name, location, radius, material):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(material)
    return obj

blue = make_material("mat_blue", (0.106, 0.376, 0.690), 0.35)
dark = make_material("mat_dark", (0.173, 0.208, 0.251), 0.5)
cyan = make_material("mat_cyan", (0.353, 0.820, 1.0), 0.2)
wheel_dark = make_material("mat_wheel", (0.110, 0.129, 0.169), 0.7)
hub_gray = make_material("mat_hub", (0.616, 0.643, 0.690), 0.5)
sensor_mat = make_material("mat_sensor", (0.9, 0.2, 0.2), 0.4)

# Body
body = add_cube("body", (0, 0, 0.4), (2.4, 1.2, 0.5), blue)
# Cabin
cabin = add_cube("cabin", (0, 0, 1.05), (1.6, 0.9, 0.4), dark)
# Window
window = add_cube("window", (0, 0.46, 1.05), (1.2, 0.05, 0.25), cyan)
# Wheels (four)
wheels = [
    ("wheel_FL", (-1.0, 0.7, 0.15)),
    ("wheel_FR", (1.0, 0.7, 0.15)),
    ("wheel_RL", (-1.0, -0.7, 0.15)),
    ("wheel_RR", (1.0, -0.7, 0.15)),
]
for name, loc in wheels:
    w = add_cylinder(name, loc, 0.28, 0.25, wheel_dark, rotation=(1.5708, 0, 0))
    # hub
    hub = add_cylinder(name + "_hub", (loc[0], loc[1], loc[2]), 0.12, 0.27, hub_gray, rotation=(1.5708, 0, 0))

# Sensor
sensor = add_sphere("sensor", (0, 0, 1.45), 0.18, sensor_mat)

# Camera
bpy.ops.object.camera_add(location=(4.5, -4.5, 3.0), rotation=(1.1, 0, 0.785))
cam = bpy.context.active_object
cam.name = "camera"
bpy.context.scene.camera = cam

# Light
bpy.ops.object.light_add(type="SUN", location=(3, -2, 5))
sun = bpy.context.active_object
sun.name = "sun"
sun.data.energy = 3.0

# Render settings
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.render.resolution_x = 640
scene.render.resolution_y = 480
scene.cycles.samples = 16
scene.render.filepath = PNG_PATH
scene.render.image_settings.file_format = "PNG"

bpy.ops.render.render(write_still=True)

# Save blend
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH, compress=True)
print("Done:", BLEND_PATH, PNG_PATH)
