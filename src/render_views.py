# -*- coding: utf-8 -*-
"""render_views.py —— 三件壳 + 板卡代理渲染（Blender 5.3 headless, Workbench）
用法: blender --background --python render_views.py
"""
import bpy, bmesh, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
STL = os.path.join(ROOT, "stl")
PREV = os.path.join(ROOT, "预览")
os.makedirs(PREV, exist_ok=True)

BOARD = [
    (2.5, 2.5, 91.5, 58.5, 8.8, 10.4),
    (76.4, 42.6, 93.9, 55.8, 10.4, 25.9), (76.4, 23.1, 93.9, 38.1, 10.4, 25.9),
    (72.7, 5.0, 93.7, 21.0, 10.4, 23.7),
    (13.05, 2.5, 22.01, 10.3, 10.4, 13.6), (30.7, 2.5, 45.7, 14.5, 10.4, 16.6),
    (56.9, 1.1, 62.8, 15.0, 10.4, 15.4), (2.2, 10.97, 11.88, 16.58, 10.4, 14.9),
    (2.5, 16.86, 14.2, 28.93, 7.2, 8.8),
    (5.16, 3.0, 7.71, 10.5, 10.4, 19.0), (24.4, 2.5, 29.4, 6.2, 10.4, 19.0),
    (13.6, 50.8, 64.5, 57.5, 10.4, 19.0),
    (5.5, 29.9, 90.7, 51.7, 3.8, 8.8), (48.5, 3.35, 64.5, 26.7, 2.8, 8.8),
]

bpy.ops.wm.read_homefile(use_empty=True)
sc = bpy.context.scene


def load(name, color):
    bpy.ops.wm.stl_import(filepath=os.path.join(STL, name + ".stl"))
    ob = bpy.context.selected_objects[0]
    ob.name = name
    ob.color = color
    return ob

bottom = load("opi3b_case_bottom", (0.75, 0.55, 0.30, 1))
half = load("opi3b_case_top_half", (0.35, 0.55, 0.85, 1))
full = load("opi3b_case_top_full", (0.40, 0.75, 0.50, 1))

bm = bmesh.new()
for x0, y0, x1, y1, z0, z1 in BOARD:
    vs = [bm.verts.new(v) for v in
          [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
           (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
    for f in [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in f])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("board")
bm.to_mesh(me); bm.free()
board = bpy.data.objects.new("board", me)
sc.collection.objects.link(board)
board.color = (0.25, 0.25, 0.28, 1)

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.studio_light = 'paint.sl'
sh.color_type = 'OBJECT'
sh.show_cavity = True; sh.cavity_type = 'WORLD'
sh.curvature_ridge_factor = 2.5; sh.curvature_valley_factor = 1.5
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.2, 0.2, 0.2)
sc.render.resolution_x = 1200; sc.render.resolution_y = 900
camd = bpy.data.cameras.new("cam"); camd.type = 'ORTHO'
cam = bpy.data.objects.new("cam", camd)
sc.collection.objects.link(cam); sc.camera = cam


def shoot(name, pos, target, scale):
    from mathutils import Vector
    cam.location = Vector(pos)
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    camd.ortho_scale = scale
    sc.render.filepath = os.path.join(PREV, name)
    bpy.ops.render.render(write_still=True)
    print("rendered", name)


c = (47, 30, 13)
# 半包装配
full.hide_render = True
shoot("01-半包装配-接口侧iso.png", (150, 130, 120), c, 135)
shoot("02-半包装配-音频侧-Y.png", (47, -195, 13), (47, 0, 13), 105)
# 全包装配
half.hide_render = True; full.hide_render = False
shoot("03-全包装配-接口侧iso.png", (150, 130, 150), (47, 30, 16), 145)
shoot("04-全包装配-开关侧-X.png", (-170, 30, 14), (0, 30, 14), 75)
# 爆炸图（三件）
half.hide_render = False
half.location.z += 35; full.location.z += 75
shoot("05-三件爆炸图.png", (155, 135, 190), (47, 30, 35), 165)
half.location.z -= 35; full.location.z -= 75
# 单件
board.hide_render = True; half.hide_render = True; full.hide_render = True
shoot("06-底壳-内部.png", (125, 115, 135), (47, 30, 4), 120)
bottom.hide_render = True; half.hide_render = False
shoot("07-半包顶盖-外面.png", (125, 115, 135), (47, 30, 16), 120)
half.hide_render = True; full.hide_render = False
shoot("08-全包顶盖-外面.png", (125, 115, 160), (47, 30, 20), 120)
print("RENDER DONE")
