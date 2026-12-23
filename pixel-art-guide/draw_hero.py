"""Draws the 8 x 9 hero from text and saves it sharp. Needs Pillow: pip install pillow"""
from PIL import Image
COLORS = {"H": "#D9803F", "R": "#FF6B7A", "S": "#FFD2A6", "B": "#4FB4FF", "W": "#FFF6E0", "E": "#1D1B45"}
STAND = [
    "..HHHH..",
    ".HHHHHH.",
    ".RRRRRR.",
    ".SSESES.",
    ".SSSSSS.",
    "S.BBBB.S",
    ".SBBBBS.",
    "..WWWW..",
    "..H..H.."
]
JUMP = [
    "..HHHH..",
    ".HHHHHH.",
    ".RRRRRR.",
    "SSSESESS",
    ".SSSSSS.",
    "..BBBB..",
    ".BBBBBB.",
    "..WWWW..",
    ".H....H."
]
SCALE = 40  # always a whole number

def draw(rows):
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                r, g, b = bytes.fromhex(COLORS[c][1:])
                im.putpixel((x, y), (r, g, b, 255))
    return im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)  # NEAREST keeps the edges sharp

if __name__ == "__main__":
    draw(STAND).save("hero-stand.png")
    draw(JUMP).save("hero-jump.png")
