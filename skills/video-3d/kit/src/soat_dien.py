"""Soát mọi hành động trên cảnh đã chạy ràng buộc: blender -b work/dien.blend -P soat_dien.py -- [chi=02,03] [buoc=6]
truot=1: chỉ đo trượt chân, từng khung một. Lấy các đỉnh đế chạm đất ở cả hai khung liền nhau, đỉnh nào dời ít nhất là tâm xoay; bàn chân lăn qua gót và mũi thì số này gần 0, trượt thật thì mọi đỉnh cùng dời.
Báo: điểm thấp nhất của từng bàn chân (âm là lún đất), trượt chân trụ, trọng tâm ước theo diện tích mặt so với vùng chân đế, vật cầm so với đất."""
import bpy, sys, math
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cau_hinh import CFG, CO_, opt, rig_, vat, hanh_dong
rig = rig_(bpy)
VAT = (vat(rig) or [None])[0]
sc = bpy.context.scene
bpy.context.view_layer.update()
CUNG = {}
for o in bpy.data.objects:
    if o.type == 'MESH' and o.parent_type == 'BONE':
        me = o.data
        c = np.empty(len(me.vertices) * 3, 'f4')
        me.vertices.foreach_get('co', c)
        ar, ct = np.empty(len(me.polygons), 'f4'), np.empty(len(me.polygons) * 3, 'f4')
        me.polygons.foreach_get('area', ar), me.polygons.foreach_get('center', ct)
        CUNG[o.name] = (o, c.reshape(-1, 3), float(ar.sum()), (ct.reshape(-1, 3) * ar[:, None]).sum(0) / ar.sum())
THAN = [n for n in CUNG if not n.startswith(tuple(CFG.get('ngoai_bong', ())) or ('\0',))]      # cụm rời không tính vào trọng tâm
VU = [n for n in CUNG if VAT and CUNG[n][0]['bone'] == VAT]


def ch(n):
    o, c, *_ = CUNG[n]
    m = np.array(o.matrix_world)
    return c @ m[:3, :3].T + m[:3, 3]


def vo_loi(P):
    P = sorted(map(tuple, np.round(P, 3)))
    f = lambda Q: [q for q in _nua(Q)]
    def _nua(Q):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return np.array(f(P) + f(P[::-1]))


def trong_vung(p, H):
    """Khoảng cách tới mép đa giác lồi, dương là nằm trong."""
    a, b = H, np.roll(H, -1, 0)
    n = np.stack([-(b - a)[:, 1], (b - a)[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    return float(((p - a) * n).sum(1).min())


chi = opt('chi', '')
if opt('truot', '0') == '1':
    for act in hanh_dong(bpy, chi):
        rig.animation_data.action = act
        f0, f1 = map(int, act.frame_range)
        cu, xau, tong, cham = {}, {s: (0.0, 0) for s in 'RL'}, dict.fromkeys('RL', 0.0), dict.fromkeys('RL', 0)
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            for s in 'RL':
                P = np.concatenate([ch(n) for n in CUNG if CUNG[n][0]['bone'] in (f'Foot.{s}', f'Toe.{s}')])
                if s in cu:
                    m = (P[:, 2] < 0.10 * CO_) & (cu[s][:, 2] < 0.10 * CO_)
                    if m.sum() > 2:
                        v = float(np.percentile(np.linalg.norm(P[m, :2] - cu[s][m, :2], axis=1), 5))
                        xau[s], tong[s], cham[s] = max(xau[s], (round(v, 4), f)), tong[s] + v, cham[s] + 1
                cu[s] = P
        print(f'{act.name}: trượt lớn nhất trong một khung (m, khung) {xau}; cộng dồn {({s: round(v, 3) for s, v in tong.items()})} m qua {cham} khung chạm đất', flush=True)
    raise SystemExit(0)
for act in hanh_dong(bpy, chi):
    rig.animation_data.action = act
    f0, f1 = map(int, act['khung'])
    lun, trong, truoc, truot, dao, bang = {}, [], {}, {}, 9, []
    for f in range(f0, f1 + 1, int(opt('buoc', 6))):
        sc.frame_set(f)
        de, tru = [], []
        for s in 'RL':
            P = np.concatenate([ch(n) for n in CUNG if CUNG[n][0]['bone'] in (f'Foot.{s}', f'Toe.{s}')])
            z = P[:, 2].min()
            lun[s] = min(lun.get(s, (9, 0)), (round(float(z), 3), f))
            if z < 0.12 * CO_:
                de.append(P[P[:, 2] < 0.35 * CO_][:, :2])
                tru.append(s)
            q = np.array(rig.pose.bones[f'Toe.{s}' if f'Toe.{s}' in rig.pose.bones else f'Foot.{s}'].head)
            if z < 0.12 * CO_ and s in truoc and truoc[s][1] and f - truoc[s][2] <= int(opt('buoc', 6)):
                truot[s] = max(truot.get(s, 0), float(np.linalg.norm((q - truoc[s][0])[:2])))
            truoc[s] = (q, z < 0.12 * CO_, f)
        S = sum(CUNG[n][2] for n in THAN)
        tt = sum(CUNG[n][2] * (np.array(CUNG[n][0].matrix_world)[:3, :3] @ CUNG[n][3] + np.array(CUNG[n][0].matrix_world)[:3, 3]) for n in THAN) / S
        kc = trong_vung(tt[:2], vo_loi(np.concatenate(de))) if de else -9
        trong.append((round(kc, 2), f, ''.join(tru), *(tt[:2] - np.concatenate(de).mean(0)).round(1).tolist()) if de else (-9, f, ''))
        dao = min([dao] + [ch(n)[:, 2].min() for n in VU])
    print(f'{act.name}: thấp nhất R {lun["R"]} L {lun["L"]}, mũi chân trụ trượt giữa hai lần đo {({k: round(v, 3) for k, v in truot.items()})}, vật cầm cách đất {dao:.2f}, trọng tâm hụt nhất', sorted(trong)[:5], flush=True)
