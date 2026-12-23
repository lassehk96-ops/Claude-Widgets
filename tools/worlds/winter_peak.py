"""Scene 5, winter-peak: snowy summit under northern lights. Writes the lock and home picture.
Usage: python3 scene_5_winter-peak.py [output folder]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import Art, P, W, H, h, HERO, HERO_KEY, BAYER, check

# own colours (10)
P.update({k: h(v) for k, v in dict(
    aurG='5fe0a0', aurT='2fa39c', aurD='245f80', aurV='6a3fa0',
    snow='e4e4f8', snow2='a9abdf', snow3='6f74bd',
    ice='86cbe4', ice2='4b86b8', wine='7d3450').items()})

# Home Screen: the shared drawing parts swap to darker colours from the same palette
DIM = dict(snow='star1', snow2='violet2', ice='hill2e', ice2='hill2',
           dirt='dirtD2', dirt2='night3', dirtD2='night1', gold='dirtD', gold2='dirtD2')

class Scene(Art):
    def __init__(s, dim=False):
        super().__init__('night0', 5); s.dim = dim
    def c(s, c):
        if s.dim and isinstance(c, str): c = DIM.get(c, c)
        return super().c(c)

def aurora(s, foot, height, ramp, seed, x0=0, x1=W, top=100):
    """Hanging curtain: bright foot at y=foot(x), 3 px wide rays whose height swells and sinks in small steps, dithered up through ramp."""
    n = len(ramp)
    for x in range(x0, x1):
        ray = x//3
        swell = .7+.17*math.sin(ray*.31+seed)+.08*math.sin(ray*.62+seed*2.1)   # broad folds
        hh = height*(swell+[0, .05, -.02, .04, .07, .02][(ray+seed) % 6])      # fine steps between rays
        hh *= min(1, (x1-x+2)/14) if x1 < W else 1   # a short curtain thins out instead of being cut
        f = foot(x)
        for y in range(int(max(top, f-hh)), int(f)+1):
            u = (f-y)/hh*n
            u += min(1, max(0, u-.5))*[0, .2, .1, .3, .15][(ray*3+seed) % 5]   # darker gaps between rays
            i = int(u); fr = u-i
            if i >= n: continue
            t = max(0, (fr-.2)/.8)
            if (BAYER[y % 4][x % 4]+.5)/16 < t: i += 1
            if i < n: s.px(x, y, ramp[i])

ZIG = [0, 1, 2, 1, 3, 2, 0, -1, 1, 0, -2, -1, 0, 2, 1, -1]
def mountain(s, px, py, sl, sr, cap, cols, y1, k=1.0):
    """One peak lit from the right. sl/sr = px down per px out; cap = snow depth; cols = snow, snow shade, rock, rock shade, rim"""
    sn, sns, ro, ros, rim = cols
    for x in range(W):
        dx = x-px; top = py+int(abs(dx)*(sr if dx > 0 else sl))
        for y in range(top, y1):
            d = y-py
            lit = dx > ZIG[(d//2) % 16]*k - d*.12
            edge = cap+ZIG[(x*3) % 16]*1.6*k+(3*k if x % 7 < 3 else 0)-abs(dx)*.25
            if d < edge: c = sn if lit else sns
            else: c = ro if lit else ros
            if y == top and d >= edge: c = rim if lit else ro
            s.px(x, y, c)

def pine(s, x, base, tiers, body='night1', sn='snow', sns='snow2', trunk=True):
    """Snowy pine: tiers of 5 rows; snow lies on the right shoulder of every tier."""
    y = base-tiers*4-(2 if trunk else 0)
    if trunk: s.rect(x, base-2, 1 if tiers < 4 else 2, 2, 'dirtD2')
    for t in range(tiers):
        for r in range(5 if t < tiers-1 else 4):
            half = t+r if t < 3 else 2+(t-1)//2+r
            yy = y+t*4+r
            s.rect(x-half, yy, half*2+1, 1, body)
            if r < 3:
                a = max(0, half-1-r//2)
                s.rect(x+a-(1 if r == 0 and half else 0), yy, half-a+1, 1, sn)
                if r > 0: s.rect(x-half, yy, 1 if r == 1 else 2, 1, sns)
    s.px(x, y-1, sn)

def snowcap(s, x, y, w, seed=0, ice=()):
    s.rect(x, y, w, 3, 'snow')
    for i in range(w):
        d = [1, 1, 2, 2, 1, 0, 0, 1, 2, 3, 2, 1, 0][(i+seed) % 13]
        s.rect(x+i, y+2, 1, d, 'snow'); s.px(x+i, y+2+d, 'snow2')
    for ix, il in ice:
        s.rect(x+ix, y+4, 1, il, 'ice'); s.px(x+ix, y+4+il, 'ice2')

def column(s, x, y, w, seed=0, ice=(), left=True):
    """Brick column with snow; lit rim right, shade left."""
    yy = y
    y0 = yy+(252-y) % 5   # courses count from the ground up
    s.rect(x, yy, w, 5, 'dirt'); s.bricks(x, y0, w, 252-y0, 'dirt', 'dirt2')
    s.rect(x, yy, 2 if left else 0, 252-yy, 'dirtD2')
    snowcap(s, x, y, w, seed, ice)

FLAG = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0]   # wave, from the pole outwards
def notch(i, r): return i in (9, 10) and r in (3, 4) or i == 11 and 2 <= r <= 5   # swallowtail

def ledge(s, x, y, w, seed, ice):
    """A stone sticking out of the wall with snow on top and icicles below."""
    s.rect(x, y, w, 3, 'dirtL'); s.rect(x, y+3, w, 1, 'dirtD2')
    s.rect(x-1, y-2, w+2, 2, 'snow'); s.rect(x, y-3, w-3, 1, 'snow')
    for i in range(w+2):
        if (i+seed) % 5 < 3: s.px(x-1+i, y, 'snow2')
    for ix, il in ice:
        s.rect(x+ix, y+4, 1, il, 'ice'); s.px(x+ix, y+4+il, 'ice2')

def lock():
    s = Scene()
    s.sky([(0, 'night0'), (16, 'night1'), (62, 'ink'), (100, 'night2'), (128, 'night3'), (168, 'violet')])
    s.stars(46, 2, 100, ('star1', 'star1', 'star2'), avoid=[(44, 3, 87, 17)])
    s.stars(12, 100, 140, ('star2', 'star3'))
    # northern lights: a faint one behind, the bright one in front
    aurora(s, lambda x: 113+.34*x+3*math.sin(x/6+1), 15, ['aurT', 'aurD', 'aurV'], 3, 0, 39)
    aurora(s, lambda x: 144+7*math.sin(x/17.0)+3*math.sin(x/7.0+1), 36, ['aurG', 'aurT', 'aurT', 'aurD', 'aurV'], 1)
    # 1 far range
    far = ('lilac', 'violet3', 'violet2', 'violet', 'violet3')
    for p in ((8, 163, .8, .7, 9), (66, 158, .8, .8, 11), (124, 160, .7, .8, 10)): mountain(s, *p[:4], p[4], far, 215)
    # 2 the big mountain and its shoulder
    mid = ('snow2', 'snow3', 'hill1e', 'hill1', 'snow3')
    mountain(s, 71, 177, .9, .8, 9, mid, 230)
    mountain(s, 34, 160, 1.15, 1.05, 20, mid, 230)
    # 3 dark forest: plain silhouettes with a moonlit right edge
    for i, x in enumerate(range(-1, W+4, 6)):
        top = 201+[2, 0, 3, 1, -2, 2, 0][i % 7]
        for y in range(top, 216):
            d = y-top; hw = min(d//4+d % 4*2//3, 4)
            s.rect(x-hw, y, hw*2+1, 1, 'hill2')
            if d < 9 and d % 4 == 2: s.rect(x+hw-1, y, 2, 1, 'hill2e')
    s.rect(0, 213, W, 10, 'hill2')
    # 4 snow field with frozen stream
    s.ridge(lambda x: 217-3*math.sin(x/16.0), 'snow3', 'snow2')
    for y in range(216, 250):
        t = (y-216)/33
        cx = 30+(4+9*t)*math.sin(1.2+5.4*t**.7); w = 1+t*8
        a, b = round(cx-w), round(cx+w)
        s.rect(a-1, y, 1, 1, 'snow2'); s.rect(a, y, b-a+1, 1, 'ice2'); s.rect(b, y, 1, 1, 'hill1e')
        if y in (221, 226, 231, 237, 242): s.rect(a+1+w*.4, y, w*.9, 1, 'ice')
    for x, y, w in ((13, 226, 5), (43, 224, 6), (45, 229, 4), (1, 219, 4)): s.rect(x, y, w, 1, 'snow2')   # drifts
    s.rect(2, 240, 11, 1, 'violet3'); pine(s, 7, 240, 6)
    # 5 the climb
    s.bricks(0, 252, W, H-252, 'dirtD', 'dirtD2')
    column(s, 0, 244, 40, 3, left=False)
    column(s, 40, 232, 18, 6, ((4, 3), (13, 2)))
    column(s, 58, 214, 17, 1, ((3, 2), (12, 4)))
    column(s, 75, 196, 17, 9, ((5, 3),))
    column(s, 114, 206, 17, 2, ((11, 3),))
    pine(s, 124, 206, 4)
    # gold block on its own brick pillar
    column(s, 90, 187, 26, 0)
    s.bricks(90, 172, 26, 20, 'gold', 'gold2'); s.rect(90, 192, 26, 2, 'dirtD2')
    s.rect(116, 209, 2, 43, 'dirtD2')
    snowcap(s, 89, 172, 28, 5, ((3, 3), (24, 2)))
    # flag
    s.rect(93, 142, 1, 30, 'wood'); s.px(93, 141, 'gold')
    for i, a in enumerate(FLAG):
        for r in range(8):
            if not notch(i, r):
                s.px(92-i, 143+a+r, 'red' if r < 6 else 'red2')
    # footprints in the snow, one pair per step
    for x, y in ((8, 244), (14, 244), (20, 244), (26, 244), (32, 244), (45, 232), (51, 232), (62, 214), (68, 214), (80, 196), (86, 196)):
        s.rect(x, y, 2, 1, 'snow2')
    # small details on the big wall, kept clear of the camera button
    for x, y, w in ((95, 212, 7), (79, 222, 7), (107, 232, 7), (63, 232, 7), (99, 242, 7)):   # paler bricks
        s.rect(x, y, w, 4, 'dirtL')
    ledge(s, 97, 222, 13, 4, ((2, 3), (5, 5), (8, 2), (11, 4)))
    ledge(s, 77, 236, 10, 8, ((2, 2), (5, 4), (8, 2)))
    # snow blown up against the foot of the wall
    for x, w in ((58, 32), (118, 13)): snowcap(s, x, 250, w, x)
    for x, y in ((47, 219), (63, 201), (80, 175)): s.coin(x, y)
    s.sprite(97, 154, HERO, HERO_KEY, 2)
    s.rect(100, 164, 10, 1, 'red'); s.rect(97, 164, 3, 1, 'red2'); s.rect(95, 165, 3, 1, 'red')   # scarf in the wind
    for x, y in ((12, 108), (40, 118), (70, 112), (118, 126), (22, 150), (54, 172), (122, 178), (82, 134), (10, 190), (58, 196), (124, 196), (28, 206), (86, 166), (66, 146)):
        s.px(x, y, 'snow')
    return s

def home():
    """The same summit after dark: flat night, everything recognisable in the strip below y 222."""
    s = Scene(True)
    s.sky([(0, 'night0'), (20, 'night1'), (176, 'night1'), (214, 'ink')])
    s.stars(40, 2, 140, ('star1',), avoid=[(44, 3, 87, 17)])
    # one broad, very dark ridge
    s.ridge(lambda x: 206-9*math.sin(x/30.0+.4)-3*math.sin(x/11.0), 'night2')
    # low northern light just above the trees
    aurora(s, lambda x: 229+2.2*math.sin(x/15.0+2), 9, ['hill2e', 'hill2', 'hill3'], 1, top=222)
    # forest
    for i, x in enumerate(range(-1, W+4, 6)):
        top = 229+[2, 0, 3, 1, -1, 2, 0][i % 7]
        for y in range(top, 244):
            d = y-top; hw = min(d//4+d % 4*2//3, 4)
            s.rect(x-hw, y, hw*2+1, 1, 'night1')
            if d < 9 and d % 4 == 2: s.rect(x+hw-1, y, 2, 1, 'night3')
    # snow field with the frozen stream
    s.ridge(lambda x: 241-2*math.sin(x/16.0), 'violet2', 'star2')
    for y in range(246, H):
        for x in range(W): s.dither(x, y, 'violet', (y-245)/12)
    for y in range(243, H):
        t = (y-243)/40
        cx = 34+(4+9*t)*math.sin(1.2+5.4*t**.7); w = 1+t*8
        a, b = round(cx-w), round(cx+w)
        s.rect(a-1, y, 1, 1, 'violet3'); s.rect(a, y, b-a+1, 1, 'hill2'); s.rect(b, y, 1, 1, 'night3')
    for x, y, w in ((48, 249, 6), (54, 256, 4), (2, 262, 5), (60, 268, 7), (66, 245, 5), (6, 280, 9)): s.rect(x, y, w, 1, 'violet3')
    pine(s, 9, 250, 6); pine(s, 123, 249, 5); pine(s, 20, 247, 3)
    # the climb, only its top, with the flag planted on it
    s.bricks(75, 260, 17, H-260); s.rect(75, 260, 2, H-260, 'night1'); snowcap(s, 75, 260, 17, 9, ((5, 3),))
    s.bricks(90, 262, 26, H-262); s.rect(90, 262, 2, H-262, 'night1')
    s.bricks(90, 243, 26, 20, 'gold', 'gold2'); s.rect(90, 263, 26, 2, 'night1')
    snowcap(s, 89, 241, 28, 5, ((3, 3), (24, 2)))
    s.rect(93, 222, 1, 19, 'dirtD')
    for i, a in enumerate(FLAG):
        for r in range(8):
            if not notch(i, r): s.px(92-i, 223+a+r, 'red2' if r < 6 else 'wine')
    return s

def main(out):
    a, b = (os.path.join(out, f'winter-peak-{n}.png') for n in ('lock', 'home'))
    lock().export(a); home().export(b)
    return a, b

if __name__ == '__main__':
    a, b = main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'wallpapers'))
    print(check(a, b) or 'check: pass')
