"""학교 어른들. 다리와 팔은 학생 것(char_leg, char_arm)을 함께 쓰고, 게임에서 1.24배로 키운다."""
C.update(uniformDark="176c70")



def adult_head(k):
    k.t = Matrix.Translation((0, .79, 0)) @ Matrix.Scale(.88, 4) @ Matrix.Translation((0, -.79, 0))
    head(k)


def adult_torso(k):
    k.lathe([(.0, .42), (.122, .42), (.128, .47), (.118, .58), (.136, .7), (.128, .765), (.09, .806), (.05, .82)], 'uniform', 0, 0, 0, 22, 1.1, .76)
    k.lathe([(.052, .785), (.056, .83)], 'white', 0, 0, .004, 16)
    # shirt showing between the open front
    k.box(.07, .2, .012, 'white', 0, .7, .1, .004, (-4, 0, 0))
    for s in (-1, 1):
        k.box(.034, .22, .016, 'uniformDark', s * .046, .695, .103, .005, (-4, 0, s * 11))
        k.box(.062, .012, .012, 'uniformDark', s * .072, .525, .092, .003, (0, s * 18, 0))


def char_adult_a():                    # shoulder-length hair, cardigan, staff badge
    k = Kit('char_adult_a')
    adult_torso(k)
    for s in (-1, 1):
        k.box(.012, .19, .008, 'main', s * .03, .7, .112, .002, (-4, 0, s * 9))
    k.box(.062, .078, .012, 'white', 0, .572, .108, .006)
    k.box(.046, .02, .014, 'main', 0, .592, .109, .002)
    k.box(.02, .024, .014, 'skin', -.012, .565, .109, .002)
    for y in (.64, .5):
        k.ball(.009, .009, .006, 'white', .03, y, .108, 6, 4)
    adult_head(k)
    k.ball(.172, .174, .17, 'hair', 0, 1.0, -.006, 22, 16, keep=lambda p: p.y > .4 or (p.z < .28 and p.y > -.9))
    k.ball(.165, .11, .09, 'hair', 0, .885, -.075, 16, 10)
    k.ball(.12, .05, .032, 'hair', -.05, 1.096, .122, 12, 8, (-28, -14, 16))
    k.ball(.07, .046, .03, 'hair', .092, 1.082, .112, 10, 7, (-26, 30, -34))
    for s in (-1, 1):
        k.ball(.03, .125, .06, 'hair', s * .15, .925, .03, 10, 8, (0, 0, s * 3))
    k.done()


def char_adult_b():                    # suit, tie, side parting, glasses
    k = Kit('char_adult_b')
    adult_torso(k)
    k.box(.026, .17, .01, 'main', 0, .69, .112, .004, (-4, 0, 0))
    k.box(.03, .026, .014, 'main', 0, .782, .1, .005)
    k.box(.04, .022, .01, 'white', .078, .706, .096, .003, (0, 26, 0))
    for y in (.56, .5):
        k.ball(.01, .01, .006, 'uniformDark', 0, y, .102, 6, 4)
    adult_head(k)
    k.ball(.166, .168, .163, 'hair', 0, 1.004, -.008, 22, 16, keep=lambda p: p.y > .56 or (p.z < .12 and p.y > -.35))
    k.ball(.12, .046, .06, 'hair', .035, 1.128, .072, 12, 8, (-18, 8, -10))
    k.ball(.05, .04, .045, 'hair', -.1, 1.105, .07, 9, 7, (-18, -20, 24))
    for s in (-1, 1):
        k.ring(.047, .0045, 'eye', s * .057, .985, .17, 20, 5, (90, 0, 0))
        k.box(.006, .006, .13, 'eye', s * .125, .99, .1, 0, (0, -s * 14, 0))
    k.box(.022, .006, .006, 'eye', 0, .99, .174, 0)
    k.done()


def char_adult_c():                    # school guard: cap and bright vest
    k = Kit('char_adult_c')
    adult_torso(k)
    k.lathe([(.134, .45), (.134, .57), (.142, .7), (.134, .765)], 'main', 0, 0, 0, 22, 1.1, .78)
    k.lathe([(.139, .555), (.14, .59)], 'white', 0, 0, 0, 22, 1.1, .785)
    k.box(.018, .3, .012, 'uniformDark', 0, .61, .112, .003)
    k.box(.05, .034, .01, 'white', .07, .69, .106, .003, (0, 18, 0))
    adult_head(k)
    k.ball(.162, .15, .16, 'hair', 0, .99, -.012, 20, 14, keep=lambda p: p.z < .1 and p.y > -.4)
    k.lathe([(.168, 1.03), (.172, 1.06), (.165, 1.13), (.11, 1.18), (0, 1.195)], 'uniform', 0, 0, -.004, 24)
    k.lathe([(.171, 1.035), (.174, 1.065)], 'uniformDark', 0, 0, -.004, 24)
    k.ball(.13, .014, .1, 'uniformDark', 0, 1.045, .17, 16, 6, (8, 0, 0))
    k.box(.05, .04, .01, 'amber', 0, 1.1, .158, .004, (-14, 0, 0))
    k.done()


MAKERS += [char_adult_a, char_adult_b, char_adult_c]
