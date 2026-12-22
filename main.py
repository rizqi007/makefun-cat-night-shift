#!/usr/bin/env python3
"""Cat night-shift convenience-store cashier, 1024x1024 PNG.
Pure stdlib: geometric primitives + 2x supersampling + hand-encoded PNG.
"""
import zlib, struct, math, os

S = 2                 # supersampling factor
W = H = 1024
IW, IH = W * S, H * S
buf = bytearray(IW * IH * 3)

def put(x, y, c):
    if 0 <= x < IW and 0 <= y < IH:
        i = (y * IW + x) * 3
        buf[i], buf[i+1], buf[i+2] = c

def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0*S), int(y0*S), int(x1*S), int(y1*S)
    for y in range(max(0, y0), min(IH, y1)):
        base = y * IW * 3
        for x in range(max(0, x0), min(IW, x1)):
            i = base + x * 3
            buf[i], buf[i+1], buf[i+2] = c

def rrect(x0, y0, x1, y1, r, c):
    x0i, y0i, x1i, y1i, ri = int(x0*S), int(y0*S), int(x1*S), int(y1*S), int(r*S)
    for y in range(max(0, y0i), min(IH, y1i)):
        for x in range(max(0, x0i), min(IW, x1i)):
            cx = min(max(x, x0i + ri), x1i - ri - 1)
            cy = min(max(y, y0i + ri), y1i - ri - 1)
            if (x - cx) ** 2 + (y - cy) ** 2 <= ri * ri:
                put(x, y, c)

def ellipse(cx, cy, rx, ry, c):
    x0, x1 = int((cx-rx)*S), int((cx+rx)*S)
    y0, y1 = int((cy-ry)*S), int((cy+ry)*S)
    for y in range(max(0, y0), min(IH, y1)):
        dy = ((y / S) - cy) / ry
        for x in range(max(0, x0), min(IW, x1)):
            dx = ((x / S) - cx) / rx
            if dx*dx + dy*dy <= 1.0:
                put(x, y, c)

def poly(pts, c):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1 = int(min(xs)*S), int(max(xs)*S)
    y0, y1 = int(min(ys)*S), int(max(ys)*S)
    n = len(pts)
    for y in range(max(0, y0), min(IH, y1)):
        py = y / S
        for x in range(max(0, x0), min(IW, x1)):
            px = x / S; inside = False; j = n - 1
            for i in range(n):
                xi, yi = pts[i]; xj, yj = pts[j]
                if ((yi > py) != (yj > py)) and (px < (xj-xi)*(py-yi)/(yj-yi)+xi):
                    inside = not inside
                j = i
            if inside:
                put(x, y, c)

def line(x0, y0, x1, y1, w, c):
    pad = w + 2
    xa, xb = int((min(x0, x1)-pad)*S), int((max(x0, x1)+pad)*S)
    ya, yb = int((min(y0, y1)-pad)*S), int((max(y0, y1)+pad)*S)
    dx, dy = x1-x0, y1-y0
    L2 = dx*dx + dy*dy or 1
    for y in range(max(0, ya), min(IH, yb)):
        py = y / S
        for x in range(max(0, xa), min(IW, xb)):
            px = x / S
            t = max(0.0, min(1.0, ((px-x0)*dx + (py-y0)*dy) / L2))
            d = math.hypot(px-(x0+t*dx), py-(y0+t*dy))
            if d <= w:
                put(x, y, c)

def arc(cx, cy, r, a0, a1, w, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r*math.cos(a), cy + r*math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

# palette
NAVY   = (16, 24, 54)
NIGHT  = (24, 38, 78)
WALL   = (178, 222, 210)
WALL2  = (140, 196, 188)
GLOW   = (255, 246, 196)
TEAL   = (18, 122, 128)
TEALD  = (12, 84, 96)
CREAM  = (255, 238, 200)
ORANGE = (245, 150, 52)
ORANGED= (214, 108, 32)
PINK   = (250, 160, 170)
DARK   = (38, 32, 40)
WHITE  = (255, 255, 250)
RED    = (232, 64, 72)
BLUE   = (44, 92, 180)
YELLOW = (252, 196, 52)
GREEN  = (72, 184, 110)
PURPLE = (140, 96, 200)

# ---- background: night windows up top, mint wall below ----
rect(0, 0, 1024, 1024, WALL)
rect(0, 0, 1024, 246, NAVY)
# window panes
for x in (40, 360, 680):
    rrect(x, 30, x+304, 218, 18, NIGHT)
    rect(x+146, 30, x+158, 218, NAVY)
# moon + stars
ellipse(862, 104, 44, 44, GLOW)
ellipse(884, 92, 38, 38, NIGHT)
for sx, sy, sr in [(110,80,6),(220,140,5),(470,70,6),(560,160,5),(740,180,5),(150,190,5),(620,80,4)]:
    ellipse(sx, sy, sr, sr, GLOW)
# fluorescent light bar (the glow source), clear of the ears
rrect(252, 258, 772, 290, 16, WHITE)
rrect(272, 266, 752, 282, 8, GLOW)
# wall band
rect(0, 246, 1024, 258, WALL2)

# ---- snack shelves left & right behind cat ----
def shelf(x, y):
    rrect(x, y, x+196, y+248, 10, TEALD)
    cols = [RED, YELLOW, GREEN, PURPLE, BLUE, ORANGE]
    for row in range(3):
        sy = y + 22 + row*76
        for k in range(4):
            rrect(x+16+k*44, sy, x+52+k*44, sy+48, 6, cols[(row*4+k) % 6])
            rect(x+16+k*44, sy+18, x+52+k*44, sy+28, WHITE)
        rect(x+8, sy+52, x+188, sy+60, CREAM)
shelf(28, 404)
shelf(800, 404)

# clock showing 3 a.m., on the wall above the left shelf
ellipse(126, 332, 44, 44, WHITE)
arc(126, 332, 42, 0, 2*math.pi, 5, TEALD)
line(126, 332, 126, 302, 5, DARK)      # minute hand up
line(126, 332, 152, 332, 6, RED)       # hour hand at 3
ellipse(126, 332, 6, 6, DARK)
for a in range(12):
    t = a * math.pi / 6
    ellipse(126+34*math.sin(t), 332-34*math.cos(t), 3, 3, TEALD)

# hanging OPEN sign above the right shelf (block letters)
rrect(818, 292, 978, 372, 14, DARK)
rrect(828, 302, 968, 362, 10, (52, 30, 60))
line(898, 292, 898, 262, 3, TEALD)
def letter_o(x, y):
    arc(x+13, y+16, 13, 0, 2*math.pi, 4, RED)
def letter_p(x, y):
    line(x+4, y+32, x+4, y, 4, RED); line(x+4, y, x+20, y, 4, RED)
    line(x+20, y, x+20, y+16, 4, RED); line(x+20, y+16, x+4, y+16, 4, RED)
def letter_e(x, y):
    line(x+20, y, x+4, y, 4, RED); line(x+4, y, x+4, y+32, 4, RED)
    line(x+4, y+16, x+17, y+16, 4, RED); line(x+4, y+32, x+20, y+32, 4, RED)
def letter_n(x, y):
    line(x+4, y+32, x+4, y, 4, RED); line(x+4, y, x+22, y+32, 4, RED)
    line(x+22, y+32, x+22, y, 4, RED)
letter_o(840, 316); letter_p(874, 316); letter_e(904, 316); letter_n(934, 316)

# ---- cat body (behind counter) ----
# tail rising on the right of the body, tip curling beside the head
line(646, 724, 682, 642, 20, ORANGE)
line(682, 642, 690, 562, 20, ORANGE)
line(690, 562, 666, 506, 19, ORANGE)
line(666, 506, 640, 492, 17, ORANGED)
line(672, 606, 698, 596, 7, ORANGED)
line(680, 548, 704, 540, 7, ORANGED)
# tail proper: smooth arc rising behind the scanner, tip left of the head
arc(336, 566, 82, math.radians(78), math.radians(262), 17, ORANGE)
arc(336, 566, 82, math.radians(238), math.radians(262), 17, ORANGED)
# torso in tiny blue uniform vest
rrect(372, 560, 652, 780, 70, BLUE)
poly([(452, 566), (572, 566), (512, 660)], CREAM)   # shirt V
# name tag (comic detail)
rrect(560, 636, 640, 682, 8, WHITE)
ellipse(580, 659, 10, 10, ORANGE)
rect(598, 650, 630, 657, TEAL)
rect(598, 662, 622, 669, TEAL)

# ---- cat head ----
# ears
poly([(372, 430), (398, 300), (486, 382)], ORANGE)
poly([(652, 430), (626, 300), (538, 382)], ORANGE)
poly([(396, 408), (410, 336), (458, 384)], PINK)
poly([(628, 408), (614, 336), (566, 384)], PINK)
# face
ellipse(512, 486, 168, 142, ORANGE)
# forehead stripes
for dx in (-52, 0, 52):
    line(512+dx, 356, 512+dx, 396, 9, ORANGED)
# muzzle
ellipse(512, 548, 84, 52, CREAM)
# sleepy half-closed eyes
arc(442, 482, 30, math.radians(15), math.radians(165), 7, DARK)
arc(582, 482, 30, math.radians(15), math.radians(165), 7, DARK)
# nose + mouth (tiny yawn)
poly([(496, 528), (528, 528), (512, 546)], PINK)
ellipse(512, 566, 16, 20, (140, 60, 70))
ellipse(512, 576, 11, 9, PINK)
# cheeks
ellipse(404, 536, 26, 15, PINK)
ellipse(620, 536, 26, 15, PINK)
# whiskers
for sgn in (-1, 1):
    for dy, tilt in [(-16, -14), (0, 0), (16, 14)]:
        line(512+sgn*82, 542+dy, 512+sgn*198, 542+dy+tilt, 4, WHITE)

# ---- counter ----
rect(0, 724, 1024, 1024, TEAL)
rect(0, 724, 1024, 762, CREAM)          # counter top
rect(0, 762, 1024, 776, TEALD)
for x in (90, 330, 570, 810):           # counter-front drink fridges
    rrect(x, 824, x+170, 946, 14, TEALD)
    rrect(x+14, 838, x+156, 932, 8, (36, 96, 116))
    cols = [RED, YELLOW, GREEN, PURPLE]
    for k in range(4):
        bx = x + 28 + k*32
        rect(bx+6, 856, bx+18, 868, CREAM)          # bottle cap/neck
        rrect(bx, 868, bx+24, 922, 6, cols[k])      # bottle body
        rect(bx, 890, bx+24, 902, WHITE)            # label
rect(0, 986, 1024, 1024, TEALD)

# ---- till / register on right of counter ----
rrect(700, 586, 884, 724, 14, DARK)
rrect(722, 606, 862, 662, 8, (150, 240, 190))   # screen
rect(740, 624, 820, 636, TEALD)
rect(740, 642, 792, 652, TEALD)
for r in range(2):
    for k in range(5):
        rrect(724+k*30, 676+r*22, 746+k*30, 692+r*22, 4, CREAM)
rrect(688, 712, 896, 736, 8, (70, 64, 80))

# ---- scanner + paw + snack packet (comic detail) ----
rrect(196, 690, 420, 740, 12, DARK)             # scanner plate
rrect(222, 702, 394, 722, 8, (90, 200, 220))
line(238, 712, 378, 712, 5, RED)                # scan beam
# packet being scanned
rrect(268, 612, 356, 706, 10, RED)
rect(268, 648, 356, 672, YELLOW)
ellipse(312, 660, 16, 16, WHITE)
# arm reaching from the uniform sleeve to the paw
line(404, 648, 336, 616, 34, BLUE)
line(352, 622, 318, 608, 26, ORANGE)
# paw pressing the packet down
ellipse(312, 606, 52, 40, ORANGE)
for dx in (-34, -12, 12, 34):
    ellipse(312+dx, 578, 13, 16, ORANGE)
    ellipse(312+dx, 580, 6, 8, PINK)
# other paw resting on counter edge
ellipse(640, 730, 48, 30, ORANGE)
for dx in (-26, 0, 26):
    line(640+dx, 714, 640+dx, 732, 4, ORANGED)

# coffee cup on counter (night-shift fuel)
poly([(84, 686), (152, 686), (145, 724), (91, 724)], WHITE)
rect(78, 672, 158, 688, TEALD)
rect(89, 700, 147, 714, ORANGE)

# ---- downsample + encode PNG ----
raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        r = g = b = 0
        for dy in range(S):
            base = ((y*S+dy)*IW + x*S) * 3
            for dx in range(S):
                i = base + dx*3
                r += buf[i]; g += buf[i+1]; b += buf[i+2]
        n = S*S
        raw += bytes((r//n, g//n, b//n))

def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "catshift.png")
with open(out, "wb") as f:
    f.write(png)
print(out, len(png), "bytes", W, "x", H)
