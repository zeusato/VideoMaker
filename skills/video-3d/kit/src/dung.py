# Dựng một hoặc nhiều phần: blender -b --factory-startup --python-exit-code 1 -P dung.py -- [draft] only=chan out=chan
import sys, time
from pathlib import Path
SRC = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
only = next((a[5:].split(',') for a in args if a.startswith('only=')), [])
name = next((a[4:] for a in args if a.startswith('out=')), '-'.join(only))
G = {'__file__': str(SRC / 'kit.py'), '__name__': 'kit'}
for mod in ['kit', 'vai_tam', 'bake', 'chung'] + only:
    f = SRC / (mod + '.py')
    if f.exists():
        t = time.time()
        exec(compile(f.read_text(encoding='utf8'), str(f), 'exec'), G)
        if mod in only:
            print(f'{mod} {time.time() - t:.1f}s', flush=True)
t = time.time()
G['bake_all']()
print(f'bake {time.time() - t:.1f}s', flush=True)
import bpy
out = SRC.parent / 'work' / (name + '.blend')
out.parent.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=False)
print('đã lưu', out.name, flush=True)
