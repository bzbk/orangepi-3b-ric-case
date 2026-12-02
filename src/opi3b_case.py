# -*- coding: utf-8 -*-
"""opi3b_case.py —— Ric「OrangePi 4 Pro Case」逆向 CAD 源码（OrangePi 3B V2.1 适配）

可编辑 CAD 源码：全部几何由 参数 + 特征（草图→拉伸→布尔→圆角/阵列）生成。
三件：bottom（底壳）/ top_half（半包盖=原版标准盖，总高 21.6）/
      top_full（全包盖=原版加高风扇盖，总高 29.6）。

**接口位置全部集中在「接口参数」区**，改数值即可移动窗口。当前值为 3B 校准值
（与 4Pro 原版相比：TF 卡槽位置 + 电源开关窗形式 + 三处让位/延窗）。

用法:  uv run --with cadquery python opi3b_case.py [bottom|half|full|all]
"""
import cadquery as cq
from cadquery import exporters
import math, os, json, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
STL, STEP = os.path.join(ROOT, "stl"), os.path.join(ROOT, "step")
os.makedirs(STL, exist_ok=True)
os.makedirs(STEP, exist_ok=True)

# ======================== 外形与主体 ========================
W, D = 94.0, 61.0              # 外形（原版实测 93.997 × 61.000）
R_OUT = 3.327                  # 外立角（逆向圆弧拟合 rms 0.074）
EDGE_R = 1.0                   # 底/顶面外缘圆角（逆向 bbox 收缩曲线拟合）
SPLIT = 10.45                  # 分模面 = PCB 顶面(10.4) + 0.05
CAV = (2.0, 2.0, 92.0, 59.0)   # 内腔 90 × 57
R_CAV = 1.0                    # 内腔圆角（逆向拟合 rms 0.026）
WALL = 2.0                     # 壁厚（内腔 90×57 于 94×61 外形）
FLOOR = 2.0                    # 底板厚（地板顶 z=2.0）
PCB_BOT, PCB_TOP = 8.8, 10.4   # 支撑柱顶 / PCB 顶面
PLATE_T = 2.0
TOP_HALF_Z = 21.6              # 半包总高（原版标准盖）
TOP_FULL_Z = 29.6              # 全包总高（原版加高风扇盖）

# ======================== 六角格栅（原版实测） ========================
HEX_FLAT = 3.0                 # 对边距
HEX_PITCH = 3.5                # 三角晶格最近邻
HEX_ROW = 3.5 * math.sqrt(3) / 2
HEX_DIA = HEX_FLAT * 2 / math.sqrt(3)
HEX_PHASE = (2.5, 1.75)        # 晶格相位（逆向拟合残差 0.04mm）
HEX_RIM = 0.55                 # 格栅距外缘
HEX_TOP_XMAX = {"half": 66.85, "full": 73.0}   # 顶格栅在接口侧的边界（实测）

# ======================== 螺丝 ========================
HOLES = [(9.98, 5.97), (67.98, 5.97), (9.98, 54.97), (67.98, 54.97)]
POCKET_D, POCKET_TOP = 6.0, 3.1    # 原版沉窝
BORE_D = 3.4                        # 原版过孔
PILOT_D = 2.1                       # 3B：φ2.7 板孔 → M2.5 自攻（原版 φ3.0/M3）
PAD_R = 2.5                         # 支撑柱半径（OD5.0）
BOSS_R = 3.0                        # 盖内柱半径（OD6.0）

# ======================== 接口参数（3B 校准；改这里 = 移动窗口） ========================
# +X 边三梳齿槽：(y0, y1, 顶板槽内端 x)
BAY = [(4.45, 21.20, 72.20),
       (24.20, 38.95, 76.45),
       (41.95, 56.45, 76.45)]
BAY_R = 2.0
BAY_WIN_TOP = {"half": TOP_HALF_Z + 1, "full": [24.45, 26.30, 26.30]}  # 半包通顶；全包闭顶高窗
GUSSET = [(21.20, 24.10), (39.00, 41.80)]   # 梳齿槽间三角斜撑
GUSSET_X = 73.0
# −Y 边三矮窗：(名称, x0, x1, z0, z1)
# 窗底 = 盖底平面（z0 取 SPLIT-0.5，切到分模面以下 → 接口窗直接开到底，无 0.05 薄边）
WIN_Y = [("TypeC", 12.94, 22.84, SPLIT - 0.5, 14.40),
         ("HDMI", 28.94, 45.34, SPLIT - 0.5, 17.20),
         ("Audio", 55.44, 63.34, 8.95, 15.90)]
WIN_R = 0.5
SWITCH = (10.50, 16.20, SPLIT - 0.5, 15.20)       # −X 电源开关窗（3B 拨动）
TF = (16.40, 29.35, 5.45, 10.50)            # −X TF 侧窗（3B 位置）
SLOT_Y = (6.14, 7.39, SPLIT - 0.5, 15.20)         # +Y 小槽（原版细节）

# ======================== 天线抱持夹（原版实测方管卡环） ========================
WITH_ANTENNA = True          # 是否做天线抱持夹（无天线架版设 False）
PADDLES = [(22.0, 34.5), (49.9, 63.3)]
PD_Y = (59.5, 68.39)
PD_Z = (12.6, 21.6)
PD_TUN_Y = (61.0, 66.8)
PD_TUN_Z = (14.2, 20.0)

# ======================== 全包盖风扇孔 ========================
FAN_HOLES = [(13.98, 23.98), (13.98, 47.98), (37.98, 23.98), (37.98, 47.98),
             (46.95, 23.98), (46.95, 47.98), (70.95, 23.98), (70.95, 47.98)]
FAN_HOLE_D = 3.2


# ======================== 几何工具 ========================
def rprism(x0, y0, x1, y1, z0, z1, r, seg=6):
    w, h = x1 - x0, y1 - y0
    r = max(0.0, min(r, w / 2 - 1e-3, h / 2 - 1e-3))
    if r > 1e-6:
        pts = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                           (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for i in range(seg + 1):
                a = math.radians(a0 + 90 * i / seg)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    else:
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return cq.Workplane("XY", origin=(0, 0, z0)).polyline(pts).close().extrude(z1 - z0)


def wall_win(kind, a0, a1, b0, b1, w0, w1, r):
    """墙面窗刀：kind='x-'(−X 墙) / 'y-'(−Y 墙) / 'y+'(+Y 墙)；a,b 为墙面内坐标"""
    if kind == "x-":
        pl = cq.Plane(origin=(w0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
        wp = cq.Workplane(pl).center((a0 + a1) / 2, (b0 + b1) / 2).rect(a1 - a0, b1 - b0).extrude(w1 - w0)
        eax = "|X"
    elif kind == "y-":
        pl = cq.Plane(origin=(0, w0, 0), xDir=(1, 0, 0), normal=(0, 1, 0))
        wp = cq.Workplane(pl).center((a0 + a1) / 2, -(b0 + b1) / 2).rect(a1 - a0, b1 - b0).extrude(w1 - w0)
        eax = "|Y"
    else:  # y+
        pl = cq.Plane(origin=(0, w1, 0), xDir=(1, 0, 0), normal=(0, -1, 0))
        wp = cq.Workplane(pl).center((a0 + a1) / 2, (b0 + b1) / 2).rect(a1 - a0, b1 - b0).extrude(w1 - w0)
        eax = "|Y"
    r = min(r, (a1 - a0) / 2 - 0.01, (b1 - b0) / 2 - 0.01)
    if r > 1e-6:
        wp = wp.edges(eax).fillet(r)
    return wp


def hex_points(x0, y0, x1, y1):
    px, py = HEX_PHASE
    pts = []
    k = -3
    while True:
        y = py + k * HEX_ROW
        if y > y1 + 2 * HEX_ROW:
            break
        if y >= y0 - 2 * HEX_ROW:
            off = 1.75 if (k % 2) else 0.0
            i0 = int(math.floor((x0 - 3.5 - px - off) / 3.5))
            i1 = int(math.ceil((x1 + 3.5 - px - off) / 3.5))
            for i in range(i0, i1 + 1):
                pts.append((px + 3.5 * i + off, y))
        k += 1
    return pts


def hex_cutter(x0, y0, x1, y1, z0, z1, skip=()):
    """六角阵列刀。OCC 复合体 rotate+intersect 会丢实体 → 逐实体裁剪（实测 400/400 存活）"""
    pts = [p for p in hex_points(x0, y0, x1, y1)
           if all((p[0] - sx) ** 2 + (p[1] - sy) ** 2 > sr * sr for sx, sy, sr in skip)]
    base = (cq.Workplane("XY", origin=(0, 0, z0)).polygon(6, HEX_DIA)
            .extrude(z1 - z0).rotate((0, 0, 0), (0, 0, 1), 30).val())
    clip = rprism(x0, y0, x1, y1, z0 - 1, z1 + 1, 2.78).val()
    shapes = []
    for (x, y) in pts:
        s = base.moved(cq.Location(cq.Vector(x, y, 0)))
        d_edge = min(x - x0, x1 - x, y - y0, y1 - y)
        if d_edge < HEX_DIA / 2 + 0.2:
            s = s.intersect(clip)
            if s is None or s.Volume() <= 1e-3:
                continue
        if s.Volume() > 1e-3:
            shapes.append(s)
    return cq.Workplane("XY").newObject(shapes)


def boss(cx, cy, z0, z1, rad, rib=True):
    out = cq.Workplane("XY", origin=(0, 0, z0)).center(cx, cy).circle(rad).extrude(z1 - z0)
    if rib:
        wx = WALL if cx < W / 2 else W - WALL
        wy = WALL if cy < D / 2 else D - WALL
        for axis, near in (("x", wx), ("y", wy)):
            if abs((cx if axis == "x" else cy) - near) > 5.5:
                continue
            if axis == "x":
                a, b = sorted([near + (-1.4 if cx > W / 2 else 1.4), cx])
                out = out.union(cq.Workplane("XY", origin=(0, 0, z0)).center((a + b) / 2, cy)
                                .rect(b - a, 1.1).extrude(z1 - z0))
            else:
                a, b = sorted([near + (-1.4 if cy > D / 2 else 1.4), cy])
                out = out.union(cq.Workplane("XY", origin=(0, 0, z0)).center(cx, (a + b) / 2)
                                .rect(1.1, b - a).extrude(z1 - z0))
        try:
            out = out.edges("|Z").fillet(0.9)
        except Exception:
            pass
    return out


def paddle(x0, x1, z0, z1):
    """方管卡环：椭圆截面圆管（实测外截面 7.39×9.0）+ 沿 X 的穿线方孔 5.8×5.8"""
    cy = (PD_Y[0] + PD_Y[1]) / 2
    cz = (z0 + z1) / 2
    ry = (PD_Y[1] - PD_Y[0]) / 2
    rz = (z1 - z0) / 2
    outer = (cq.Workplane("YZ", origin=(x0, 0, 0)).center(cy, cz)
             .ellipse(ry, rz).extrude(x1 - x0))
    # 穿线圆孔 φ5.8（沿 X 贯通；实测 z 14.2..20.0 / y 61..66.8）
    tun = (cq.Workplane("YZ", origin=(x0 - 1, 0, 0))
           .center((PD_TUN_Y[0] + PD_TUN_Y[1]) / 2, (PD_TUN_Z[0] + PD_TUN_Z[1]) / 2)
           .circle(2.9).extrude(x1 - x0 + 2))
    return outer.cut(tun)


# ======================== 底壳 ========================
def build_bottom():
    m = rprism(0, 0, W, D, 0, SPLIT, R_OUT).edges("<Z").fillet(EDGE_R)
    # 内腔：柱脚段用逆向提取的原版轮廓（含柱脚+贴墙圆角），其上为纯圆角矩形
    cav_pts = json.load(open(os.path.join(HERE, "cavity_bottom.json")))
    m = m.cut(cq.Workplane("XY", origin=(0, 0, FLOOR)).polyline(cav_pts).close()
              .extrude(PCB_BOT - FLOOR))
    m = m.cut(rprism(CAV[0], CAV[1], CAV[2], CAV[3], PCB_BOT, SPLIT + 1, R_CAV))
    # 六角底格栅
    skip = [(x, y, 8.5) for x, y in HOLES]
    m = m.cut(hex_cutter(HEX_RIM, HEX_RIM, W - HEX_RIM, D - HEX_RIM, -1, FLOOR + 0.2, skip))
    # 螺丝沉窝 + 过孔
    for (x, y) in HOLES:
        m = m.cut(cq.Workplane("XY", origin=(0, 0, -0.5)).center(x, y)
                  .circle(POCKET_D / 2).extrude(POCKET_TOP + 0.5))
        m = m.cut(cq.Workplane("XY", origin=(0, 0, POCKET_TOP - 0.1)).center(x, y)
                  .circle(BORE_D / 2).extrude(PCB_BOT - POCKET_TOP + 0.7))
    # TF 侧窗 + audio 下探
    m = m.cut(wall_win("x-", TF[0], TF[1], TF[2], TF[3], -1, 3.5, WIN_R))
    _, ax0, ax1, az0, az1 = WIN_Y[2]
    m = m.cut(wall_win("y-", ax0, ax1, az0, az1, -1, 3.5, WIN_R))
    return m


# ======================== 上盖（半包 / 全包） ========================
def build_top(kind, antenna=None):
    if antenna is None:
        antenna = WITH_ANTENNA
    ztop = TOP_HALF_Z if kind == "half" else TOP_FULL_Z
    p_und = ztop - PLATE_T
    m = rprism(0, 0, W, D, SPLIT, ztop, R_OUT).edges(">Z").fillet(EDGE_R)
    # 内腔（纯圆角矩形）+ 4 柱
    m = m.cut(rprism(CAV[0], CAV[1], CAV[2], CAV[3], SPLIT - 0.5, p_und, R_CAV))
    for (x, y) in HOLES:
        m = m.union(boss(x, y, SPLIT, p_und + 0.3, BOSS_R, rib=False))
    # 顶格栅
    skip = [(x, y, BOSS_R + 1.2) for x, y in HOLES]
    hx = hex_cutter(HEX_RIM, HEX_RIM, HEX_TOP_XMAX[kind], D - HEX_RIM, p_und - 0.2, ztop + 1, skip)
    if kind == "full":
        for (fx, fy) in FAN_HOLES:
            hx = hx.cut(cq.Workplane("XY", origin=(0, 0, p_und - 2)).center(fx, fy)
                        .circle(4.6).extrude(PLATE_T + 4))
    m = m.cut(hx)
    # 自攻底孔
    for (x, y) in HOLES:
        m = m.cut(cq.Workplane("XY", origin=(0, 0, SPLIT - 0.5)).center(x, y)
                  .circle(PILOT_D / 2).extrude(p_und - SPLIT + 0.2))
    # +X 梳齿槽
    for i, (y0, y1, x0) in enumerate(BAY):
        zc = BAY_WIN_TOP[kind] if kind == "half" else BAY_WIN_TOP["full"][i]
        m = m.cut(rprism(x0, y0, W + 2, y1, SPLIT - 1, zc + 1, BAY_R))
    # 三角斜撑（原版实测：XZ 三角形）
    for (y0, y1) in GUSSET:
        tri = (cq.Workplane("XZ", origin=(0, y1, 0))
               .polyline([(W, SPLIT), (W, p_und), (GUSSET_X, p_und)]).close()
               .extrude(y1 - y0))
        m = m.union(tri)
    # −Y 三窗
    for (name, x0, x1, z0, z1) in WIN_Y:
        m = m.cut(wall_win("y-", x0, x1, z0, z1, -1, 3.5, WIN_R))
    # −X 开关窗；+Y 小槽
    m = m.cut(wall_win("x-", SWITCH[0], SWITCH[1], SWITCH[2], SWITCH[3], -1, 3.5, WIN_R))
    m = m.cut(wall_win("y+", SLOT_Y[0], SLOT_Y[1], SLOT_Y[2], SLOT_Y[3], D - 3.5, D + 1, 0.3))
    # 天线抱持夹 ×2（两盖同高：z 12.6..21.6 —— 实测加高盖也如此）
    if antenna:
        for (x0, x1) in PADDLES:
            m = m.union(paddle(x0, x1, PD_Z[0], PD_Z[1]))
    # 全包：风扇孔
    if kind == "full":
        for (fx, fy) in FAN_HOLES:
            m = m.cut(cq.Workplane("XY", origin=(0, 0, p_und - 1)).center(fx, fy)
                      .circle(FAN_HOLE_D / 2).extrude(PLATE_T + 2))
    return m


def export(name, solid):
    stl = os.path.join(STL, name + ".stl")
    stp = os.path.join(STEP, name + ".step")
    exporters.export(solid, stl, tolerance=0.02, angularTolerance=0.1)
    exporters.export(solid, stp)
    v = solid.val().Volume() / 1000
    bb = solid.val().BoundingBox()
    print(f"{name:26s} {v:7.3f} cm3  bbox {bb.xmin:.2f},{bb.ymin:.2f},{bb.zmin:.2f} → "
          f"{bb.xmax:.2f},{bb.ymax:.2f},{bb.zmax:.2f}")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "bottom"):
        export("opi3b_case_bottom", build_bottom())
    if which in ("all", "half"):
        export("opi3b_case_top_half", build_top("half", antenna=True))
    if which in ("all", "full"):
        export("opi3b_case_top_full", build_top("full", antenna=True))
    if which in ("all", "noant"):
        export("opi3b_case_top_half_noant", build_top("half", antenna=False))
    if which in ("all", "noant"):
        export("opi3b_case_top_full_noant", build_top("full", antenna=False))
    print("DONE")
