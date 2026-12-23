"""Scene 3, sleep-camp: asleep by the campfire at a still forest lake (sleep and recovery).
Writes sleep-camp-lock.png and sleep-camp-home.png one folder up, or into the folder given as argument."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
# own colours (at most 10)
OWN = dict(pine='0f1a33', pineL='1f4a52', pine2='17294a', lake='262260', glint='4a49a0', pine1='14263e',
           flame='f0743c', flame2='ffae57', wallD='5a3340', bank='1b3350')
P.update({k: h(v) for k, v in OWN.items()})
MX, MY = 86, 125                       # moon
GY = 238                               # top of the camp ledge
FX = 41                                # campfire centre

def pine(a, cx, top, base, hw, tiers, body, edge, side=1, trunk=None, boughs=False):
    """layered pine; the lower half of each tier is moonlit on `side` (+1 right, -1 left)"""
    if trunk: a.rect(cx-1, base-6, 3, 6, trunk)
    n = base-(5 if trunk else 2)-top
    weights = [i+4 for i in range(tiers)]; tot = sum(weights); acc = 0
    a.px(cx, top-1, body); a.px(cx, top-2, body)
    for i in range(tiers):
        ya = top+round(n*acc/tot); acc += weights[i]; yb = top+round(n*acc/tot)
        w1 = hw*(i+1.2)/(tiers+.2); w0 = 0 if i == 0 else w1*.38
        for y in range(ya, yb):
            t = (y-ya)/max(1, yb-ya-1); w = int(round(w0+(w1-w0)*t**1.1))
            a.rect(cx-w, y, 2*w+1, 1, body)
            if edge and w > 0 and t > .3: a.px(cx+side*w, y, edge)
        w = int(round(w1))
        if w > 3:                                                # drooping tips and a lit underside bough
            for q in (w, w-1, w-4, -w, -w+1, -w+4): a.px(cx+q, yb, body)
            if edge: a.px(cx+side*w, yb, edge)
            if boughs and w > 5:
                for q in range(min(5, w//2)): a.px(cx+side*(w-3-q), yb-1-q//2, 'pine2')

def far_trees(a, base):
    """two rows of small pines on the far shore"""
    r = random.Random(33)
    for lift, body, edge, hts in ((6, 'hill1', 'hill1e', (12, 20)), (0, 'pine2', 'pineL', (9, 17))):
        x = -3
        while x < W+4:
            hh = r.randint(*hts); valley = 1-.35*max(0, 1-abs(x-74)/34)
            hh = int(hh*valley); a.rect(x-5, base-lift-2, 12, lift+2, body)
            pine(a, x, base-lift-hh, base-lift+1, max(3, hh//4+1), 3, body, edge, 1 if x < MX else -1)
            x += r.randint(5, 8)
        a.rect(0, base-lift, W, lift, body)

def lake(a, y0, y1, moon):
    a.rect(0, y0, W, y1-y0, 'lake')
    for y in range(y0, y1):                                      # shore reflection, then open water
        t = (y-y0)/(y1-y0)
        for x in range(W):
            if t < .4: a.dither(x, y, 'pine2', 1.05-t*2.5)
            elif t > .5: a.dither(x, y, 'night3', (t-.5)*2)
    a.rect(20, y0, 88, 1, 'glint')
    for x, y, w in ((52, 4, 7), (66, 9, 5), (106, 7, 6), (59, 15, 9), (102, 17, 7), (63, 24, 6), (108, 26, 5), (20, 6, 5), (98, 12, 4), (70, 20, 5)):
        if y0+y < y1: a.rect(x, y0+y, w, 1, 'glint')
    if moon:                                                     # broken moon path
        rows = [(2, 7, 0), (4, 13, 1), (5, 5, -5), (7, 17, 0), (9, 11, 2), (10, 5, -6), (12, 15, -1), (14, 8, 3),
                (16, 12, -2), (18, 5, 4), (19, 7, -3), (21, 9, 1), (24, 5, -1), (27, 6, 2), (30, 3, 0)]
        for dy, w, o in rows:
            if y0+dy >= y1: break
            x = MX+o-w//2
            a.rect(x-2, y0+dy, w+4, 1, 'violet3'); a.rect(x, y0+dy, w, 1, 'cream' if dy < 15 else 'cream2')
            if w > 10: a.rect(x+w//3, y0+dy, 2, 1, 'violet3')

def cabin(a, x, y, smoke=True):
    """x = left wall, y = ground. 26 wide."""
    w, hh = 25, 14
    ch = 14 if smoke else 10
    a.rect(x+4, y-hh-ch, 4, ch-5, 'wallD'); a.rect(x+7, y-hh-ch, 1, ch-5, 'dirtD'); a.rect(x+3, y-hh-ch-1, 6, 1, 'violet3')
    for q, z, n in ((5, 18, 1), (6, 22, 2), (4, 27, 3), (6, 33, 2)) if smoke else ():                     # smoke
        a.rect(x+q, y-hh-z, n, 1, 'violet3'); a.rect(x+q-1, y-hh-z+1, n+2, 1, 'violet2')
    a.rect(x, y-hh, w, hh, 'dirtD')
    for yy in range(y-hh+2, y, 3): a.rect(x, yy, w, 1, 'wallD')
    a.rect(x, y-hh, 1, hh, 'wallD'); a.rect(x+w-1, y-hh, 1, hh, 'dirt2')
    for i in range(10):                                          # roof
        a.rect(x-3+i, y-hh-i, w+6-2*i, 1, 'night3' if i % 3 else 'ink')
    a.rect(x+6, y-hh-10, w-12, 1, 'violet3')
    for i in range(10): a.px(x+w+2-i, y-hh-i, 'violet3')
    a.rect(x-3, y-hh+1, w+6, 1, 'night0')
    a.rect(x+4, y-10, 6, 10, 'night0'); a.rect(x+5, y-9, 4, 9, 'wallD'); a.px(x+8, y-5, 'dirtL')   # door
    a.rect(x+13, y-11, 8, 8, 'wallD'); a.rect(x+14, y-10, 6, 6, 'gold')                            # lit window
    a.rect(x+14, y-10, 6, 1, 'goldL'); a.rect(x+16, y-10, 1, 6, 'dirt2'); a.rect(x+14, y-8, 6, 1, 'dirt2')

def tuft(a, x, y, c, c2):
    for dx, hh in ((0, 2), (1, 4), (2, 1), (3, 3), (4, 2)): a.rect(x+dx, y-hh, 1, hh, c if dx % 2 else c2)

def ledge(a, x, y, w):
    a.bricks(x, y, w, H-y)
    for yy in range(max(252, y), H):                                     # deeper, darker courses
        for xx in range(x, x+w):
            if 0 <= xx < W: a.px(xx, yy, 'dirtD' if a.a[xx, yy] == P['dirt'] else 'dirtD2')
    a.grass(x, y, w)

def fire(a, cx, y):
    rows = ['.....r.....', '.....r.....', '....rf..r..', '..r.rff....', '....fffr...', '...rffffr..', '..rfFFffr..', '..rfFFFfr..',
            '.rffFcFFfr.', '.rfFFccFfr.', '.rfFcccFfr.', '..rfFccFr..']
    a.sprite(cx-5, y-14, rows, dict(r='red2', f='flame', F='flame2', c='cream'))
    a.rect(cx-6, y-2, 13, 2, 'wood'); a.rect(cx-7, y-1, 3, 1, 'dirtL'); a.rect(cx+5, y-1, 3, 1, 'dirtL')
    a.rect(cx-3, y-2, 7, 1, 'flame')
    for x, y2 in ((cx+3, y-18), (cx-3, y-21)): a.px(x, y2, 'flame')

def head(a, x, y):
    """HERO rows 0-4 at k=2, upright, facing the fire; the open eyes become two flat closed lids"""
    rows = [r.replace('E', 'S') for r in HERO[:5]]
    a.sprite(x-2, y, rows, HERO_KEY, 2, flip=True)
    for q in (1, 6): a.rect(x+q, y+7, 3, 1, 'ink')

def bag(a, x, y, w):
    """sleeping bag, foot end left at x, open end at x+w, lying on y"""
    tops = lambda i: 9 if i < 1 else 11 if i < 6 else 9 if i < 10 else 10 if i < 15 else 11
    for i in range(w):
        t = tops(i); a.rect(x+i, y-t, 1, t, 'blue2'); a.rect(x+i, y-t, 1, 2 if t > 9 else 1, 'blue')
    for q in range(9, w-3, 7): a.rect(x+q, y-7, 1, 5, 'violet2')
    a.rect(x+1, y-1, w-1, 1, 'violet2'); a.px(x, y-1, 'bank')
    a.rect(x, y-9, 1, 8, 'flame2'); a.rect(x+1, y-11, 4, 1, 'flame2'); a.rect(x+1, y-10, 1, 9, 'flame')      # fire side

def sleeper(a, x, y):
    """asleep on his back, head propped up at the right. y = ground"""
    a.rect(x+26, y-12, 20, 12, 'lilac2'); a.rect(x+28, y-14, 16, 2, 'lilac2'); a.rect(x+46, y-10, 1, 8, 'lilac2')
    a.rect(x+26, y-1, 20, 1, 'lilac'); a.rect(x+44, y-10, 1, 8, 'lilac')
    head(a, x+29, y-18)
    bag(a, x, y, 27)
    a.rect(x+26, y-8, 16, 8, 'blue2'); a.rect(x+42, y-7, 1, 6, 'blue2'); a.rect(x+25, y-8, 17, 2, 'blue')   # turned-down edge
    a.rect(x+26, y-1, 16, 1, 'violet2')

WARM = dict(dirt='dirtL', dirt2='dirt', dirtD='dirt', grass2='grass', grass='grassL', bank='dirtD2', hill2='dirtD2',
            hill2e='dirt', dirtD2='dirt2', grass3='grass', grassD='grass3', wallD='dirt2')
def firelight(a, cx, cy):
    """three hard steps of light, ordered dither, only on surfaces"""
    m = {P[k]: P[v] for k, v in WARM.items()}; src = a.im.copy().load()
    for y in range(cy-26, cy+18):
        for x in range(cx-32, cx+33):
            if not (0 <= x < W and 0 <= y < H): continue
            d = (((x-cx)*.85)**2+((y-cy)*1.15)**2)**.5
            t = 1 if d < 8 else .5 if d < 14 else .19 if d < 20 else 0
            c = src[x, y]
            if c == P['bank']: t = min(t, .5) if d < 11 else .25 if d < 17 else 0
            if t and c in m: a.dither(x, y, m[c], t)

def firefly(a, x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): a.px(x+dx, y+dy, 'grass3')
    a.px(x, y, 'grassL')

def world(a, dy=0, lock=True):
    Y = lambda y: y+dy
    # mountains
    a.ridge(lambda x: Y(157)+7*math.sin(x/17+.6)+3*math.sin(x/7.3), 'violet', 'violet2')
    far_trees(a, Y(180)); lake(a, Y(180), Y(216), lock)
    # near bank with cabin
    pine(a, 21, Y(162), Y(214), 8, 6, 'pine2', 'pineL', 1, 'wallD')
    pine(a, 109, Y(170), Y(219), 8, 6, 'pine2', 'pineL', -1, 'wallD')
    a.ridge(lambda x: Y(211)+4*(1-math.cos((x-36)/19)) if x < 100 else Y(211)+4*(1-math.cos(64/19))-(x-100)*.22, 'bank', 'hill2e')
    cabin(a, 29, Y(213))
    for x, y in ((62, 219), (92, 220), (74, 226), (100, 227)): tuft(a, x, Y(y), 'hill2e', 'pineL')
    # camp ledge
    ledge(a, 0, Y(GY), W)
    ledge(a, 0, Y(GY-7), 17); ledge(a, 114, Y(GY-6), 17)

def frame(a, dy=0):
    for x in (0, 120): a.rect(x, 178+dy, 11, GY-12-178, 'pine1')     # no stray lake pixels between the trunks
    pine(a, 14, 146+dy, GY-7+dy, 11, 8, 'pine1', 'pineL', 1, 'wallD', True)
    pine(a, 1, 106+dy, GY-7+dy, 16, 11, 'pine', 'pineL', 1, 'wallD', True)
    pine(a, 118, 154+dy, GY-6+dy, 10, 7, 'pine1', 'pineL', -1, 'wallD', True)
    pine(a, 130, 112+dy, GY-6+dy, 15, 10, 'pine', 'pineL', -1, 'wallD', True)

def lock(path):
    a = Art('night0', 3)
    a.sky([(0, 'night0'), (14, 'night1'), (62, 'night2'), (112, 'night3'), (168, 'violet')])
    a.stars(42, 2, 104, cols=('star1', 'star1', 'star2'), avoid=[LOCK_ISLAND]); a.stars(16, 104, 146, avoid=[(MX-14, MY-14, MX+14, MY+14)])
    for x, y in ((36, 112), (57, 128), (108, 106)): a.plus(x, y)
    nubs = [(MX+q*12, MY) for q in (-1, 1)]+[(MX, MY+q*12) for q in (-1, 1)]; old = [a.a[p] for p in nubs]
    a.moon(MX, MY, 12)
    for p, c in zip(nubs, old): a.a[p] = c                       # rounder rim, no single-pixel nubs
    world(a); frame(a)
    fire(a, FX, GY); sleeper(a, 54, GY); firelight(a, FX, GY-5)
    for x, y in ((64, 208), (100, 213), (73, 196)): firefly(a, x, y)
    a.export(path)

def home(path):
    a = Art('night0', 3)
    a.sky([(0, 'night0'), (24, 'night1'), (150, 'night1'), (222, 'night2')])
    a.stars(34, 2, 146, cols=('star1',)); a.stars(5, 146, 200, cols=('night3',))
    sky = a.im.copy().load()
    # low strip: far shore, lake, bank with cabin, pines at the edges. Horizon y 235, cabin foot y 247
    r = random.Random(12)
    a.ridge(lambda x: 227+3*math.sin(x/15+1.2)+1.5*math.sin(x/6), 'violet', 'violet2')
    for x in range(-2, W+5, 7):
        pine(a, x, 235-r.randint(7, 12), 236, 3, 3, 'pine2', 'pineL', 1 if x < MX else -1)
    a.rect(0, 233, W, 2, 'pine2')
    a.rect(0, 235, W, 20, 'lake'); a.rect(0, 235, W, 1, 'violet3')
    for x, y, w in ((62, 238, 6), (70, 241, 8), (100, 239, 6), (64, 244, 5), (104, 243, 5)): a.rect(x, y, w, 1, 'violet3')
    for y, w, o in ((236, 9, 0), (238, 13, 1), (240, 7, -1), (242, 10, 1), (244, 5, 0)): a.rect(MX+o-w//2, y, w, 1, 'lilac')
    a.ridge(lambda x: 246+1.6*(1-math.cos((x-40)/15)), 'bank', 'hill2e')
    for x, y in ((66, 251), (94, 251)): tuft(a, x, y, 'hill2e', 'pineL')
    pine(a, 21, 224, 247, 6, 4, 'pine1', 'pineL', 1); pine(a, 111, 225, 250, 6, 4, 'pine1', 'pineL', -1)
    cabin(a, 30, 247, smoke=False)
    ledge(a, 0, 262, W)
    pine(a, 6, 212, 262, 13, 6, 'pine', 'pineL', 1, None); pine(a, 126, 214, 262, 13, 6, 'pine', 'pineL', -1, None)
    # night falls: the strip moves toward deep indigo, still a flat indexed palette
    keep = {P['gold']: h('b98a3a'), P['goldL']: h('c99b4c')}
    p = a.a; base = P['night1']
    for y in range(H):
        for x in range(W):
            c = p[x, y]
            if c == sky[x, y]: continue
            t = .22 if y < 222 else .6 if y < 252 else .45       # above the strip only a dark edge shape remains
            p[x, y] = keep.get(c) or tuple(round(b+(v-b)*t) for v, b in zip(c, base))
    a.export(path)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'wallpapers')
    L, M = (os.path.join(out, f'sleep-camp-{n}.png') for n in ('lock', 'home'))
    lock(L); home(M); print(check(L, M) or 'check: pass')
