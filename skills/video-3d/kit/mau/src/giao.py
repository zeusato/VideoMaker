# Giáo dài: cụm rời đứng cạnh thân; khi ráp có xương riêng và công tắc "nằm trong tay". Trục Y của xương Giao dọc cán, Z về phía cạnh trước.
C5 = '05 Giáo'
GX, GY = -196.0, -20.0
part('Giao', 'Giao', (GX, GY, 551), C5)                       # gốc cụm ở chỗ tay nắm, cũng là gốc xương Giao
gz = lambda z: V((GX, GY, z))
cyl(gz(38), gz(812), 5.6, 'L', 24)
for z_ in (300, 340, 560, 600, 790):
    lathe(gz(z_), Z, [(5.4, -5), (7.4, -4), (8.0, 0), (7.4, 4), (5.4, 5)], 'G', 24)
lathe(gz(0), Z, [(0.6, 0), (6, 14), (8.4, 30), (8.4, 38), (6.2, 42)], 'G', 8, bevel=0.5)
lathe(gz(812), Z, [(6, 0), (11, 5), (12, 18), (8, 30), (5, 40)], 'G', 8, bevel=0.6)
A_ = [gz(z) + V((0, -y, 0)) for z, y in ((836, 6), (858, 17), (900, 15), (946, 8), (985, 0.4))]
B_ = [gz(z) + V((0, y, 0)) for z, y in ((836, 6), (854, 11), (900, 11), (946, 6), (985, 0.4))]
R_ = [gz(z) + V((-x, 0, 0)) for z, x in ((836, 4), (858, 5), (900, 4.4), (946, 2.6), (985, 0.4))]
thoi(A_, R_, B_, mats=('W', 'W', 'W', 'W'))
for s_ in (1, -1):
    da([gz(836 + 7 * cos(2 * pi * i / 4)) + V((s_ * 6.4, 4.4 * sin(2 * pi * i / 4), 0)) for i in range(4)], gz(836) + V((s_ * 10, 0, 0)), V((s_, 0, 0)))
