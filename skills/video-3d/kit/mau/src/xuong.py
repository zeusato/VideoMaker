# Bộ xương và khai báo riêng của mẫu. Chỉ khai bên phải; hàm xg, ngon ở bang_xuong.py. Số đo góc theo độ.
_th, _sh, _ua = J['knee'] - J['hip'], J['ankle'] - J['knee'], J['elbow'] - J['shoulder']
xg('Root', None, (0, 0, 0), (0, 60, 0), toi=Z, nhom='Điều khiển')
xg('Hips', 'Root', J['waist'], J['spine1'], doi=True)
xg('Spine', 'Hips', J['spine1'], J['spine2'], gh=dict(x=(-14, 28), y=(-20, 20), z=(-14, 14)))
xg('Chest', 'Spine', J['spine2'], J['neck'], gh=dict(x=(-12, 24), y=(-24, 24), z=(-12, 12)))
xg('Neck', 'Chest', J['neck'], J['head'], gh=dict(x=(-14, 20), y=(-35, 35), z=(-12, 12)))
xg('Head', 'Neck', J['head'], P3(300, 100, 764), gh=dict(x=(-20, 22), y=(-40, 40), z=(-14, 14)))
xg('Thigh.R', 'Hips', J['hip'], J['knee'], toi=TH.dir(0, 1), gh=dict(x=(-30, 85), y=(-30, 30), z=(-14, 40)), nhom='Chân')
xg('Shin.R', 'Thigh.R', J['knee'], J['ankle'], truc=-kax, gh=dict(x=(0, 105)), nhom='Chân')
xg('KneeCap.R', 'Thigh.R', J['knee'], doc=_sh * 0.3, truc=-kax, nhom='Chân')
xg('Foot.R', 'Shin.R', J['ankle'], J['toe'], toi=Z, gh=dict(x=(-38, 30), y=(-16, 16), z=(-22, 22)), nhom='Chân')
xg('Toe.R', 'Foot.R', J['toe'], P3(234, 950, 664), toi=Z, gh=dict(x=(-15, 45)), nhom='Chân')
xg('Clavicle.R', 'Chest', P3(236, 252, 766), J['shoulder'], toi=Z, gh=dict(x=(-6, 22), z=(-14, 14)), nhom='Tay')
xg('VaiNgam.R', 'Clavicle.R', J['shoulder'], J['elbow'], nhom='Cơ cấu', phu=True)                    # chỉ hướng cánh tay, bỏ xoắn, để giáp vai chạy theo
xg('Pauldron.R', 'Clavicle.R', P3(212, 226, 766), doc=_ua * 0.5, nhom='Tay')
xg('UpperArm.R', 'Clavicle.R', J['shoulder'], J['elbow'], gh=dict(x=(-45, 150), y=(-80, 80), z=(-88, 20)), nhom='Tay')
xg('Forearm.R', 'UpperArm.R', J['elbow'], Wr, truc=-eax, gh=dict(x=(0, 120)), nhom='Tay')
xg('ForearmRoll.R', 'Forearm.R', J['elbow'], Wr, truc=-eax, gh=dict(y=(-85, 85)), nhom='Tay')
xg('Hand.R', 'ForearmRoll.R', Wr, H(32, 0, 0), toi=-HW, gh=dict(x=(-55, 60), y=(-6, 6), z=(-25, 25)), nhom='Tay')
for n_, (u_, v_, xoe_, dai_) in NGON_.items():
    ngon(n_, H(u_, v_, 0), Hd(1, xoe_, 0), HW, dai_, ((-18, 88), (0, 100), (0, 78)), dict(z=(-12, 12)))
ngon('Thumb', CAI_['goc'], CAI_['doc'], CAI_['mu'], CAI_['dai'], ((-35, 55), (0, 70), (0, 78)), dict(y=(-75, 75), z=(-62, 62)))
xg('CamGiao.R', 'Hand.R', H(*CAN), doc=HV * 26, toi=HU, nhom='Cơ cấu', phu=True)                      # chỗ nắm: trục Y dọc cán về phía ngón cái
xg('Giao', 'Root', (-196, -20, 551), doc=(0, 0, 90), nhom='Phụ kiện', doi=True)

SAN = ('Foot', 'Toe.')                                       # cụm lấy điểm thấp nhất làm mặt đất
CHAM_DAT = ('Giao',)                                         # vật rời hạ cho chạm đúng đất
THEO = {'KneeCap': ('Shin', 0.5), 'Pauldron': ('VaiNgam', 0.55)}
CAM = {'Giao': ('CamGiao.R', 'cam_giao', 'Giáo: 0 đứng riêng, 1 nằm trong tay phải')}
VAI = dict(khoi={'Thigh': {}, 'Shin': {}, 'KneeCap': {}, 'Foot': {}}, truoc_sau=[['TaTruoc', 'TaSau']], ru={'TaTruoc': 1, 'TaSau': -1})
