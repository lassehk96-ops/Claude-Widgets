"""Shared toolkit for the five iPhone 16 pixel-art backgrounds.
Art grid: 131 x 284 px, exported x9 to 1179 x 2556 (nearest neighbour).
Every colour is an indexed RGB tuple; no alpha, blur or anti-aliasing."""
import math, random, os
from PIL import Image, ImageDraw
W, H, S = 131, 284, 9
def h(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
P = {k: h(v) for k, v in dict(
  night0='0d0b26', night1='15133a', ink='1d1b45', night2='1f1c50', night3='2c2768', violet='372f7c',
  violet2='433688', violet3='5a4fa6', lilac='8f8acb', lilac2='c4c1ea',
  star1='4a4585', star2='6a64a8', star3='8f8acb', cream='fff6e0', cream2='e3d9b8', cream3='cfc39c',
  hill1='2a2a66', hill1e='3b3f86', hill2='1f3a57', hill2e='2f6b62', hill3='25405a',
  grass='5bd75b', grass2='3baf58', grass3='2f8f5a', grassD='1f6a48', grassL='a4f28c',
  dirt='a8693f', dirt2='84502f', dirtD='7a4a38', dirtD2='5e3830', dirtL='c98a56', wood='8a4b32',
  gold='ffcb3d', gold2='d99a1e', goldL='ffe08a', red='ff6b7a', red2='c9485f', blue='4fb4ff', blue2='2f7fc4',
  skin='ffd2a6', hair='d9803f', white='ffffff').items()}
# keep-calm zones in art px (x0,y0,x1,y1)
LOCK_CLOCK = (12, 26, 119, 72)      # date line + clock: only sky / tiny dim stars
LOCK_WIDGETS = (9, 74, 122, 97)     # accessory widget row: only sky / tiny dim stars
LOCK_ISLAND = (44, 3, 87, 17)
LOCK_BUTTONS = [(14, 252, 33, 272), (98, 252, 117, 272)]  # torch and camera
HOME_CONTENT = (0, 18, 131, 236)    # widgets, icons, labels: low contrast only
HOME_WIDGET_MIN = 17.3             # y 20-146: night1 (#15133A) or darker, stars excepted
HOME_ICON_MIN = 15.4               # y 146-222: night2 (#1F1C50) or darker, stars excepted
HOME_DOCK = (4, 246, 127, 280)
BAYER = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]

class Art:
    def __init__(s, bg='night1', seed=1):
        s.im = Image.new('RGB', (W, H), P.get(bg, bg)); s.a = s.im.load()
        s.d = ImageDraw.Draw(s.im); s.r = random.Random(seed)
    def c(s, c): return P[c] if isinstance(c, str) and c in P else (h(c) if isinstance(c, str) else c)
    def px(s, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H: s.a[x, y] = s.c(c)
    def rect(s, x, y, w, hh, c):
        if w > 0 and hh > 0: s.d.rectangle((int(x), int(y), int(x+w-1), int(y+hh-1)), fill=s.c(c))
    def dither(s, x, y, c, t):
        """set pixel if ordered-dither threshold < t (0..1)"""
        if (BAYER[int(y) % 4][int(x) % 4] + .5) / 16 < t: s.px(x, y, c)
    def sky(s, stops, y0=0, band=.55):
        """stops: [(y, colour), ...]; flat bands joined by dithered transitions"""
        for i, (y, c) in enumerate(stops):
            y2, c2 = stops[i+1] if i+1 < len(stops) else (H, c)
            for yy in range(y, y2):
                t = (yy-y)/max(1, y2-y); t = max(0, (t-(1-band))/band)
                for x in range(W):
                    s.px(x, yy, c)
                    if t > 0: s.dither(x, yy, c2, t)
    def stars(s, n, y0, y1, cols=('star1', 'star2', 'star3'), avoid=()):
        for _ in range(n):
            x, y = s.r.randrange(W), s.r.randrange(y0, y1)
            if any(a <= x <= c and b <= y <= d for a, b, c, d in avoid): continue
            s.px(x, y, s.r.choice(cols))
    def plus(s, x, y, c='cream'):
        for dx, dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1)): s.px(x+dx, y+dy, c)
    def ridge(s, f, body, edge=None, y1=H, edge_h=1):
        """fill below y=f(x); returns list of tops"""
        tops = []
        for x in range(W):
            t = int(round(f(x))); tops.append(t)
            s.rect(x, t, 1, y1-t, body)
            if edge: s.rect(x, t, 1, edge_h, edge)
        return tops
    def disc(s, cx, cy, r, c):
        for y in range(int(cy-r)-1, int(cy+r)+2):
            for x in range(int(cx-r)-1, int(cx+r)+2):
                if (x-cx)**2+(y-cy)**2 <= r*r: s.px(x, y, c)
    def moon(s, cx, cy, r=12):
        s.disc(cx, cy, r, 'cream2')
        for y in range(cy-r, cy+r+1):
            for x in range(cx-r, cx+r+1):
                if (x-cx)**2+(y-cy)**2 <= r*r and (x-cx+r*.3)**2+(y-cy+r*.3)**2 <= r*r: s.px(x, y, 'cream')
        s.rect(cx-r//2, cy-r//2, 3, 2, 'cream3'); s.rect(cx+r//4, cy+2, 4, 3, 'cream3')
    def bricks(s, x, y, w, hh, body='dirt', line='dirt2', bw=8, bh=5):
        s.rect(x, y, w, hh, body)
        for r_, yy in enumerate(range(y, y+hh, bh)):
            s.rect(x, min(yy+bh-1, y+hh-1), w, 1, line)
            for xx in range(x+(bw//2 if r_ % 2 else 0), x+w, bw): s.rect(xx, yy, 1, min(bh, y+hh-yy), line)
    def grass(s, x, y, w):
        s.rect(x, y, w, 2, 'grass')
        for i in range(w): s.px(x+i, y+2, 'grass2' if (i % 4) else 'dirt2')
    def coin(s, x, y):  # 6x6
        s.rect(x+1, y, 4, 6, 'gold'); s.rect(x, y+1, 6, 4, 'gold'); s.rect(x+1, y+1, 1, 4, 'cream'); s.rect(x+4, y+1, 1, 4, 'gold2')
    def sprite(s, x, y, rows, key, k=1, flip=False):
        """rows of characters, key maps char->colour, '.'/' ' transparent, k = scale"""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[::-1] if flip else row):
                if ch in '. ': continue
                s.rect(x+i*k, y+j*k, k, k, key[ch])
    def export(s, path):
        s.im.resize((W*S, H*S), Image.NEAREST).save(path)

HERO_KEY = dict(H='hair', R='red', S='skin', E='ink', B='blue', W='cream')
# canonical figure, drawn at k=2 -> 16 x 18 art px. Feet are at y+18.
HERO = ['..HHHH..', '.HHHHHH.', '.RRRRRR.', '.SSESES.', '.SSSSSS.', 'S.BBBB.S', '.SBBBBS.', '..WWWW..', '..H..H..']

def lum(c):
    v = [(x/255/12.92 if x/255 <= .03928 else ((x/255+.055)/1.055)**2.4) for x in c[:3]]
    return .2126*v[0]+.7152*v[1]+.0722*v[2]
def contrast(c): return 1.05/(lum(c)+.05)   # against white text
def check(lock, home):
    """hard rules; returns list of failures (empty = pass)"""
    bad = []
    for n, p in (('lock', lock), ('home', home)):
        im = Image.open(p).convert('RGB')
        if im.size != (1179, 2556): bad.append(f'{n}: size {im.size}'); continue
        s = im.resize((W, H), Image.NEAREST)
        if s.resize(im.size, Image.NEAREST).tobytes() != im.tobytes(): bad.append(f'{n}: off the 9 px grid')
        nc = len(s.getcolors(99999))
        if nc > 64: bad.append(f'{n}: {nc} colours (max 64)')
        zones = [('clock', LOCK_CLOCK, 4.5, .02), ('widgets', LOCK_WIDGETS, 4.5, .02), ('below widgets', (0, 97, W, 111), 3, .015)] + [('button', z, 4.5, .02) for z in LOCK_BUTTONS] if n == 'lock' else [('content', HOME_CONTENT, 7, .01)]
        for zn, z, mn, tol in zones:
            px = [s.getpixel((x, y)) for y in range(z[1], z[3]) for x in range(z[0], z[2])]
            low = sum(contrast(c) < mn for c in px)/len(px)
            if low > tol: bad.append(f'{n}/{zn}: {low:.1%} of pixels under {mn}:1 against white (max {tol:.0%})')
        if n == 'home':
            # widgets are #1D1B45, so the sky behind them must be clearly darker; icon rows must be near flat
            for zn, y0, y1, mn in (('behind widgets', 20, 146, HOME_WIDGET_MIN), ('behind icons', 146, 222, HOME_ICON_MIN)):
                px = [s.getpixel((x, y)) for y in range(y0, y1) for x in range(W)]
                low = sum(contrast(c) < mn for c in px)/len(px)
                if low > .015: bad.append(f'home/{zn}: {low:.1%} of pixels too light (under {mn}:1 to white, max 1.5%)')
    return bad
