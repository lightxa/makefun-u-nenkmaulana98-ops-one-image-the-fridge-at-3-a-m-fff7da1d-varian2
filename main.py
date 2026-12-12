#!/usr/bin/env python3
"""The 3 A.M. Interrogation - one deterministic PNG, pure stdlib.

Inside a dark fridge the bulb burns like an interrogation lamp. A big
cake is missing one slice, a trail of frosting footprints crosses the
shelf, and a small strawberry stands in the spotlight with cream all
over its mouth and both hands up, while the other food watches.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)
INK = (18, 22, 38)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def mix(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            buf[i + k] = int(buf[i + k] * (1.0 - a) + c[k] * a)


def box(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            buf[i:i + 3] = bytes(c)


def rbox(x0, y0, x1, y1, r, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            dx = max(x0 + r - x, 0, x - (x1 - r - 1))
            dy = max(y0 + r - y, 0, y - (y1 - r - 1))
            if dx * dx + dy * dy <= r * r:
                put(x, y, c)


def disc(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                put(x, y, c)


def oval(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(x, y, c)


def ring(cx, cy, r, wdt, c):
    for y in range(cy - r - wdt, cy + r + wdt + 1):
        for x in range(cx - r - wdt, cx + r + wdt + 1):
            d = math.hypot(x - cx, y - cy)
            if r - wdt <= d <= r + wdt:
                put(x, y, c)


def poly(pts, c):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        for x in range(max(0, min(xs)), min(W, max(xs) + 1)):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, c)


def stroke(pts, wdt, c):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        for s in range(steps + 1):
            disc(int(x0 + (x1 - x0) * s / steps),
                 int(y0 + (y1 - y0) * s / steps), wdt, c)


def glow(cx, cy, r, c, peak):
    for y in range(max(0, cy - r), min(H, cy + r)):
        for x in range(max(0, cx - r), min(W, cx + r)):
            d = math.hypot(x - cx, y - cy) / r
            if d < 1.0:
                mix(x, y, c, peak * (1.0 - d) ** 2)


def eyes(cx, cy, gap, r, look=0, lid=0):
    for s in (-1, 1):
        disc(cx + s * gap, cy, r, (255, 255, 255))
        disc(cx + s * gap + look, cy + 2, max(3, r // 2), INK)
        disc(cx + s * gap + look + 3, cy - 3, max(2, r // 5), (255, 255, 255))
        if lid:
            box(cx + s * gap - r, cy - r, cx + s * gap + r, cy - r + lid, INK)


def backdrop():
    # Night kitchen darkness around the open fridge mouth.
    for y in range(H):
        t = y / H
        box(0, y, W, y + 1, (int(8 + 10 * t), int(12 + 14 * t), int(30 + 22 * t)))
    # Fridge shell and cold inner cavity.
    rbox(58, 34, 966, 990, 46, (38, 52, 78))
    rbox(78, 54, 946, 970, 36, (96, 128, 158))
    for y in range(84, 940):
        t = (y - 84) / 856
        box(108, y, 916, y + 1,
            (int(30 + 26 * t), int(58 + 34 * t), int(86 + 38 * t)))
    # Side walls in perspective.
    poly([(108, 84), (168, 140), (168, 884), (108, 940)], (24, 46, 72))
    poly([(916, 84), (856, 140), (856, 884), (916, 940)], (24, 46, 72))
    poly([(108, 84), (916, 84), (856, 140), (168, 140)], (20, 40, 66))
    poly([(108, 940), (916, 940), (856, 884), (168, 884)], (36, 66, 96))
    # Frost speckles and condensation on the back wall.
    seed = 1234567
    for _ in range(900):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = 180 + seed % 660
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = 150 + seed % 720
        mix(x, y, (210, 235, 255), 0.35)
        mix(x + 1, y, (210, 235, 255), 0.2)
    # Vent slits high on the back wall.
    for i in range(5):
        rbox(238, 166 + i * 17, 352, 176 + i * 17, 5, (18, 38, 60))


def shelf(y, x0=150, x1=874):
    box(x0, y, x1, y + 16, (168, 205, 226))
    box(x0, y + 16, x1, y + 24, (70, 104, 132))
    for x in range(x0 + 26, x1 - 10, 54):
        mix(x, y + 5, (255, 255, 255), 0.5)


def clock():
    cx, cy = 742, 226
    disc(cx, cy, 66, INK)
    disc(cx, cy, 57, (238, 242, 240))
    for k in range(12):
        a = k * math.pi / 6
        disc(int(cx + 46 * math.sin(a)), int(cy - 46 * math.cos(a)),
             5 if k % 3 == 0 else 3, INK)
    # Both hands on three: hour right, minute up.
    stroke([(cx, cy), (cx + 34, cy)], 7, INK)
    stroke([(cx, cy), (cx, cy - 44)], 6, (214, 64, 70))
    disc(cx, cy, 8, INK)
    # Crescent moon magnet beside it.
    disc(838, 176, 30, (250, 214, 110))
    disc(856, 164, 26, (34, 62, 92))


def blend_oval(cx, cy, rx, ry, c, a):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                mix(x, y, c, a)


def bulb_and_beam():
    # The hero light: one bare fridge bulb, cone aimed at the suspect.
    poly([(512, 128), (560, 706), (838, 706)], (255, 224, 150))
    # Soften the cone by repainting its edges with translucent dark.
    for i in range(46):
        t = i / 46
        mix(int(512 + (560 - 512) * t), int(128 + 578 * t), (30, 58, 86), 0.0)
    glow(512, 132, 300, (255, 226, 156), 0.55)
    box(486, 84, 538, 112, (52, 64, 84))
    disc(512, 138, 40, INK)
    disc(512, 138, 33, (255, 240, 190))
    disc(500, 126, 11, (255, 255, 240))
    for a in (-2.6, -1.9, -1.2, -0.5, 0.2, 0.9):
        stroke([(int(512 + 52 * math.cos(a)), int(138 + 52 * math.sin(a))),
                (int(512 + 76 * math.cos(a)), int(138 + 76 * math.sin(a)))],
               5, (255, 226, 150))


def milk_witness():
    # Top shelf, left: the milk points an accusing arm at the suspect.
    poly([(206, 252), (306, 252), (330, 380), (182, 380)], INK)
    poly([(214, 262), (298, 262), (318, 372), (194, 372)], (240, 244, 246))
    poly([(214, 262), (256, 214), (298, 262)], (214, 64, 70))
    poly([(256, 214), (298, 262), (256, 262)], (178, 44, 54))
    box(202, 316, 312, 352, (64, 130, 196))
    disc(257, 334, 15, (255, 255, 255))
    eyes(256, 296, 24, 13, look=6)
    stroke([(226, 272), (248, 280)], 5, INK)
    stroke([(286, 272), (264, 280)], 5, INK)
    stroke([(306, 330), (368, 300)], 9, INK)
    disc(374, 298, 11, INK)
    stroke([(374, 298), (398, 292)], 6, INK)


def jars_witness():
    # Jam jar and pickle jar share the top shelf, all eyes on the scene.
    rbox(392, 282, 478, 380, 16, INK)
    rbox(400, 290, 470, 374, 12, (196, 52, 84))
    box(396, 262, 474, 288, (250, 196, 84))
    eyes(435, 330, 20, 11, look=5)
    oval(435, 356, 12, 8, INK)
    rbox(736, 292, 848, 380, 18, INK)
    rbox(744, 300, 840, 374, 14, (120, 178, 150))
    box(742, 272, 842, 296, (84, 96, 112))
    for cx in (772, 806):
        oval(cx, 338, 17, 34, (74, 148, 74))
        for dy in (-18, 0, 18):
            disc(cx - 5, 338 + dy, 3, (160, 210, 140))
    eyes(789, 322, 22, 10, look=-5)


def bottom_witnesses():
    # Egg carton on the floor, six heads turned up at the drama.
    poly([(196, 884), (224, 806), (452, 806), (480, 884)], INK)
    poly([(210, 876), (234, 818), (442, 818), (466, 876)], (196, 164, 128))
    for i, cx in enumerate((262, 338, 414)):
        oval(cx, 798, 34, 44, INK)
        oval(cx, 798, 28, 38, (250, 238, 220))
        eyes(cx, 792, 11, 8, look=3)
        oval(cx, 812, 7, 5, INK)
    # Cheese wedge keeping very quiet.
    poly([(540, 884), (540, 792), (700, 884)], INK)
    poly([(552, 876), (552, 806), (684, 876)], (250, 196, 72))
    for cx, cy, r in ((584, 842, 15), (622, 862, 11), (574, 818, 9)):
        disc(cx, cy, r, (226, 164, 44))
    eyes(612, 844, 15, 9, look=4)
    # Leftover tub with its lid ajar, peeking out.
    rbox(724, 800, 852, 884, 14, INK)
    rbox(732, 808, 844, 878, 10, (150, 190, 206))
    poly([(716, 802), (820, 764), (856, 788), (748, 824)], (96, 140, 168))
    eyes(788, 842, 20, 10, look=-4)


def cake():
    # The victim: a tall layered cake, one slice cleanly gone.
    oval(368, 700, 196, 30, INK)
    oval(368, 694, 186, 26, (226, 234, 240))
    oval(368, 692, 150, 19, (188, 204, 218))
    rbox(222, 512, 470, 692, 18, INK)
    # Cut face on the right shows the layers where the slice was.
    box(424, 522, 462, 684, (255, 236, 204))
    box(424, 566, 462, 592, (244, 150, 170))
    box(424, 622, 462, 648, (244, 150, 170))
    box(232, 522, 424, 684, (255, 248, 238))
    box(232, 566, 424, 592, (244, 150, 170))
    box(232, 622, 424, 648, (244, 150, 170))
    # Pink frosting cap with drips.
    rbox(216, 486, 476, 540, 24, INK)
    rbox(224, 494, 468, 534, 18, (246, 128, 162))
    for cx, ln in ((252, 34), (306, 52), (364, 30), (416, 48)):
        rbox(cx - 13, 520, cx + 13, 520 + ln, 12, (246, 128, 162))
    # Cherries that remain, and one bare stem where a cherry was taken.
    for cx in (272, 342):
        stroke([(cx, 496), (cx + 16, 462)], 5, (74, 120, 66))
        disc(cx, 502, 24, INK)
        disc(cx, 502, 19, (206, 38, 62))
        disc(cx - 7, 494, 6, (255, 170, 180))
    stroke([(424, 500), (446, 458)], 5, (74, 120, 66))
    disc(424, 504, 9, (246, 128, 162))
    # The cake itself stares at the suspect, horrified.
    eyes(322, 606, 30, 16, look=8)
    oval(322, 646, 17, 22, INK)
    oval(322, 650, 10, 14, (150, 60, 80))
    # A dark wedge bitten out of the right side: the missing slice.
    poly([(472, 500), (472, 694), (372, 598)], INK)
    poly([(464, 514), (464, 680), (386, 598)], (58, 44, 58))
    poly([(464, 514), (464, 566), (420, 560)], (255, 236, 204))
    poly([(464, 628), (464, 680), (420, 638)], (255, 236, 204))
    stroke([(464, 514), (386, 598), (464, 680)], 7, (255, 248, 238))
    # Crumbs and frosting footprints trailing right, toward the suspect.
    for cx, cy, r in ((492, 688, 9), (524, 696, 7), (552, 686, 8),
                      (584, 696, 6), (610, 688, 7)):
        disc(cx, cy, r, (255, 236, 204))
    for cx, cy in ((506, 664), (548, 648), (590, 664)):
        oval(cx, cy, 17, 9, (246, 128, 162))
        for dx in (-10, 0, 10):
            disc(cx + dx, cy - 12, 5, (246, 128, 162))


def strawberry():
    cx = 706
    # Shadow pooled in the spotlight.
    blend_oval(cx, 706, 108, 20, (20, 30, 48), 0.45)
    # Arms up in surrender, drawn before the body.
    stroke([(cx - 74, 596), (cx - 140, 500)], 13, INK)
    stroke([(cx + 74, 596), (cx + 140, 500)], 13, INK)
    for sx in (-1, 1):
        disc(cx + sx * 146, 492, 17, INK)
        for f in (-1, 0, 1):
            stroke([(cx + sx * 146, 486),
                    (cx + sx * 146 + f * 16, 452)], 6, INK)
    # Legs and shoes, one shoe still pink with frosting.
    stroke([(cx - 34, 676), (cx - 44, 706)], 13, INK)
    stroke([(cx + 34, 676), (cx + 48, 706)], 13, INK)
    oval(cx - 52, 710, 30, 13, INK)
    oval(cx + 58, 710, 30, 13, (246, 128, 162))
    # Body: a plump berry tapering to a point.
    pts = []
    for k in range(49):
        a = k / 48 * 2 * math.pi
        rx = 96 * (1 - 0.34 * max(0.0, math.sin(a)))
        pts.append((int(cx + rx * math.cos(a)),
                    int(598 + 112 * math.sin(a))))
    poly([(x, y) for x, y in pts], INK)
    pts = []
    for k in range(49):
        a = k / 48 * 2 * math.pi
        rx = 86 * (1 - 0.34 * max(0.0, math.sin(a)))
        pts.append((int(cx + rx * math.cos(a)),
                    int(598 + 102 * math.sin(a))))
    poly(pts, (224, 44, 66))
    blend_oval(cx - 38, 560, 30, 52, (255, 140, 150), 0.55)
    # Seeds.
    for dx, dy in ((-52, -6), (0, 18), (52, -6), (-34, 44), (34, 44),
                   (-58, 34), (58, 34), (0, 66), (-20, -34), (24, -30)):
        oval(cx + dx, 598 + dy, 6, 10, (255, 214, 150))
    # Leafy hair, sticking up in alarm.
    for dx, tilt in ((-62, -46), (-24, -18), (16, 10), (56, 42)):
        poly([(cx + dx - 22, 516), (cx + dx + tilt, 448),
              (cx + dx + 26, 512)], (58, 160, 84))
    stroke([(cx, 500), (cx + 12, 452)], 9, (58, 140, 74))
    # Wide eyes glancing back at the cake.
    eyes(cx, 566, 34, 21, look=-9)
    stroke([(cx - 58, 532), (cx - 22, 524)], 7, INK)
    stroke([(cx + 58, 532), (cx + 22, 524)], 7, INK)
    # The evidence: cream smeared all around the mouth.
    oval(cx, 632, 52, 34, (255, 248, 238))
    for dx, dy, r in ((-48, 618, 17), (48, 618, 17), (-30, 656, 15),
                      (32, 656, 15), (0, 664, 16)):
        disc(cx + dx, dy, r, (255, 248, 238))
    oval(cx, 636, 20, 13, INK)
    disc(cx + 62, 596, 10, (255, 248, 238))
    disc(cx - 70, 640, 8, (255, 248, 238))
    # Blush and flying sweat drops.
    blend_oval(cx - 62, 606, 17, 11, (255, 120, 130), 0.7)
    blend_oval(cx + 62, 606, 17, 11, (255, 120, 130), 0.7)
    for dx, dy in ((-128, 540), (128, 540), (-108, 486), (112, 478)):
        poly([(cx + dx, dy - 22), (cx + dx - 13, dy + 12),
              (cx + dx + 13, dy + 12)], (140, 210, 250))
        disc(cx + dx, dy + 10, 13, (140, 210, 250))


def atmosphere():
    # Cold mist curling along the floor and shelf edges.
    for cx, cy, rx in ((300, 928, 210), (620, 940, 260), (840, 922, 160),
                       (250, 742, 150), (820, 748, 140)):
        blend_oval(cx, cy, rx, 26, (214, 238, 252), 0.12)
        blend_oval(cx - 60, cy - 16, rx // 2, 18, (214, 238, 252), 0.09)
    # Vignette: corners fall back into night.
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - 512, y - 500) / 760
            if d > 0.72:
                mix(x, y, (6, 10, 24), min(0.55, (d - 0.72) * 1.5))


def grain():
    # Fine deterministic grain so flat areas still feel printed, not empty.
    seed = 987654321
    for i in range(W * H):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        n = ((seed >> 16) % 7) - 3
        j = i * 3
        for k in range(3):
            v = buf[j + k] + n
            buf[j + k] = 0 if v < 0 else 255 if v > 255 else v


def save_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    backdrop()
    clock()
    bulb_and_beam()
    shelf(380)
    milk_witness()
    jars_witness()
    shelf(712)
    cake()
    strawberry()
    bottom_witnesses()
    atmosphere()
    grain()
    save_png("/output/entry.png")


if __name__ == "__main__":
    main()
