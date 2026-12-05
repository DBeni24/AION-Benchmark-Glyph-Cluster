import os
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BLEND_PATH = os.path.join(HERE, "face.blend")
PNG_PATH = os.path.join(HERE, "face.png")

# Reset scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for block in bpy.data.meshes:
    bpy.data.meshes.remove(block)
for mat in bpy.data.materials:
    bpy.data.materials.remove(mat)

def make_material(name, color, roughness=0.5):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

def add_primitive(op, name, location, scale, material, **kw):
    op(**kw, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(material)
    return obj

skin = make_material("mat_skin", (0.831, 0.604, 0.455), 0.6)
eye_white = make_material("mat_eye_white", (1.0, 1.0, 1.0), 0.3)
iris = make_material("mat_iris", (0.173, 0.208, 0.251), 0.4)
mouth = make_material("mat_mouth", (0.427, 0.169, 0.192), 0.5)

# Head
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0))
head = bpy.context.active_object
head.name = "head"
head.scale = (0.85, 1.1, 0.9)
head.data.materials.append(skin)

# Eyes
eye_l = add_primitive(bpy.ops.mesh.primitive_uv_sphere_add, "eye_L", (-0.32, 0.85, 0.15), (0.18, 0.12, 0.12), eye_white, radius=1.0)
eye_r = add_primitive(bpy.ops.mesh.primitive_uv_sphere_add, "eye_R", (0.32, 0.85, 0.15), (0.18, 0.12, 0.12), eye_white, radius=1.0)
# pupils
pupil_l = add_primitive(bpy.ops.mesh.primitive_uv_sphere_add, "pupil_L", (-0.32, 0.88, 0.18), (0.06, 0.06, 0.06), iris, radius=1.0)
pupil_r = add_primitive(bpy.ops.mesh.primitive_uv_sphere_add, "pupil_R", (0.32, 0.88, 0.18), (0.06, 0.06, 0.06), iris, radius=1.0)

# Mouth
mouth_obj = add_primitive(bpy.ops.mesh.primitive_uv_sphere_add, "mouth", (0, 0.35, -0.25), (0.25, 0.08, 0.06), mouth, radius=1.0)

# Camera
bpy.ops.object.camera_add(location=(0, -3.5, 0.5), rotation=(1.35, 0, 0))
cam = bpy.context.active_object
cam.name = "camera"
bpy.context.scene.camera = cam

# Light
bpy.ops.object.light_add(type="AREA", location=(0, -2, 2))
area = bpy.context.active_object
area.name = "area_light"
area.data.energy = 200
area.data.size = 2

# Animation settings
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 48
scene.render.fps = 24

# Blink animation on eyes (scale Z)
for eye in (eye_l, eye_r):
    eye.scale = (0.18, 0.12, 0.12)
    eye.keyframe_insert(data_path="scale", frame=1)
    eye.scale = (0.18, 0.12, 0.01)
    eye.keyframe_insert(data_path="scale", frame=12)
    eye.scale = (0.18, 0.12, 0.12)
    eye.keyframe_insert(data_path="scale", frame=16)

# Mouth movement
mouth_obj.scale = (0.25, 0.08, 0.06)
mouth_obj.keyframe_insert(data_path="scale", frame=1)
mouth_obj.scale = (0.25, 0.16, 0.12)
mouth_obj.keyframe_insert(data_path="scale", frame=24)
mouth_obj.scale = (0.25, 0.08, 0.06)
mouth_obj.keyframe_insert(data_path="scale", frame=48)

# Render settings
scene.render.engine = "CYCLES"
scene.render.resolution_x = 640
scene.render.resolution_y = 480
scene.frame_set(1)
scene.cycles.samples = 16
scene.render.filepath = PNG_PATH
scene.render.image_settings.file_format = "PNG"

bpy.ops.render.render(write_still=True)

# Save blend
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH, compress=True)
print("Done:", BLEND_PATH, PNG_PATH)
