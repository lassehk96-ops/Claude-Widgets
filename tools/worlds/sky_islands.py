"""Scene 1, sky-islands: floating brick islands at night above a sea of clouds.
Writes ../sky-islands-lock.png and ../sky-islands-home.png (or to the folder in argv[1])."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *

# own colours (max 10)
WAT, WAT2, WAT3 = h('a9dcf5'), h('5f9fd8'), h('3f68ac')     # waterfalls
SHADE = h('43282f')                                       # deepest brick shadow
CL1 = h('4d4299')                                         # lit face of the cloud towers
FAR, FARE = h('3b3482'), 'violet3'                        # farthest islands (edge from the palette)
MID, MIDL, MIDD = h('47458c'), h('625fa8'), h('363473')   # middle islands
MIDG = h('3f8278')                                        # their grass

NEAR = dict(ramp=['dirtL', 'dirt', 'dirt2', 'dirtD', 'dirtD2', SHADE], hi='grassL', g='grass', g2='grass2', g3='grass3',
            root='dirtD', vine='grass3', w=(WAT, WAT2, WAT3), rope='cream3', plank='dirtL', plank2='wood')
FRONT = dict(NEAR, ramp=['dirt2', 'dirtD', 'dirtD', 'dirtD2', 'dirtD2', SHADE], hi='grass2', g='grass3', g2='grassD', g3='grassD', root='dirtD2', vine='grassD')
MIDP = dict(ramp=[MIDL, MID, MID, MIDD, MIDD, MIDD], hi=MIDG, g=MIDG, g2='hill2e', g3='hill2e', root=MIDD, vine='hill2e', w=(WAT2, WAT3, WAT3))


def profile(w, dep, seed, peak=.5):
    """underside depth per column: a taper with stepped, hand-cut teeth"""
    r = random.Random(seed); out = []; i = 0
    while i < w:
        n = r.choice((2, 3, 3, 4)); u = min(1, (i+n/2)/w)
        v = u/peak if u < peak else (1-u)/(1-peak)
        b = 6+(dep-6)*max(0, v)**.85+(r.choice((-3, 0, 0, 2)) if .1 < u < .9 else 0)
        out += [int(b)]*n; i += n
    return out[:w]


def island(a, x, y, w, dep, seed, pal, peak=.5, roots=5, bw=8, bh=5):
    r = random.Random(seed+99); prof = profile(w, dep, seed, peak); ramp = pal['ramp']; tone = {}
    for i in range(w):
        for j in range(prof[i]):
            row = j//bh; off = bw//2 if row % 2 else 0
            k = (row, (i+off)//bw); sx, sy = (i+off) % bw, j % bh
            if k not in tone:
                cx = (k[1]+.5)*bw-off
                tone[k] = max(0, min(4, int(.6+2.7*j/dep+1.5*cx/w+r.choice((-.35, 0, 0, .35)))))
            t = tone[k]
            c = ramp[t]
            if sy == bh-1 or sx == 0: c = next((q for q in ramp[t+1:] if q != ramp[t]), ramp[5])
            if j == prof[i]-1: c = ramp[min(5, t+2)]
            a.px(x+i, y+j, c)
        if i and prof[i-1] < prof[i]:                      # moon side of each tooth
            for j in range(prof[i-1], prof[i]-1): a.px(x+i, y+j, ramp[max(0, tone[(j//bh, (i+(bw//2 if (j//bh) % 2 else 0))//bw)]-1)])
    for n in range(roots):                                 # roots and vines under the edge
        i = int((n+.5)*w/roots)+r.choice((-2, -1, 0, 1)); i = max(1, min(w-2, i)); xx = x+i; L = r.randint(4, 9)
        c = pal['vine'] if n % 3 == 1 else pal['root']
        for j in range(L):
            if j and j % 3 == 0: xx += r.choice((-1, 0, 1))
            a.px(xx, y+prof[i]+j, c)
        if n % 3 == 1: a.px(xx+1, y+prof[i]+L-2, c); a.px(xx-1, y+prof[i]+L-4, c)
    # grass cap, one px overhang, moonlit from the left
    a.rect(x-1, y-1, w+2, 3, pal['g']); a.rect(x-1, y-1, int(w*.62), 1, pal['hi'])
    drip = 0
    for i in range(-1, w+1):
        if (i+1) % 3 == 0: drip = r.choice((0, 1, 1, 2))
        a.rect(x+i, y+1, 1, 1+drip, pal['g2'])
        if i > w*.7: a.px(x+i, y, pal['g2'])
    return prof


def fall(a, x, y, w, y1, pal, seed=0):
    """waterfall over the edge; breaks into drops before the clouds"""
    A, B, C = pal['w']; r = random.Random(seed); ph = [r.randrange(9) for _ in range(w)]
    for yy in range(y, y1):
        for i in range(w):
            t = (yy-y)/(y1-y)
            c = A if i == 0 or (yy+ph[i]) % 9 < 3 else B
            if i == w-1: c = C
            if t > .8 and i in (0, w-1) and (yy+i) % 5 < 2: continue      # only the edges fray, the core stays whole
            a.px(x+i, yy, c)
    a.rect(x-1, y-1, w+1, 1, A); a.px(x-2, y-1, B); a.px(x+w, y-1, B)


MIST = ['......HHHH.......',
        '...HHHHHHBB.HH...',
        '.HHHBBHHBBBHHBBB.',
        'HHBBBBBBBBBBBBBBB',
        '.BBBBLLBBBBBLLBB.',
        '...LL....LLL.....']


def mist(a, cx, y, cols):
    """foam puff where a waterfall meets the clouds, 17 x 6, centred on cx"""
    a.sprite(cx-8, y-3, MIST, dict(zip('HBL', cols)))


def bridge(a, x0, y0, x1, y1, sag, pal):
    n = x1-x0; f = lambda x, s: y0+(y1-y0)*(x-x0)/n+s*4*((x-x0)/n)*(1-(x-x0)/n)
    py = y0; pr = y0-7
    for x in range(x0, x1+1):
        y = round(f(x, sag)); r = round(f(x, sag+1)-7)
        if (x-x0) % 6 == 4: a.rect(x, r, 1, y-r, pal['plank2'])
        for yy in range(min(y, py+(1 if y > py else -1) if y != py else y), y+1): a.px(x, yy, pal['plank'])
        a.rect(x, y+1, 1, 1 if py == y or abs(y1-y0) < 5 else 2, pal['plank2'])
        if (x-x0) % 4 == 3: a.px(x, y, pal['plank2'])
        for yy in range(min(r, pr), max(r, pr-1)+1 if r >= pr else pr): a.px(x, yy, pal['rope'])
        py, pr = y, r
    for x, y in ((x0-1, y0), (x1+1, y1)):
        a.rect(x, y-9, 2, 9, pal['plank2']); a.rect(x, y-9, 1, 9, pal['plank']); a.rect(x, y-10, 2, 1, pal['rope'])


def stars(a, n, y0, y1, cols, seen):
    """single-pixel stars that keep at least 6 px between them"""
    for _ in range(n*20):
        x, y = a.r.randrange(1, W-1), a.r.randrange(y0, y1)
        if all(abs(x-u)+abs(y-v) > 6 for u, v in seen): seen.append((x, y)); a.px(x, y, a.r.choice(cols)); n -= 1
        if not n: return


def step(a, x, y, w, pal, seed):
    island(a, x, y, w, 11, seed, pal, roots=1, bw=6, bh=4)


def clouds(a, y, body, edge, seed, rmin=6, rmax=13, lit=None, amp=3, puffs=2):
    """calm cloud bank: round tops with one thin moonlit rim, plus a few whole, well-spaced puffs inside"""
    r = random.Random(seed); x = -4; top = [H]*W; ds = []
    while x < W+10:
        R = r.uniform(rmin, rmax); ds.append((round(x), round(y+R*.8+r.uniform(-amp, amp)), R)); x += R*r.uniform(1.15, 1.45)+2
    for cx, cy, R in ds:
        for xx in range(max(0, int(cx-R)), min(W, int(cx+R)+1)):
            top[xx] = min(top[xx], cy-int(math.sqrt(max(0, R*R-(xx-cx)**2))))
    top = [min(t, int(y+rmax*.7)) for t in top]
    for x in range(W): a.rect(x, top[x], 1, H, body)
    for cx, cy, R in ds:                                   # rim: crown and left shoulder of each round top
        for x in range(max(0, int(cx-R*.7)), min(W, int(cx+R*.3)+1)):
            t = cy-int(math.sqrt(max(0, R*R-(x-cx)**2)))
            if t == top[x]: a.rect(x, t, 1, max(1, min(2, (top[x-1] if x else t)-t)), edge)
    if not lit: return
    step_ = W/puffs; o = r.uniform(.2, .8)
    for i in range(puffs):                                 # inner puffs: soft two-lobed caps, no outlines
        R = r.randint(5, 7); cx = int((i+o)*step_+r.uniform(-5, 5)); cy = int(y+rmax*.7+R+1+r.randint(0, 2))
        for px_, py, q in ((cx, cy, R), (cx+R, cy+2, R-2)):
            for yy in range(py-q, cy):
                for xx in range(px_-q, px_+q+1):
                    if (xx-px_)**2+(yy-py)**2 <= (q+.3)**2 and yy < cy-R//2+1: a.px(xx, yy, lit)


def moon(a, cx, cy, r=14):
    q = (r-.35)**2
    for y in range(cy-r, cy+r+1):
        for x in range(cx-r, cx+r+1):
            if (x-cx)**2+(y-cy)**2 <= q:
                a.px(x, y, 'cream' if (x-cx+4)**2+(y-cy+4)**2 <= q else 'cream2')
    for x, y, w, hh in ((-7, -7, 3, 2), (4, 2, 4, 3), (5, -7, 2, 1), (-2, 7, 2, 1), (-3, -1, 2, 2)): a.rect(cx+x, cy+y, w, hh, 'cream3')


def tuft(a, x, y, c, c2):
    for dx, hh in ((0, 2), (1, 4), (2, 3), (3, 1)): a.rect(x+dx, y-hh, 1, hh, c if dx < 2 else c2)


def tree(a, x, y, pal=('grass2', 'grass3', 'grassD', 'wood', 'dirtD2')):
    """small round tree; x = trunk left, y = ground"""
    L, M, D, T, T2 = pal
    a.rect(x, y-8, 1, 8, T); a.rect(x+1, y-8, 2, 8, T2)
    for cx, cy, R in ((x+1, y-14, 6.4), (x-4, y-10, 4.3), (x+6, y-10, 4.3)): a.disc(cx, cy, R, D)
    for cx, cy, R in ((x, y-15, 5.2), (x-5, y-11, 3.2), (x+5, y-11, 3)): a.disc(cx, cy, R, M)
    for cx, cy, R in ((x-1, y-17, 2.9), (x-6, y-12, 1.5)): a.disc(cx, cy, R, L)


def hut(a, x, y):
    """small house far off; the lit window is the only gold on it"""
    a.rect(x+1, y-5, 9, 5, MID); a.rect(x+1, y-5, 1, 5, MIDL); a.rect(x+8, y-5, 2, 5, MIDD); a.rect(x+3, y-4, 2, 2, 'gold')
    a.rect(x+8, y-12, 2, 5, MIDD); a.px(x+8, y-12, MIDL)
    for j in range(5): a.rect(x+4-j, y-10+j, 3+2*j, 1, MIDD); a.px(x+4-j, y-10+j, MIDL)


def goldblock(a, x, y, w, hh):
    a.rect(x, y, w, hh, 'gold'); a.rect(x, y, w, 2, 'cream')
    for i in range(0, w, 2): a.px(x+i, y+2, 'goldL')
    a.rect(x, y+hh-1, w, 1, 'gold2'); a.rect(x+w-1, y+2, 1, hh-2, 'gold2'); a.rect(x, y+2, 1, hh-3, 'goldL')
    a.rect(x+1, y+6, w-2, 1, 'gold2'); a.rect(x+6, y+3, 1, 3, 'gold2'); a.rect(x+12, y+3, 1, 3, 'gold2'); a.rect(x+3, y+7, 1, 4, 'gold2'); a.rect(x+10, y+7, 1, 4, 'gold2')


def lock(out):
    a = Art('night0', 7)
    a.sky([(0, 'night0'), (30, 'night1'), (76, 'night2'), (122, 'night3'), (178, 'violet'), (215, 'violet2')])
    big = [(74, 107), (118, 118), (9, 141), (62, 130)]
    seen = big+[(90, y) for y in range(140, 170, 4)]+[(82, 152), (98, 152)]
    stars(a, 34, 0, 98, ('star1', 'star1', 'star2'), seen); stars(a, 22, 98, 158, ('star1', 'star2', 'star3'), seen)
    for x, y in big: a.plus(x, y)
    # moon and its halo
    mx, my = 33, 127
    for y in range(104, 151):
        for x in range(W):
            d = math.hypot(x-mx, y-my)
            if d < 18.6: a.px(x, y, 'violet')
            elif d < 22.6: a.px(x, y, 'violet' if (x+y) % 2 else 'night3')
    moon(a, mx, my)
    # farthest islands
    farp = dict(ramp=[FAR]*6, hi=FARE, g=FARE, g2=FAR, g3=FAR, root=FAR, vine=FAR)
    island(a, 100, 131, 15, 10, 4, farp, roots=2); island(a, 3, 158, 21, 13, 5, farp, roots=2)
    # cloud towers
    clouds(a, 186, 'violet2', 'violet3', 3, 9, 18, lit=CL1, amp=8)
    # middle island with a hut
    island(a, 107, 156, 30, 24, 8, MIDP, .45, roots=4, bw=6, bh=4); hut(a, 116, 155); fall(a, 127, 156, 3, 222, MIDP, 2)
    clouds(a, 209, 'violet', 'violet3', 21, 7, 13, lit='violet2')
    a.rect(125, 208, 6, 2, 'violet3'); a.rect(126, 207, 5, 1, 'star3')   # its foam
    # play field
    island(a, -5, 199, 41, 33, 12, NEAR, .45, roots=6); fall(a, 27, 199, 5, 235, NEAR, 5)
    island(a, 66, 179, 50, 38, 17, NEAR, .5, roots=7); fall(a, 106, 179, 5, 228, NEAR, 9)
    bridge(a, 36, 198, 64, 178, 3, NEAR)
    tree(a, 10, 198)
    tuft(a, 21, 198, 'grass', 'grass2'); tuft(a, 72, 178, 'grass', 'grass2'); tuft(a, 101, 178, 'grass2', 'grass3')
    step(a, 46, 214, 10, NEAR, 31); step(a, 64, 226, 11, NEAR, 33)
    # figure on the gold block
    goldblock(a, 82, 166, 16, 12); a.sprite(82, 148, HERO, HERO_KEY, 2)
    for x, y in ((40, 176), (47, 165), (56, 157), (67, 152)): a.coin(x, y)
    # sea of clouds, front island between the banks
    clouds(a, 231, 'night3', 'violet3', 41, 7, 13, lit='violet')
    foam = ('lilac2', 'lilac', 'violet3'); mist(a, 29, 234, foam); mist(a, 108, 228, foam)
    island(a, 82, 237, 54, 46, 23, FRONT, .6, roots=4); tuft(a, 90, 236, 'grass3', 'grassD'); tuft(a, 120, 236, 'grass3', 'grassD')
    clouds(a, 249, 'night2', 'violet', 52, 10, 16, lit='night3'); clouds(a, 267, 'night1', 'night3', 63, 11, 17)
    a.export(out)


def home(out):
    a = Art('night0', 11)
    a.sky([(0, 'night0'), (40, 'night1'), (150, 'night1'), (214, 'night2')])
    stars(a, 30, 0, 144, ('star1', 'night3', 'star1'), [])
    dim = dict(ramp=['dirtD', 'dirtD2', 'dirtD2', SHADE, SHADE, SHADE], hi='grass3', g='grassD', g2='hill2', g3='hill2', root=SHADE, vine='hill2',
               w=(WAT3, 'hill1e', 'hill1'), rope='star3', plank='dirt2', plank2='dirtD')
    clouds(a, 252, 'night3', 'violet', 21, 8, 13)
    island(a, -5, 242, 41, 30, 12, dim, .45, roots=0); fall(a, 27, 242, 5, 268, dim, 5)
    island(a, 82, 240, 56, 34, 17, dim, .5, roots=0)
    bridge(a, 36, 241, 80, 239, 3, dim)
    tree(a, 10, 241, ('grass3', 'grassD', 'hill2', 'dirtD', 'dirtD2'))
    tuft(a, 92, 239, 'grass3', 'grassD'); tuft(a, 121, 239, 'grass3', 'grassD')
    clouds(a, 267, 'night2', 'night3', 52, 8, 14); clouds(a, 277, 'night1', 'night2', 63, 9, 15)
    a.export(out)


if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'wallpapers')
    L, M = os.path.join(o, 'sky-islands-lock.png'), os.path.join(o, 'sky-islands-home.png')
    lock(L); home(M); print(check(L, M) or 'check: pass')
