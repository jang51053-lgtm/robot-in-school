"""장소(충전소·접수대·반납기 …)와 학교 물건. build_school_kit.py가 kit_robot.py 다음에 불러서 실행한다.

place_* 는 로봇이 멈추는 곳이 원점이고 시설은 +z 쪽에 선다(로봇은 -z 쪽에서 다가온다).
prop_*·wall_* 는 앞이 -z 이다. wall_* 중 벽에 거는 것은 z=0 이 벽면이고 -z 로 튀어나온다.
"""
C.update(brick='b8694a', brickDark='9a5439', grass='7fa865', path='cfc6b4', trunk='7a5638', yellow='e8b93a',
         navyCloth='2b3f63', ivory='f1ead9', paper='fbf8f0', screenOn='2f7fa0', sky='9fd0e4', pink='e39aa0')


def place_pad():                       # flat plate under a docked robot
    k = Kit('place_pad')
    k.box(1.02, .03, 1.02, 'armDark', 0, -.027, 0, .012)
    k.box(.92, .03, .92, 'main', 0, -.022, 0, .01)
    for s in (-1, 1):
        k.box(.2, .012, .9, 'armDark', s * .31, -.007, 0, 0)       # wheel tracks
        for i in range(7):
            k.box(.18, .008, .03, 'joint', s * .31, 0, -.39 + i * .13, 0)
        k.box(.035, .02, .26, 'yellow', s * .06, -.004, .12, 0)    # contacts
    k.done()


def place_charger():
    k = Kit('place_charger')
    k.box(1.1, .08, .5, 'armDark', 0, .0, .86, .02)
    slab(k, .92, 1.5, .34, .09, 'shell', 0, .79, .9, .02)
    slab(k, .8, 1.36, .03, .06, 'main', 0, .8, .725, .008)
    slab(k, .56, .36, .03, .04, 'screen', 0, 1.2, .705, .006)
    k.box(.34, .13, .012, 'leafHi', -.05, 1.2, .688, .01)           # battery picture on the screen
    k.box(.03, .06, .012, 'leafHi', .15, 1.2, .688, 0)
    # lightning bolt
    k.box(.05, .2, .014, 'yellow', .02, .93, .704, 0, (0, 0, -24))
    k.box(.05, .2, .014, 'yellow', -.02, .8, .704, 0, (0, 0, -24))
    k.box(.11, .035, .014, 'yellow', 0, .865, .704, 0, (0, 0, 14))
    # docking head with two spring contacts
    k.box(.42, .2, .14, 'armDark', 0, .3, .68, .03)
    for s in (-1, 1):
        k.cyl(.03, .1, 'yellow', s * .1, .3, .6, 10, (90, 0, 0))
        k.cyl(.045, .04, 'joint', s * .1, .3, .62, 10, (90, 0, 0))
        k.box(.05, 1.3, .05, 'yellow', s * .62, .62, .86, .012)     # bumper posts
    # cable and plug at the side
    k.ring(.13, .02, 'tire', .5, .78, .88, 16, 6, (0, 0, 90))
    k.ring(.1, .02, 'tire', .5, .74, .9, 16, 6, (0, 0, 90))
    k.box(.07, .16, .07, 'armDark', .5, .56, .82, .015)
    k.done()


def place_machine():                   # cabinet beside a robot-arm work cell
    k = Kit('place_machine')
    k.box(2.1, .06, .95, 'armDark', 0, -.01, 1.12, .015)
    for i in range(11):                                             # hazard edge
        k.box(.1, .012, .07, 'yellow' if i % 2 else 'navy', -1 + i * .2, .024, .68, 0)
    slab(k, .66, 1.3, .5, .05, 'steel', -.68, .67, 1.24, .015)
    slab(k, .5, .34, .03, .03, 'screen', -.68, 1.05, .985, .006)
    for i in range(3):
        k.box(.09 + i * .07, .03, .01, ('leafHi', 'yellow', 'sky')[i], -.76 + i * .035, 1.13 - i * .07, .968, 0)
    for i, c in enumerate(('red', 'yellow', 'leaf')):
        k.cyl(.032, .03, c, -.8 + i * .12, .78, .985, 12, (90, 0, 0))
    k.box(.4, .3, .015, 'joint', -.68, .4, .985, .005)
    k.cyl(.02, .3, 'joint', -.9, 1.45, 1.3, 8)
    # small conveyor on the right, the arm stands between
    k.box(.42, .36, .8, 'armDark', .82, .2, 1.14, .02)
    k.box(.38, .05, .84, 'tire', .82, .4, 1.14, .02)
    for s in (-1, 1):
        k.box(.03, .08, .84, 'yellow', .82 + s * .2, .42, 1.14, 0)
    k.done()


def counter_base(k, w, z, wood='wood', top='woodPale'):
    k.box(w, .74, .5, wood, 0, .37, z, .02)
    k.box(w + .1, .06, .62, top, 0, .77, z, .02)
    k.box(w - .16, .46, .02, 'accent', 0, .4, z - .255, .01)
    k.box(w, .07, .44, 'dark', 0, .02, z, 0)


def monitor(k, x, z, yaw=0, y=.8):
    save = k.t
    k.t = k.t @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
    k.box(.2, .015, .14, 'dark', 0, .008, 0, 0)
    k.box(.03, .16, .03, 'dark', 0, .08, 0, 0)
    slab(k, .42, .27, .03, .02, 'dark', 0, .28, 0, .005)
    k.box(.38, .23, .006, 'screenOn', 0, .28, .018, 0)
    k.t = save


def place_info():                      # school entrance information desk, stands on a wall block
    k = Kit('place_info')
    counter_base(k, 1.7, .1)
    slab(k, .5, .13, .03, .03, 'white', 0, .52, -.17, .006)
    k.lathe([(.06, 0), (.055, .025), (.02, .05), (.012, .06), (0, .062)], 'yellow', -.2, .8, -.08, 14)    # bell
    monitor(k, .5, .16, 180)
    for i, c in enumerate(('blue', 'rose', 'leafHi')):                                                   # leaflets
        k.box(.1, .15, .02, c, -.72 + i * .12, .88, .0, 0, (-14, 0, 0))
    k.box(.4, .05, .12, 'steel', -.6, .82, .03, .01)
    k.lathe([(.06, 0), (.075, .14), (.06, .15)], 'white', .8, .8, .1, 12)
    for i in range(6):
        a = i * 1.05
        k.ball(.05, .05, .05, ('pink', 'yellow', 'white')[i % 3], .8 + .06 * math.cos(a), 1.04 + (i % 2) * .05, .1 + .06 * math.sin(a), 7, 5)
        k.cyl(.007, .16, 'green', .8 + .03 * math.cos(a), .98, .1 + .03 * math.sin(a), 5)
    k.box(1.7, .3, .06, 'accent', 0, 1.74, .3, .015)                                                      # board for the name
    for s in (-1, 1):
        k.box(.05, 1.8, .05, 'steel', s * .8, .85, .33, .008)
    k.done()


def place_return():                    # library return machine
    k = Kit('place_return')
    k.box(1.3, .06, .62, 'dark', 0, 0, 1.14, .01)
    slab(k, 1.2, 1.55, .5, .07, 'cream', 0, .8, 1.16, .015)
    slab(k, 1.06, .5, .03, .05, 'accent', 0, .55, .9, .008)
    slab(k, .74, .2, .05, .04, 'dark', 0, .6, .885, .01)
    k.box(.7, .03, .16, 'steel', 0, .5, .84, .008, (-14, 0, 0))
    for i, c in enumerate(('blue', 'red')):
        k.box(.32, .05, .18, c, .02 + i * .02, .55 + i * .05, .87, .008, (0, i * 9, 0))
    slab(k, .4, .3, .03, .03, 'screen', -.24, 1.14, .9, .006)
    k.box(.24, .03, .01, 'sky', -.24, 1.2, .883, 0)
    k.box(.16, .03, .01, 'leafHi', -.28, 1.13, .883, 0)
    k.box(.16, .2, .04, 'dark', .26, 1.14, .895, .01)
    k.box(.1, .01, .01, 'red', .26, 1.16, .873, 0)
    k.box(1.2, .28, .1, 'accent', 0, 1.72, 1.1, .02)
    k.done()


def place_librarian():                 # hand-over desk
    k = Kit('place_librarian')
    counter_base(k, 1.9, 1.75, 'woodDark', 'wood')
    monitor(k, -.6, 1.78, 180)
    books(k, .35, .85, .8, 1.86, 2, .26, .18)
    k.box(.42, .07, .3, 'steel', .1, .83, 1.62, .01)
    k.box(.36, .05, .24, 'paper', .1, .86, 1.62, 0)
    k.cyl(.05, .02, 'dark', -.2, .81, 1.84, 12)
    k.cyl(.01, .3, 'dark', -.2, .95, 1.84, 6)
    k.lathe([(.03, .1), (.1, 0)], 'yellow', -.2, 1.05, 1.8, 14)
    chair(k, 0, 2.3, 180, 'blue')
    for s in (-1, 1):
        k.box(.05, 1.8, .05, 'steel', s * .9, .85, 1.97, .008)
    k.box(1.9, .3, .06, 'accent', 0, 1.74, 1.94, .015)
    k.done()


def place_report():                    # patrol report kiosk, hangs close to the corridor wall
    k = Kit('place_report')
    k.box(1.0, .06, .5, 'dark', 0, 0, .1, .01)
    slab(k, .84, .9, .34, .06, 'steel', 0, .46, .12, .015)
    k.box(.9, .05, .42, 'white', 0, .93, .06, .015, (-16, 0, 0))
    k.box(.5, .02, .24, 'screen', 0, .966, .04, .005, (-16, 0, 0))
    k.box(.3, .014, .02, 'sky', 0, .985, .08, 0, (-16, 0, 0))
    k.box(.2, .014, .02, 'leafHi', -.05, .97, .03, 0, (-16, 0, 0))
    slab(k, .5, .3, .02, .03, 'accent', 0, .5, -.06, .005)
    k.box(.05, .9, .05, 'steel', .36, 1.3, .24, .008)
    k.box(.05, .9, .05, 'steel', -.36, 1.3, .24, .008)
    k.box(1.0, .3, .06, 'accent', 0, 1.74, .22, .015)
    k.done()


def place_line():                      # waiting line: two posts and a belt, along x
    k = Kit('place_line')
    for s in (-1, 1):
        k.lathe([(.17, -.03), (.17, 0), (.05, .03)], 'dark', s * .62, 0, 0, 16)
        k.cyl(.028, .84, 'joint', s * .62, .43, 0, 10)
        k.lathe([(.045, 0), (.05, .06), (.03, .09), (0, .1)], 'yellow', s * .62, .84, 0, 12)
    for i in range(6):
        a = (i - 2.5) / 3
        k.box(.21, .06, .012, ('red', 'white')[i % 2], (i - 2.5) * .205, .76 + .05 * (a * a - .7), 0, 0, (0, 0, a * 6))
    k.done()


def place_mat():                       # door mat / carpet, 2 x 2, stretched by the game
    k = Kit('place_mat')
    k.box(2, .014, 2, 'main2', 0, -.034, 0, .004)
    k.box(1.86, .012, 1.86, 'main', 0, -.028, 0, 0)
    for i in range(9):
        k.box(1.78, .004, .05, 'main2', 0, -.021, -.8 + i * .2, 0)
    k.done()


def place_sign():                      # name board on a pole, outside the driving floor
    k = Kit('place_sign')
    k.lathe([(.22, -.03), (.22, .01), (.05, .05)], 'dark', 0, 0, 0, 16)
    k.cyl(.03, 1.5, 'joint', 0, .75, 0, 10)
    slab(k, 1.5, .4, .06, .06, 'accent', 0, 1.62, 0, .012)
    k.done()


# ------------------------------------------------------------------ school things
def leaves(k, spots, n=9, v=7):
    for i, (x, y, z, r) in enumerate(spots):
        k.ball(r, r * .86, r, ('leaf', 'leafHi', 'green')[i % 3], x, y, z, n, v, (0, i * 37, 0))


def prop_tree():
    k = Kit('prop_tree')
    k.lathe([(.16, -.04), (.1, .15), (.08, .9), (.05, 1.3)], 'trunk', 0, 0, 0, 9)
    k.cyl(.035, .5, 'trunk', .14, 1.15, 0, 6, (0, 0, -42))
    leaves(k, ((0, 1.85, 0, .62), (.42, 1.6, .1, .42), (-.4, 1.62, -.08, .44), (.05, 1.58, .42, .42), (0, 1.6, -.42, .4), (.12, 2.25, .05, .4)), 10, 7)
    k.done()


def prop_bush():
    k = Kit('prop_bush')
    leaves(k, ((0, .2, 0, .32), (.36, .16, .05, .26), (-.36, .17, -.04, .27), (.1, .3, -.08, .22)), 8, 6)
    for x, y, z in ((-.2, .42, -.18), (.16, .46, -.2), (.4, .32, -.16), (-.42, .34, -.18)):
        k.ball(.035, .035, .035, 'pink', x, y, z, 6, 4)
    k.done()


def prop_lamp():
    k = Kit('prop_lamp')
    k.cyl(.09, .1, 'dark', 0, 0, 0, 10)
    k.cyl(.03, 2.3, 'dark', 0, 1.15, 0, 8)
    k.box(.5, .04, .1, 'dark', .2, 2.32, 0, .01)
    k.box(.28, .03, .09, 'ivory', .28, 2.29, 0, 0)
    k.done()


def prop_bikes():
    k = Kit('prop_bikes')
    k.box(2.3, .04, .05, 'steel', 0, .4, .25, 0)
    for x in (-1.1, 0, 1.1):
        k.cyl(.02, .42, 'steel', x, .2, .25, 6)
    for i, c in enumerate(('red', 'teal', 'amber')):
        x = -.78 + i * .78
        for z in (-.3, .3):
            k.ring(.21, .018, 'tire', x, .22, z, 16, 5, (0, 0, 90))
            k.cyl(.03, .04, 'steel', x, .22, z, 6, (0, 0, 90))
        k.cyl(.018, .42, c, x, .4, -.02, 6, (62, 0, 0))
        k.cyl(.018, .4, c, x, .5, 0, 6, (90, 0, 0))
        k.cyl(.018, .36, c, x, .38, .22, 6, (-24, 0, 0))
        k.cyl(.018, .36, c, x, .38, -.22, 6, (18, 0, 0))
        k.box(.09, .035, .18, 'dark', x, .58, .15, .01)
        k.box(.34, .025, .025, 'dark', x, .62, -.22, 0)
    k.done()


def prop_flags():
    k = Kit('prop_flags')
    k.box(2.3, .14, .7, 'path', 0, .03, 0, .02)
    for i, (c, h) in enumerate((('blue', 2.7), ('white', 3.1), ('leaf', 2.7))):
        x = -.8 + i * .8
        k.cyl(.022, h, 'steel', x, h / 2 + .08, 0, 8)
        k.ball(.04, .04, .04, 'yellow', x, h + .1, 0, 8, 6)
        for j in range(3):
            k.box(.18, .34, .012, c, x + .11 + j * .165, h - .14 - j * .02, (-.02, .02, -.01)[j], 0, (0, (12, -12, 10)[j], 0))
    k.done()


def prop_vending():
    k = Kit('prop_vending')
    for x, c in ((-.42, 'red'), (.42, 'blue')):
        k.box(.78, 1.62, .6, c, x, .8, 0, .03)
        k.box(.6, .86, .02, 'ivory', x, 1.06, -.3, 0)
        for r in range(3):
            for i in range(5):
                k.box(.07, .15, .03, ('amber', 'leafHi', 'white', 'pink', 'sky')[(i + r * 2) % 5], x - .22 + i * .11, .78 + r * .27, -.32, .01)
            k.box(.6, .02, .05, 'steel', x, .69 + r * .27, -.32, 0)
        k.box(.5, .18, .02, 'dark', x, .3, -.3, .01)
        k.box(.1, .12, .03, 'steel', x + .24, .5, -.3, .006)
    k.done()


def prop_fountain():
    k = Kit('prop_fountain')
    k.box(1.5, .5, .4, 'steel', 0, .3, 0, .03)
    k.box(1.4, .02, .3, 'glass', 0, .56, -.02, 0)
    k.box(1.5, .36, .05, 'white', 0, .74, .18, .01)
    for i in range(3):
        x = -.46 + i * .46
        k.cyl(.016, .12, 'joint', x, .68, .1, 7, (60, 0, 0))
        k.cyl(.03, .02, 'blue', x, .78, .14, 8, (90, 0, 0))
    k.done()


def prop_plant():
    k = Kit('prop_plant')
    k.lathe([(.13, 0), (.18, .3), (.16, .3), (.15, .25)], 'main', 0, -.03, 0, 14)
    k.cyl(.15, .02, 'soil', 0, .23, 0, 12)
    for i in range(9):
        a = i * 2.4
        t = 18 + i % 3 * 13
        k.ball(.06, .28 - i % 3 * .04, .018, ('leaf', 'leafHi', 'green')[i % 3], .1 * math.cos(a), .5, .1 * math.sin(a), 7, 5,
               (t * math.sin(a), 0, -t * math.cos(a)))
    k.done()


def prop_piano():
    k = Kit('prop_piano')
    k.box(1.3, .9, .3, 'woodDark', 0, .47, .1, .02)
    k.box(1.3, .08, .32, 'woodDark', 0, .55, -.15, .015)
    k.box(1.2, .025, .15, 'paper', 0, .6, -.2, 0)
    for i in range(16):
        if i % 7 not in (2, 6):
            k.box(.03, .02, .08, 'dark', -.55 + i * .073, .62, -.165, 0)
    k.box(.36, .24, .015, 'paper', 0, .78, -.07, 0, (-10, 0, 0))
    k.box(.5, .05, .26, 'dark', 0, .38, -.62, .02)
    for s in (-1, 1):
        k.box(.04, .38, .2, 'woodDark', s * .2, .18, -.62, 0)
        k.box(.06, .55, .06, 'woodDark', s * .6, .26, -.26, .01)
    k.done()


def prop_trolley():
    k = Kit('prop_trolley')
    for y in (.2, .5, .8):
        k.box(.9, .03, .5, 'steel', 0, y, 0, .01)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.cyl(.016, .85, 'joint', sx * .42, .5, sz * .22, 6)
            k.cyl(.05, .03, 'tire', sx * .42, .04, sz * .22, 10, (0, 0, 90))
    for x, c in ((-.22, 'steel'), (.22, 'steel')):
        k.cyl(.17, .22, c, x, .93, 0, 14)
        k.cyl(.18, .02, 'joint', x, 1.05, 0, 14)
        k.cyl(.025, .03, 'dark', x, 1.07, 0, 8)
    for i in range(5):
        k.box(.34, .025, .4, 'white', -.2, .54 + i * .03, 0, .006)
        k.box(.34, .025, .4, 'accent', .2, .54 + i * .03, 0, .006)
    k.done()


def prop_slide():
    k = Kit('prop_slide')
    for x in (-.35, .35):
        for z in (-.35, .35):
            k.cyl(.035, 1.9, 'blue', x, .92, z, 8)
    k.box(.8, .06, .8, 'amber', 0, 1.0, 0, .01)
    k.box(1.0, .06, .62, 'red', 0, 1.98, -.26, .01, (-32, 0, 0))
    k.box(1.0, .06, .62, 'red', 0, 1.98, .26, .01, (32, 0, 0))
    k.box(1.5, .04, .5, 'yellow', .98, .55, 0, .01, (0, 0, -40))
    for s in (-1, 1):
        k.box(1.52, .14, .04, 'yellow', 1.0, .6, s * .25, .01, (0, 0, -40))
        k.box(.03, 1.05, .03, 'blue', -.62, .5, s * .22, 0, (0, 0, -26))
    for i in range(4):
        k.box(.05, .03, .44, 'steel', -.78 + i * .11, .15 + i * .22, 0, 0)
    for s in (-1, 1):
        k.box(.7, .26, .03, 'teal', 0, 1.2, s * .36, .01)
    k.done()


def prop_goal():
    k = Kit('prop_goal')
    for s in (-1, 1):
        k.cyl(.04, 1.4, 'white', s * 1.2, .68, 0, 8)
        k.cyl(.025, 1.55, 'white', s * 1.2, .68, .4, 6, (-31, 0, 0))
    k.cyl(.04, 2.44, 'white', 0, 1.36, 0, 8, (0, 0, 90))
    for i in range(9):
        k.box(.008, 1.55, .008, 'cream', -1.05 + i * .262, .68, .4, 0, (-31, 0, 0))
    for i in range(6):
        k.box(2.4, .008, .008, 'cream', 0, .1 + i * .23, .74 - i * .138, 0)
    k.ball(.12, .12, .12, 'white', .4, .1, -.5, 10, 8)
    k.done()


def prop_cleaning():
    k = Kit('prop_cleaning')
    k.box(.6, 1.5, .4, 'steel', 0, .74, 0, .015)
    k.box(.27, 1.4, .02, 'cream', -.14, .74, -.2, .005)
    k.box(.27, 1.4, .02, 'cream', .14, .74, -.2, .005)
    k.cyl(.018, 1.2, 'woodPale', .42, .62, -.1, 6, (0, 0, 8))
    k.box(.26, .1, .06, 'amber', .5, .06, -.1, .01)
    k.lathe([(.1, 0), (.13, .22), (.11, .22), (.1, .05)], 'blue', -.44, -.02, -.1, 12)
    k.done()


def wall_door():                       # classroom sliding door on the wall face
    k = Kit('wall_door')
    k.box(1.7, 1.86, .05, 'woodPale', 0, .9, -.02, .01)
    for s in (-1, 1):
        k.box(.74, 1.72, .03, 'cream', s * .385, .86, -.055, .008)
        k.box(.5, .56, .01, 'glass', s * .385, 1.26, -.075, 0)
        k.box(.14, .6, .012, 'glassHi', s * .385 - .06, 1.26, -.078, 0, (0, 0, -10))
        k.box(.03, .2, .02, 'steel', s * .08, .82, -.078, .004)
        k.box(.6, .28, .008, 'accent', s * .385, .3, -.074, 0)
    k.done()


def wall_clock():
    k = Kit('wall_clock')
    k.cyl(.2, .05, 'dark', 0, 1.62, -.03, 22, (90, 0, 0))
    k.cyl(.175, .02, 'paper', 0, 1.62, -.055, 22, (90, 0, 0))
    k.box(.015, .1, .008, 'dark', -.028, 1.655, -.07, 0, (0, 0, 40))
    k.box(.012, .14, .008, 'red', .045, 1.66, -.072, 0, (0, 0, -48))
    for i in range(12):
        a = math.pi * i / 6
        k.box(.01, .022, .006, 'dark', .15 * math.sin(a), 1.62 + .15 * math.cos(a), -.067, 0, (0, 0, -math.degrees(a)))
    k.done()


def wall_extinguisher():
    k = Kit('wall_extinguisher')
    k.box(.34, .56, .06, 'red', 0, .52, -.03, .012)
    k.box(.27, .48, .01, 'white', 0, .52, -.062, 0)
    k.lathe([(.07, 0), (.075, .02), (.075, .28), (.03, .34), (.03, .38)], 'red', 0, .32, -.08, 12)
    k.box(.09, .03, .04, 'dark', .01, .71, -.08, .006)
    k.box(.14, .14, .01, 'red', 0, 1.02, -.01, 0)
    k.done()


def wall_posters():
    k = Kit('wall_posters')
    for x, w, h, c, d in ((-.55, .42, .56, 'sky', 'leafHi'), (0, .42, .56, 'yellow', 'red'), (.55, .42, .56, 'pink', 'blue')):
        k.box(w, h, .015, 'paper', x, 1.2, -.012, 0)
        k.box(w - .06, h * .55, .008, c, x, 1.28, -.022, 0)
        k.ball(.08, .08, .008, d, x, 1.27, -.026, 10, 6)
        for i in range(3):
            k.box(w - .12 - i * .06, .02, .006, 'dark', x - i * .02, 1.05 - i * .045, -.022, 0)
    k.done()


def wall_bars():                       # gym wall bars, 2 wide
    k = Kit('wall_bars')
    for x in (-.98, 0, .98):
        k.box(.08, 1.85, .12, 'woodDark', x, .9, -.06, .01)
    for i in range(9):
        k.cyl(.022, 1.94, 'woodPale', 0, .2 + i * .2, -.1, 7, (0, 0, 90))
    k.done()


def wall_score():
    k = Kit('wall_score')
    k.box(1.8, .66, .08, 'dark', 0, 1.46, -.04, .02)
    for x, c in ((-.55, 'red'), (.55, 'blue')):
        k.box(.5, .06, .01, c, x, 1.71, -.084, 0)
        for d in (-.12, .12):
            for y in (1.32, 1.46, 1.6):
                k.box(.13, .025, .01, 'amber', x + d, y, -.084, 0)
            for s in (-1, 1):
                k.box(.025, .13, .01, 'amber', x + d + s * .065, 1.53, -.084, 0)
                k.box(.025, .13, .01, 'amber', x + d + s * .065, 1.39, -.084, 0)
    for y in (1.4, 1.52):
        k.box(.04, .04, .01, 'white', 0, y, -.084, 0)
    k.done()


def wall_tv():
    k = Kit('wall_tv')
    slab(k, 1.3, .76, .06, .03, 'dark', 0, 1.3, -.04, .01)
    k.box(1.2, .66, .01, 'screenOn', 0, 1.3, -.074, 0)
    k.box(.5, .06, .006, 'paper', -.28, 1.5, -.08, 0)
    for i in range(3):
        k.box(.7 - i * .14, .035, .006, 'sky', -.18 - i * .07, 1.36 - i * .09, -.08, 0)
    k.ball(.12, .12, .006, 'yellow', .38, 1.22, -.08, 12, 6)
    k.done()


def seated(name, body, hair_long):     # low-detail pupil on a chair, faces -z like the chairs
    k = Kit(name)
    k.t = Matrix.Rotation(math.pi, 4, 'Y')
    k.lathe([(0, .46), (.115, .46), (.125, .6), (.125, .72), (.08, .8), (.045, .82)], 'uniform', 0, 0, -.06, 12, 1.05, .8)
    k.cyl(.045, .08, 'skin', 0, .84, -.06, 8)
    k.ball(.15, .155, .148, 'skin', 0, .99, -.045, 14, 10)
    k.ball(.166, .168, .162, 'hair', 0, 1.0, -.062, 14, 10, keep=lambda p: p.y > .42 or (p.z < .22 and p.y > (-.62 if hair_long else -.4)))
    if hair_long:
        k.ball(.055, .13, .05, 'hair', 0, .96, -.26, 8, 6, (14, 0, 0))
    for s in (-1, 1):
        k.ball(.02, .028, .01, 'eye', s * .055, .985, .097, 7, 5)
        k.box(.105, .1, .32, 'trousers', s * .068, .5, .08, .03)
        k.cyl(.045, .4, 'trousers', s * .068, .28, .22, 8)
        k.ball(.052, .045, .085, 'shoe', s * .068, .045, .25, 8, 5)
        k.cyl(.036, .24, 'uniform', s * .15, .72, .04, 7, (-52, 0, 0))
        k.cyl(.032, .2, 'uniform', s * .125, .755, .2, 7, (-84, s * -12, 0))
        k.ball(.032, .026, .036, 'skin', s * .11, .77, .31, 7, 5)
    k.done()


def char_sit_a():
    seated('char_sit_a', 0, False)


def char_sit_b():
    seated('char_sit_b', 0, True)


MAKERS += [place_pad, place_charger, place_machine, place_info, place_return, place_librarian, place_report, place_line, place_mat,
           place_sign, prop_tree, prop_bush, prop_lamp, prop_bikes, prop_flags, prop_vending, prop_fountain, prop_plant, prop_piano,
           prop_trolley, prop_slide, prop_goal, prop_cleaning, wall_door, wall_clock, wall_extinguisher, wall_posters, wall_bars,
           wall_score, wall_tv, char_sit_a, char_sit_b]
