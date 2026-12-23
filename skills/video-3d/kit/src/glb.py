"""Đọc, sửa, ghi GLB bằng numpy, không cần Blender: chèn hành động đã nung, thêm extras, đọc accessor không nén.
    g = Glb('a.glb')
    g.hanh_dong('Bước', [(nut, 'rotation', t, xyzw), (nut, 'translation', t, xyz), (nut, 'weights', t, w)])
    g.j['extras'] = {...}; g.ghi('b.glb')"""
import json, struct
from pathlib import Path
import numpy as np
SO = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
DANG = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}


class Glb:
    def __init__(s, tep):
        b = Path(tep).read_bytes()
        if b[:4] != b'glTF':
            raise ValueError(f'{tep} không phải GLB')
        s.j, s.bin, i = None, bytearray(), 12
        while i < len(b):
            n, loai = struct.unpack_from('<I4s', b, i)
            if loai == b'JSON':
                s.j = json.loads(b[i + 8:i + 8 + n])
            elif loai == b'BIN\0':
                s.bin = bytearray(b[i + 8:i + 8 + n])
            i += 8 + n
        s._t = {}

    def nut(s):
        return {n.get('name'): i for i, n in enumerate(s.j['nodes'])}

    def doc(s, i):
        """Đọc accessor thành mảng (bỏ qua accessor nén Draco, vì không có bufferView)."""
        a = s.j['accessors'][i]
        v = s.j['bufferViews'][a['bufferView']]
        d, k = np.dtype(DANG[a['componentType']]), SO[a['type']]
        o, buoc = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride', d.itemsize * k)
        b = np.frombuffer(bytes(s.bin[o:o + buoc * (a['count'] - 1) + d.itemsize * k]), 'u1')
        if buoc == d.itemsize * k:
            return b.view(d).reshape(-1, k)
        return np.stack([b[q * buoc:q * buoc + d.itemsize * k] for q in range(a['count'])]).copy().view(d).reshape(-1, k)

    def them(s, a, bien=False):
        """Thêm mảng số thực thành accessor. Mảng trùng nội dung dùng lại accessor cũ."""
        a = np.ascontiguousarray(a, '<f4')
        a = a.reshape(len(a), -1)
        raw = a.tobytes()
        kh = (raw, a.shape, bien)
        if kh in s._t:
            return s._t[kh]
        s.bin += b'\0' * (-len(s.bin) % 4)
        s.j.setdefault('bufferViews', []).append(dict(buffer=0, byteOffset=len(s.bin), byteLength=len(raw)))
        s.bin += raw
        acc = dict(bufferView=len(s.j['bufferViews']) - 1, componentType=5126, count=len(a), type={1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[a.shape[1]])
        if bien:                                           # mốc thời gian bắt buộc có min, max
            acc.update(min=[float(q) for q in a.min(0)], max=[float(q) for q in a.max(0)])
        s.j.setdefault('accessors', []).append(acc)
        s._t[kh] = len(s.j['accessors']) - 1
        return s._t[kh]

    def bo_uv_thua(s):
        """Bỏ TEXCOORD_n mà vật liệu của phần lưới không đọc. Bộ xuất của Blender ghi mọi lớp UV cho mọi phần, kể cả khi chỉ một vật liệu dùng."""
        def tim(q):
            if isinstance(q, dict):
                r = {q.get('texCoord', 0)} if 'index' in q else set()
                return r.union(*(tim(v) for v in q.values()))
            return set().union(*(tim(v) for v in q)) if isinstance(q, list) else set()
        dung = [tim({k: v for k, v in m.items() if k != 'extras'}) for m in s.j['materials']]
        bo = 0
        for m in s.j['meshes']:
            for p in m['primitives']:
                giu = dung[p['material']] if 'material' in p else set()
                for A in (p['attributes'], p.get('extensions', {}).get('KHR_draco_mesh_compression', {}).get('attributes', {})):
                    for k in [k for k in A if k.startswith('TEXCOORD_') and int(k[9:]) not in giu]:
                        del A[k]
                        bo += 1
        s.don()
        return bo

    def don(s):
        """Bỏ accessor và bufferView không còn ai trỏ tới, đánh số lại và dồn bộ đệm."""
        j = s.j
        P = [p for m in j.get('meshes', []) for p in m['primitives']]
        ch = [(d, k) for p in P for d in (p['attributes'], *p.get('targets', [])) for k in d] + [(p, 'indices') for p in P if 'indices' in p]
        ch += [(k, 'inverseBindMatrices') for k in j.get('skins', []) if 'inverseBindMatrices' in k]
        ch += [(q, k) for a in j.get('animations', []) for q in a['samplers'] for k in ('input', 'output')]
        ds = sorted({d[k] for d, k in ch})
        so = {a: i for i, a in enumerate(ds)}
        for d, k in ch:
            d[k] = so[d[k]]
        j['accessors'] = [j['accessors'][a] for a in ds]
        cv = [d for a in j['accessors'] for d in (a, a.get('sparse', {}).get('indices', {}), a.get('sparse', {}).get('values', {}))]
        cv += j.get('images', []) + [p.get('extensions', {}).get('KHR_draco_mesh_compression', {}) for p in P]
        cv = [d for d in cv if 'bufferView' in d]
        ds = sorted({d['bufferView'] for d in cv})
        so = {a: i for i, a in enumerate(ds)}
        for d in cv:
            d['bufferView'] = so[d['bufferView']]
        moi, V = bytearray(), []
        for a in ds:
            v = j['bufferViews'][a]
            o = v.get('byteOffset', 0)
            moi += b'\0' * (-len(moi) % 4)
            V.append({**v, 'byteOffset': len(moi)})
            moi += s.bin[o:o + v['byteLength']]
        s.bin, j['bufferViews'], s._t = moi, V, {}

    def hanh_dong(s, ten, kenh, extras=None):
        """kenh: [(chỉ số nút, 'rotation'|'translation'|'scale'|'weights', thời gian giây, giá trị)], nội suy thẳng."""
        A = dict(name=ten, samplers=[], channels=[])
        for n, path, t, v in kenh:
            A['samplers'].append(dict(input=s.them(np.asarray(t, 'f4')[:, None], True), output=s.them(np.asarray(v, 'f4').reshape(-1, 1) if path == 'weights' else v), interpolation='LINEAR'))
            A['channels'].append(dict(sampler=len(A['samplers']) - 1, target=dict(node=n, path=path)))
        if extras:
            A['extras'] = extras
        s.j.setdefault('animations', []).append(A)

    def ghi(s, tep):
        s.bin += b'\0' * (-len(s.bin) % 4)
        s.j['buffers'] = [dict(byteLength=len(s.bin))]
        t = json.dumps(s.j, ensure_ascii=False, separators=(',', ':')).encode()
        t += b' ' * (-len(t) % 4)
        Path(tep).write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(s.bin)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(s.bin), b'BIN\0') + bytes(s.bin))


def quat(R):
    """Ma trận xoay (n,3,3) -> quaternion xyzw liên tục dấu theo thời gian."""
    R = np.asarray(R, 'f8')
    t = np.stack([1 + R[:, 0, 0] - R[:, 1, 1] - R[:, 2, 2], 1 - R[:, 0, 0] + R[:, 1, 1] - R[:, 2, 2], 1 - R[:, 0, 0] - R[:, 1, 1] + R[:, 2, 2], 1 + R[:, 0, 0] + R[:, 1, 1] + R[:, 2, 2]], 1)
    k = t.argmax(1)
    a, b, c = R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]
    d, e, f = R[:, 0, 1] + R[:, 1, 0], R[:, 0, 2] + R[:, 2, 0], R[:, 1, 2] + R[:, 2, 1]
    Q = np.stack([np.stack([t[:, 0], d, e, a], 1), np.stack([d, t[:, 1], f, b], 1), np.stack([e, f, t[:, 2], c], 1), np.stack([a, b, c, t[:, 3]], 1)], 1)
    q = Q[np.arange(len(R)), k]
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    dau = np.ones(len(q))
    dau[1:] = np.cumprod(np.where((q[1:] * q[:-1]).sum(1) < 0, -1.0, 1.0))
    return q * dau[:, None]


def gon_khoa(t, v, sai, goc=False):
    """Bỏ khoá thừa: trả chỉ số các khoá cần giữ để nội suy thẳng (slerp nếu goc) lệch không quá `sai` (mét hoặc radian)."""
    giu = np.zeros(len(t), bool)
    giu[[0, -1]] = True
    st = [(0, len(t) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2:
            continue
        u = ((t[a + 1:b] - t[a]) / (t[b] - t[a]))[:, None]
        if goc:
            p, q = v[a], v[b]
            c = float(np.clip(p @ q, -1, 1))
            if c < 0:
                q, c = -q, -c
            w = np.arccos(c)
            s = p + (q - p) * u if w < 1e-6 else (np.sin((1 - u) * w) * p + np.sin(u * w) * q) / np.sin(w)
            s /= np.linalg.norm(s, axis=1, keepdims=True)
            d = 2 * np.arccos(np.clip(np.abs((s * v[a + 1:b]).sum(1)), -1, 1))
        else:
            d = np.linalg.norm(v[a] + (v[b] - v[a]) * u - v[a + 1:b], axis=1)
        k = int(d.argmax())
        if d[k] > sai:
            m = a + 1 + k
            giu[m] = True
            st += [(a, m), (m, b)]
    return np.nonzero(giu)[0]
