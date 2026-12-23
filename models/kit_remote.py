"""중급 16번부터 쓰는 조종기. 앞면이 +z 이고 가운데 화면은 비워 둔다(게임이 그 자리에 로봇 시야를 그린다).

화면 자리: x -1.45~1.45, y -.875~.875. 스틱 축은 (±1.9, .42), 단추 자리는 게임의 remoteSlots 와 같다.
"""
C.update(rcShell='262d36', rcDark='0e1216', rcGrip='161b21', rcRing='46525f', rcMetal='6d7882')


def rc_body():
    k = Kit('rc_body')
    slab(k, 4.62, 2.36, .42, .42, 'rcShell', 0, 0, -.24, .07, n=8)
    slab(k, 4.3, 2.06, .06, .34, 'rcGrip', 0, 0, -.03, .02, n=8)
    # frame of the screen: four bars, so the middle stays open for the picture
    for s in (-1, 1):
        k.box(3.06, .075, .1, 'rcDark', 0, s * .912, .02, .015)
        k.box(.075, 1.9, .1, 'rcDark', s * 1.4875, 0, .02, .015)
    k.box(2.96, 1.8, .02, 'rcDark', 0, 0, .0, 0)
    for s in (-1, 1):
        # hand grips on both sides
        slab(k, .34, 1.7, .56, .16, 'rcGrip', s * 2.33, -.12, -.3, .05)
        for i in range(6):
            k.box(.02, .03, .3, 'rcDark', s * 2.5, -.62 + i * .13, -.25, 0)
        # stick wells
        k.lathe([(.37, 0), (.37, .035), (.33, .05), (.3, .02), (.12, -.02)], 'rcDark', s * 1.9, .42, 0, 28, rot=(90, 0, 0))
        k.ring(.345, .012, 'rcRing', s * 1.9, .42, .045, 30, 6, (90, 0, 0))
        for i in range(4):
            a = math.pi / 2 * i
            k.box(.04, .04, .012, 'rcRing', s * 1.9 + .42 * math.cos(a), .42 + .42 * math.sin(a), .004, 0, (0, 0, 45))
        # folding antennas
        k.box(.2, .16, .16, 'rcDark', s * 1.55, 1.2, -.22, .03)
        k.box(.09, .95, .06, 'rcDark', s * 1.78, 1.52, -.24, .02, (0, 0, -s * 34))
        # shoulder wheel
        k.cyl(.12, .3, 'rcMetal', s * 2.0, 1.17, -.24, 16, (0, 0, 90))
        for i in range(9):
            k.box(.012, .012, .012, 'rcRing', s * 1.0 - .16 + i * .04, -1.06, .004, 0)
    for i in range(5):
        k.box(.04, .018, .01, 'leafHi', -.1 + i * .05, -1.0, .006, 0)
    k.done()


def rc_stick():                        # pivot at the bottom of the well
    k = Kit('rc_stick')
    k.t = Matrix.Rotation(math.radians(90), 4, 'X')      # built upright, then turned to face +z
    k.lathe([(.0, .0), (.17, .0), (.15, .05), (.07, .09)], 'rcGrip', 0, 0, 0, 20)
    k.cyl(.05, .26, 'rcMetal', 0, .17, 0, 14)
    k.lathe([(.08, .28), (.17, .3), (.185, .34), (.17, .375), (.11, .36), (0, .35)], 'rcDark', 0, 0, 0, 24)
    k.ring(.15, .012, 'rcRing', 0, .372, 0, 24, 6)
    for i in range(12):
        a = 2 * math.pi * i / 12
        k.box(.02, .06, .02, 'rcGrip', .182 * math.cos(a), .335, .182 * math.sin(a), 0, (0, -math.degrees(a), 0))
    k.done()


def rc_key():
    k = Kit('rc_key')
    slab(k, .37, .245, .05, .06, 'rcDark', 0, 0, .0, .01)
    slab(k, .34, .215, .07, .05, 'main', 0, 0, .04, .016)
    k.done()


def rc_round():
    k = Kit('rc_round')
    k.t = Matrix.Rotation(math.radians(90), 4, 'X')
    k.lathe([(.17, 0), (.17, .025), (.145, .03)], 'rcDark', 0, 0, 0, 24)
    k.lathe([(.14, .0), (.14, .06), (.12, .085), (0, .09)], 'main', 0, 0, 0, 24)
    k.done()


MAKERS += [rc_body, rc_stick, rc_key, rc_round]
