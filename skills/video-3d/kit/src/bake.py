# Chuyển các cụm thành đối tượng Blender (mét): vát cạnh từng vỏ bằng bmesh, UV theo mét, thuộc tính mòn, gốc cụm đặt tại tâm khớp.
# Thuộc tính Mon (theo góc mặt): R mòn sát mép, G sắc riêng từng tấm, B độ cao trong tấm.
import time, json
COLLS = {}
UU_TIEN = list(dict.fromkeys([k for k in ('Ie', 'We', 'Ge', 'De') if k in EDGE.values()] + list(EDGE.values())))      # mép của hai chất liệu gặp nhau thì lấy chất liệu đứng trước
WARN = []


def coll(name):
    if name not in COLLS:
        c = bpy.data.collections.new(name)
        SC.collection.children.link(c)
        COLLS[name] = c
    return COLLS[name]


def orient(s):
    """Vỏ kín phải có pháp tuyến hướng ra ngoài (thể tích dương)."""
    if s['solid']:
        return
    e = {}
    for f in s['f']:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (a, b) if a < b else (b, a)
            e[k] = e.get(k, 0) + 1
    if any(k != 2 for k in e.values()):
        return
    v, o = s['v'], s['v'][0]
    vol = 0
    for f in s['f']:
        a = v[f[0]] - o
        for i in range(1, len(f) - 1):
            vol += a.dot((v[f[i]] - o).cross(v[f[i + 1]] - o))
    if vol < 0:
        s['f'] = [tuple(reversed(f)) for f in s['f']]
        for k in ('uv', 'wear', 'nong'):
            if s.get(k):
                s[k] = [list(reversed(q)) for q in s[k]]


def box_uv_np(P, N, fr):
    """Chiếu hộp hàng loạt: P, N theo góc mặt; fr là ma trận hàng (u, v, w)."""
    a, b, c = (N @ fr[k] for k in range(3))
    x, y, z = (P @ fr[k] for k in range(3))
    A, B, C = abs(a), abs(b), abs(c)
    fb = (B >= A) & (B >= C)
    fa = ~fb & (A >= C)
    u = np.where(fb, np.where(b > 0, -x, x), np.where(fa, np.where(a > 0, y, -y), x))
    v = np.where(fb | fa, z, np.where(c > 0, y, -y))
    return np.stack([u, v], 1)


def nhiet(bm, slots, co_dinh):
    """Dải nhiệt cho đèn nhỏ làm từ hull, ghi vào UV "Nong": vành vát cam đậm, mặt bàn vàng sáng, vệt sáng dồn ở gờ giữa hai mặt.
    Rãnh dài và hẹp thì ngược lại, sáng nhất ở dọc giữa. Đường nóng (Ah) giữ 0,92. Vỏ chỉ có A là mạch sáng.
    co_dinh: vỏ có dạng thứ hai, không được thêm đỉnh. Xong thì mọi mặt nóng về chung vật liệu A."""
    loai = {slots[k]: k for k in ('A', 'Al', 'Ah') if k in slots}
    nong = [f for f in bm.faces if f.material_index in loai]
    if not nong:
        return
    ln = bm.loops.layers.uv.new('Nong')
    nong = [f for f in bm.faces if f.material_index in loai]     # thêm lớp dữ liệu làm hỏng tham chiếu cũ
    ra = {}                                                      # mặt -> nhiệt theo thứ tự góc (lệnh co mặt có thể thay đỉnh, thứ tự góc thì giữ)
    lk = {f: loai[f.material_index] for f in nong}
    dl = {v for f in nong if lk[f] == 'Al' for v in f.verts}
    for f in nong:
        if lk[f] == 'Ah':
            ra[f] = [0.92] * len(f.loops)
        elif lk[f] == 'A' and any(v in dl for v in f.verts):     # viền cam hay thành bên ôm lấy lõi
            ra[f] = [0.44 if l.vert in dl else 0.02 for l in f.loops]
    for k, lo, hi in (('Al', 0.96, 0.78), ('A', 0.36, 0.80)):
        cho = {f for f in nong if lk[f] == k and f not in ra}
        while cho:
            hang, vung = [cho.pop()], set()
            while hang:
                f = hang.pop()
                vung.add(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g in cho:
                            cho.discard(g)
                            hang.append(g)
            bien = [e for f in vung for e in f.edges if sum(g in vung for g in e.link_faces) == 1]
            dt, cv = sum(f.calc_area() for f in vung), max(1e-6, sum(e.calc_length() for e in bien))
            t = 0.72 * dt / cv
            l0, h0 = lo, hi
            if k == 'Al' and 4 * dt ** 0.5 / cv < 0.66:          # rãnh dài: sáng dọc giữa
                l0, h0 = 0.50, 1.0
            elif k == 'Al':
                t = min(t, 1.1)
            if co_dinh or t < 0.08 or len(bien) < 3:             # vỏ kín hoặc quá mảnh: sáng đều, vật liệu tự làm mép tối dần khi nhìn xiên
                ra.update({f: [0.66 if k == 'A' else (l0 + h0) / 2] * len(f.loops) for f in vung})
                continue
            r = bmesh.ops.inset_region(bm, faces=list(vung), use_boundary=True, use_even_offset=True, use_interpolate=True, thickness=t, depth=0.0)
            trong = {v for f in vung for v in f.verts}
            ra.update({f: [h0] * len(f.loops) for f in vung})
            ra.update({f: [h0 if l.vert in trong else l0 for l in f.loops] for f in r['faces']})
    a = slots.setdefault('A', len(slots))
    for f, h in ra.items():
        f.material_index = a
        for l, x in zip(f.loops, h):
            l[ln].uv = (1.0, x)


def bake_shell(s, slots, ts, seed):
    """Một vỏ thành các mảng: đỉnh, chỉ số góc, số góc mỗi mặt, vật liệu, uv, mòn, nhiệt."""
    orient(s)
    keys = s['mats'] or [s['m']] * len(s['f'])
    dk = keys[0]
    for wd in ((s['bevel'], s['bevel'] * 0.5, s['bevel'] * 0.22, 0) if s['bevel'] and not DRAFT else (0,)):
        bm = bmesh.new()
        bm.loops.layers.uv.new('UVMap')
        if s.get('nong'):
            bm.loops.layers.uv.new('Nong')
        lw, lf = bm.loops.layers.float_color.new('Mon'), bm.faces.layers.int.new('lop')
        lu, lh = bm.loops.layers.uv['UVMap'], bm.loops.layers.uv.get('Nong')
        vs = [bm.verts.new(v) for v in s['v']]
        for i, f in enumerate(s['f']):
            try:
                q = bm.faces.new([vs[a] for a in f])
            except ValueError:
                continue
            q.material_index = slots[keys[i]]
            q[lf] = s['lop'][i] if s.get('lop') else 0
            w_ = s['wear'][i] if s['wear'] else None
            for j, l in enumerate(q.loops):
                if s['uv']:
                    l[lu].uv = s['uv'][i][j]
                l[lw] = (w_[j] if w_ else 0.0, 0, 0, 1)
                if lh:
                    l[lh].uv = (1.0, s['nong'][i][j])
        if s['solid']:
            bm.normal_update()
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=s['solid'])
        bm.normal_update()
        strips = set()
        if wd:
            ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > radians(s['blim'])]
            if ed:
                bm.faces.index_update()
                r = bmesh.ops.bevel(bm, geom=ed, offset=wd, offset_type='OFFSET', segments=s['seg'], profile=0.5, affect='EDGES', clamp_overlap=True, material=-1, loop_slide=True, miter_outer='SHARP')
                strips = set(r['faces'])
                a = np.array([tuple(v) for v in s['v']])
                co = np.array([tuple(v.co) for v in bm.verts])
                pad = wd * 2 + 0.4 + s['solid']
                if not np.isfinite(co).all() or (co < a.min(0) - pad).any() or (co > a.max(0) + pad).any():
                    bm.free()
                    WARN.append((CUR[0].name, s['m'], round(wd, 2)))
                    continue
        break
    # dải vát lấy vật liệu mép mòn của mặt kề
    inv = {v: k for k, v in slots.items()}
    song = set()                                          # dải nằm giữa hai mặt trên: chỉ là nếp gãy, không phải mép
    for f in strips:
        dai = sorted(f.edges, key=lambda e: -e.calc_length())[:2]
        kb = [g for e in dai for g in e.link_faces if g is not f and g not in strips]
        if len(kb) == 2 and all(g[lf] == 2 for g in kb):
            song.add(f)
    if strips:
        todo = set(strips)
        got = {}
        for rd in range(4):
            nx = {}
            for f in todo:
                c = [got.get(g, inv[g.material_index] if g not in strips else None) for e in f.edges for g in e.link_faces if g is not f]
                c = [EDGE.get(k, k) for k in c if k]
                if c:
                    pr = [k for k in UU_TIEN if k in c]
                    nx[f] = pr[0] if pr else c[0]
            got.update(nx)
            todo -= set(nx)
            if not todo:
                break
        for f, k in got.items():
            if f in song and k in ('De', 'Ge'):              # gang và đồng: sống chỉ sáng hơn chút, không viền
                k = k[0]
            f.material_index = slots.setdefault(k, len(slots))
            for l in f.loops:
                l[lw] = (0.22 if f in song else 1.0, 0, 0, 1)
    if not s.get('nong'):
        nhiet(bm, slots, bool(s.get('morph')))
    ln = bm.loops.layers.uv.get('Nong')
    bm.normal_update()
    bm.verts.index_update()
    n = len(bm.faces)
    co = np.array([v.co[:] for v in bm.verts], 'f4').reshape(-1, 3)
    vi, lt, mi, uv, wr, fn, st, nh = [], [], [], [], [], [], [], []
    for f in bm.faces:
        lt.append(len(f.loops))
        mi.append(f.material_index)
        fn.append(f.normal[:])
        st.append(f in strips)
        for l in f.loops:
            vi.append(l.vert.index)
            uv.append(l[lu].uv[:])
            wr.append(l[lw][0])
            if ln:
                nh.append(l[ln].uv[:])
    # cạnh sắc: chỉ với vỏ không vát
    sh = []
    if not strips:
        lim = radians(s['sharp'])
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
                sh.append((e.verts[0].index, e.verts[1].index))
    bm.free()
    vi, lt, mi = np.array(vi, 'i'), np.array(lt, 'i'), np.array(mi, 'i')
    uv, wr, fn, st = np.array(uv, 'f4').reshape(-1, 2), np.array(wr, 'f4'), np.array(fn, 'f4').reshape(-1, 3), np.array(st, bool)
    fi = np.repeat(np.arange(n), lt)
    fr = np.array([tuple(a) for a in (s['fr'] or (X, Y, Z))], 'f4')
    P, N = co[vi], fn[fi]
    if not s['uv']:
        uv = box_uv_np(P, N, fr)
    elif st.any():
        m_ = st[fi]
        uv[m_] = box_uv_np(P[m_], N[m_], fr)
    r = random.Random(seed)
    # UV thành số ô vân; mỗi tấm lệch pha riêng
    tl = np.array([(TILE.get(inv2) or 0) * ts for inv2 in [k for k, _ in sorted(slots.items(), key=lambda q: q[1])]], 'f4')
    t = tl[mi][fi]
    of = np.array([r.uniform(0, 400), r.uniform(0, 400)], 'f4')
    uv = np.where(t[:, None] > 0, (uv + of) / np.maximum(t[:, None], 1e-6), uv)
    z = co[:, 2]
    zz = (z[vi] - z.min()) / max(1e-6, z.max() - z.min())
    tone = r.random() if s['tone'] is None else s['tone']
    mon = np.stack([wr, np.full(len(vi), tone, 'f4'), zz, np.ones(len(vi), 'f4')], 1).astype('f4')
    nh = np.array(nh, 'f4').reshape(-1, 2) if ln else np.zeros((len(vi), 2), 'f4')
    nh = np.stack([uv[:, 0], 0.03 + 0.94 * nh[:, 1]], 1).astype('f4') * nh[:, :1]                 # chừa lề hai đầu dải để không lẫn màu khi thu nhỏ
    return co, vi, lt, mi, uv, mon, np.array(sh, 'i').reshape(-1, 2), nh


def bake_part(p, ts=1.0):
    CUR[0] = p
    slots = {}
    for s in p.shells:
        for k in (s['mats'] or [s['m']]):
            slots.setdefault(k, len(slots))
    out, base = [], 0
    sd = zlib.crc32(p.name.encode())
    for i, s in enumerate(p.shells):
        co, vi, lt, mi, uv, mon, sh, nh = bake_shell(s, slots, ts, sd + i)
        out.append((co, vi + base, lt, mi, uv, mon, sh + base, nh))
        base += len(co)
    co, vi, lt, mi, uv, mon, sh, nh = (np.concatenate([o[k] for o in out]) for k in range(8))
    ten = [k for k, _ in sorted(slots.items(), key=lambda q: q[1])]
    dung = np.unique(mi)                                      # bỏ ô vật liệu không còn mặt nào dùng
    mi = np.searchsorted(dung, mi).astype('i')
    piv = np.array(tuple(p.pivot), 'f4')
    me = bpy.data.meshes.new(p.name)
    me.vertices.add(len(co))
    me.vertices.foreach_set('co', ((co - piv) * M_PX).astype('f4').ravel())
    me.loops.add(len(vi))
    me.loops.foreach_set('vertex_index', vi)
    me.polygons.add(len(lt))
    ls = np.concatenate([[0], np.cumsum(lt)[:-1]]).astype('i')
    me.polygons.foreach_set('loop_start', ls)
    me.polygons.foreach_set('loop_total', lt)
    for i in dung:
        me.materials.append(MAT[ten[i]])
    me.polygons.foreach_set('material_index', mi)
    me.polygons.foreach_set('use_smooth', np.ones(len(lt), bool))
    me.update(calc_edges=True)
    lay = me.uv_layers.new(name='UVMap')
    lay.data.foreach_set('uv', uv.astype('f4').ravel())
    if nh.any():
        me.uv_layers.new(name='Nong').data.foreach_set('uv', nh.ravel())
        me.uv_layers.active_index = 0
    a = me.color_attributes.new('AO', 'BYTE_COLOR', 'CORNER')
    a.data.foreach_set('color', np.ones(len(vi) * 4, 'f4'))
    a = me.color_attributes.new('Mon', 'BYTE_COLOR', 'CORNER')
    a.data.foreach_set('color', mon.ravel())
    if len(sh):
        ev = np.empty(len(me.edges) * 2, 'i')
        me.edges.foreach_get('vertices', ev)
        ev = np.sort(ev.reshape(-1, 2), 1).astype('i8')
        sh = np.sort(sh, 1).astype('i8')
        nv = len(co)
        fl = np.isin(ev[:, 0] * nv + ev[:, 1], sh[:, 0] * nv + sh[:, 1])
        at = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
        at.data.foreach_set('value', fl)
    bad = me.validate(clean_customdata=False)
    ob = bpy.data.objects.new(p.name, me)
    coll(p.coll).objects.link(ob)
    ob.location = p.pivot * M_PX
    ob['bone'] = p.bone or ''
    if p.extra:
        ob['co_cau'] = json.dumps(dict(p.extra, dinh=[len(o[0]) for o in out]) if 'nhieu' in p.extra else p.extra)     # toạ độ px
    # pháp tuyến có trọng số theo diện tích để mặt lớn giữ phẳng, dải vát bo sáng
    mo = ob.modifiers.new('w', 'WEIGHTED_NORMAL')
    mo.keep_sharp = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    ob.modifiers.clear()
    ob.data = m2
    bpy.data.meshes.remove(me)
    m2.name = p.name
    names = sorted({k for s in p.shells for k in (s.get('morph') or {})})
    for k in names:                                        # dạng thứ hai của cụm: các vỏ không đổi giữ nguyên chỗ
        ob.shape_key_add(name='Basis') if not ob.data.shape_keys else None
        q = np.concatenate([np.array([tuple(v) for v in (s.get('morph') or {}).get(k, s['v'])], 'f4') if s.get('morph') else o[0] for s, o in zip(p.shells, out)])
        if len(q) != len(ob.data.vertices):
            raise ValueError(f'{p.name}: số đỉnh dạng {k} lệch, vỏ có morph phải để bevel = 0')
        kb = ob.shape_key_add(name=k)
        kb.data.foreach_set('co', ((q - piv) * M_PX).astype('f4').ravel())
        kb.value = 0
    if bad:
        print('  ! lưới', p.name, 'phải sửa khi kiểm')
    return ob


def bake_all():
    tot = 0
    for p in PARTS.values():
        if not p.shells:
            continue
        t = time.time()
        ob = bake_part(p)
        k = sum(q.loop_total - 2 for q in ob.data.polygons)
        tot += k
        if 'v' in OPTS or time.time() - t > 6:
            print(f'  {p.name}: {len(p.shells)} vỏ, {k} tam giác, {time.time() - t:.1f}s', flush=True)
    if WARN:
        print('vát lại', len(WARN), WARN[:6])
    print('cụm', len([p for p in PARTS.values() if p.shells]), 'vỏ', sum(len(p.shells) for p in PARTS.values()), 'tam giác', tot, flush=True)
