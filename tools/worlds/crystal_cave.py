"""Scene 4, crystal-cave: an underground cave level with a red heart crystal as the reward.
Run: python3 scene_4_crystal-cave.py [output folder]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from kit import *

# own colours (10)
P.update({k: h(v) for k, v in dict(
  teal1='17405a', teal2='1f7583', teal3='3fbcb4', teal4='b4f7e4',   # teal crystal, moss, water
  amet='8a5fd6',                                                     # violet crystal, body
  wine='7a2350', redL='ffb9b4', glow='4d2a7a',                       # heart edge, shine, light on the air
  stone='3a3566', stoneD='292450').items()})        # cave brick

TEAL = ('teal1', 'teal2', 'teal3', 'teal4')
VIOL = ('night3', 'violet3', 'amet', 'lilac2')
HEARTKEY = dict(D='wine', r='red2', R='red', L='redL', W='cream')

# 17 x 15 heart, cut like a gem: a bright table in the middle, bevel facets around it
HEART = ['..DDDD.....DDDD..',
         '.DLLRRD...DRRRrD.',
         'DLWWRRRD.DRRRrrrD',
         'DLWLLLLRDRLLLrrrD',
         'DLLLLLLLRLLLRRrrD',
         'DRLLLLLLLLLRRRrrD',
         'DRRLLLLLLLRRRRrrD',
         '.DrRLLLLLRRRRrrD.',
         '..DrrLLLRRRRrrD..',
         '...DrrLRRRRrrD...',
         '....DrrRRRrrD....',
         '.....DrrRrrD.....',
         '......DrDrD......',
         '.......DDD.......',
         '........D........']

def crystal(A, bx, by, ln, w, lean, ramp, lit=1):
    """six-sided crystal: base centre, length, width, lean (px per row), lit side (1 right, -1 left)"""
    dk, md, lt, hi = ramp; tip = int(w*1.1)+1
    for j in range(ln):
        cx = bx+lean*j; rest = ln-1-j
        hw = w/2 if rest >= tip else w/2*rest/tip
        x0, x1 = int(round(cx-hw)), int(round(cx+hw))
        n = x1-x0+1
        for i in range(n):
            u = (i+.5)/n
            if lit < 0: u = 1-u
            c = dk if u < .34 else md if u < .68 else lt
            if rest < tip: c = md if u < .5 else lt      # cap facets
            if n > 3 and ((i == n-1 and lit > 0) or (i == 0 and lit < 0)): c = hi if rest > ln*.3 or rest < tip else lt
            A.px(x0+i, by-j, c)
        if rest == tip and n > 4:                         # shoulder line between prism and cap
            for i in range(1, n-1): A.px(x0+i, by-j, dk if i % 2 else md)

def halo(A, cx, cy, r0, r1, c, only, k=1.0):
    """stepped dither light; paints only on the colours in `only`"""
    ok = {A.c(o) for o in only}; steps = 5
    for y in range(int(cy-r1), int(cy+r1)+1):
        for x in range(int(cx-r1), int(cx+r1)+1):
            if not (0 <= x < W and 0 <= y < H) or A.a[x, y] not in ok: continue
            d = math.hypot(x-cx, y-cy)
            if d > r1: continue
            t = 1 if d < r0 else 1-(d-r0)/(r1-r0)
            A.dither(x, y, c, k*math.ceil(t*steps)/steps)

def mushroom(A, x, y, big=True):
    """glowing mushroom, foot centre at (x, y)"""
    if big:
        A.rect(x-1, y-6, 3, 7, 'lilac'); A.rect(x+1, y-6, 1, 7, 'violet3')
        A.rect(x-5, y-9, 11, 3, 'teal3'); A.rect(x-4, y-11, 9, 2, 'teal3'); A.rect(x-2, y-12, 5, 1, 'teal3')
        A.rect(x-5, y-7, 11, 1, 'teal2'); A.rect(x+4, y-10, 1, 3, 'teal2')
        A.rect(x-3, y-10, 2, 2, 'teal4'); A.rect(x+1, y-9, 2, 1, 'teal4'); A.px(x, y-11, 'teal4')
    else:
        A.rect(x, y-3, 1, 4, 'lilac'); A.rect(x-2, y-5, 5, 2, 'teal3'); A.rect(x-1, y-6, 3, 1, 'teal3')
        A.px(x-1, y-5, 'teal4'); A.rect(x-2, y-4, 5, 1, 'teal2')

def moss(A, x, y, w):
    A.rect(x, y, w, 2, 'teal3')
    for i in range(w): A.px(x+i, y+2, 'teal2' if (x+i) % 4 else 'stoneD')

def roof(A, base, spikes, body, edge, amp=2):
    """rock hanging from above: base height plus (x, length, half width) stalactites"""
    lows = []
    for x in range(W):
        y = base+amp*math.sin(x*.11+1)+amp*.6*math.sin(x*.31)
        for sx, ln, hw in spikes:
            d = abs(x-sx)/hw
            if d < 1: y = max(y, base+ln*(1-d)**1.25)
        lows.append(int(round(y)))
    return lows

def lock():
    A = Art('night0', 4)
    # 1. far cavern: glow rises from the pool
    A.sky([(0, 'night1'), (92, 'night3'), (106, 'violet'), (150, 'violet2')], band=.6)
    # far pillars and far crystals
    for y in range(96, 214):
        t = abs((y-158)/56); hw = 4+int(round(9*t**3.2))+(1 if (y//5) % 3 == 0 else 0)
        A.rect(65-hw, y, 2*hw, 1, 'night3'); A.px(64+hw, y, 'violet3')
    # 2. middle walls
    def left(y):  # right edge of the left wall
        t = (y-100)/110
        return 30-14*math.sin(math.pi*min(1, max(0, t*1.25)))+(2 if y//7 % 2 else 0)
    def right(y):
        t = (y-100)/110
        return 115+7*math.sin(math.pi*min(1, max(0, t*1.15)))-(2 if y//9 % 2 else 0)
    for y in range(90, 222):
        l, r_ = int(left(y)), int(right(y))
        A.rect(0, y, l, 1, 'hill1'); A.px(l, y, 'hill1e')
        A.rect(r_, y, W-r_, 1, 'hill1'); A.px(r_, y, 'hill1e')
    # rock facets: short steps, few and deliberate
    for x, y, n in ((4, 150, 6), (12, 158, 4), (2, 166, 5), (125, 140, 4)):
        A.rect(x, y, n, 1, 'hill1e'); A.rect(x+n, y+1, 1, 2, 'hill1e')
    halo(A, 118, 136, 14, 32, 'violet', ('hill1',))
    # 3. big crystals
    for a in ((118, 206, 76, 10, .02, VIOL, -1), (129, 206, 38, 7, 0, TEAL, -1)):
        crystal(A, a[0], a[1], *a[2:])
    for a in ((3, 173, 34, 8, -.05, TEAL, 1), (19, 173, 30, 7, .2, TEAL, 1), (11, 173, 46, 10, .06, TEAL, 1)):
        crystal(A, a[0], a[1], *a[2:])
    halo(A, 11, 148, 16, 32, 'teal1', ('hill1',), .5)
    # 4. roof: back row, front row
    back = roof(A, 111, [(30, 14, 6), (46, 21, 7), (58, 12, 5), (73, 20, 6), (90, 13, 6), (101, 22, 6)], 0, 0)
    front = roof(A, 106, [(4, 24, 8), (17, 15, 7), (37, 15, 7), (64, 11, 6), (82, 16, 6), (110, 14, 6), (127, 24, 8)], 0, 0)
    for x in range(W):
        A.rect(x, 0, 1, back[x], 'night2'); A.px(x, back[x], 'violet2')
    for x in range(W):
        for y in range(0, front[x]):
            A.px(x, y, 'night1')
        A.px(x, front[x], 'violet')
    # dark mass above, flat bands with dither
    for x in range(W):
        for y in range(0, min(front[x], 106)):
            A.px(x, y, 'night0' if y < 20 else 'night1')
            if 20 <= y < 52: A.dither(x, y, 'night0', 1-(y-20)/32)
    # dark outer edges of the shaft
    for y in range(0, 140):
        e = 5+2*math.sin(y*.09)+1.2*math.sin(y*.23+2); e2 = 5+2*math.sin(y*.08+3)+1.2*math.sin(y*.27)
        e, e2 = int(max(1, e)), int(max(1, e2))
        c = 'night0'
        for x in (*range(e), *range(W-e2, W)):
            if y < front[x]: A.px(x, y, c)
        if y > 24 and y < min(front[e], front[W-e2-1]): A.px(e, y, 'ink'); A.px(W-e2-1, y, 'ink')
    A.stars(26, 6, 94, ('star1', 'star1', 'star2'), avoid=[LOCK_ISLAND])
    # 5. tunnel mouth with mine supports, left
    ty = 174
    A.rect(0, ty, 32, 32, 'hill1')
    A.rect(5, ty+4, 23, 28, 'night0')
    for i in range(3): A.rect(9+i*2, ty+9+i*2, 15-i*4, 1, 'night2')
    for x in (3, 26):
        A.rect(x, ty+3, 4, 29, 'dirt2'); A.rect(x+3, ty+3, 1, 29, 'dirt'); A.rect(x, ty+3, 1, 29, 'dirtD2')
        A.rect(x+1, ty+14, 1, 5, 'dirtD2')
    A.rect(0, ty, 33, 4, 'dirt'); A.rect(0, ty, 33, 1, 'dirtL'); A.rect(0, ty+3, 33, 1, 'dirtD2')
    A.rect(10, ty+1, 6, 1, 'dirt2'); A.px(5, ty+1, 'cream3'); A.px(28, ty+1, 'cream3')
    for i in range(5): A.rect(7+i, ty+8-i, 2, 1, 'dirt2'); A.rect(24-i, ty+8-i, 2, 1, 'dirt2')
    # 6. pool, full width behind and in front of the banks
    wy = 212
    A.rect(0, wy, W, 32, 'teal1'); A.rect(0, wy, W, 1, 'teal2')
    # banks
    A.bricks(0, 205, 62, 21, 'stone', 'stoneD'); moss(A, 0, 205, 62)
    A.bricks(72, 205, W-72, 21, 'stone', 'stoneD'); moss(A, 72, 205, W-72)
    A.bricks(80, 200, 28, 5, 'violet3', 'stone'); A.rect(80, 200, 28, 1, 'lilac')
    for x, w_ in ((0, 62), (72, W-72)):
        A.rect(x, 226, w_, 1, 'teal2')
        A.rect(x+w_-1, 208, 1, 18, 'violet3') if x == 0 else A.rect(x, 208, 1, 18, 'violet3')
    # small red shards at the plinth, mushrooms on the banks
    for x, l_, le in ((83, 5, -.2), (104, 6, .2)): crystal(A, x, 199, l_, 3, le, ('wine', 'red2', 'red', 'redL'))
    halo(A, 93, 178, 23, 40, 'glow', ('violet', 'violet2'))
    mushroom(A, 76, 204, False)
    # gold block
    A.bricks(38, 195, 20, 31, 'gold', 'gold2'); A.rect(38, 195, 20, 2, 'cream')
    for x in range(38, 58, 2): A.px(x, 197, 'goldL')
    A.sprite(40, 177, HERO, HERO_KEY, 2)
    A.sprite(76, 164, HEART, HEARTKEY, 2)
    # reflections: broken dashes under each light
    def dashes(cx, ys, col):
        for y, w_, dx in ys: A.rect(cx-w_//2+dx, y, w_, 1, col)
    dashes(93, ((229, 10, 0), (231, 22, -1), (233, 28, 1), (235, 20, 0), (237, 12, 1)), 'red2')
    dashes(93, ((230, 16, 2), (234, 24, -2), (236, 16, 2)), 'wine')
    dashes(48, ((228, 16, 0), (231, 12, 1), (234, 8, -1)), 'gold2')
    for x, y, n in ((63, 215, 7), (65, 219, 5), (2, 230, 9), (18, 234, 7), (62, 229, 8), (68, 235, 6), (121, 228, 8), (118, 234, 6)):
        A.rect(x, y, n, 1, 'teal2')
    halo(A, 121, 234, 8, 17, 'teal2', ('teal1',), .5)
    # 7. near ledge with track
    gy = 243
    A.bricks(0, gy, W, H-gy, 'stone', 'stoneD')
    for y in range(262, H):
        for x in range(W):
            if A.a[x, y] == A.c('stone'): A.px(x, y, 'stoneD')
            else: A.px(x, y, 'ink')
    for x in range(1, W, 9): A.rect(x, gy-1, 5, 3, 'dirt2'); A.rect(x, gy-1, 5, 1, 'dirt')
    A.rect(0, gy-3, W, 1, 'lilac'); A.rect(0, gy-2, W, 1, 'violet3')
    # cart
    cx, cy = 9, 224
    for a in ((cx+6, 9, 5, -.2), (cx+17, 8, 5, .2), (cx+11, 12, 6, 0)): crystal(A, a[0], cy+3, a[1], a[2], a[3], VIOL)
    for j in range(12):
        k = j//4; A.rect(cx+k, cy+2+j, 24-2*k, 1, 'dirt2' if j % 4 != 3 else 'dirtD2')
    A.rect(cx-1, cy+1, 26, 2, 'lilac'); A.rect(cx-1, cy+2, 26, 1, 'violet3')
    for x in (cx+3, cx+19): A.rect(x, cy+3, 2, 10, 'violet3')
    for x in (cx+3, cx+16):
        A.rect(x+1, cy+12, 4, 6, 'ink'); A.rect(x, cy+13, 6, 4, 'ink'); A.rect(x+2, cy+14, 2, 2, 'lilac')
    for x, y, c in ((57, 251, 'teal3'), (74, 261, 'amet'), (46, 266, 'teal3')):   # gems set in the wall
        t = c == 'teal3'; y = y
        A.sprite(x, y, ['.hcd.', 'hccdd', '.ccd.', '..d..'], dict(h='teal4' if t else 'lilac2', c=c, d='teal2' if t else 'violet3'))
    # near mushrooms
    mushroom(A, 121, gy-1); mushroom(A, 111, gy-1, False); mushroom(A, 128, gy-1, False)
    return A

TEALD = ('teal1', 'teal1', 'teal2', 'teal2')     # dimmed ramps for the Home Screen
VIOLD = ('violet', 'violet2', 'violet3', 'violet3')

def home():
    """same cave, farther down the track: near-flat dark, all detail in the low strip from y 222"""
    A = Art('night1', 4)
    for y in range(20, 52):
        for x in range(W): A.dither(x, y, 'night0', 1-(y-20)/32)
    A.rect(0, 0, W, 20, 'night0')
    A.stars(24, 6, 140, ('night3', 'night3', 'star1'), avoid=[LOCK_ISLAND])
    # one broad ridge, barely lighter than the dark
    top = [int(208-9*math.sin(x*.045+.6)-2*math.sin(x*.17)) for x in range(W)]
    for x in range(W):
        for y in range(top[x], 246): A.px(x, y, 'ink')
    # shaft walls
    for y in range(0, 246):
        g = max(0, y-150)/72
        for side, ph in ((0, 0), (1, 3)):
            e = int(5+2*math.sin(y*.09+ph)+1.2*math.sin(y*.23+2+ph)+5*min(1, g)**2)
            for x in range(e): A.px(W-1-x if side else x, y, 'night0')
    ry = 242                                       # rail height, just above the dock
    # crystals, short enough to stay in the strip
    for a in ((3, 16, 6, 0, TEALD, 1), (45, 11, 5, -.1, TEALD, 1), (51, 16, 6, .1, TEALD, 1),
              (97, 13, 6, -.15, VIOLD, -1), (112, 13, 6, .15, VIOLD, -1), (104, 20, 8, 0, VIOLD, -1), (126, 17, 7, 0, TEALD, -1)):
        crystal(A, a[0], ry, *a[1:])
    # tunnel mouth
    A.rect(10, 226, 26, ry-226, 'night0')
    for i in range(3): A.rect(17+i*2, 230+i*2, 12-i*4, 1, 'night2')
    for x in (10, 32):
        A.rect(x, 226, 4, ry-226, 'dirtD2'); A.rect(x+3, 226, 1, ry-226, 'dirtD')
    A.rect(7, 223, 32, 3, 'dirtD2'); A.rect(7, 223, 32, 1, 'dirt2')
    for i in range(3): A.rect(14+i, 228-i, 2, 1, 'dirtD2'); A.rect(30-i, 228-i, 2, 1, 'dirtD2')
    # cart with violet load
    cx, cy = 63, 230
    for a in ((cx+6, 6, 4, -.2), (cx+16, 6, 4, .2), (cx+11, 8, 5, 0)): crystal(A, a[0], cy, *a[1:], VIOLD)
    for j in range(8):
        k = j//3; A.rect(cx+k, cy+1+j, 22-2*k, 1, 'dirtD2' if j % 3 == 2 else 'dirtD')
    A.rect(cx-1, cy, 24, 1, 'violet3')
    for x in (cx+3, cx+17): A.rect(x, cy+1, 2, 8, 'violet')
    for x in (cx+3, cx+14):
        A.rect(x+1, cy+7, 3, 5, 'night0'); A.rect(x, cy+8, 5, 3, 'night0'); A.px(x+2, cy+9, 'violet3')
    # ground, sleepers, rail
    A.bricks(0, ry+2, W, H-ry-2, 'ink', 'night1')
    for x in range(1, W, 9): A.rect(x, ry+2, 5, 2, 'dirtD2')
    A.rect(0, ry, W, 1, 'violet3'); A.rect(0, ry+1, W, 1, 'night3')
    return A

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'wallpapers')
    l, m = (os.path.join(out, f'crystal-cave-{n}.png') for n in ('lock', 'home'))
    lock().export(l); home().export(m)
    print(check(l, m) or 'check: pass')
