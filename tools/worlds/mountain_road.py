"""Scene 2, mountain-road: a road-bike climb at late dusk. Lock Screen: the climb. Home Screen: same pass, late night, bike parked
in a low strip above and around the dock."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
KODE = os.path.dirname(HERE)
sys.path[:0] = [HERE, KODE]
from kit import *

# own colours (10)
OWN = dict(plum='46306f', plum2='683a75', rose='934a72', rose2='b9626c', amber='d98a5c',
           road='625b8e', roadL='8a82b4', roadD='3d3866', slope='1a3049', pine='12243a')
P.update({k: h(v) for k, v in OWN.items()})

def lerp_pts(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1: return y0+(y1-y0)*(x-x0)/max(1e-6, x1-x0)
    return pts[-1][1] if x > pts[-1][0] else pts[0][1]

def smooth_pts(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            t = (x-x0)/(x1-x0); return y0+(y1-y0)*(t*t*(3-2*t))
    return pts[-1][1]

def crag(pts, seed, amp):
    """angular ridge with small steps, deterministic"""
    r = random.Random(seed); n = [r.choice((-1, 0, 0, 1))*amp for _ in range(W//3+2)]
    keep = {p[0] for p in pts}
    return lambda x: lerp_pts(pts, x)+(0 if any(abs(x-k) < 2 for k in keep) else n[x//3])

# ---- geometry (lock coordinates) -------------------------------------------------
FAR  = [(0, 146), (14, 139), (30, 149), (46, 141), (58, 150), (72, 156), (86, 151), (97, 142), (110, 149), (131, 138)]
MAIN = [(0, 139), (9, 133), (24, 115), (31, 124), (38, 129), (50, 143), (62, 151), (72, 154), (82, 154), (90, 148),
        (99, 139), (106, 135), (115, 126), (122, 133), (131, 141)]
SP3  = [(0, 180), (30, 176), (60, 171), (84, 163), (104, 160), (131, 150)]
SP2  = [(0, 166), (18, 173), (40, 181), (74, 192), (104, 200), (131, 205)]
SP1  = [(0, 237), (40, 230), (74, 222), (104, 208), (131, 200)]
# road centre line, far to near: (x, y, half width x, half height)
ROAD = [(77, 153, 1.2, .8), (70, 156.5, 1.6, .9), (55, 159, 2, 1), (51.5, 160.5, 2.1, 1.1), (51.5, 162, 2.2, 1.2), (55, 163.5, 2.4, 1.3),
        (89, 168, 2.8, 1.6), (94, 169.8, 3, 1.8), (95, 172, 3.2, 1.9), (92, 174.3, 3.2, 2), (87, 176, 3.4, 2.1),
        (33, 184, 3.8, 2.3), (27, 186, 4, 2.4), (25, 188.5, 4.2, 2.6), (27.5, 191, 4.4, 2.8), (34, 193, 4.6, 2.9),
        (103, 207.5, 5.6, 3.5), (110.5, 210.5, 5.8, 3.8), (113.5, 214.5, 6, 4), (111, 219, 6.2, 4.3), (103, 222.5, 6.5, 4.7),
        (60, 233, 7, 5.4), (-8, 247, 7, 6)]
CUT = 14     # index where the road moves on to the nearest hillside

def road_y(x):  # nearest stretch
    a, b, c = ROAD[-3], ROAD[-2], ROAD[-1]
    p, q = (b, c) if x < b[0] else (a, b)
    return p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0])

def between(p, i, t):
    b, c = p[i], p[i+1]
    return [b[k]+(c[k]-b[k])*t for k in range(4)]

def road_mask(Y, pts):
    m = set()
    for i in range(len(pts)-1):
        n = int(abs(pts[i+1][0]-pts[i][0])*2+abs(pts[i+1][1]-pts[i][1])*2)+2
        for j in range(n+1):
            x, y, rx, ry = between(pts, i, j/n); y = Y(y)
            for yy in range(int(y-ry)-1, int(y+ry)+2):
                for xx in range(int(x-rx)-1, int(x+rx)+2):
                    if ((xx-x)/rx)**2+((yy-y)/ry)**2 <= 1: m.add((xx, yy))
    return m

def paint_road(a, m, every, body, light, dark):
    """edges only where the road really ends, so the pieces join without a seam"""
    for x, y in m:
        a.px(x, y, light if (x, y-1) not in every else dark if (x, y+1) not in every else body)

def pine(a, x, y, n, body, lit):
    """pine standing at y, n tiers, lit on the moon side (right)"""
    a.rect(x, y-2, 1, 2, 'pine'); top = y-2-n*3
    a.px(x, top-1, lit)
    for i in range(n):
        for j in range(3):
            w = i+j if i else j
            w = min(w, n+1)
            yy = top+i*3+j
            a.rect(x-w, yy, 2*w+1, 1, body)
            if w: a.px(x+w, yy, lit)
            if w > 2: a.px(x+w-1, yy, lit)

def stone(a, x, y, big=True, lit='cream2', sh='lilac', band='red2'):
    if big:
        a.rect(x, y-5, 3, 6, sh); a.rect(x+1, y-5, 2, 6, lit); a.rect(x, y-3, 3, 1, band); a.px(x, y-5, sh)
    else: a.rect(x, y-1, 1, 2, lit)

def line(a, x0, y0, x1, y1, c, w=1):
    n = int(max(abs(x1-x0), abs(y1-y0))) or 1
    for i in range(n+1): a.rect(round(x0+(x1-x0)*i/n), round(y0+(y1-y0)*i/n), w, w, c)

WHEEL = [(dx, dy) for dx in range(-7, 8) for dy in range(-7, 8)]
def wheel(a, cx, cy, tyre, rim, spoke):
    for dx, dy in WHEEL:
        d = math.hypot(dx, dy)
        if 6.5 <= d < 7.5: a.px(cx+dx, cy+dy, tyre)
        elif 5.5 <= d < 6.5: a.px(cx+dx, cy+dy, rim)
    for i in range(-4, 5):
        if i: a.px(cx+i, cy, spoke); a.px(cx, cy+i, spoke)
    a.rect(cx-1, cy-1, 2, 2, rim)

def bike(a, X, Yb, up, c):
    """road bike heading right. (X, Yb) rear hub; front hub `up` px higher."""
    f = lambda x, y: (X+x, Yb+y-round(up*x/24))
    wheel(a, *f(0, 0), c['tyre'], c['rim'], c['spoke']); wheel(a, *f(24, 0), c['tyre'], c['rim'], c['spoke'])
    R, B, T, HT, HB, F = f(0, 0), f(9, 1), f(6, -9), f(18, -10), f(19, -7), f(24, 0)
    fr = c['frame']
    line(a, *R, *B, fr); line(a, *R, *T, fr); line(a, *B, *T, fr); line(a, *T, *HT, fr)
    line(a, *B, *HB, fr); line(a, B[0], B[1]-1, HB[0], HB[1]-1, fr)
    line(a, *HT, *HB, fr, 2); line(a, HB[0]+1, HB[1]+1, *F, c['fork'])
    x, y = T; line(a, x, y, x-1, y-3, c['fork']); a.rect(x-4, y-4, 7, 1, c['saddle']); a.rect(x-4, y-5, 3, 1, c['saddle'])
    x, y = HT; bar = c['bar']                     # stem and drop bar
    a.rect(x, y-2, 1, 2, bar); a.rect(x, y-3, 6, 1, bar); a.rect(x+6, y-2, 1, 3, bar); a.rect(x+3, y+1, 3, 1, bar)
    x, y = B; a.rect(x-1, y-1, 3, 3, bar); a.px(x, y, fr)
    return f

def rider(a, X, Yb, up):
    f = lambda x, y: (X+x, Yb+y-round(up*x/24))
    bike(a, X, Yb, up, dict(tyre='night0', rim='lilac2', spoke='star2', frame='red', fork='cream', saddle='wood', bar='cream'))
    # near leg, stretched on the down stroke
    line(a, *f(6, -12), *f(12, -7), 'skin', 2); line(a, *f(6, -11), *f(12, -6), 'skin', 2)
    line(a, *f(12, -6), *f(9, 2), 'skin', 2); a.rect(*f(8, 4), 5, 2, 'hair')
    # shorts, shirt, arm, head
    x, y = f(3, -16); a.rect(x, y, 7, 4, 'cream'); a.rect(x+3, y+4, 5, 1, 'cream')
    a.rect(x-2, y+4, 5, 1, 'wood'); a.rect(x-2, y+3, 2, 1, 'wood'); a.rect(x+2, y+5, 1, 3, 'lilac2')  # saddle, seat post
    x, y = f(4, -18); a.rect(x, y, 9, 3, 'blue'); a.rect(x+2, y-2, 11, 3, 'blue'); a.rect(x+4, y-4, 10, 3, 'blue')
    a.rect(x, y+2, 6, 1, 'blue2')
    x, y = f(15, -19); a.rect(x, y+1, 3, 2, 'skin'); a.rect(x+2, y+3, 3, 2, 'skin'); a.rect(x+4, y+5, 3, 2, 'skin')
    x, y = f(7, -21); a.sprite(x, y-10, HERO[:5], HERO_KEY, 2)

CRESCENT = ['......ww...', '.......ww..', '.......cww.', '........ww.', '........cww', '........cww', '........cww',
            '.......ccww', 'w.....ccww.', 'wwccccccww.', '.wwwwwwww..', '...wwwww...']

def small_coin(a, x, y):
    a.rect(x, y+1, 4, 2, 'gold'); a.rect(x+1, y, 2, 4, 'gold'); a.px(x+1, y+1, 'cream'); a.px(x+3, y+2, 'gold2'); a.px(x+2, y+3, 'gold2')

def hut(a, x, y, wall, wallD, roof, win):
    """x left, y ground; 11 wide"""
    a.rect(x+1, y-5, 9, 5, wall); a.rect(x+1, y-5, 3, 5, wallD)
    for i in range(4): a.rect(x+3-i, y-9+i, 5+2*i, 1, roof)
    a.rect(x+8, y-11, 1, 3, wallD); a.rect(x+5, y-4, 2, 2, win)

def summit(a, x, y, c, cD, pole, L):
    """gold pennant on a cairn at the pass"""
    a.rect(x-2, y-1, 5, 2, pole); a.rect(x-1, y-2, 3, 1, pole)
    a.rect(x, y-14, 1, 12, cD)
    for i, w in enumerate((7, 6, 4, 6, 7)): a.rect(x+1, y-14+i, w, 1, c if i < 4 else cD)
    a.rect(x+1, y-14, 1, 4, L); a.px(x, y-15, L)

def layer(a, f, body, edge, Y):
    return a.ridge(lambda x: Y(f(x)), body, edge)

def mountain_faces(a, tops, body, lit, snow, snowD, Y, y1):
    """moonlit right faces and small snow caps on the two peaks"""
    for px_, w, seed, s in ((24, 24, 3, 12), (115, 16, 5, 9)):
        r = random.Random(seed); sx = float(px_); top = tops[px_]
        for y in range(top, y1):
            if (y-top) % 3 == 0 and y > top: sx += r.choice((-1, 1, 2, 2))
            t = 1-max(0, (y-top-10)/(y1-top-10))
            for x in range(int(sx), W if px_ > 60 else 76):
                if y > tops[x] and x < sx+(y-top)*1.15+1: a.dither(x, y, lit, t*1.1)
            if snow and y-top < s:
                jag = (0, 2, 1, 3)
                for x in range(px_-s, px_+s):
                    if y >= tops[x] and y-top < s-jag[(x//2) % 4]-abs(x-px_)*.25: a.px(x, y, snow if x >= sx else snowD)

def brick(a, row, k, body, top=None):
    """recolour one brick of the wall grid (rows of 5 px from y 200, 8 px bricks)"""
    x, y = k*8+(5 if row % 2 else 1), 200+row*5
    a.rect(x, y, 7, 4, body)
    if top: a.rect(x, y, 7, 1, top)
    return x, y

FOSSIL = ['.ccc..c.c...c', 'cc.cc.c.c..cc', 'cccccccccccc.', '.cccc.c.c..cc', '..cc..c.c...c']
FERN = ['...ll...ll...', '..lgg...ggl..', '.lg.ll.ll.gl.', '.g.lgglggl.g.', 'l.lg.ggg.gl.l', '..g...g...g..', '..l..ggg..l..', '.....ggg.....']

def wall_details(a):
    """few, deliberate, clear of the torch and camera buttons"""
    for row, k in ((14, 11), (12, 7)): brick(a, row, k, 'dirt')
    # fish fossil in a wide pale block, two courses high
    a.rect(72, 255, 17, 10, 'dirtD2'); a.rect(73, 255, 15, 9, 'dirt')
    a.sprite(74, 257, FOSSIL, dict(c='cream3'))
    # a missing brick with a fern growing out of it
    x, y = brick(a, 13, 5, 'night1'); a.rect(x, y+3, 7, 1, 'dirtD2'); a.rect(x, y, 1, 3, 'night0')
    a.sprite(x-3, y-5, FERN, dict(l='grass2', g='grassD'))

def lock():
    a = Art('night0', 22); Y = lambda y: y
    a.sky([(0, 'night0'), (18, 'night1'), (60, 'ink'), (84, 'night2'), (102, 'night3'), (116, 'violet'), (125, 'plum'),
           (133, 'plum2'), (140, 'rose'), (147, 'rose2'), (152, 'amber')], band=.8)
    a.stars(34, 0, 72); a.stars(12, 72, 100, ('star1', 'star2')); a.stars(9, 98, 120, ('star2', 'star3'), avoid=[(86, 98, 108, 128)])
    a.plus(57, 106); a.plus(8, 104, 'lilac2')
    a.sprite(91, 112, CRESCENT, dict(w='cream', c='cream2'), flip=True)
    for x, y, w, c in ((40, 128, 21, 'plum2'), (45, 127, 9, 'plum2'), (66, 134, 26, 'rose'), (74, 133, 11, 'rose'), (120, 124, 11, 'plum2')): a.rect(x, y, w, 1, c)
    layer(a, crag(FAR, 7, .8), 'plum2', 'rose', Y)
    t = layer(a, crag(MAIN, 4, .7), 'violet', 'violet3', Y)
    mountain_faces(a, t, 'violet', 'violet2', 'lilac2', 'lilac', Y, 160)
    layer(a, lambda x: smooth_pts(SP3, x), 'hill1', 'hill1e', Y)
    layer(a, lambda x: smooth_pts(SP2, x), 'hill2', 'hill2e', Y)
    for y in range(205, 240):
        for x in range(W): a.dither(x, y, 'slope', (y-205)/22) if a.a[x, y] == P['hill2'] else None
    hut(a, 104, 160, 'dirtD', 'dirtD2', 'night1', 'gold')
    for x, n in ((120, 3), (127, 4)): pine(a, x, int(smooth_pts(SP3, x))+3, n, 'night2', 'hill1e')
    for x, n in ((3, 5), (11, 4)): pine(a, x, int(smooth_pts(SP2, x))+4, n, 'slope', 'hill2e')
    every = road_mask(Y, ROAD)
    paint_road(a, road_mask(Y, ROAD[:10]), every, 'road', 'roadL', 'roadD')
    paint_road(a, road_mask(Y, ROAD[9:CUT+4]), every, 'road', 'roadL', 'roadD')
    layer(a, lambda x: smooth_pts(SP1, x), 'grassD', 'grass3', Y)
    m = road_mask(Y, ROAD[CUT+2:])
    # ground below the road: grass lip, brick retaining wall
    low = [max([y for (xx, y) in m if xx == x] or [0]) for x in range(W)]
    for x in range(W):
        if x > 104: low[x] = max(low[x], round(224-(x-104)*.12)+2)
    b1 = Art('dirt'); b1.bricks(0, 200, W, 84, 'dirt', 'dirt2')
    b2 = Art('dirtD'); b2.bricks(0, 200, W, 84, 'dirtD', 'dirtD2')
    for x in range(W):
        y0 = int(round(smooth_pts(SP1, x))); g = low[x]
        a.rect(x, y0+1, 1, max(0, g-y0), 'grassD')
        brk = min(250, 200+((low[x//8*8]+17-200)//5)*5)  # darker ground behind the torch button
        for y in range(g+1, H): a.px(x, y, (b1 if y < brk else b2).a[x, y])
        a.rect(x, g+1, 1, 2, 'grass'); a.px(x, g+3, 'grass2' if x % 4 else 'dirt2')
    paint_road(a, m, every, 'road', 'roadL', 'roadD')
    pine(a, 124, 212, 7, 'slope', 'grass3')
    summit(a, 78, 153, 'gold', 'gold2', 'night1', 'goldL')
    for x, y in ((62, 191), (46, 187)): small_coin(a, x, y-1)
    # centre dashes, stones
    for x in range(64, 98, 10): a.rect(x, road_y(x), 4, 1, 'lilac')
    for x in (4, 76, 94): stone(a, x, int(road_y(x))+7)
    for x in (38, 58, 78): stone(a, x, int(193+(x-34)*.21)+2, False)
    for x in (65, 77, 89): a.coin(x, int(road_y(x))-15)
    X = 25; gy = road_y(X)
    a.rect(X-6, int(gy)+1, 14, 1, 'roadD'); a.rect(X+18, int(gy)-4, 14, 1, 'roadD')
    wall_details(a)
    rider(a, X, int(gy)-7, 5)
    return a

# ---- Home Screen ------------------------------------------------------------------
H_RIDGE = [(0, 206), (10, 200), (24, 187), (34, 196), (48, 211), (62, 224), (74, 231), (84, 231), (94, 223), (106, 209), (116, 201), (131, 212)]
H_HILL = [(0, 229), (30, 233), (62, 238), (90, 237), (131, 228)]
h_road = lambda x: 245-x*.05     # far road edge, same climb as the Lock Screen

def home():
    a = Art('night0', 22)
    a.sky([(0, 'night0'), (30, 'night1')], band=.8)
    a.stars(26, 0, 150, ('star1', 'star1', 'violet'))
    # last light, only in the pass and only under the labels
    a2 = Art(); a2.sky([(0, 'night1'), (220, 'night1'), (224, 'night3'), (228, 'plum'), (233, 'plum2')], band=.9)
    for y in range(220, 234):
        for x in range(W): a.px(x, y, a2.a[x, y])
    t = a.ridge(crag(H_RIDGE, 4, .7), 'ink')
    for x in range(W):
        a.rect(x, t[x], 1, 1, 'night2' if t[x] < 222 else 'night3')
    a.ridge(lambda x: smooth_pts(H_HILL, x), 'pine', 'hill3')
    pine(a, 122, 240, 5, 'slope', 'hill2e'); pine(a, 111, 241, 3, 'slope', 'hill2e')
    a.rect(77, 231, 5, 2, 'night0'); a.rect(78, 230, 3, 1, 'night0'); a.rect(79, 222, 1, 8, 'dirt2')  # the pass flag, far off
    for i, w in enumerate((5, 3, 5)): a.rect(80, 222+i, w, 1, 'gold2')
    # road, grass lip, wall
    w = Art('night2'); w.bricks(0, 200, W, 84, 'night2', 'night1')
    for x in range(W):
        y = int(round(h_road(x)))
        a.rect(x, y-1, 1, 1, 'grassD'); a.rect(x, y, 1, 10, 'roadD'); a.px(x, y, 'star1'); a.px(x, y+9, 'night2')
        a.rect(x, y+10, 1, 2, 'grassD'); a.px(x, y+12, 'slope' if x % 4 else 'night1')
        for yy in range(y+13, H): a.px(x, yy, w.a[x, yy])
    for x in range(4, W, 14): a.rect(x, h_road(x)+5, 5, 1, 'star1')
    X, Yb = 21, 240
    # milestone, the front wheel rests against it
    x, y = X+33, 231
    a.rect(x+1, y, 6, 1, 'star3'); a.rect(x, y+1, 8, 14, 'star2'); a.rect(x+6, y+1, 2, 14, 'star3'); a.rect(x, y+4, 8, 3, 'red2'); a.rect(x-1, y+15, 10, 1, 'night2')
    a.rect(X-6, Yb+8, 14, 1, 'night1'); a.rect(X+18, Yb+7, 14, 1, 'night1')
    bike(a, X, Yb, 1, dict(tyre='night0', rim='star3', spoke='star1', frame='red2', fork='star3', saddle='dirt', bar='star3'))
    return a

if __name__ == '__main__':
    out = os.environ.get('OUT') or (sys.argv[1] if len(sys.argv) > 1 else None) or os.path.join(HERE, '..', '..', 'wallpapers')
    L, M = (os.path.join(out, 'mountain-road-%s.png' % n) for n in ('lock', 'home'))
    lock().export(L); home().export(M)
    print(check(L, M))
