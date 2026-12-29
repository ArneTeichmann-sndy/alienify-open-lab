"""Run in a new background Blender process with factory settings."""
import argparse
import sys
import math
from pathlib import Path
import bpy

parser = argparse.ArgumentParser()
parser.add_argument('--head', type=float, default=1)
parser.add_argument('--color', default='13bfa8')
parser.add_argument('--out', default='avatar.glb')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if not .7 <= args.head <= 1.3 or len(args.color) != 6:
    parser.error('Expected --head 0.7..1.3 and --color RRGGBB')
rgb = bytes.fromhex(args.color)
if len(rgb) != 3:
    parser.error('Invalid color')
bpy.ops.wm.read_factory_settings(use_empty=True)
def material(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.metallic = .12
    return m

shell = material('Shell', [(c/255)**2.2 for c in rgb])
ink = material('Joint', (.025,.035,.065))
light = material('Beacon', (1,.61,.09))
def block(name, pos, size, mat, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.parent = parent
    obj.location = pos
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new('Edges','BEVEL')
    bevel.width = min(size)*.18
    bevel.segments = 3
    return obj

block('Core',(0,0,.85),(.65,.39,.71),shell)
block('Badge',(0,-.2,.95),(.19,.035,.07),light)
head = block('Head',(0,0,1.26+.23*args.head),(.74,.49,.46),shell)
head.scale = (args.head,)*3
block('Visor',(0,-.24,0),(.62,.08,.28),ink,head)
for side, s in [('Left',-1),('Right',1)]:
    block(side+'Lens',(.15*s,-.285,0),(.087,.025,.13),light,head)
    block(side+'Leg',(.18*s,0,.31),(.22,.27,.54),ink)
    block(side+'Foot',(.18*s,-.05,.1),(.29,.44,.2),shell)
    block(side+'Arm',(.46*s,0,.93),(.18,.28,.54),ink)
    block(side+'Hand',(.46*s,0,.6),(.2,.3,.2),shell)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 0, 24
for frame, angle in [(0,0),(12,22),(24,0)]:
    head.rotation_euler.z = math.radians(angle)
    head.keyframe_insert(data_path='rotation_euler',frame=frame)
head.animation_data.action.name = 'Look'
scene.frame_set(0)
bpy.ops.export_scene.gltf(filepath=str(Path(args.out).resolve()), export_format='GLB',
                          export_apply=True, export_animations=True)
