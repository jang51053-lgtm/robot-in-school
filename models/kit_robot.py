"""로봇과 로봇팔. build_school_kit.py가 불러서 실행한다(Kit, C 등을 그대로 쓴다).

부품마다 원점이 회전축이다. 게임이 이 부품들을 관절 묶음(labArms, labWheels …)에 매달아 움직인다.
로봇 앞은 +z, 위는 +y. shell·glow 는 '꾸미기' 색이 들어가는 자리다.
"""
C.update(shell='f5f9ff', navy='18273a', joint='6e8999', tire='18232f', glow='42f5ef', screen='09111c', lens='346991',
         armShell='f2a03d', armDark='2b3a4d')


def slab(k, w, h, d, r, color, x=0, y=0, z=0, bevel=.02, rot=None, n=5):
    """둥근 모서리 판. 앞뒤 면은 평평하고 테두리만 살짝 깎인다."""
    bm = bmesh.new()

    def ring(inset, depth):
        pts = []
        for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for i in range(n + 1):
                a = math.radians(start + 90 * i / n)
                pts.append(bm.verts.new((sx * (w / 2 - r) + (r - inset) * math.cos(a),
                                         sy * (h / 2 - r) + (r - inset) * math.sin(a), depth)))
        return pts
    b = min(bevel, d * .3, r * .5)
    rings = [ring(b, -d / 2), ring(0, -d / 2 + b), ring(0, d / 2 - b), ring(b, d / 2)]
    for p, q in zip(rings, rings[1:]):
        for i in range(len(p)):
            j = (i + 1) % len(p)
            bm.faces.new((p[i], p[j], q[j], q[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k._place(bm, x, y, z, rot)
    k._add(bm, color, True)


def axle(k, r, h, color, x=0, y=0, z=0, n=18):
    k.cyl(r, h, color, x, y, z, n, (0, 0, 90))


def bolts(k, count, R, size, color, x, axis='x', y=0, z=0):
    for i in range(count):
        a = 2 * math.pi * i / count
        if axis == 'x':
            k.cyl(size, .012, color, x, y + R * math.cos(a), z + R * math.sin(a), 6, (0, 0, 90))
        else:
            k.cyl(size, .012, color, y + R * math.cos(a), x, z + R * math.sin(a), 6)


# ------------------------------------------------------------------ the main robot
def bot_body():
    k = Kit('bot_body')
    slab(k, .65, .54, .51, .12, 'shell', 0, .62, 0)
    slab(k, .69, .13, .57, .054, 'navy', 0, .36, 0)
    slab(k, .43, .16, .38, .064, 'shell', 0, .20, 0)
    k.cyl(.14, .11, 'navy', 0, .94, 0, 22)
    k.cyl(.105, .05, 'joint', 0, 1.0, 0, 22)
    for s in (-1, 1):
        k.box(.052, .025, .022, 'glow', s * .25, .408, .273, 0)
        # collar and motor behind each arm
        axle(k, .128, .03, 'navy', s * .33, .83, .015)
        axle(k, .098, .04, 'joint', s * .345, .83, .015)
        # drive motor and wheel arch
        axle(k, .075, .07, 'joint', s * .222, .16, 0)
        axle(k, .05, .09, 'navy', s * .222, .16, 0, 12)
        # neck pistons
        k.cyl(.012, .1, 'joint', s * .115, .965, -.05, 8, (0, 0, s * 9))
        k.cyl(.019, .05, 'navy', s * .12, .93, -.05, 8, (0, 0, s * 9))
        # side service panel
        k.box(.012, .2, .2, 'navy', s * .322, .6, .03, .005)
        k.box(.014, .17, .17, 'shell', s * .324, .6, .03, .005)
        # bumper brackets
        k.box(.04, .04, .1, 'joint', s * .14, .235, .2, .008)
    # front: bumper, ultrasonic pair, floor colour sensors
    slab(k, .47, .06, .05, .028, 'tire', 0, .235, .255, .012)
    for s in (-1, 1):
        k.cyl(.034, .026, 'joint', s * .062, .36, .29, 14, (90, 0, 0))
        k.cyl(.024, .03, 'screen', s * .062, .36, .291, 14, (90, 0, 0))
        k.box(.05, .035, .05, 'navy', s * .1, .1, .17, .008)
        k.cyl(.013, .012, 'lens', s * .1, .08, .17, 8)
    # back: vents, power button, charging contacts
    slab(k, .4, .24, .02, .035, 'navy', 0, .66, -.258, .006)
    for i in range(4):
        k.box(.3, .018, .014, 'joint', 0, .73 - i * .042, -.268, 0, (24, 0, 0))
    k.cyl(.022, .014, 'glow', .14, .465, -.258, 12, (90, 0, 0))
    for s in (-1, 1):
        k.box(.05, .035, .03, 'joint', s * .06, .22, -.198, .006)
    k.done()


def bot_head():
    k = Kit('bot_head')
    slab(k, .84, .49, .57, .15, 'shell', 0, 0, 0)
    slab(k, .746, .395, .075, .131, 'navy', 0, -.008, .288)
    slab(k, .691, .355, .045, .112, 'screen', 0, -.008, .326, .01)
    slab(k, .21, .067, .04, .025, 'navy', 0, .181, .328, .008)
    for s in (-1, 1):
        k.cyl(.018, .015, 'joint', s * .066, .178, .351, 14, (90, 0, 0))
        k.cyl(.011, .017, 'screen', s * .066, .178, .354, 10, (90, 0, 0))
        # microphones at the sides
        axle(k, .085, .03, 'navy', s * .425, -.01, -.02)
        axle(k, .06, .036, 'joint', s * .43, -.01, -.02)
        axle(k, .03, .042, 'glow', s * .431, -.01, -.02, 12)
    k.box(.5, .02, .012, 'navy', 0, .1, -.284, 0)
    k.box(.5, .02, .012, 'navy', 0, .05, -.284, 0)
    k.cyl(.092, .022, 'navy', 0, .252, -.03, 20)         # seat of the distance scanner
    k.done()


def bot_lidar():                       # turns on the head, origin = its axis
    k = Kit('bot_lidar')
    k.lathe([(.078, 0), (.08, .012), (.08, .05), (.068, .062), (0, .064)], 'navy', 0, 0, 0, 20)
    k.box(.075, .024, .02, 'lens', 0, .03, .073, .006)
    k.box(.02, .012, .024, 'glow', 0, .03, .075, 0)
    k.box(.05, .008, .012, 'joint', 0, .065, .03, 0)
    k.done()


def bot_wheel():                       # axis = x, hub faces +x
    k = Kit('bot_wheel')
    k.lathe([(.108, -.066), (.146, -.066), (.153, -.05), (.153, .05), (.146, .066), (.108, .066)], 'tire', 0, 0, 0, 24, rot=(0, 0, -90))
    for i in range(14):
        a = 2 * math.pi * i / 14
        for s in (-1, 1):
            k.box(.062, .016, .02, 'tire', s * .032, .153 * math.cos(a + s * .08), .153 * math.sin(a + s * .08), 0,
                  (math.degrees(a + s * .08), 0, 0))
    axle(k, .112, .1, 'navy', 0, 0, 0, 22)
    k.ring(.104, .009, 'joint', .058, 0, 0, 22, 5, (0, 0, -90))
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.box(.022, .075, .026, 'joint', .056, .062 * math.cos(a), .062 * math.sin(a), .006, (math.degrees(a), 0, 0))
    axle(k, .036, .05, 'joint', .06, 0, 0, 14)
    bolts(k, 5, .024, .006, 'navy', .086)
    k.box(.012, .03, .022, 'glow', .066, .09, 0, 0)
    k.done()


def bot_caster():                      # small free wheel, origin = top of its swivel
    k = Kit('bot_caster')
    k.cyl(.035, .02, 'joint', 0, -.008, 0, 12)
    for s in (-1, 1):
        k.box(.01, .07, .035, 'joint', s * .026, -.05, -.02, 0, (-20, 0, 0))
    axle(k, .046, .036, 'tire', 0, -.082, -.032, 14)
    axle(k, .018, .06, 'joint', 0, -.082, -.032, 8)
    k.done()


def bot_shoulder():                    # outside = +x
    k = Kit('bot_shoulder')
    axle(k, .111, .145, 'navy')
    k.ring(.104, .012, 'joint', -.05, 0, 0, 20, 5, (0, 0, -90))
    axle(k, .08, .03, 'joint', .076)
    bolts(k, 6, .06, .008, 'navy', .092)
    axle(k, .034, .034, 'glow', .08, 0, 0, 14)
    k.done()


def bot_upper():                       # hangs from the shoulder, elbow at y = -.41
    k = Kit('bot_upper')
    slab(k, .145, .3, .142, .046, 'shell', 0, -.2, 0)
    k.box(.08, .16, .012, 'navy', 0, -.2, .071, .004)
    k.box(.05, .012, .008, 'glow', 0, -.15, .077, 0)
    for s in (-1, 1):
        slab(k, .1, .17, .016, .045, 'joint', s * .086, -.375, 0, .004, (0, 90, 0), 4)
    k.cyl(.014, .2, 'tire', 0, -.23, -.085, 8)            # cable
    for y in (-.13, -.33):
        k.box(.05, .02, .034, 'navy', 0, y, -.078, .005)
    k.done()


def bot_fore():                        # hangs from the elbow, wrist at y = -.38
    k = Kit('bot_fore')
    axle(k, .091, .15, 'navy')
    for s in (-1, 1):
        axle(k, .058, .014, 'joint', s * .099)
        bolts(k, 5, .04, .006, 'navy', s * .107)
        k.box(.008, .03, .03, 'glow', s * .108, 0, 0, 0)
        # wrist rods slide out of their sleeves
        k.cyl(.017, .13, 'navy', s * .042, -.15, .078, 8)
        k.cyl(.009, .17, 'joint', s * .042, -.27, .078, 8)
    slab(k, .13, .25, .138, .045, 'shell', 0, -.185, 0)
    k.box(.07, .11, .012, 'navy', 0, -.19, -.069, .004)
    k.box(.1, .05, .1, 'joint', 0, -.325, 0, .012)
    k.done()


def bot_wrist():                       # the gripper points to +z
    k = Kit('bot_wrist')
    axle(k, .072, .135, 'joint')
    axle(k, .04, .15, 'navy', 0, 0, 0, 12)
    slab(k, .18, .103, .133, .032, 'navy', 0, 0, .080)
    k.box(.27, .026, .02, 'joint', 0, -.018, .135, .005)   # rail the fingers slide on
    k.box(.27, .012, .02, 'joint', 0, .018, .135, .003)
    k.box(.06, .012, .04, 'glow', 0, .052, .05, 0)
    k.done()


def bot_jaw():                         # right-hand finger; the game mirrors it for the other side
    k = Kit('bot_jaw')
    k.box(.05, .075, .045, 'joint', 0, 0, .02, .01)
    k.box(.032, .044, .11, 'joint', .012, 0, .08, .01, (0, -8, 0))
    k.box(.03, .066, .07, 'navy', -.004, -.002, .135, .01)
    for i in range(4):
        k.box(.01, .06, .009, 'tire', -.021, -.002, .11 + i * .016, 0)
    k.done()


def bot_gear():                        # turns while the fingers slide, axis = y
    k = Kit('bot_gear')
    k.cyl(.03, .016, 'joint', 0, 0, 0, 14)
    for i in range(9):
        a = 2 * math.pi * i / 9
        k.box(.013, .014, .014, 'joint', .033 * math.cos(a), 0, .033 * math.sin(a), 0, (0, -math.degrees(a), 0))
    k.cyl(.01, .024, 'navy', 0, 0, 0, 8)
    k.done()


# ------------------------------------------------------------------ robot arm: turntable + 3 joints + gripper
def arm_base():
    k = Kit('arm_base')
    k.box(.86, .06, .86, 'armDark', 0, .01, 0, .02)
    k.lathe([(.36, .03), (.36, .09), (.27, .15), (.25, .34), (.28, .36), (.28, .4), (0, .4)], 'steel', 0, 0, 0, 24)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.cyl(.035, .03, 'joint', sx * .36, .05, sz * .36, 8)
    k.box(.2, .14, .06, 'armDark', 0, .23, -.255, .015)
    k.cyl(.02, .02, 'red', -.05, .24, -.29, 10, (90, 0, 0))
    k.cyl(.02, .02, 'glow', .05, .24, -.29, 10, (90, 0, 0))
    k.done()


def arm_turret():                      # origin on the turntable axis at floor level, shoulder joint at y = .66
    k = Kit('arm_turret')
    k.cyl(.26, .07, 'armDark', 0, .435, 0, 24)
    k.box(.36, .12, .34, 'armShell', 0, .52, 0, .04, seg=2)
    for s in (-1, 1):
        slab(k, .26, .3, .06, .12, 'armShell', s * .165, .63, 0, .012, (0, 90, 0))
        axle(k, .085, .05, 'armDark', s * .205, .66, 0)
        axle(k, .045, .03, 'joint', s * .232, .66, 0, 12)
    k.cyl(.05, .22, 'armDark', 0, .6, -.2, 12, (90, 0, 0))
    k.done()


def arm_upper():                       # grows upward from the shoulder, elbow at y = .62
    k = Kit('arm_upper')
    axle(k, .11, .25, 'armDark')
    slab(k, .2, .62, .17, .085, 'armShell', 0, .31, 0)
    k.box(.1, .3, .02, 'armDark', 0, .31, .086, .006)
    axle(k, .1, .3, 'armDark', 0, .62, 0)
    for s in (-1, 1):
        axle(k, .06, .03, 'joint', s * .155, .62, 0, 14)
        k.cyl(.013, .4, 'tire', s * .05, .32, -.1, 7)
    k.done()


def arm_fore():                        # elbow at the origin, wrist at y = .5
    k = Kit('arm_fore')
    slab(k, .16, .17, .19, .06, 'armDark', 0, .02, 0)
    k.lathe([(.085, .08), (.075, .2), (.055, .42), (.055, .46)], 'armShell', 0, 0, 0, 16)
    k.ring(.08, .012, 'armDark', 0, .14, 0, 16, 5)
    for s in (-1, 1):
        slab(k, .1, .13, .025, .045, 'armDark', s * .055, .48, 0, .006, (0, 90, 0), 4)
    k.done()


def arm_hand():                        # wrist at the origin, fingers slide along x at y = .2
    k = Kit('arm_hand')
    axle(k, .045, .15, 'joint', 0, 0, 0, 14)
    k.cyl(.045, .1, 'armShell', 0, .07, 0, 14)
    k.box(.28, .07, .11, 'armDark', 0, .15, 0, .015)
    k.box(.3, .016, .03, 'joint', 0, .19, .025, 0)
    k.box(.3, .016, .03, 'joint', 0, .19, -.025, 0)
    k.box(.05, .02, .014, 'glow', 0, .15, .058, 0)
    k.done()


def arm_finger():                      # right finger
    k = Kit('arm_finger')
    k.box(.05, .05, .09, 'joint', 0, .01, 0, .008)
    k.box(.028, .17, .06, 'joint', .012, .1, 0, .008)
    for i in range(4):
        k.box(.012, .012, .056, 'tire', -.006, .06 + i * .035, 0, 0)
    k.done()


MAKERS += [bot_body, bot_head, bot_lidar, bot_wheel, bot_caster, bot_shoulder, bot_upper, bot_fore, bot_wrist, bot_jaw,
           bot_gear, arm_base, arm_turret, arm_upper, arm_fore, arm_hand, arm_finger]
