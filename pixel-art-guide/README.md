# Draw a hero in 6 steps

![Standing](hero-stand.png) ![Jumping](hero-jump.png)

1. **Start small.** 8 x 9 pixels.
2. **Fill one shape** in one color.
3. **Add 5 colors.** They are in [`palette.json`](palette.json).
4. **Two dark pixels** and he can see.
5. **Move a few pixels** in a second picture. Switch between the two and he jumps.
6. **Scale up sharp.** Pick "nearest neighbor" and a whole number, so nothing gets blurry.

```
Stand      Jump
..HHHH..   ..HHHH..
.HHHHHH.   .HHHHHH.
.RRRRRR.   .RRRRRR.
.SSESES.   SSSESESS
.SSSSSS.   .SSSSSS.
S.BBBB.S   ..BBBB..
.SBBBBS.   .BBBBBB.
..WWWW..   ..WWWW..
..H..H..   .H....H.
```

H hair, R band, S skin, E eyes, B shirt, W pants. Change the letters in [`draw_hero.py`](draw_hero.py) and run it to get your own figure:

```
pip install pillow
python draw_hero.py
```

# Build a world in 7 layers

1. Sky in 5 dark bands
2. Dots where two bands meet (dithering)
3. Stars and a moon, with light from one side
4. Far hills, close to the sky color
5. Near hills, with one light edge on top
6. One brick, repeated, with grass on top
7. Gold for rewards only

# Ask Claude

> Draw a mountain at night, as pixel art on a 96 x 96 grid. Use only 12 colors. Scale up sharp, no blur. Add a hero who jumps.

Swap the mountain for your own idea.
