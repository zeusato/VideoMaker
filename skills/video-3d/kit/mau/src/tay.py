# Tay phải rồi soi gương: đòn vai, giáp vai, cánh tay, cẳng tay, bàn tay mười lăm đốt.
C4 = '04 Tay'
UA, FA = (J['elbow'] - J['shoulder']), (J['wrist'] - J['elbow'])
ong = lambda a, b, bang: Body(a, frame(b - a, Y)[1], frame(b - a, Y)[0], (b - a).normalized(), [(t * (b - a).length, 0, 0, *([r] * 4 if not isinstance(r, tuple) else r), 2.5) for t, r in bang], n=48, step=4)
part('Clavicle.R', 'Clavicle.R', P3(214, 252, 766), C4)
cyl(P3(222, 256, 766), P3(196, 262, 765), 17, 'K', 32)
ball(J['shoulder'], 19, 'K')
part('Pauldron.R', 'Pauldron.R', P3(212, 226, 766), C4)
PV = dict(a=(216, 222, 766), b=(178, 218, 766), c=(152, 240, 766), d=(141, 290, 766), e=(216, 238, 730), f=(180, 236, 724), g=(155, 258, 726), h=(150, 296, 730), i=(214, 274, 722), j=(180, 292, 719),
          e_=(216, 238, 802), f_=(180, 236, 808), g_=(155, 258, 806), h_=(150, 296, 802), i_=(214, 274, 810), j_=(180, 292, 813))
PV = {k: P3(*p) for k, p in PV.items()}
# mỗi mảng một tấm riêng, ghép sát bằng manh: gộp cả chỏm vào một tấm thì lớp đáy sẽ cắt ngang và lòi ra mặt trước
manh(PV, [
    (V((-0.3, 0, 1)), ['a b f', 'a f e', 'b c f', 'c g f', 'b a f_', 'a e_ f_', 'c b f_', 'c f_ g_'], None),
    (V((-1, 0, 0.3)), ['c d h', 'c h g', 'd c h_', 'c g_ h_'], None),
    (V((-0.3, -1, 0)), ['f g h', 'f h j'], None), (V((-0.3, 1, 0)), ['g_ f_ h_', 'f_ j_ h_'], None),
    (V((0, -1, 0)), ['e f j i'], {'e f j i': 'X'}), (V((0, 1, 0)), ['f_ e_ i_ j_'], {'f_ e_ i_ j_': 'X'}),
], {}, khe=0.5, th=6, sty='I')
cyl(P3(214, 250, 766), P3(172, 256, 766), 12, 'K', 28)                                                      # trục đỡ giáp vai
horn([P3(172, 226, 766), P3(154, 208, 770), P3(142, 184, 780)], 8, 'G')
part('UpperArm.R', 'UpperArm.R', J['shoulder'], C4)
ut = ong(J['shoulder'], J['elbow'], [(0.10, 13), (0.25, 18), (0.6, 18), (0.84, 13)])
ut.mesh('M')
TN = [(754, 304), (784, 304), (782, 352), (769, 366), (757, 352)]
ut.plate('S', TN, 'om', off=2.5, th=5, sty='I')
ut.vay(0, 1, 0.14 * UA.length, 0.82 * UA.length, 12, 17, off=0.2, th=1.6, seed=11, tilt=1.4, up=True, skip=ut.cover(TN, view='S'))
for s_ in (1, -1):
    disc(J['elbow'] + eax * s_ * 12, eax * s_, 11, 4, bolts=6)
cyl(J['elbow'] - eax * 12, J['elbow'] + eax * 12, 9, 'K', 24)
part('Forearm.R', 'Forearm.R', J['elbow'], C4)
cyl(J['elbow'], J['elbow'] + FA * 0.24, 10.5, 'K', 28)
part('ForearmRoll.R', 'ForearmRoll.R', J['elbow'], C4)
ct = ong(J['elbow'], J['wrist'], [(0.15, 13), (0.3, 19), (0.6, 18), (0.88, 13), (0.94, 11)])
ct.mesh('M')
CG = [(752, 414), (780, 416), (776, 476), (761, 500), (747, 476)]
ct.plate('S', CG, 'om', off=2.5, th=6, sty='I', rise=3)
ct.scales(0, 1, 0.18 * FA.length, 0.9 * FA.length, 13, 18, off=0, th=1.8, seed=13, rise=0.7, tilt=0.8, skip=ct.cover(CG, view='S'))
ct.plate('F', [(151, 418), (164, 418), (161, 470), (153, 482)], 'om', off=2.5, th=4, sty='X')
ct.plate('B', [(1071, 418), (1084, 418), (1081, 470), (1072, 482)], 'om', off=2.5, th=4, sty='X')
part('Hand.R', 'Hand.R', Wr, C4)
cyl(Wr - HU * 3, Wr + HU * 5, 9, 'K', 24)
box(H(18, 0, 0), HU, HV, HW, 27, 31, 11, 'D', bevel=2.0)
box(H(17, 0, 6.6), HU, HV, HW, 21, 25, 4, 'I', bevel=1.0)
cyl(H(8, 12, -4), H(14, 16, -7), 5, 'K', 18)
for n_, (u_, v_, xoe_, dai_) in {**NGON_, 'Thumb': (0, 0, 0, CAI_['dai'])}.items():
    d_ = (CAI_['doc'] if n_ == 'Thumb' else Hd(1, xoe_, 0)).normalized()
    p_ = V(CAI_['goc']) if n_ == 'Thumb' else H(u_, v_, 0)
    mu_ = V(CAI_['mu']) if n_ == 'Thumb' else HW
    w_ = (mu_ - d_ * mu_.dot(d_)).normalized()
    for i_, l_ in enumerate(dai_):
        part(f'{n_}{i_ + 1}.R', f'{n_}{i_ + 1}.R', p_, C4)
        r_ = 3.5 - 0.35 * i_
        cyl(p_ - d_.cross(w_) * r_, p_ + d_.cross(w_) * r_, r_ * 0.86, 'K', 14)
        box(p_ + d_ * (l_ * 0.5 + 0.6), d_, d_.cross(w_), w_, l_ - 2.4, r_ * 1.8, r_ * 1.7, 'D', bevel=0.7)
        box(p_ + d_ * (l_ * 0.5 + 0.4) + w_ * r_ * 0.86, d_, d_.cross(w_), w_, l_ - 4.6, r_ * 1.5, 1.6, 'I' if i_ < 2 else 'X', bevel=0.4)
        p_ = p_ + d_ * l_
mirror_all([p for p in list(PARTS) if p.endswith('.R')])
