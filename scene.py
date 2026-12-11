#!/usr/bin/env python3
"""Render 'The Fridge at 3 A.M.' — the cake on trial.

One frame, one joke: at 3 a.m. the fridge food holds court. The chocolate
cake, a huge bite missing and frosting on its face, wears a sign reading
UNTOUCHED while the milk guard shines a flashlight on it, a pickle
detective inspects the crumbs, and the egg jury gasps.

Rendered at 2x supersampling with PIL vector-style drawing, downscaled to
a crisp 1024x1024 PNG. Deterministic: fixed seed, no network.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2
W = H = 1024
rng = random.Random(300)
img = Image.new("RGB", (W * S, H * S), (10, 14, 38))
d = ImageDraw.Draw(img, "RGBA")
INK = (24, 28, 58)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def rr(x0, y0, x1, y1, r, fill, outline=None, w=4):
    d.rounded_rectangle(box(x0, y0, x1, y1), r * S, fill=fill,
                        outline=outline, width=max(1, int(w * S)))


def ell(x0, y0, x1, y1, fill, outline=None, w=4):
    d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline,
              width=max(1, int(w * S)))


def poly(pts, fill, outline=None, w=4):
    d.polygon([P(x, y) for x, y in pts], fill=fill)
    if outline:
        d.line([P(x, y) for x, y in pts] + [P(*pts[0])], fill=outline,
               width=max(1, int(w * S)), joint="curve")


def line(pts, fill, w=5):
    d.line([P(x, y) for x, y in pts], fill=fill,
           width=max(1, int(w * S)), joint="curve")


def circ(cx, cy, r, fill, outline=None, w=3):
    ell(cx - r, cy - r, cx + r, cy + r, fill, outline, w)


def font(size):
    return ImageFont.truetype(FONT, int(size * S))


def text(cx, cy, s, size, fill=(255, 255, 255), stroke=0, sfill=INK):
    d.text(P(cx, cy), s, font=font(size), fill=fill, anchor="mm",
           stroke_width=int(stroke * S), stroke_fill=sfill)


def vgrad(x0, y0, x1, y1, top, bot):
    for i in range(int(y1 - y0)):
        t = i / max(1, (y1 - y0 - 1))
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([P(x0, y0 + i), P(x1, y0 + i)], fill=c, width=S)


def shadow(cx, cy, rx, ry, a=70):
    ell(cx - rx, cy - ry, cx + rx, cy + ry, (10, 30, 60, a))


def eyes(cx, cy, gap=16, r=7, look=(0, 0), blink=False, worried=False):
    for sgn in (-1, 1):
        ex = cx + sgn * gap
        if blink:
            line([(ex - r, cy), (ex + r, cy)], INK, 4)
        else:
            circ(ex, cy, r + 3, (255, 255, 255), INK, 3)
            circ(ex + look[0], cy + look[1], r - 2, INK)
            circ(ex + look[0] + 2, cy + look[1] - 2, 2, (255, 255, 255))
        if worried:
            line([(ex - 10, cy - 16 - sgn * 3), (ex + 10, cy - 13 + sgn * 3)], INK, 4)


def mouth(cx, cy, kind="smile", w=26):
    if kind == "smile":
        d.arc(box(cx - w / 2, cy - 10, cx + w / 2, cy + 12), 15, 165,
              fill=INK, width=4 * S)
    elif kind == "o":
        ell(cx - 7, cy - 9, cx + 7, cy + 10, (90, 30, 40), INK, 3)
    elif kind == "flat":
        line([(cx - w / 2, cy), (cx + w / 2, cy)], INK, 4)
    elif kind == "wobble":
        pts = [(cx - w / 2 + i * w / 8, cy + (4 if i % 2 else -4)) for i in range(9)]
        line(pts, INK, 4)
    elif kind == "grin":
        d.pieslice(box(cx - w / 2, cy - 12, cx + w / 2, cy + 16), 0, 180,
                   fill=(110, 35, 45), outline=INK, width=3 * S)
        rr(cx - w / 2 + 3, cy - 1, cx + w / 2 - 3, cy + 6, 3, (255, 255, 255))


def cheeks(cx, cy, gap=34):
    for sgn in (-1, 1):
        ell(cx + sgn * gap - 11, cy - 7, cx + sgn * gap + 11, cy + 7, (255, 130, 150, 110))


def arm(x0, y0, x1, y1, color=INK, hand=True):
    line([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + 6), (x1, y1)], color, 7)
    if hand:
        circ(x1, y1, 8, (255, 240, 220), INK, 3)


def feet(cx, cy, gap=24, color=(60, 60, 90)):
    for sgn in (-1, 1):
        ell(cx + sgn * gap - 16, cy - 7, cx + sgn * gap + 16, cy + 8, color, INK, 3)


# ---------- night kitchen backdrop ----------
vgrad(0, 0, W, H, (16, 20, 52), (5, 7, 24))
for _ in range(90):  # distant kitchen sparkle / dust
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    r = rng.uniform(1, 3)
    circ(x, y, r, (180, 210, 255, rng.randint(30, 90)))
# window with moon, top-left corner peeking behind fridge
rr(8, 30, 120, 210, 10, (20, 34, 80), (90, 120, 190), 4)
line([(64, 30), (64, 210)], (90, 120, 190), 4)
line([(8, 120), (120, 120)], (90, 120, 190), 4)
circ(88, 72, 20, (245, 240, 200))
circ(98, 64, 17, (20, 34, 80))
# floor + cold light spill
poly([(0, 950), (W, 950), (W, H), (0, H)], (12, 16, 40))
poly([(150, 965), (850, 965), (980, H), (30, H)], (120, 200, 255, 55))
poly([(230, 965), (770, 965), (870, H), (130, H)], (170, 225, 255, 60))

# ---------- fridge body ----------
shadow(500, 972, 430, 26, 120)
rr(92, 34, 884, 972, 34, (210, 228, 242), INK, 6)          # outer shell
rr(92, 34, 884, 972, 34, None, (255, 255, 255, 90), 3)
# interior cavity
vgrad(128, 74, 848, 936, (215, 245, 255), (120, 190, 225))
rr(128, 74, 848, 936, 22, None, INK, 6)
# side walls shading
poly([(128, 74), (168, 108), (168, 902), (128, 936)], (150, 205, 235, 160))
poly([(848, 74), (808, 108), (808, 902), (848, 936)], (105, 170, 215, 170))
poly([(128, 74), (848, 74), (808, 108), (168, 108)], (235, 252, 255, 200))
# back-wall panel lines + vents
for x in (300, 488, 676):
    line([(x, 112), (x, 900)], (255, 255, 255, 70), 3)
for i in range(5):
    rr(430, 118 + i * 11, 546, 124 + i * 11, 3, (140, 195, 225, 160))
# condensation droplets
for _ in range(70):
    x, y = rng.uniform(150, 830), rng.uniform(95, 920)
    circ(x, y, rng.uniform(1.5, 4), (255, 255, 255, rng.randint(50, 130)))

# fridge lamp + spotlight cone on the cake
glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.polygon([P(448, 96), P(528, 96), P(720, 660), P(260, 660)], fill=(255, 246, 190, 95))
gd.ellipse(box(300, 90, 676, 330), fill=(255, 250, 205, 80))
glow = glow.filter(ImageFilter.GaussianBlur(18 * S))
img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
rr(438, 78, 538, 108, 14, (255, 250, 210), INK, 4)
circ(488, 93, 11, (255, 214, 90), INK, 3)

# clock: 3:00 sharp
circ(212, 168, 47, (255, 255, 255), INK, 6)
circ(212, 168, 38, None, (170, 210, 235), 3)
for a in range(12):
    ang = a * math.pi / 6
    line([(212 + 30 * math.sin(ang), 168 - 30 * math.cos(ang)),
          (212 + 35 * math.sin(ang), 168 - 35 * math.cos(ang))], INK, 3)
line([(212, 168), (212, 140)], INK, 6)       # minute hand up
line([(212, 168), (238, 168)], (220, 60, 80), 7)  # hour hand at 3
circ(212, 168, 6, INK)
text(212, 124, "", 21, (20, 60, 110))

# banner
poly([(330, 128), (646, 128), (628, 172), (348, 172)], (255, 209, 102), INK, 4)
text(488, 150, "THE 3 A.M. COURT", 27, (90, 45, 10))
for bx in (330, 646):
    circ(bx, 128, 6, (220, 60, 80), INK, 3)

# shelves (glass)
def shelf(y):
    rr(140, y, 836, y + 14, 6, (225, 248, 255, 215), (90, 150, 190), 3)
    line([(150, y + 4), (826, y + 4)], (255, 255, 255, 220), 3)
    shadow(488, y + 20, 330, 9, 45)

# ================= TOP SHELF (y surface 318) =================
# sleeping egg carton (the jury, half awake) left
shadow(240, 318, 105, 12)
rr(140, 268, 340, 320, 12, (240, 205, 160), INK, 4)
for i, ex in enumerate((178, 226, 274, 318)):
    ell(ex - 21, 216, ex + 21, 282, (255, 248, 235), INK, 4)
    if i == 1:
        eyes(ex, 248, gap=8, r=4, look=(3, 2))
        mouth(ex, 262, "o", 12)
    elif i == 3:
        eyes(ex, 248, gap=8, r=4, look=(-3, 2))
        mouth(ex, 262, "wobble", 16)
    else:
        eyes(ex, 248, gap=8, r=4, blink=True)
        mouth(ex, 260, "smile", 14)
        text(ex + 24, 214, "z", 18, (70, 110, 190))
rr(140, 282, 340, 320, 10, (225, 185, 135), INK, 4)
text(240, 301, "JURY", 19, (110, 70, 30))
# jam jar witness
shadow(408, 318, 46, 9)
rr(372, 226, 444, 318, 14, (215, 45, 85), INK, 4)
rr(366, 208, 450, 234, 8, (255, 209, 102), INK, 4)
for i in range(6):
    line([(378 + i * 13, 210), (378 + i * 13, 232)], (200, 150, 60), 3)
rr(384, 262, 432, 300, 8, (255, 245, 230), INK, 3)
text(408, 281, "JAM", 17, (180, 30, 70))
eyes(408, 248, gap=12, r=5, look=(4, 3))
arm(376, 282, 344, 262)
arm(440, 282, 472, 258)
# yogurt cup with party hat (came for the show)
shadow(512, 318, 44, 9)
poly([(478, 240), (546, 240), (536, 318), (488, 318)], (140, 200, 255), INK, 4)
rr(472, 226, 552, 246, 8, (255, 255, 255), INK, 4)
poly([(512, 172), (490, 228), (534, 228)], (255, 110, 160), INK, 4)
circ(512, 170, 10, (255, 230, 120), INK, 3)
eyes(512, 272, gap=12, r=5, look=(0, 3))
mouth(512, 290, "grin", 24)
cheeks(512, 286, 26)
# ketchup bottle, arms crossed, unimpressed
shadow(606, 318, 38, 9)
rr(578, 232, 634, 318, 16, (225, 50, 55), INK, 4)
poly([(592, 232), (620, 232), (612, 202), (600, 202)], (225, 50, 55), INK, 4)
rr(596, 186, 616, 206, 5, (255, 240, 220), INK, 3)
rr(582, 268, 630, 304, 8, (255, 245, 230), INK, 3)
text(606, 286, "KETCHUP", 8, (190, 35, 40))
eyes(606, 252, gap=11, r=5, look=(-4, 2))
mouth(606, 264, "flat", 18)
line([(582, 292), (630, 306)], INK, 7)
line([(630, 292), (582, 306)], INK, 7)
# milk guard with flashlight (right, beam hits cake)
shadow(742, 318, 58, 10)
poly([(700, 318), (700, 208), (742, 168), (784, 208), (784, 318)], (250, 252, 255), INK, 5)
poly([(700, 208), (742, 168), (784, 208)], (90, 160, 240), INK, 4)
line([(742, 168), (742, 208)], INK, 3)
rr(706, 238, 778, 300, 10, (90, 160, 240), INK, 3)
text(742, 258, "MILK", 24, (255, 255, 255))
text(742, 284, "GUARD", 15, (220, 240, 255))
# guard cap
poly([(706, 196), (778, 196), (766, 172), (718, 172)], (35, 55, 120), INK, 4)
rr(700, 192, 784, 204, 6, (35, 55, 120), INK, 3)
circ(742, 184, 7, (255, 209, 102), INK, 2)
eyes(742, 224, gap=14, r=6, look=(-4, 4))
mouth(742, 240, "flat", 20)
arm(780, 272, 812, 300)                     # pointing down at cake
# flashlight in left hand, aimed down-left at the cake
arm(704, 272, 664, 306)
poly([(646, 296), (676, 282), (688, 308), (658, 324)], (95, 110, 150), INK, 4)
circ(652, 310, 10, (255, 240, 170), INK, 3)
shelf(318)

# flashlight beam to the cake (over shelf, under characters' faces)
beam = Image.new("RGBA", img.size, (0, 0, 0, 0))
bd = ImageDraw.Draw(beam)
bd.polygon([P(652, 310), P(700, 520), P(520, 620)], fill=(255, 244, 180, 145))
beam = beam.filter(ImageFilter.GaussianBlur(10 * S))
img.paste(Image.alpha_composite(img.convert("RGBA"), beam).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ================= HERO SHELF (y surface 668): the trial =================
# judge: leftover container on a raised stack of books/boxes, left
shadow(222, 668, 92, 12)
rr(150, 622, 296, 668, 8, (120, 90, 200), INK, 4)
text(223, 645, "RECIPES", 16, (255, 255, 255))
rr(160, 584, 286, 624, 8, (70, 170, 160), INK, 4)
text(223, 604, "COOKBOOK", 15, (255, 255, 255))
# container body (judge robe = dark lid)
rr(158, 470, 290, 586, 18, (245, 250, 252), INK, 5)
rr(150, 442, 298, 482, 14, (45, 48, 80), INK, 4)   # judge cap/lid
circ(224, 462, 9, (255, 209, 102), INK, 3)
# spaghetti peeking out
for i in range(7):
    x = 178 + i * 16
    d.arc(box(x - 12, 428, x + 12, 462), 180, 360, fill=(250, 205, 110), width=5 * S)
eyes(224, 512, gap=17, r=7, look=(5, 2), worried=True)
mouth(224, 540, "flat", 30)
cheeks(224, 534, 40)
rr(186, 552, 262, 580, 8, (255, 240, 210), INK, 3)
text(224, 566, "JUDGE", 17, (120, 80, 20))
# gavel raised in left hand
arm(160, 520, 142, 472)
line([(142, 472), (136, 430)], (150, 100, 55), 9)
rr(108, 400, 166, 434, 10, (180, 125, 70), INK, 4)
line([(120, 400), (120, 434)], INK, 3)
line([(154, 400), (154, 434)], INK, 3)
arm(288, 520, 322, 556)

# pickle detective, front-left of cake, magnifying crumbs
shadow(356, 668, 44, 10)
feet(356, 662, 20)
rr(326, 500, 388, 656, 30, (85, 175, 85), INK, 5)
for bx, by in [(342, 540), (372, 566), (346, 604), (374, 628), (360, 520)]:
    circ(bx, by, 5, (60, 140, 65))
# detective hat
ell(318, 478, 396, 506, (120, 85, 55), INK, 4)
rr(334, 446, 382, 492, 12, (150, 110, 70), INK, 4)
rr(334, 476, 382, 492, 6, (90, 60, 35))
eyes(357, 528, gap=13, r=6, look=(6, 5))
mouth(357, 552, "o", 16)
arm(386, 576, 434, 606)
circ(458, 618, 30, (200, 240, 255, 90), INK, 6)   # magnifier
line([(440, 640), (420, 664)], (120, 80, 45), 10)
circ(458, 618, 20, (255, 255, 255, 60))
# crumbs under magnifier
for cx, cy, r in [(446, 640, 7), (470, 648, 9), (458, 630, 5), (484, 636, 6)]:
    circ(cx, cy, r, (120, 70, 40), INK, 2)

# snapshot of the empty shelf so the bite can reveal the real background
bg_snapshot = img.copy()
# ---- THE CAKE (center hero) ----
shadow(560, 672, 185, 16)
ell(398, 634, 722, 684, (235, 245, 255), INK, 5)      # plate
ell(428, 642, 692, 676, (200, 225, 245), None)
# body: chocolate layers
rr(438, 472, 682, 652, 26, (110, 62, 38), INK, 6)
rr(438, 540, 682, 578, 10, (255, 214, 170))
rr(438, 596, 682, 628, 10, (255, 160, 190))
line([(438, 540), (682, 540)], INK, 3)
line([(438, 596), (682, 596)], INK, 3)
# frosting top with drips
rr(438, 448, 682, 512, 24, (255, 240, 245), INK, 5)
for dx, dr in [(462, 20), (506, 26), (552, 19), (596, 25), (640, 20)]:
    circ(dx, 508, dr, (255, 240, 245))
    d.arc(box(dx - dr, 508 - dr, dx + dr, 508 + dr), 20, 160, fill=INK, width=4 * S)
rr(438, 448, 682, 500, 24, (255, 240, 245))
line([(446, 452), (674, 452)], INK, 4)
# THE BITE: scalloped chunk missing top-right, pale interior
for bx, by, br in [(694, 440, 48), (650, 420, 34), (710, 490, 40)]:
    # punch the bite: paste the pre-cake background through a circular mask
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse(box(bx - br, by - br, bx + br, by + br), fill=255)
    img.paste(bg_snapshot, (0, 0), mask)
d = ImageDraw.Draw(img, "RGBA")
for bx, by, br, a0, a1 in [(694, 440, 48, 100, 190), (650, 420, 34, 50, 130), (710, 490, 40, 130, 230)]:
    d.arc(box(bx - br + 7, by - br + 7, bx + br - 7, by + br - 7), a0, a1, fill=(250, 225, 190), width=7 * S)
    d.arc(box(bx - br, by - br, bx + br, by + br), a0, a1, fill=INK, width=4 * S)
# cherries (one survivor, one stem only)
circ(500, 438, 19, (225, 40, 70), INK, 4)
circ(493, 431, 6, (255, 255, 255, 200))
line([(500, 420), (516, 398)], (70, 130, 60), 5)
line([(596, 446), (606, 420)], (70, 130, 60), 5)   # lonely stem
circ(596, 448, 6, (225, 40, 70), INK, 2)
# guilty face: eyes sliding toward the bite, wobbly mouth, sweat
eyes(548, 556, gap=26, r=11, look=(7, -3), worried=True)
mouth(548, 594, "wobble", 44)
cheeks(548, 586, 58)
# frosting moustache (evidence!)
ell(516, 574, 548, 590, (255, 240, 245), INK, 3)
ell(548, 574, 580, 590, (255, 240, 245), INK, 3)
for sx, sy in [(470, 520), (452, 556), (636, 560)]:
    poly([(sx, sy - 14), (sx - 8, sy + 6), (sx + 8, sy + 6)], (140, 215, 255), INK, 3)
# arms up in surrender
arm(442, 560, 398, 500)
arm(678, 560, 724, 498)
# sign around neck: UNTOUCHED
line([(500, 606), (516, 620)], INK, 3)
line([(596, 606), (580, 620)], INK, 3)
rr(440, 618, 656, 664, 10, (255, 250, 235), INK, 5)
text(548, 641, "UNTOUCHED", 29, (200, 40, 60))
# detective magnifier in front, over the crumb evidence
circ(412, 614, 27, (200, 240, 255, 110), INK, 6)
line([(396, 636), (380, 660)], (120, 80, 45), 10)
circ(412, 614, 18, (255, 255, 255, 70))
for cx, cy, r in [(404, 626, 7), (424, 632, 8), (412, 610, 5)]:
    circ(cx, cy, r, (120, 70, 40), INK, 2)
# crumbs trail from cake to the right
for cx, cy, r in [(706, 656, 8), (736, 664, 6), (762, 654, 9), (790, 666, 5)]:
    circ(cx, cy, r, (120, 70, 40), INK, 2)

# cheese witness pointing at cake (right)
shadow(776, 668, 62, 11)
feet(776, 662, 26)
poly([(716, 652), (836, 652), (836, 540)], (255, 200, 70), INK, 5)
for hx, hy, hr in [(796, 612, 15), (818, 578, 11), (762, 632, 10), (822, 632, 8)]:
    circ(hx, hy, hr, (240, 170, 45), INK, 3)
eyes(782, 588, gap=12, r=6, look=(-6, 0))
mouth(782, 614, "o", 18)
arm(742, 616, 700, 588)   # accusing point
# sausage bailiff behind cheese
rr(802, 438, 848, 540, 23, (190, 95, 80), INK, 5)
ell(802, 438, 848, 470, (215, 120, 100), INK, 4)
eyes(825, 484, gap=10, r=5, look=(-4, 3))
mouth(825, 506, "flat", 18)
rr(808, 514, 842, 538, 6, (35, 55, 120), INK, 3)
circ(825, 526, 6, (255, 209, 102), INK, 2)
arm(804, 524, 774, 550)
shelf(668)

# ================= BOTTOM SHELF (y surface 908): the audience =================
# broccoli fan with tiny flag
shadow(228, 908, 62, 11)
feet(228, 902, 24)
poly([(210, 908), (246, 908), (238, 836), (218, 836)], (150, 215, 140), INK, 4)
for bx, by, br in [(228, 792, 52), (182, 818, 38), (274, 818, 38), (204, 766, 36), (254, 766, 36)]:
    circ(bx, by, br, (70, 170, 85), INK, 4)
for bx, by in [(206, 786), (250, 800), (228, 758), (184, 820), (272, 820)]:
    circ(bx, by, 7, (45, 135, 60))
eyes(228, 806, gap=15, r=7, look=(4, -3))
mouth(228, 834, "grin", 30)
cheeks(228, 828, 40)
arm(196, 856, 156, 812)
arm(260, 856, 306, 806)
line([(306, 806), (306, 748)], INK, 5)
poly([(306, 748), (356, 760), (306, 776)], (255, 110, 160), INK, 4)
text(322, 762, "!", 20, (255, 255, 255))
# carrot twins whispering
for cx, flip in [(392, 1), (452, -1)]:
    shadow(cx, 908, 34, 9)
    feet(cx, 902, 16)
    poly([(cx - 26, 790), (cx + 26, 790), (cx, 900)], (250, 140, 50), INK, 5)
    for ly in (822, 848, 872):
        line([(cx - 14 + (ly - 790) // 8, ly), (cx + 8, ly + 4)], (205, 100, 35), 4)
    for a in (-0.5, 0, 0.5):
        line([(cx, 792), (cx + a * 46, 742)], (70, 170, 85), 8)
        circ(cx + a * 46, 740, 9, (85, 190, 95), INK, 3)
    eyes(cx, 816, gap=11, r=5, look=(flip * 4, -2))
    mouth(cx, 838, "o", 14)
arm(416, 836, 440, 820)  # whisper hand between twins
# soda bottle + juice box audience
shadow(548, 908, 40, 9)
rr(518, 788, 578, 908, 20, (60, 180, 200), INK, 5)
poly([(532, 788), (564, 788), (556, 756), (540, 756)], (60, 180, 200), INK, 4)
rr(534, 738, 562, 760, 6, (255, 110, 160), INK, 3)
for bx, by in [(536, 830), (560, 856), (540, 884), (562, 812)]:
    circ(bx, by, 6, (255, 255, 255, 170))
rr(526, 836, 570, 876, 8, (255, 250, 235), INK, 3)
text(548, 856, "FIZZ", 16, (30, 130, 160))
eyes(548, 812, gap=11, r=5, look=(-3, -4))
mouth(548, 826, "grin", 20)
arm(520, 856, 488, 820)
arm(576, 856, 606, 818)
shadow(652, 908, 44, 9)
rr(614, 790, 690, 908, 10, (255, 170, 60), INK, 5)
poly([(614, 790), (652, 762), (690, 790)], (240, 140, 40), INK, 4)
line([(652, 762), (676, 724)], (255, 255, 255), 9)
line([(652, 762), (676, 724)], INK, 3)
circ(652, 848, 24, (255, 120, 60), INK, 4)
text(652, 848, "OJ", 19, (255, 255, 255))
eyes(652, 812, gap=12, r=5, look=(-4, -4))
mouth(652, 828, "o", 14)
# leftover pizza slice asleep in a box (missed everything)
shadow(782, 908, 66, 11)
rr(716, 848, 848, 908, 10, (240, 205, 160), INK, 4)
poly([(736, 852), (828, 852), (782, 768)], (255, 205, 110), INK, 5)
poly([(736, 852), (828, 852), (820, 830), (744, 830)], (225, 165, 85), INK, 4)
for px, py in [(782, 806), (764, 828), (800, 828)]:
    circ(px, py, 11, (215, 70, 70), INK, 3)
eyes(782, 812, gap=11, r=5, blink=True)
mouth(782, 830, "smile", 16)
text(818, 762, "Z", 30, (70, 110, 190))
text(838, 734, "z", 22, (70, 110, 190))
shelf(908)

# crisper drawer strip
rr(150, 922, 826, 934, 6, (160, 215, 240, 200))

# ---------- open door (right edge, perspective) ----------
poly([(884, 60), (992, 108), (992, 924), (884, 972)], (225, 238, 250), INK, 6)
poly([(900, 110), (976, 146), (976, 880), (900, 922)], (190, 222, 244), INK, 4)
for dy in (300, 520, 740):
    poly([(900, dy), (976, dy - 34), (976, dy - 16), (900, dy + 18)],
         (240, 250, 255), INK, 3)
# door bottles (small, watching)
for bx, by, col, lab in [(938, 300, (255, 120, 90), "HOT"), (938, 520, (120, 200, 120), "PEA"),
                          (938, 740, (255, 210, 90), "MUS")]:
    rr(bx - 24, by - 108, bx + 24, by - 18, 12, col, INK, 4)
    rr(bx - 12, by - 132, bx + 12, by - 106, 6, (255, 250, 235), INK, 3)
    eyes(bx, by - 78, gap=9, r=4, look=(-4, 0))
    mouth(bx, by - 60, "o", 12)
    text(bx, by - 34, lab, 13, (255, 255, 255), stroke=2)
# door handle
line([(896, 420), (896, 620)], (140, 165, 195), 12)
line([(896, 420), (896, 620)], INK, 3)

# cold sparkles over hero
for _ in range(26):
    x, y = rng.uniform(160, 840), rng.uniform(120, 900)
    r = rng.uniform(4, 9)
    line([(x - r, y), (x + r, y)], (255, 255, 255, 150), 3)
    line([(x, y - r), (x, y + r)], (255, 255, 255, 150), 3)

out = img.resize((W, H), Image.LANCZOS)
out.save("fridge.png", optimize=True)
print("wrote fridge.png", out.size)
