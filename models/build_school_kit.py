"""로봇 인 스쿨 — 학교 가구·학생 모델 묶음. Blender 안에서 실행한다.

1 Blender unit = 게임의 1칸(250 mm). 좌표는 게임 기준 (x, 높이 y, z)으로 적고, 여기서 Blender 축으로 바꾼다.
재질 이름은 '이름#색' 이고, SLOTS에 있는 이름은 게임이 방·학생마다 다른 색을 넣는다.
모델마다 models/<이름>.glb 로 내보내고, 그다음 `node models/pack.js` 가 index.html에 넣는다.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

OUT = globals().get('KIT_OUT') or os.path.dirname(os.path.abspath(__file__))
SCENE = 'SchoolKit'

if SCENE in bpy.data.scenes:
    old = bpy.data.scenes[SCENE]
    for o in list(old.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = old
else:
    scene = bpy.data.scenes.new(SCENE)
bpy.context.window.scene = scene

# ------------------------------------------------------------------ colours
C = dict(
    accent='2b8b92', main='c8c2b4', main2='b9b2a3', uniform='1f8e92', skin='c9885c', hair='382d3b',
    wood='b98b56', woodDark='8f6338', woodPale='cfa874', cream='e3d6bc', white='ece8dd', steel='8b949c',
    metal='6d7a85', dark='2e3740', rubber='3a434c', glass='7fb4cc', glassHi='a9d2e2', green='4f7a56',
    leaf='6b9148', leafHi='86ab58', soil='5d4a37', board='2f5b4a', red='b5533f', amber='d79a3c',
    blue='3f6b9b', rose='b55a78', violet='6b5ba3', teal='2b8b92', plaster='b3a894', plasterDeep='8d8270',
    trousers='2f4e6b', shoe='e9e4d8', sole='c9742c', eye='2a2230', blush='d98a72', lip='8c4a3c', bag='c95b45',
    bagDark='9a4234', orange='cf7a34')


def lin(v):
    v /= 255
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def material(name):
    key = f'{name}#{C[name]}'
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    h = C[name]
    rgba = [lin(int(h[i:i + 2], 16)) for i in (0, 2, 4)] + [1]
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = rgba
    b.inputs['Roughness'].default_value = .75
    m.diffuse_color = rgba
    return m


# ------------------------------------------------------------------ builder
class Kit:
    """Collects shapes for one model; done() joins them into a single object."""

    def __init__(self, name):
        self.name, self.parts = name, []
        self.t = Matrix.Identity(4)

    def _add(self, bm, color, smooth):
        # game (x, y up, z) -> Blender (x, -z, y)
        swap = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        bmesh.ops.transform(bm, matrix=swap @ self.t, verts=bm.verts)
        for f in bm.faces:
            f.smooth = smooth
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(material(color))
        o = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(o)
        self.parts.append(o)

    def box(self, w, h, d, color, x=0, y=0, z=0, bevel=.02, rot=None, seg=1, taper=None):
        """Box centred at (x, y, z). rot = (rx, ry, rz) in degrees."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            k = taper if taper and v.co.y > 0 else 1
            v.co = Vector((v.co.x * w * k, v.co.y * h, v.co.z * d * k))
        b = min(bevel, min(w, h, d) * .45)
        if b > .006:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.6, affect='EDGES')
        self._place(bm, x, y, z, rot)
        self._add(bm, color, seg > 1)

    def _place(self, bm, x, y, z, rot):
        m = Matrix.Translation((x, y, z))
        if rot:
            for axis, deg in zip('YXZ', (rot[1], rot[0], rot[2])):
                m = m @ Matrix.Rotation(math.radians(deg), 4, axis)
        bmesh.ops.transform(bm, matrix=m, verts=bm.verts)

    def lathe(self, profile, color, x=0, y=0, z=0, n=14, sx=1, sz=1, rot=None, smooth=True):
        """Profile [(radius, height)...] turned round the vertical axis."""
        bm = bmesh.new()
        rings = []
        for r, h in profile:
            if r < 1e-4:
                rings.append([bm.verts.new((0, h, 0))])
            else:
                rings.append([bm.verts.new((r * sx * math.cos(a), h, r * sz * math.sin(a)))
                              for a in (2 * math.pi * i / n for i in range(n))])
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                f = [a[i % len(a)], b[i % len(b)], b[j % len(b)], a[j % len(a)]]
                f = list(dict.fromkeys(f))
                if len(f) > 2:
                    bm.faces.new(f)
        closed = math.dist(profile[0], profile[-1]) < 1e-6      # ring(): nothing to cap
        for ring in () if closed else (rings[0], rings[-1]):
            if len(ring) > 1:
                bm.faces.new(ring)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self._place(bm, x, y, z, rot)
        self._add(bm, color, smooth)

    def cyl(self, r, h, color, x=0, y=0, z=0, n=12, rot=None, r2=None):
        r2 = r if r2 is None else r2
        self.lathe([(r, -h / 2), (r2, h / 2)], color, x, y, z, n, rot=rot)

    def ball(self, rx, ry, rz, color, x=0, y=0, z=0, u=14, v=10, rot=None, keep=None):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1)
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.radians(-90), 3, 'X'))
        if keep:
            gone = [w for w in bm.verts if not keep(w.co)]
            bmesh.ops.delete(bm, geom=gone, context='VERTS')
            for w in [w for w in bm.verts if w.is_boundary]:   # tuck the open edge into the head
                w.co *= .87
        for w in bm.verts:
            w.co = Vector((w.co.x * rx, w.co.y * ry, w.co.z * rz))
        self._place(bm, x, y, z, rot)
        self._add(bm, color, True)

    def ring(self, R, r, color, x=0, y=0, z=0, n=18, m=6, rot=None):
        self.lathe([(R + r * math.cos(a), r * math.sin(a)) for a in (2 * math.pi * i / m for i in range(m + 1))],
                   color, x, y, z, n, rot=rot)

    def quad(self, x0, z0, x1, z1, y, color):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in ((x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0))])
        self._add(bm, color, False)

    def done(self):
        ctx = bpy.context
        for o in ctx.selected_objects:
            o.select_set(False)
        # box()/lathe() cap faces read flat, round sides read smooth
        for o in self.parts:
            o.select_set(True)
        ctx.view_layer.objects.active = self.parts[0]
        with ctx.temp_override(active_object=self.parts[0], selected_editable_objects=self.parts, scene=scene):
            bpy.ops.object.join()
        o = self.parts[0]
        o.name = o.data.name = self.name
        for e in o.data.edges:
            e.use_edge_sharp = False
        o.data.set_sharp_from_angle(angle=math.radians(42))
        KITS.append(o)
        return o


KITS = []
BOOKS = ['red', 'blue', 'amber', 'green', 'rose', 'teal', 'violet', 'cream']


def books(k, x0, x1, y, z, seed, tall=.27, deep=.2):
    """A row of upright books from x0 to x1, with a gap and a leaning one."""
    x, i = x0, seed
    while x < x1 - .05:
        w = .045 + (i * 7 % 5) * .009
        h = tall * (.74 + (i * 5 % 7) * .043)
        if (i * 3 + seed) % 11 == 0:
            k.box(w, h, deep, BOOKS[i % 8], x + .07, y + h / 2 * .97, z, 0, (0, 0, 14))
            x += .16
        else:
            k.box(w, h, deep, BOOKS[(i * 3 + seed) % 8], x + w / 2, y + h / 2, z, 0)
            x += w + .006
        i += 1


def chair(k, x, z, yaw, color='accent'):
    """Seat faces -z before yaw."""
    save = k.t
    k.t = k.t @ Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
    k.box(.44, .045, .42, color, 0, .445, 0, .02)
    k.box(.42, .24, .035, color, 0, .75, .2, .015, (8, 0, 0))
    for s in (-1, 1):
        k.cyl(.017, .44, 'metal', s * .18, .22, -.16, 6)
        k.cyl(.017, .66, 'metal', s * .18, .33, .18, 6, (3, 0, 0))
        k.cyl(.013, .34, 'metal', s * .18, .16, .01, 5, (90, 0, 0))
    k.t = save


# ------------------------------------------------------------------ furniture
def make_desk():
    k = Kit('prop_desk')
    k.box(1.25, .05, .65, 'woodPale', 0, .735, 0, .02)
    k.box(1.27, .02, .67, 'woodDark', 0, .705, 0, 0)
    k.box(1.06, .11, .46, 'steel', 0, .635, .02, .012)
    k.box(.98, .07, .02, 'dark', 0, .64, .255, 0)
    for s in (-1, 1):
        for d in (-1, 1):
            k.cyl(.024, .68, 'metal', s * .54, .34, d * .25, 7)
        k.cyl(.02, .5, 'metal', s * .54, .06, 0, 6, (90, 0, 0))
    k.box(.34, .035, .25, 'accent', -.25, .78, .02, .008, (0, 9, 0))
    k.box(.3, .012, .22, 'white', -.23, .803, .015, 0, (0, 4, 0))
    k.box(.26, .055, .08, 'amber', .28, .787, -.12, .02, (0, -8, 0))
    k.cyl(.012, .22, 'red', .25, .772, .08, 6, (90, 62, 0))
    k.box(.1, .3, .28, 'bag', .66, .42, .02, .04)
    k.box(.03, .14, .18, 'bagDark', .715, .37, .02, .012)
    chair(k, 0, .52, 0)
    k.done()


def make_teacher_desk():
    k = Kit('prop_teacherdesk')
    k.box(1.7, .06, .8, 'woodPale', 0, .8, 0, .02)
    k.box(1.6, .5, .05, 'wood', 0, .5, .3, .01)
    for s in (-1, 1):
        k.box(.36, .74, .7, 'wood', s * .62, .39, 0, .02)
        for i in range(3):
            k.box(.3, .19, .02, 'woodPale', s * .62, .17 + i * .22, -.36, .006)
            k.box(.1, .02, .025, 'metal', s * .62, .2 + i * .22, -.375, 0)
    k.box(.62, .38, .035, 'dark', .1, 1.1, .1, .012)
    k.box(.56, .32, .01, 'glass', .1, 1.1, .08, 0)
    k.box(.07, .14, .05, 'metal', .1, .88, .12, 0)
    k.box(.26, .02, .18, 'metal', .1, .84, .11, 0)
    k.box(.46, .02, .15, 'cream', .1, .84, -.17, .006)
    k.box(.3, .1, .24, 'accent', -.55, .88, .05, .008)
    k.lathe([(.05, 0), (.06, .12)], 'red', .65, .83, .1, 10)
    chair(k, .1, -.62, 180)
    k.done()


def make_board():
    k = Kit('prop_board')
    k.box(8, 1.72, .1, 'cream', 0, .86, .06, .02)
    k.box(7.7, 1.2, .07, 'woodDark', 0, 1.12, -.01, .015)
    k.box(3.7, 1.06, .03, 'board', -1.89, 1.12, -.045, 0)
    k.box(3.7, 1.06, .03, 'board', 1.89, 1.12, -.045, 0)
    k.box(7.5, .04, .14, 'wood', 0, .5, -.09, .01)
    for i, c in enumerate(['white', 'amber', 'rose', 'white']):
        k.cyl(.014, .13, c, -1.2 + i * .23, .535, -.1, 6, (0, 20 * i, 90))
    k.box(.24, .07, .09, 'blue', .6, .555, -.1, .012)
    # chalk drawings: a sum, a house and a sun — no letters, the game world is mirrored
    for i in range(4):
        k.box(.62 - i * .1, .03, .01, 'white', -2.9 + i * .03, 1.42 - i * .17, -.063, 0)
    k.box(.5, .025, .01, 'amber', 1.3, .85, -.063, 0)
    for s in (-1, 1):
        k.box(.025, .32, .01, 'amber', 1.3 + s * .24, 1.0, -.063, 0)
        k.box(.36, .025, .01, 'amber', 1.3 + s * .13, 1.24, -.063, 0, (0, 0, -s * 38))
    k.ring(.11, .013, 'rose', 2.4, 1.38, -.063, 14, 4, (90, 0, 0))
    k.done()


def make_cubby():
    k = Kit('prop_cubby')
    k.box(3, .06, .44, 'woodPale', 0, .97, 0, .015)
    k.box(3, .08, .42, 'woodDark', 0, .04, 0, 0)
    k.box(2.96, .88, .03, 'wood', 0, .5, .2, 0)
    for i in range(7):
        k.box(.04, .88, .42, 'woodPale', -1.48 + i * .4933, .51, 0, 0)
    k.box(2.96, .035, .41, 'woodPale', 0, .52, 0, 0)
    for i in range(6):
        for j in range(2):
            x, y = -1.233 + i * .4933, .1 + j * .44
            n = (i * 2 + j * 3) % 5
            if n == 0:
                k.box(.32, .26, .3, 'bag', x, y + .14, .02, .05)
            elif n == 1:
                books(k, x - .19, x + .15, y, 0, i + j, .28)
            elif n == 2:
                k.box(.36, .22, .3, 'accent', x, y + .12, 0, .02)
                k.box(.12, .03, .01, 'white', x, y + .15, -.155, 0)
            elif n == 3:
                k.ball(.14, .14, .14, 'orange', x, y + .15, 0, 12, 8)
            else:
                k.box(.34, .1, .28, 'blue', x, y + .06, 0, .012)
                k.box(.3, .08, .26, 'amber', x, y + .16, 0, .012)
    k.lathe([(.09, 0), (.12, .16), (.1, .16), (.09, .13)], 'red', -1.15, 1.0, 0, 12)
    for a in range(5):
        k.ball(.05, .15, .03, 'leaf', -1.15 + .07 * math.cos(a * 1.26), 1.25, .07 * math.sin(a * 1.26), 6, 5,
               (18 * math.sin(a * 1.26), 0, -18 * math.cos(a * 1.26)))
    k.ball(.15, .15, .15, 'blue', 1.05, 1.24, 0, 14, 10)
    k.lathe([(.11, 0), (.02, .04), (.02, .1)], 'woodDark', 1.05, 1.0, 0, 10)
    k.done()


def make_shelf():
    k = Kit('prop_shelf')
    for s in (-1, 1):
        k.box(.05, 1.72, .42, 'wood', s * .71, .86, 0, .012)
    k.box(1.42, 1.66, .03, 'woodDark', 0, .86, .19, 0)
    k.box(1.5, .06, .46, 'woodPale', 0, 1.74, 0, .015)
    k.box(1.4, .1, .38, 'woodDark', 0, .05, 0, 0)
    for r in range(4):
        y = .13 + r * .4
        k.box(1.38, .035, .4, 'woodPale', 0, y, 0, 0)
        books(k, -.67, .28 + (r % 2) * .36, y + .02, -.04, r * 5 + 1, .3, .24)
    k.box(.3, .1, .22, 'blue', .47, .2, -.02, 0)
    k.box(.28, .08, .2, 'amber', .47, .29, -.02, 0)
    k.box(.3, .22, .24, 'cream', .47, 1.07, -.02, .015)
    k.box(.42, .2, .3, 'accent', -.35, 1.87, 0, .02)
    k.done()


def make_bench():
    k = Kit('prop_bench')
    for i in range(3):
        k.box(3, .045, .125, 'woodPale', 0, .43, -.12 + i * .14, .014)
    for i in range(2):
        k.box(3, .12, .035, 'woodPale', 0, .6 + i * .16, -.2 - i * .03, .012, (-10, 0, 0))
    for x in (-1.2, 0, 1.2):
        k.box(.06, .4, .06, 'metal', x, .2, .13, .01)
        k.box(.06, .8, .05, 'metal', x, .4, -.21, .01, (-6, 0, 0))
        k.box(.06, .05, .4, 'metal', x, .385, -.03, .01)
    for x in (-1.46, 1.46):
        k.box(.05, .05, .4, 'metal', x, .62, -.02, .015)
        k.box(.05, .22, .05, 'metal', x, .53, .15, .01)
    k.done()


def make_read_table():
    k = Kit('prop_readtable')
    k.box(2.55, .07, 1.4, 'woodPale', 0, .85, 0, .03)
    k.box(2.3, .08, 1.16, 'woodDark', 0, .78, 0, 0)
    for s in (-1, 1):
        for d in (-1, 1):
            k.box(.1, .76, .1, 'wood', s * 1.1, .38, d * .55, .015)
    for x, z, a in ((-.7, .28, 8), (.65, -.3, 186)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for side in (-1, 1):
            k.box(.24, .018, .32, 'white', x + side * .122 * c, .9, z - side * .122 * s, 0, (0, a, side * 6))
        k.box(.52, .012, .35, 'accent', x, .889, z, 0, (0, a, 0))
    for i, c in enumerate(['red', 'blue', 'amber']):
        k.box(.34, .055, .24, c, .05, .915 + i * .056, .05, .006, (0, 12 * i, 0))
    k.cyl(.015, .34, 'dark', 1.0, 1.05, .1, 6)
    k.lathe([(.11, 0), (.1, .02)], 'dark', 1.0, .885, .1, 12)
    k.lathe([(.14, 0), (.05, .13), (0, .13)], 'accent', 1.0, 1.18, .1, 12)
    for x in (-.62, .62):
        chair(k, x, .96, 0)
        chair(k, x, -.96, 180)
    k.done()


def make_dining_table():
    k = Kit('prop_diningtable')
    k.box(4, .07, 1.35, 'white', 0, .85, 0, .03)
    k.box(4.02, .025, 1.37, 'accent', 0, .835, 0, 0)
    for x in (-1.45, 1.45):
        k.box(.1, .76, .5, 'steel', x, .42, 0, .02)
        k.box(.12, .05, 1.9, 'steel', x, .05, 0, .015)
    k.box(2.9, .06, .08, 'steel', 0, .3, 0, 0)
    for i in range(4):
        x = -1.5 + i
        for d in (-1, 1):
            k.lathe([(.2, 0), (.21, .025), (.19, .05)], 'accent', x, .45, d * 1.06, 12)
            k.cyl(.03, .45, 'steel', x, .225, d * 1.06, 7)
            k.box(.05, .05, .7, 'steel', x, .1, d * .74, 0)
    for x, d in ((-1.5, 1), (-.5, 1), (.5, -1), (1.5, 1), (-1.5, -1)):
        z = d * .4
        k.box(.62, .025, .4, 'steel', x, .9, z, .01)
        k.box(.25, .03, .15, 'cream', x - .15, .915, z + d * .09, .012)
        k.lathe([(.09, 0), (.1, .03)], 'red', x + .16, .91, z + d * .09, 10)
        for i, c in enumerate(['leaf', 'amber', 'orange']):
            k.box(.13, .03, .1, c, x - .18 + i * .18, .915, z - d * .1, .01)
    k.done()


def make_work_table():
    k = Kit('prop_worktable')
    k.box(2.55, .08, 1.4, 'steel', 0, .85, 0, .02)
    k.box(2.3, .66, 1.1, 'accent', 0, .45, 0, .02)
    k.box(2.2, .1, 1.0, 'dark', 0, .06, 0, 0)
    for s in (-1, 1):
        for x in (-.75, 0, .75):
            k.box(.66, .5, .02, 'cream', x, .48, s * .56, .008)
            k.box(.2, .025, .03, 'metal', x, .64, s * .575, 0)
    k.box(.55, .02, .42, 'dark', -.85, .895, 0, .01)
    k.cyl(.018, .3, 'white', -.85, 1.04, -.24, 6)
    k.cyl(.016, .18, 'white', -.85, 1.18, -.16, 6, (90, 0, 0))
    for i, (r, c) in enumerate(((.07, 'blue'), (.055, 'rose'), (.08, 'amber'))):
        k.lathe([(r, 0), (r, .06), (r * .35, .17), (r * .35, .24), (r * .45, .25)], c, -.15 + i * .24, .89, .25 - i * .1, 10)
    k.box(.42, .17, .24, 'red', .85, .98, -.22, .02)
    k.box(.22, .035, .04, 'dark', .85, 1.1, -.22, .01)
    k.box(.3, .02, .4, 'white', .8, .9, .3, 0, (0, 14, 0))
    for x in (-.7, .7):
        for d in (-1, 1):
            k.lathe([(.17, 0), (.18, .04), (.16, .06)], 'wood', x, .5, d * 1.0, 12)
            for a in range(3):
                t = a * 2.094
                k.cyl(.016, .52, 'metal', x + .11 * math.cos(t), .25, d + .11 * math.sin(t) if d > 0 else d - .11 * math.sin(t), 5,
                      (0, 0, 0))
            k.ring(.12, .012, 'metal', x, .18, d * 1.0, 12, 4)
    k.done()


def make_counter():
    """Kitchen counter, 1.6 long along z."""
    k = Kit('prop_counter')
    k.box(.74, .74, 1.6, 'steel', 0, .45, 0, 0)
    k.box(.66, .1, 1.6, 'dark', 0, .05, 0, 0)
    k.box(.86, .06, 1.6, 'white', 0, .85, 0, .012)
    for s in (-1, 1):
        for z in (-.4, .4):
            k.box(.02, .56, .72, 'main', s * .375, .47, z, .008)
            k.box(.03, .025, .3, 'metal', s * .39, .69, z, 0)
    k.box(.62, .02, .66, 'dark', 0, .89, -.4, .008)
    k.lathe([(.23, 0), (.24, .26), (.25, .27)], 'steel', 0, .9, -.4, 16)
    k.lathe([(.25, 0), (.2, .05), (.03, .07), (.03, .11), (0, .11)], 'metal', 0, 1.17, -.4, 16)
    for s in (-1, 1):
        k.box(.08, .03, .05, 'dark', s * .27, 1.08, -.4, .01)
    k.box(.5, .1, .34, 'steel', 0, .93, .35, .015)
    k.box(.44, .03, .28, 'amber', 0, .985, .35, .01)
    k.done()


def make_hoop():
    """Basketball stand; the board faces +x."""
    k = Kit('prop_hoop')
    k.box(.24, .12, 1.56, 'accent', -.02, .06, 0, .03)
    k.box(.14, 1.9, .16, 'metal', -.1, 1.0, 0, .02)
    k.box(.2, .8, .24, 'accent', -.1, .5, 0, .04)
    for y in (1.72, 2.05):
        k.box(.22, .05, .05, 'metal', 0, y, 0, 0)
    k.box(.06, 1.0, 1.6, 'white', .1, 1.95, 0, .02)
    for y, w in ((1.72, .5), (2.05, .5)):
        k.box(.01, .035, w, 'red', .135, y, 0, 0)
    for z in (-.25, .25):
        k.box(.01, .36, .035, 'red', .135, 1.885, z, 0)
    k.ring(.2, .016, 'orange', .36, 1.68, 0, 18, 6)
    k.box(.08, .04, .12, 'orange', .15, 1.67, 0, 0)
    for i in range(10):
        a = 2 * math.pi * i / 10
        for t in (-1, 1):
            b = a + t * .3
            x0, z0, x1, z1 = .2 * math.cos(a), .2 * math.sin(a), .13 * math.cos(b), .13 * math.sin(b)
            k.box(.008, .29, .008, 'white', .36 + (x0 + x1) / 2, 1.535, (z0 + z1) / 2, 0,
                  (math.degrees(math.atan2(z0 - z1, .28)), 0, math.degrees(-math.atan2(x0 - x1, .28))))
    k.done()


# ------------------------------------------------------------------ one-cell obstacles (front = -z)
def make_locker():
    k = Kit('wall_locker')
    k.box(.94, .1, .88, 'dark', 0, .05, 0, 0)
    k.box(.92, 1.3, .86, 'main2', 0, .75, 0, .015)
    k.box(.96, .06, .92, 'cream', 0, 1.43, 0, .015)
    for s in (-1, 1):
        for y in (.44, 1.06):
            k.box(.42, .59, .03, 'main', s * .225, y, -.44, .012)
            for v in range(3):
                k.box(.2, .018, .01, 'dark', s * .225, y + .2 - v * .045, -.457, 0)
            k.box(.03, .1, .03, 'steel', s * .225 + .15, y - .04, -.465, .006)
            k.box(.13, .055, .01, 'white', s * .225 - .05, y - .06, -.457, 0)
    k.box(.36, .22, .3, 'amber', -.2, 1.57, .05, .02)
    k.box(.4, .05, .3, 'blue', .22, 1.485, 0, .01, (0, 12, 0))
    k.box(.36, .05, .27, 'rose', .22, 1.535, 0, .01, (0, -6, 0))
    k.done()


def make_bookcase():
    k = Kit('wall_bookcase')
    k.box(.94, .1, .84, 'woodDark', 0, .05, 0, 0)
    for s in (-1, 1):
        k.box(.05, 1.26, .84, 'wood', s * .445, .72, 0, .012)
    k.box(.84, 1.24, .04, 'woodDark', 0, .72, 0, 0)
    k.box(.96, .06, .9, 'woodPale', 0, 1.37, 0, .015)
    for r in range(3):
        k.box(.84, .035, .82, 'woodPale', 0, .12 + r * .41, 0, 0)
        for d in (-1, 1):
            books(k, -.41, .38 - (r + d) % 2 * .14, .14 + r * .41, d * .26, r * 4 + d + 2, .31, .24)
    k.done()


def make_planter():
    k = Kit('wall_planter')
    k.box(.94, .4, .92, 'wood', 0, .22, 0, .03)
    for y in (.13, .3):
        k.box(.955, .015, .935, 'woodDark', 0, y, 0, 0)
    k.box(.98, .06, .96, 'woodPale', 0, .43, 0, .02)
    k.box(.84, .03, .82, 'soil', 0, .455, 0, 0)
    for i, (x, z, r) in enumerate(((-.23, .2, .25), (.22, .22, .24), (.2, -.2, .26), (-.22, -.22, .23), (0, 0, .27))):
        k.ball(r, r * .85, r, ('leaf', 'green', 'leafHi')[i % 3], x, .62 + (i == 4) * .1, z, 9, 7)
    for i in range(9):
        a = i * 2.4
        r = .12 + .028 * i
        x, z = r * math.cos(a), r * math.sin(a)
        k.ball(.045, .035, .045, ('rose', 'amber', 'white')[i % 3], x, .9 - r * .4, z, 7, 5)
    k.done()


def make_gymbox():
    k = Kit('wall_gymbox')
    for i in range(4):
        w = .94 - i * .045
        k.box(w, .19, .88 - i * .045, 'woodPale' if i % 2 else 'wood', 0, .1 + i * .2, 0, .015)
        k.box(.2, .05, .01, 'dark', 0, .11 + i * .2, -(.88 - i * .045) / 2 - .004, 0)
    k.box(.8, .16, .74, 'main', 0, .88, 0, .06, seg=2)
    k.ball(.15, .15, .15, 'orange', -.18, 1.1, .1, 14, 10)
    k.ring(.15, .006, 'dark', -.18, 1.1, .1, 14, 4)
    k.ball(.13, .13, .13, 'white', .17, 1.08, -.1, 14, 10)
    k.done()


def make_cabinet():
    k = Kit('wall_cabinet')
    k.box(.9, .1, .84, 'dark', 0, .05, 0, 0)
    k.box(.94, 1.16, .88, 'steel', 0, .67, 0, .025)
    k.box(.96, .05, .9, 'metal', 0, 1.27, 0, .012)
    for s in (-1, 1):
        k.box(.42, .72, .025, 'white', s * .22, .5, -.447, .012)
        k.box(.025, .14, .03, 'dark', s * .05, .52, -.465, .006)
        for v in range(4):
            k.box(.26, .02, .012, 'metal', s * .23, .26 + v * .045, -.462, 0)
    k.box(.84, .26, .02, 'dark', 0, 1.06, -.445, .01)
    for i, c in enumerate(['leaf', 'amber', 'red']):
        k.cyl(.026, .02, c, .16 + i * .1, 1.1, -.46, 10, (90, 0, 0))
    k.box(.3, .15, .01, 'glass', -.22, 1.07, -.458, 0)
    k.cyl(.05, .28, 'metal', -.24, 1.43, .18, 10)
    k.ring(.055, .014, 'amber', -.24, 1.5, .18, 10, 4)
    k.done()


def make_display():
    k = Kit('wall_display')
    k.box(.94, .62, .9, 'wood', 0, .33, 0, .02)
    k.box(.96, .05, .92, 'woodDark', 0, .03, 0, 0)
    k.box(.96, .05, .92, 'woodPale', 0, .66, 0, .012)
    for s in (-1, 1):
        k.box(.42, .5, .02, 'woodPale', s * .22, .33, -.455, .01)
        for d in (-1, 1):
            k.box(.035, .76, .035, 'steel', s * .44, 1.05, d * .41, 0)
    k.box(.84, .68, .01, 'glass', 0, 1.03, .38, 0)
    k.box(.96, .05, .92, 'steel', 0, 1.44, 0, .012)
    k.lathe([(.09, 0), (.03, .05), (.03, .12), (.12, .2), (.13, .34), (.11, .34), (.1, .22), (0, .2)], 'amber', -.2, .7, -.05, 12)
    k.ball(.13, .13, .13, 'blue', .2, .9, .02, 12, 9)
    k.lathe([(.1, 0), (.02, .03), (.02, .08)], 'woodDark', .2, .69, .02, 10)
    k.done()


def make_rack():
    k = Kit('wall_rack')
    for s in (-1, 1):
        for d in (-1, 1):
            k.box(.05, 1.42, .05, 'metal', s * .44, .71, d * .4, .008)
    for r in range(3):
        y = .16 + r * .44
        k.box(.92, .04, .86, 'steel', 0, y, 0, .008)
        for s in (-1, 1):
            c = ('main', 'amber', 'teal', 'rose', 'blue', 'cream')[r * 2 + (s > 0)]
            k.box(.38, .25, .62, c, s * .215, y + .15, 0, .025)
            k.box(.4, .04, .64, 'white', s * .215, y + .285, 0, .01)
            k.box(.16, .08, .01, 'white', s * .215, y + .15, -.315, 0)
    k.box(.92, .04, .86, 'steel', 0, 1.42, 0, .008)
    k.done()


def make_shoerack():
    k = Kit('wall_shoerack')
    k.box(.94, 1.0, .88, 'wood', 0, .55, 0, .015)
    k.box(.98, .06, .94, 'woodPale', 0, 1.08, 0, .015)
    k.box(.9, .06, .84, 'dark', 0, .03, 0, 0)
    for i in range(3):
        for j in range(3):
            x, y = -.29 + i * .29, .22 + j * .3
            k.box(.25, .26, .02, 'woodDark', x, y, -.437, 0)
            if (i + j * 2) % 4 != 3:
                c = ('white', 'blue', 'red', 'amber')[(i * 2 + j) % 4]
                for s in (-1, 1):
                    k.box(.08, .07, .05, c, x + s * .052, y - .08, -.45, .02)
                    k.box(.084, .02, .054, 'white', x + s * .052, y - .115, -.45, 0)
    k.lathe([(.11, 0), (.14, .18), (.12, .18), (.1, .14)], 'main', -.24, 1.11, .05, 12)
    for a in range(7):
        t = a * .9
        k.ball(.045, .17, .02, ('leaf', 'leafHi')[a % 2], -.24 + .1 * math.cos(t), 1.4, .05 + .1 * math.sin(t), 6, 5,
               (28 * math.sin(t), 0, -28 * math.cos(t)))
    k.box(.34, .03, .26, 'blue', .22, 1.125, 0, .006, (0, 15, 0))
    k.done()


# ------------------------------------------------------------------ building pieces
def make_building():
    k = Kit('build_tile')              # 2 x 2 floor module, top at -.04
    k.quad(-1, -1, 1, 1, -.05, 'main2')
    for i in range(2):
        for j in range(2):
            x, z = -1 + i, -1 + j
            k.quad(x + .015, z + .015, x + .985, z + .985, -.04, 'main')
    k.done()
    k = Kit('build_plank')
    k.quad(-1, -1, 1, 1, -.05, 'main2')
    for r in range(4):
        z = -1 + r * .5
        cut = (-.2, .5, -.6, .15)[r]
        k.quad(-1, z + .008, cut - .008, z + .492, -.04, 'main')
        k.quad(cut + .008, z + .008, 1, z + .492, -.042, 'main')
    k.done()
    k = Kit('build_lowwall')           # 1 wide, cutaway height
    k.box(1, .5, .15, 'plaster', 0, .21, 0, 0)
    k.box(1, .1, .19, 'plasterDeep', 0, .01, 0, 0)
    k.box(1, .06, .19, 'accent', 0, .485, 0, 0)
    k.done()
    k = Kit('build_wall')              # 1 wide, back wall
    k.box(1, 1.9, .15, 'plaster', 0, .91, 0, 0)
    k.box(1, .1, .19, 'plasterDeep', 0, .01, 0, 0)
    k.box(1, .42, .165, 'accent', 0, .27, 0, 0)
    k.box(1, .04, .18, 'white', 0, .5, 0, 0)
    k.box(1, .06, .19, 'cream', 0, 1.88, 0, 0)
    k.done()
    k = Kit('build_window')            # 2 wide, same profile as build_wall
    k.box(2, .72, .15, 'plaster', 0, .32, 0, 0)
    k.box(2, .1, .19, 'plasterDeep', 0, .01, 0, 0)
    k.box(2, .42, .165, 'accent', 0, .27, 0, 0)
    k.box(2, .04, .18, 'white', 0, .5, 0, 0)
    k.box(2, .22, .15, 'plaster', 0, 1.76, 0, 0)
    k.box(2, .06, .19, 'cream', 0, 1.88, 0, 0)
    for s in (-1, 1):
        k.box(.2, 1.0, .15, 'plaster', s * .9, 1.17, 0, 0)
        k.box(.07, 1.0, .17, 'white', s * .78, 1.17, 0, .01)
    k.box(1.5, .97, .04, 'glass', 0, 1.17, 0, 0)
    for s in (-1, 1):
        k.box(.12, .8, .045, 'glassHi', s * .37 - .1, 1.17, 0, 0, (0, 0, -18))
    k.box(1.62, .07, .17, 'white', 0, 1.65, 0, .01)
    k.box(1.7, .06, .24, 'white', 0, .7, 0, .012)
    k.box(.05, .95, .09, 'white', 0, 1.17, 0, 0)
    k.done()
    k = Kit('build_doorpost')          # stands at each side of an inner doorway
    k.box(.16, 1.9, .24, 'woodPale', 0, .91, 0, .02)
    k.box(.2, .12, .28, 'woodDark', 0, .02, 0, .015)
    k.box(.2, .07, .28, 'accent', 0, 1.88, 0, .015)
    k.done()
    k = Kit('build_notice')            # wall board, hangs on build_wall (front = -z)
    k.box(1.7, .95, .05, 'woodDark', 0, 1.2, -.1, .015)
    k.box(1.6, .85, .02, 'cream', 0, 1.2, -.12, 0)
    for i, (x, y, w, h, c) in enumerate(((-.58, 1.36, .3, .36, 'amber'), (-.2, 1.3, .34, .46, 'white'), (.2, 1.42, .32, .26, 'teal'),
                                         (.58, 1.33, .3, .42, 'rose'), (-.58, .97, .32, .28, 'blue'), (.17, 1.04, .36, .32, 'white'),
                                         (.58, .98, .28, .22, 'leaf'), (-.2, .92, .3, .2, 'orange'))):
        k.box(w, h, .01, c, x, y, -.135, 0, (0, 0, (i * 5 % 7) - 3))
        k.ball(.016, .016, .016, 'red', x, y + h / 2 - .035, -.145, 6, 4)
    k.done()


# ------------------------------------------------------------------ students (face +z, about 1.2 tall)
def head(k):
    k.lathe([(.05, 0), (.048, .09)], 'skin', 0, .79, 0, 12)
    k.ball(.152, .155, .148, 'skin', 0, .99, .012, 22, 16)
    for s in (-1, 1):
        k.ball(.024, .038, .028, 'skin', s * .152, .98, 0, 8, 6)
        k.ball(.021, .03, .01, 'eye', s * .055, .985, .154, 10, 8)
        k.ball(.007, .009, .005, 'white', s * .055 + .007, .997, .163, 6, 4)
        k.box(.045, .009, .008, 'hair', s * .056, 1.032, .154, 0, (-10, s * 18, -s * 6))
        k.ball(.022, .014, .006, 'blush', s * .09, .945, .138, 8, 5, (0, s * 32, 0))
    k.ball(.011, .01, .012, 'skin', 0, .958, .162, 7, 5)
    k.box(.04, .008, .008, 'lip', 0, .921, .148, 0)
    for s in (-1, 1):
        k.box(.014, .008, .008, 'lip', s * .025, .925, .146, 0, (0, 0, s * 30))


def torso(k, hood):
    k.lathe([(.0, .43), (.118, .43), (.128, .46), (.128, .6), (.13, .7), (.118, .765), (.085, .805), (.05, .815)], 'uniform',
            0, 0, 0, 20, 1.05, .8)
    k.lathe([(.131, 0), (.131, .035)], 'main', 0, .428, 0, 20, 1.05, .81)
    k.box(.012, .3, .01, 'white', 0, .61, .104, 0)
    for s in (-1, 1):
        k.box(.07, .055, .016, 'main', s * .066, .53, .1, .008, (0, s * 16, 0))
        # straps
        k.box(.026, .27, .014, 'bagDark', s * .078, .665, .098, .005, (-6, s * 14, 0))
        k.box(.026, .02, .17, 'bagDark', s * .076, .8, .005, .006, (0, 0, -s * 22))
    k.box(.035, .028, .008, 'amber', .055, .69, .108, 0, (0, 14, 0))
    if hood:
        k.ring(.075, .028, 'uniform', 0, .81, -.012, 16, 7, (-10, 0, 0))
        for s in (-1, 1):
            k.cyl(.005, .09, 'white', s * .022, .745, .108, 5)
    else:
        for s in (-1, 1):
            k.box(.07, .016, .06, 'white', s * .038, .802, .055, .006, (28, s * 24, -s * 14))
    # backpack
    k.box(.235, .28, .12, 'bag', 0, .645, -.158, .045, seg=3)
    k.box(.215, .11, .128, 'bagDark', 0, .735, -.16, .04, seg=2)
    k.box(.165, .11, .05, 'bagDark', 0, .575, -.22, .02, seg=2)
    k.box(.05, .02, .012, 'amber', 0, .69, -.226, 0)
    k.ring(.022, .006, 'bagDark', 0, .8, -.155, 10, 4, (90, 0, 0))


def make_students():
    k = Kit('char_body_a')              # short hair, hoodie
    torso(k, True)
    head(k)
    k.ball(.168, .17, .165, 'hair', 0, 1.0, -.004, 22, 16,
           keep=lambda p: p.y > .42 or (p.z < .22 and p.y > -.5 + .1 * min(0, p.z)))
    for i, (x, r) in enumerate(((-.105, 26), (-.06, 14), (-.012, 4), (.04, -10), (.09, -24))):
        k.ball(.036, .056, .02, 'hair', x, 1.092 - abs(x) * .22, .138 - abs(x) * .32, 8, 6, (-26, x * 300, r))
    for x, z, a in ((-.03, -.02, 14), (.03, -.05, -16), (0, .04, 6)):
        k.ball(.03, .05, .03, 'hair', x, 1.17, z, 7, 5, (-20, 0, a))
    k.done()
    k = Kit('char_body_b')              # ponytail, collared jacket
    torso(k, False)
    head(k)
    k.ball(.17, .172, .168, 'hair', 0, 1.0, -.004, 22, 16,
           keep=lambda p: p.y > .46 or (p.z < .3 and p.y > -.62 - .2 * min(0, p.z)))
    k.ball(.098, .046, .03, 'hair', -.062, 1.09, .13, 10, 7, (-28, -18, 24))
    k.ball(.078, .042, .03, 'hair', .082, 1.092, .122, 10, 7, (-28, 26, -30))
    for s in (-1, 1):
        k.ball(.024, .085, .03, 'hair', s * .146, .955, .062, 8, 7, (0, 0, s * 4))
    k.ring(.032, .014, 'amber', 0, 1.09, -.175, 12, 6, (62, 0, 0))
    k.ball(.058, .13, .052, 'hair', 0, 1.0, -.235, 12, 10, (18, 0, 0))
    k.ball(.034, .075, .03, 'hair', 0, .895, -.262, 10, 8, (4, 0, 0))
    k.done()
    k = Kit('char_leg')                 # pivot = hip, hangs down
    k.lathe([(.05, .02), (.064, 0), (.062, -.12), (.056, -.3), (.058, -.345), (.046, -.345)], 'trousers', 0, 0, 0, 12)
    k.lathe([(.036, -.4), (.038, -.33)], 'white', 0, 0, 0, 10)
    k.ball(.055, .048, .088, 'shoe', 0, -.41, .026, 12, 8)
    k.lathe([(.05, -.459), (.054, -.45), (.054, -.436)], 'sole', 0, 0, .026, 14, 1, 1.6)
    for z in (.045, .07):
        k.box(.05, .008, .012, 'sole', 0, -.369 - (z - .045) * .4, z, 0, (24, 0, 0))
    k.done()
    k = Kit('char_arm')                 # pivot = shoulder
    k.ball(.05, .05, .048, 'uniform', 0, -.008, 0, 12, 8)
    k.lathe([(.047, -.005), (.045, -.12), (.043, -.225), (.034, -.225)], 'uniform', 0, 0, 0, 12)
    k.lathe([(.046, -.232), (.046, -.205)], 'main', 0, 0, 0, 12)
    k.lathe([(.025, -.27), (.028, -.22)], 'skin', 0, 0, 0, 10)
    k.ball(.03, .038, .028, 'skin', 0, -.287, .003, 10, 8)
    k.ball(.012, .02, .012, 'skin', 0, -.272, .03, 6, 5, (-24, 0, 0))
    k.done()


MAKERS = [make_desk, make_teacher_desk, make_board, make_cubby, make_shelf, make_bench, make_read_table,
          make_dining_table, make_work_table, make_counter, make_hoop, make_locker, make_bookcase, make_planter,
          make_gymbox, make_cabinet, make_display, make_rack, make_shoerack, make_building, make_students]
# 로봇·로봇팔, 장소와 학교 물건은 따로 적어 두었다.
for more in ('kit_robot.py', 'kit_places.py', 'kit_remote.py', 'kit_people.py'):
    path = os.path.join(OUT, more)
    if os.path.exists(path):
        exec(compile(open(path, encoding='utf-8').read(), path, 'exec'), globals())
for make in MAKERS:
    make()

# ------------------------------------------------------------------ export
total = 0
for o in KITS:
    for other in scene.objects:
        other.select_set(other is o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, o.name + '.glb'), export_format='GLB', use_selection=True, use_active_scene=True,
                              export_apply=True, export_yup=True, export_texcoords=False, export_animations=False)
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    total += tris
    print(f'{o.name}: {tris} tris, size {tuple(round(v, 2) for v in o.dimensions)}')
print('models', len(KITS), 'tris', total)

# Lay the kit out in rows so it can be looked at (positions are for viewing only; exports above sit at the origin).
x = y = row = 0
for o in KITS:
    if o.name.startswith(('char_body', 'char_leg', 'char_arm', 'bot_', 'arm_', 'rc_')):
        continue
    w, d = o.dimensions.x, o.dimensions.y
    if x + w > 17:
        x, y, row = 0, y - row - .8, 0
    o.location = (x + w / 2, y - d / 2, 0)
    x, row = x + w + .5, max(row, d)
for i, body in enumerate(('char_body_a', 'char_body_b')):
    at = Vector((i * 1.2, 4, 0))
    bpy.data.objects[body].location = at
    for limb, px, py in (('char_leg', .068, .46), ('char_arm', .163, .765)):
        for s in (-1, 1):
            src = bpy.data.objects[limb]
            o = src if i == 0 and s < 0 else bpy.data.objects.new(f'{limb}__view', src.data)
            if o is not src:
                scene.collection.objects.link(o)
            o.location = at + Vector((s * px, 0, py))
            if limb == 'char_arm':
                o.rotation_euler = (0, -s * math.radians(7), 0)

bpy.data.libraries.write(os.path.join(OUT, 'school_kit.blend'), {scene}, compress=True)
