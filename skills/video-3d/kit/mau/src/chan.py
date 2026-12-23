# Chân phải rồi soi gương: đùi, mũ gối (chạy theo nửa góc gối), cẳng, bàn và mũi chân.
C3 = '03 Chân'
part('Thigh.R', 'Thigh.R', J['hip'], C3)
d_ = TH.body([(486, 22, 20, 24, 26, 2.3), (520, 31, 25, 30, 32, 2.4), (580, 32, 26, 32, 33, 2.4), (650, 26, 23, 27, 27, 2.4), (688, 18, 18, 18, 20, 2.3)])
d_.mesh('M', off=-1.5)
# giáp vẽ bằng điểm ảnh trên từng hướng nhìn: F trước, S sườn ngoài, N sườn trong, B sau (nửa ảnh trái). ridge='om' cho sống bám mặt thân, vay bỏ lá nằm dưới giáp
DT = [(236, 506), (262, 510), (268, 560), (256, 662), (240, 676), (228, 660), (222, 556)]
DN = [(746, 520), (776, 524), (780, 600), (764, 652), (746, 640), (740, 580)]
DS = [(1178, 522), (1148, 528), (1146, 600), (1164, 634), (1180, 606)]
d_.plate('F', DT, 'om', off=2.5, th=6, sty='I', rise=3)
d_.plate('S', DN, 'om', off=2.5, th=5, sty='X')
d_.plate('B', DS, 'om', off=2.5, th=5, sty='I')
bo_ = [d_.cover(q, view=v) for v, q in (('F', DT), ('S', DN), ('B', DS))]
d_.vay(0, 1, ZE - 686, ZE - 494, 17, 26, off=-0.6, th=2.2, seed=7, tilt=1.8, rise=1.0, skip=lambda s, h: any(f(s, h) for f in bo_))
disc(J['knee'] + kax * 15, kax, 15, 5, bolts=6)
disc(J['knee'] - kax * 15, -kax, 15, 5, bolts=6)
cyl(J['knee'] - kax * 15, J['knee'] + kax * 15, 11, 'K', 28)
part('KneeCap.R', 'KneeCap.R', J['knee'], C3)
SH.mask(dict(a=(0, 30, 680), b=(14, 25, 690), c=(19, 20, 716), d=(12, 25, 742), e=(0, 31, 752), m=(0, 37, 712)), ['a b m', 'b c m', 'c d m', 'd e m'], th=6, sty='I')
part('Shin.R', 'Shin.R', J['knee'], C3)
s_ = SH.body([(724, 16, 15, 17, 20, 2.3), (748, 25, 21, 22, 30, 2.4), (790, 28, 23, 24, 34, 2.4), (850, 20, 18, 20, 24, 2.4), (888, 14, 14, 15, 17, 2.3)])
s_.mesh('M', off=-1.5)
CT = [(228, 750), (248, 750), (258, 790), (248, 872), (237, 884), (226, 872), (216, 790)]
CN = [(746, 752), (776, 756), (786, 800), (776, 846), (756, 856), (748, 800)]
s_.plate('F', CT, 'om', off=2.5, th=6, sty='I', rise=3)
s_.plate('S', CN, 'om', off=2.5, th=5, sty='X')
bo2_ = [s_.cover(q, view=v) for v, q in (('F', CT), ('S', CN))]
s_.vay(0, 1, ZE - 884, ZE - 730, 15, 24, off=-0.6, th=2.0, seed=9, tilt=1.6, rise=0.9, skip=lambda s, h: any(f(s, h) for f in bo2_))
o_, u_, v_, w_ = s_.fr(('F', 238, 800), off=10.5)          # hệ (gốc, phải, lên, ra ngoài) trên mặt giáp để đặt viên đá
da([o_ + u_ * 5.5 * sin(2 * pi * i / 6) + v_ * 20 * cos(2 * pi * i / 6) for i in range(6)], o_ + w_ * 7, w_)
piston(TH.w(0, -31, 640), SH.w(0, -31, 772), 3.6, lien=('PTGoi.R', 'Thigh.R', 'Shin.R'), dai=0.44, tang=2)
cyl(J['ankle'] + X * 13, J['ankle'] - X * 13, 10, 'K', 28)
part('Foot.R', 'Foot.R', J['ankle'], C3)
BC = lambda s, r: ((s - CS), ZE - r)                       # hồ sơ nghiêng: cột S, hàng
gx = J['ankle'].x
prism([BC(*p) for p in ((812, 957), (816, 940), (800, 914), (778, 896), (756, 900), (728, 926), (714, 940), (714, 957))], (V((gx, 0, 0)), Y, Z, X), -25, 25, 'D', bevel=2.0)
prism([BC(*p) for p in ((810, 960), (810, 955), (716, 955), (716, 960))], (V((gx, 0, 0)), Y, Z, X), -26, 26, 'P', bevel=0.8)
for x_, g in ((-26.5, -1), (26.5, 1)):
    chisel([V((gx + x_, s - CS, ZE - r)) for s, r in ((806, 950), (808, 936), (792, 908), (768, 900), (744, 920), (736, 950))], V((g, 0, 0)), sty='I', th=5, lift=2.5)
chisel([V((gx + x_, s - CS, ZE - r)) for x_, s, r in ((-14, 768, 897), (14, 768, 897), (18, 730, 922), (16, 718, 934), (-16, 718, 934), (-18, 730, 922))], V((0, -0.5, 1)), sty='X', th=5, lift=3)
part('Toe.R', 'Toe.R', J['toe'], C3)
prism([BC(*p) for p in ((711, 957), (711, 938), (692, 940), (668, 950), (664, 957))], (V((gx, 0, 0)), Y, Z, X), -24, 24, 'D', bevel=1.8)
prism([BC(*p) for p in ((710, 960), (710, 955), (668, 955), (668, 960))], (V((gx, 0, 0)), Y, Z, X), -24, 24, 'P', bevel=0.8)
for k in (-1, 1):
    chisel([V((gx + x_, s - CS, ZE - r)) for x_, s, r in ((k * 2, 709, 937), (k * 22, 709, 938), (k * 21, 688, 942), (k * 10, 668, 951), (k * 2, 670, 950))], V((0, -0.3, 1)), sty='I', th=4, lift=2)
mirror_all(['Thigh.R', 'KneeCap.R', 'Shin.R', 'Foot.R', 'Toe.R', 'PTGoiA.R', 'PTGoiB.R', 'PTGoiC.R'])
