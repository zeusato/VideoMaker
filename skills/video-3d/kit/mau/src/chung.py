# Mốc khớp dùng chung cho mọi phần, đo trên ảnh ba góc: P3(cột chính diện, hàng, cột mặt nghiêng). Chỉ đo bên phải nhân vật (cột < 300), bên trái soi gương.
J = dict(
    hip=P3(248, 500, 760), knee=P3(240, 712, 752), ankle=P3(236, 900, 772), toe=P3(234, 938, 712),
    shoulder=P3(182, 262, 765), elbow=P3(160, 392, 770), wrist=P3(150, 512, 752),
    waist=P3(300, 478, 760), spine1=P3(300, 440, 762), spine2=P3(300, 372, 764), neck=P3(300, 224, 768), head=P3(300, 192, 764),
)
TH = Limb((248, 500, 760), (240, 712, 752), 6)              # đùi: trục hai khớp, mặt trước xoay ra ngoài 6 độ
SH = Limb((240, 712, 752), (236, 900, 772), 6)              # cẳng chân


def than_giua(rows, n=64, step=5.0):
    """Khối giữa đối xứng: rows = [(hàng, nửa rộng, cột S mặt trước, cột S mặt sau, độ vuông)]."""
    t = [(ZE - r[0], 0.0, (r[2] + r[3]) / 2 - CS, r[1], r[1], (r[3] - r[2]) / 2, (r[3] - r[2]) / 2, r[4]) for r in rows]
    return Body((0, 0, 0), X, Y, Z, t, n=n, step=step)


# trục bản lề gối và khuỷu: vuông góc với cả hai đoạn, hướng ra ngoài
kax = (J['ankle'] - J['knee']).cross(SH.dir(0, 1)).normalized()
kax = kax if kax.x < 0 else -kax
eax = (J['wrist'] - J['elbow']).cross(J['elbow'] - J['shoulder']).normalized()
# bàn tay: u dọc ngón, v về phía ngón cái (ra trước), w phía mu (ra ngoài)
Wr = J['wrist']
HU = V((-3, -4, -45)).normalized()
HW = (V((-1, 0, 0)) - HU * V((-1, 0, 0)).dot(HU)).normalized()
HV = HU.cross(HW)
HV = HV if HV.y < 0 else -HV
H = lambda u, v, w: Wr + HU * u + HV * v + HW * w
Hd = lambda u, v, w: HU * u + HV * v + HW * w
NGON_ = {'Index': (31, 11, 0.05, (15, 12, 10)), 'Middle': (33, 3.6, 0.0, (17, 13, 10)), 'Ring': (32, -3.8, -0.03, (16, 12, 10)), 'Little': (30, -11, -0.07, (13, 10, 9))}     # u gốc, v gốc, độ xoè, ba đốt
CAI_ = dict(goc=H(12, 14, -6), doc=Hd(0.72, 0.62, -0.30), mu=Hd(-0.25, 0.75, 0.6), dai=(14, 12, 10))
CAN = (27.0, 0.0, -13.0)                                     # tâm cán giáo trong lòng bàn tay (u, v, w)
