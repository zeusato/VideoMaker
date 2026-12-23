"""Cấu hình chung của bộ công cụ: đọc thong-so.json, tìm rig, tham số dòng lệnh. Công cụ nào cũng lấy tên từ đây, không gõ tên riêng của mẫu.

    from cau_hinh import CFG, TEP, GOC, WORK, opt
    opt('khung', '1')          tham số khung=... sau dấu --
    rig_(bpy)                  bộ xương của mẫu
    co(rig), theo(rig), vat(rig)   mô tả cơ cấu, bảng tấm che theo khớp, vật cầm tay (xương vật, xương chỗ nắm, thuộc tính bật)"""
import json, os, sys
from pathlib import Path
SRC = Path(__file__).resolve().parent
GOC = SRC.parent
WORK, REVIEW = GOC / 'work', GOC / 'review'
CFG = json.loads((GOC / 'thong-so.json').read_text(encoding='utf8'))
TEP, M_PX, CAO, CV = CFG['tep'], CFG['met_moi_px'], CFG['cao_m'], CFG['khung_nhin']
CO_ = CAO / 49.0                                            # cỡ mẫu so với mẫu gốc 49 m; ngưỡng đo, đèn và máy quay nhân theo số này
BLENDER = os.environ.get('BLENDER', 'C:/Program Files/Blender Foundation/Blender 4.5/blender.exe')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [] if 'bpy' in sys.modules else sys.argv[1:]
NGON_TEN = ('Index', 'Middle', 'Ring', 'Little', 'Thumb')


def opt(k, d='', ds=None):
    return next((a.split('=', 1)[1] for a in (ARGS if ds is None else ds) if a.startswith(k + '=')), d)


def co_mot(ten, ds=None):
    """Có tham số trần (không dấu =) nào tên như vậy không."""
    return ten in (ARGS if ds is None else ds)


def rig_(bpy):
    return bpy.data.objects.get(TEP + '_Rig') or next(o for o in bpy.data.objects if o.type == 'ARMATURE')


def co(rig):
    return json.loads(rig['co_cau'])


def theo(rig):
    """{gốc tên tấm: (xương dẫn, tỉ lệ[, tỉ lệ trục Z, độ trượt])}."""
    ra = {}
    for n, d, *q in co(rig)['theo']:
        ra[n[:-2] if n[-2:] in ('.R', '.L') else n] = (d[:-2] if d[-2:] in ('.R', '.L') else d, *q)
    return ra


def vat(rig, ten=None):
    """(xương vật, xương chỗ nắm, thuộc tính) của vật cầm tay, None nếu mẫu không cầm gì."""
    c = co(rig).get('cam') or {}
    n = ten or next(iter(c), None)
    return (n, *c[n]) if n else None


def hanh_dong(bpy, chi=''):
    """Các hành động đánh số '00 Tên', theo thứ tự; chi='01,03' để lọc."""
    chi = [c for c in chi.split(',') if c]
    return [a for a in sorted(bpy.data.actions, key=lambda a: a.name) if a.name[:2].isdigit() and (not chi or a.name[:2] in chi)]
