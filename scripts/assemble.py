"""Blender 4.5 CLI. Create one rig from separated rigid meshes, load step clips and pose assets."""
import sys,json,argparse
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_actions import bind,apply_step,bake,apply
parser=argparse.ArgumentParser()
parser.add_argument('skeleton',type=Path)
parser.add_argument('profile',type=Path)
parser.add_argument('output',type=Path)
parser.add_argument('--clip',action='append',default=[],type=Path)
parser.add_argument('--pose',action='append',default=[],type=Path)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
if args.output.suffix.lower()!='.blend' or args.output.exists():raise FileExistsError(args.output)
if not args.clip and not args.pose:parser.error('Supply --clip or --pose')
if not bpy.app.background: raise RuntimeError('Use Blender background mode')
scene=bpy.context.scene
profile=read(args.profile)
rig=bind(read(args.skeleton),'Motion Rig')
rig.data.display_type='STICK'
for path in args.pose:
    state=read(path)
    mapped={profile['roles'][k]:v for k,v in state.items()}
    if set(mapped)!=set(rig.pose.bones.keys()):raise ValueError('Incomplete pose '+str(path))
    bake(rig,'Pose '+path.stem,1,lambda i:apply(rig,mapped),True)
fps=None
for path in args.clip:
    clip=read(path)
    if fps is not None and abs(fps-clip['fps'])>.001:raise ValueError('Resample to one frame rate first')
    fps=clip['fps']
    scene.render.fps=round(fps)
    scene.render.fps_base=round(fps)/fps
    scene.frame_start=1
    scene.frame_end=len(clip['frames'])
    callback=apply_step(rig,profile,clip)
    bake(rig,path.stem,scene.frame_end,callback)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True)
