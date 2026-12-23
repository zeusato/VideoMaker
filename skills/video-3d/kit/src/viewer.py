"""Đóng trình xem ngoại tuyến một tệp HTML từ GLB nhẹ và xem.json: python viewer.py
xem.json: phu_de, mac (hành động mở đầu), giap (mã vật liệu tháo được), lop [[nhãn, [tên lưới]]], thuoc [x, z] chỗ đứng của thước, nguoi [[x, z, xoay]], nhan {cam, mo},
goc_nhin [[nhãn, mắt, đích, góc mở độ]] (mét, trục Y lên, mặt trước +Z), khop [[nhóm, [[xương, nhãn]]]]. Tên, tệp và chiều cao lấy từ thong-so.json."""
import base64, json, os
from pathlib import Path
from cau_hinh import CFG, TEP, CAO, SRC as S, GOC as R
T = next(p / 'node_modules/three' for p in [Path(os.environ.get('LEMO') or '.')] + [p / 'vendor/lemo-opuscar' for p in S.parents] if (p / 'node_modules/three').exists())           # LEMO: nơi có lemo-opuscar đã cài deps
J = T / 'examples/jsm'
b64 = lambda b: base64.b64encode(b).decode()
c = {**json.loads((S / 'xem.json').read_text(encoding='utf8')), 'ten': CFG['ten'], 'tep': TEP, 'cao': CAO}
imp = {}
for k, p in {'three': T / 'build/three.module.min.js', 'geom': J / 'utils/BufferGeometryUtils.js', 'loader': J / 'loaders/GLTFLoader.js', 'orbit': J / 'controls/OrbitControls.js', 'draco': J / 'loaders/DRACOLoader.js'}.items():
    imp[k] = 'data:text/javascript;base64,' + b64(p.read_text(encoding='utf8').replace("'../utils/BufferGeometryUtils.js'", "'geom'").encode())
D = J / 'libs/draco/gltf'
h = (S / 'viewer.template').read_text(encoding='utf8')
for k, v in {'__VAI__': (S / 'vai.js').read_text(encoding='utf8'), '__TEN__': c['ten'], '__PHU__': c['phu_de'], '__MAP__': json.dumps({'imports': imp}), '__CFG__': json.dumps(c, ensure_ascii=False), '__GLB__': b64((R / c.get('glb', f'{TEP}-web.glb')).read_bytes()),
             '__DRACO_JS__': b64((D / 'draco_wasm_wrapper.js').read_bytes()), '__DRACO_WASM__': b64((D / 'draco_decoder.wasm').read_bytes())}.items():
    h = h.replace(k, v)
o = R / f"{c['tep']}.html"
o.write_text(h, encoding='utf8')
print(o.name, round(o.stat().st_size / 1e6, 1), 'MB')
