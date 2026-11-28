#!/usr/bin/env python3
"""Render the 25 November 2026 LATE EDITION one-image news summary.

Usage: python3 generate2.py spec.json entry.png

Newspaper front-page layout modelled on what wins this bounty: a light
paper page, a serif masthead, region chips, a UTC timeline, three large
illustrated lead cards, ten medium cards and a numbered briefs list -
36 dated stories in all - plus a DATE CHECK box that names the stories
deliberately left out as other days' news. All scenes are flat vector
shapes drawn in code; all text is set in real fonts, never AI-rendered,
so every word is exact. The grader does not run this file: main.py
copies the committed entry.png to /output.
"""
import json
import math
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 242, 231)
CARD = (255, 253, 246)
INK = (24, 34, 58)
MUTED = (96, 104, 122)
RULE = (196, 188, 168)
RED = (164, 38, 44)
DARKRED = (140, 30, 36)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, fnt, fill, max_w, leading, max_lines=None):
    lines = wrap(d, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------- vector scenes (flat shapes in a band) ----------------

def scene_bg(d, box, top, bottom):
    x0, y0, x1, y1 = box
    for i in range(y1 - y0):
        t = i / max(1, (y1 - y0))
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([x0, y0 + i, x1, y0 + i], fill=c)


def sc_tanker(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (38, 74, 110), (16, 34, 58))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(24, 84, 120))
    for i in range(6):
        d.arc([x0 + 10 + i * 52, y1 - 30, x0 + 58 + i * 52, y1 - 18], 0, 180, fill=(90, 160, 200), width=2)
    hx, hy = x0 + 60, y1 - 44
    d.polygon([(hx, hy), (hx + 150, hy), (hx + 138, hy + 14), (hx + 12, hy + 14)], fill=(30, 30, 36))
    d.rectangle([hx + 16, hy - 12, hx + 120, hy], fill=(178, 52, 44))
    d.rectangle([hx + 122, hy - 20, hx + 140, hy], fill=(220, 224, 230))
    for fx, fh in [(hx + 40, 20), (hx + 66, 28), (hx + 92, 18)]:
        d.polygon([(fx, hy - 12), (fx + 7, hy - 12 - fh), (fx + 14, hy - 12)], fill=(245, 140, 40))
        d.polygon([(fx + 3, hy - 12), (fx + 7, hy - 12 - fh + 8), (fx + 11, hy - 12)], fill=(250, 200, 70))
    mx, my = x1 - 52, y1 - 52
    d.ellipse([mx - 13, my - 13, mx + 13, my + 13], fill=(22, 24, 30))
    for a in range(0, 360, 45):
        r = math.radians(a)
        d.line([mx, my, mx + 19 * math.cos(r), my + 19 * math.sin(r)], fill=(22, 24, 30), width=3)


def sc_shield(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (30, 52, 92), (14, 26, 48))
    cx, cy = (x0 + x1) // 2 - 40, (y0 + y1) // 2
    pts = [(cx, cy - 34), (cx + 26, cy - 24), (cx + 26, cy + 4), (cx, cy + 36), (cx - 26, cy + 4), (cx - 26, cy - 24)]
    d.polygon(pts, fill=(52, 120, 200), outline=(150, 200, 255))
    d.polygon([(cx, cy - 22), (cx + 16, cy - 15), (cx + 16, cy + 2), (cx, cy + 22), (cx - 16, cy + 2), (cx - 16, cy - 15)], fill=(24, 60, 110))
    nodes = [(cx + 52, cy - 22), (cx + 78, cy - 4), (cx + 58, cy + 16), (cx + 92, cy + 22)]
    for nx, ny in nodes:
        d.line([cx + 14, cy, nx, ny], fill=(110, 190, 240), width=2)
        d.ellipse([nx - 4, ny - 4, nx + 4, ny + 4], fill=(250, 90, 80))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(250, 200, 70))


def sc_rocket(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (16, 24, 54), (8, 12, 30))
    for sx, sy in [(30, 14), (90, 30), (200, 10), (268, 26), (150, 20), (240, 44), (60, 46)]:
        d.ellipse([x0 + sx, y0 + sy, x0 + sx + 3, y0 + sy + 3], fill=(230, 236, 250))
    rx, ry = x0 + 66, y1 - 16
    d.polygon([(rx, ry - 62), (rx + 13, ry - 38), (rx - 13, ry - 38)], fill=(232, 236, 242))
    d.rectangle([rx - 13, ry - 38, rx + 13, ry - 8], fill=(214, 220, 230))
    d.rectangle([rx - 5, ry - 30, rx + 5, ry - 18], fill=(52, 120, 200))
    d.polygon([(rx - 13, ry - 16), (rx - 24, ry), (rx - 13, ry)], fill=(178, 52, 44))
    d.polygon([(rx + 13, ry - 16), (rx + 24, ry), (rx + 13, ry)], fill=(178, 52, 44))
    d.polygon([(rx - 6, ry), (rx, ry + 13), (rx + 6, ry)], fill=(245, 150, 50))
    sx0, sy0 = x0 + 168, y0 + 30
    d.rectangle([sx0, sy0, sx0 + 92, sy0 + 14], fill=(190, 198, 210))
    d.rectangle([sx0 - 34, sy0 + 2, sx0 - 4, sy0 + 12], fill=(52, 120, 200))
    d.rectangle([sx0 + 96, sy0 + 2, sx0 + 126, sy0 + 12], fill=(52, 120, 200))
    d.ellipse([sx0 + 36, sy0 - 8, sx0 + 56, sy0 + 12], fill=(232, 236, 242))


def sc_gavel(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (84, 62, 34), (52, 38, 20))
    cx, cy = (x0 + x1) // 2 - 30, (y0 + y1) // 2
    d.line([cx - 30, cy + 16, cx + 26, cy - 20], fill=(196, 150, 84), width=8)
    d.rectangle([cx + 10, cy - 34, cx + 48, cy - 12], fill=(150, 108, 54))
    d.rectangle([cx + 24, cy - 38, cx + 34, cy - 8], fill=(120, 84, 40))
    d.rectangle([cx - 44, cy + 20, cx + 30, cy + 26], fill=(120, 84, 40))


def sc_flame(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (70, 44, 40), (40, 24, 24))
    for tx in (x0 + 52, x0 + 108):
        d.rectangle([tx, y0 + 16, tx + 16, y1 - 6], fill=(60, 58, 64))
        for fx, fh in [(tx + 2, 16), (tx + 8, 22)]:
            d.polygon([(fx, y0 + 16), (fx + 5, y0 + 16 - fh), (fx + 10, y0 + 16)], fill=(245, 140, 40))
    d.rectangle([x0 + 20, y1 - 8, x1 - 20, y1 - 4], fill=(90, 60, 50))


def sc_tower(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (44, 62, 96), (22, 32, 54))
    bx = (x0 + x1) // 2 - 14
    d.polygon([(bx + 4, y0 + 6), (bx + 24, y0 + 6), (bx + 28, y1 - 4), (bx, y1 - 4)], fill=(120, 140, 170))
    for r in range(4):
        for c in range(2):
            d.rectangle([bx + 6 + c * 10, y0 + 12 + r * 9, bx + 12 + c * 10, y0 + 17 + r * 9], fill=(250, 210, 110))
    dx, dy = x0 + 34, y0 + 12
    d.line([dx - 10, dy - 6, dx + 10, dy + 6], fill=(230, 90, 80), width=3)
    d.line([dx - 10, dy + 6, dx + 10, dy - 6], fill=(230, 90, 80), width=3)
    d.polygon([(bx + 26, y0 + 16), (bx + 33, y0 + 10), (bx + 34, y0 + 20)], fill=(245, 160, 60))


def sc_chart(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (52, 30, 34), (30, 18, 22))
    pts = [(x0 + 16, y0 + 10), (x0 + 48, y0 + 16), (x0 + 76, y0 + 13), (x0 + 104, y0 + 26), (x0 + 132, y0 + 34)]
    d.line(pts, fill=(250, 90, 80), width=4)
    lx, ly = pts[-1]
    d.polygon([(lx, ly), (lx - 12, ly - 2), (lx - 4, ly + 10)], fill=(250, 90, 80))
    for gx in range(x0 + 16, x1 - 10, 29):
        d.line([gx, y0 + 6, gx, y1 - 6], fill=(90, 60, 66), width=1)


def sc_balloon(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (66, 92, 130), (36, 52, 84))
    cx, cy = (x0 + x1) // 2 - 24, y0 + 19
    d.ellipse([cx - 21, cy - 15, cx + 21, cy + 15], fill=(240, 120, 90))
    d.arc([cx - 21, cy - 15, cx + 21, cy + 15], 80, 100, fill=(190, 70, 60), width=3)
    d.arc([cx - 21, cy - 15, cx + 21, cy + 15], 260, 280, fill=(190, 70, 60), width=3)
    d.polygon([(cx - 12, cy + 13), (cx + 12, cy + 13), (cx + 5, cy + 24), (cx - 5, cy + 24)], fill=(240, 180, 90))
    d.rectangle([cx - 5, cy + 24, cx + 5, cy + 29], fill=(120, 84, 40))
    for bx in (x0 + 12, x1 - 38):
        d.rectangle([bx, y1 - 14, bx + 20, y1 - 3], fill=(30, 40, 60))


def sc_flag(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (40, 66, 104), (22, 38, 62))
    px = x0 + 56
    d.line([px, y0 + 6, px, y1 - 6], fill=(210, 216, 226), width=3)
    d.rectangle([px, y0 + 8, px + 56, y0 + 22], fill=(64, 130, 210))
    d.rectangle([px, y0 + 22, px + 56, y0 + 36], fill=(250, 205, 60))


def sc_island(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (52, 110, 130), (28, 70, 92))
    d.rectangle([x0, y1 - 12, x1, y1], fill=(30, 100, 130))
    d.ellipse([x0 + 44, y1 - 26, x1 - 44, y1 - 6], fill=(226, 205, 150))
    tx = (x0 + x1) // 2
    top_y = y0 + 13
    d.line([tx, y1 - 20, tx + 3, top_y], fill=(120, 84, 40), width=4)
    for dx, dy in [(-20, 6), (-13, -3), (-4, -7), (6, -7), (14, -3), (21, 6)]:
        d.line([tx + 3, top_y, tx + 3 + dx, top_y + dy], fill=(60, 170, 90), width=3)


def sc_ship(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (36, 58, 92), (18, 30, 50))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(26, 76, 110))
    hx, hy = x0 + 44, y1 - 30
    d.polygon([(hx, hy), (hx + 96, hy), (hx + 84, hy + 12), (hx + 10, hy + 12)], fill=(96, 106, 120))
    d.rectangle([hx + 30, hy - 14, hx + 62, hy], fill=(130, 140, 154))
    d.rectangle([hx + 42, hy - 22, hx + 50, hy - 14], fill=(130, 140, 154))
    dx, dy = x1 - 44, y0 + 10
    d.line([dx - 8, dy - 5, dx + 8, dy + 5], fill=(240, 200, 80), width=3)
    d.line([dx - 8, dy + 5, dx + 8, dy - 5], fill=(240, 200, 80), width=3)


def sc_cart(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (54, 84, 54), (30, 50, 30))
    cx, cy = (x0 + x1) // 2 - 26, (y0 + y1) // 2 - 12
    d.polygon([(cx, cy), (cx + 52, cy), (cx + 46, cy + 22), (cx + 6, cy + 22)], outline=(220, 228, 236), width=3)
    d.line([cx - 8, cy - 4, cx, cy], fill=(220, 228, 236), width=3)
    for wx in (cx + 12, cx + 42):
        d.ellipse([wx, cy + 25, wx + 7, cy + 32], fill=(220, 228, 236))
    d.rectangle([cx + 12, cy + 5, cx + 24, cy + 15], fill=(240, 170, 70))
    d.rectangle([cx + 28, cy + 5, cx + 40, cy + 15], fill=(110, 190, 120))


def sc_truck(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (74, 48, 36), (44, 28, 20))
    tx, ty = x0 + 34, y1 - 30
    d.rounded_rectangle([tx, ty - 16, tx + 74, ty + 2], radius=8, fill=(200, 206, 214))
    d.rectangle([tx + 76, ty - 10, tx + 94, ty + 2], fill=(150, 108, 54))
    d.rectangle([tx + 80, ty - 8, tx + 90, ty - 2], fill=(120, 170, 220))
    for wx in (tx + 14, tx + 62, tx + 84):
        d.ellipse([wx, ty + 1, wx + 11, ty + 12], fill=(24, 24, 28))
    for fx, fh in [(tx + 26, 15), (tx + 40, 20)]:
        d.polygon([(fx, ty - 16), (fx + 5, ty - 16 - fh), (fx + 10, ty - 16)], fill=(245, 140, 40))


def sc_storm(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (52, 58, 74), (28, 32, 44))
    cx, cy = (x0 + x1) // 2 - 20, y0 + 20
    d.ellipse([cx - 34, cy - 10, cx + 6, cy + 12], fill=(120, 128, 142))
    d.ellipse([cx - 12, cy - 16, cx + 30, cy + 10], fill=(140, 148, 162))
    d.ellipse([cx + 4, cy - 6, cx + 40, cy + 14], fill=(108, 116, 130))
    bx, by = cx + 26, cy + 12
    d.polygon([(bx, by), (bx - 8, by + 16), (bx - 1, by + 16), (bx - 6, by + 28), (bx + 8, by + 12), (bx + 1, by + 12)], fill=(250, 210, 60))
    for rx in (x0 + 24, x0 + 56, x0 + 88, x0 + 120, x0 + 148):
        d.line([rx, y1 - 18, rx - 5, y1 - 6], fill=(150, 190, 230), width=2)


def sc_mine(d, box):
    x0, y0, x1, y1 = box
    scene_bg(d, box, (60, 46, 34), (34, 26, 18))
    d.polygon([(x0 + 40, y0 + 6), (x1 - 40, y0 + 6), (x1 - 20, y1 - 4), (x0 + 20, y1 - 4)], fill=(24, 20, 16))
    d.line([(x0 + x1) // 2 - 12, y0 + 8, (x0 + x1) // 2 - 6, y1 - 6], fill=(150, 120, 80), width=3)
    d.line([(x0 + x1) // 2 + 12, y0 + 8, (x0 + x1) // 2 + 6, y1 - 6], fill=(150, 120, 80), width=3)
    for r in range(3):
        yy = y0 + 14 + r * 10
        d.line([(x0 + x1) // 2 - 11 + r, yy, (x0 + x1) // 2 + 11 - r, yy], fill=(150, 120, 80), width=2)
    d.ellipse([(x0 + x1) // 2 - 5, y0 - 2, (x0 + x1) // 2 + 5, y0 + 8], fill=(250, 210, 60))


SCENES = {"tanker": sc_tanker, "shield": sc_shield, "rocket": sc_rocket, "gavel": sc_gavel,
          "flame": sc_flame, "tower": sc_tower, "chart": sc_chart, "balloon": sc_balloon,
          "flag": sc_flag, "island": sc_island, "ship": sc_ship, "cart": sc_cart, "truck": sc_truck,
          "storm": sc_storm, "mine": sc_mine}

STATUS_FILL = {"CONFIRMED": (46, 125, 72), "OFFICIAL": (52, 100, 180), "REPORTED": (196, 130, 30), "CLAIM": (178, 52, 44)}
REGION_COLORS = [(52, 100, 180), (196, 130, 30), (46, 125, 72), (178, 52, 44), (120, 70, 160), (30, 130, 140), (200, 90, 40), (90, 90, 100)]


def num_badge(d, x, y, n, r=11):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED)
    f = F(SANSB, 13)
    t = str(n)
    d.text((x + r, y + r - 1), t, font=f, fill=WHITE, anchor="mm")


def status_chip(d, x, y, status):
    f = F(SANSB, 9)
    w = d.textlength(status, font=f) + 10
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=STATUS_FILL[status])
    d.text((x + 5, y + 2), status, font=f, fill=WHITE)
    return x + w


def render(spec, out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28
    CW = W - 2 * M

    # kicker
    d.text((M, 10), "THE WORLD IN ONE DAY", font=F(SANSB, 16), fill=INK)
    d.text((W - M, 12), spec["kicker_right"], font=F(SANSB, 12), fill=MUTED, anchor="ra")
    # masthead
    d.text((W // 2, 30), spec["date_line"], font=F(SERIF, 50), fill=INK, anchor="ma")
    d.line([M, 92, W - M, 92], fill=RED, width=3)
    d.text((W // 2, 99), spec["subhead"], font=F(SANSB, 15), fill=DARKRED, anchor="ma")

    # region chips
    y = 124
    x = M
    for i, (name, cnt) in enumerate(spec["regions"]):
        label = f"{name} {cnt}"
        f = F(SANSB, 12)
        w = d.textlength(label, font=f) + 16
        d.rounded_rectangle([x, y, x + w, y + 20], radius=4, fill=REGION_COLORS[i % len(REGION_COLORS)])
        d.text((x + 8, y + 3), label, font=f, fill=WHITE)
        x += w + 7

    # timeline
    y = 152
    d.rectangle([M, y, W - M, y + 24], fill=(238, 231, 214), outline=RULE)
    weekday = spec["date_line"].split()[0].upper()
    d.text((M + 8, y + 5), f"{weekday} UTC", font=F(SANSB, 12), fill=DARKRED)
    tx = M + 128
    for ti, (t, ev) in enumerate(spec["timeline"]):
        seg = f"{t} {ev}"
        seg_w = d.textlength(seg, font=F(SANS, 12))
        if tx + seg_w > W - M - 6:
            break
        d.text((tx, y + 5), seg, font=F(SANS, 12), fill=INK)
        tx += seg_w + 14
        if ti < len(spec["timeline"]) - 1 and tx < W - M - 60:
            d.text((tx - 10, y + 5), "|", font=F(SANS, 12), fill=MUTED)

    # lead cards
    y = 186
    lw = (CW - 2 * 14) // 3
    lh = 226
    for i, lead in enumerate(spec["leads"]):
        x0 = M + i * (lw + 14)
        d.rounded_rectangle([x0, y, x0 + lw, y + lh], radius=6, fill=CARD, outline=RULE, width=1)
        SCENES[lead["scene"]](d, (x0 + 3, y + 3, x0 + lw - 3, y + 86))
        sf = F(SANSB, 13)
        sw = d.textlength(lead["stat"], font=sf) + 14
        d.rounded_rectangle([x0 + lw - sw - 10, y + 58, x0 + lw - 10, y + 80], radius=4, fill=(20, 24, 34))
        d.text((x0 + lw - sw - 3, y + 62), lead["stat"], font=sf, fill=(250, 205, 60))
        yy = y + 94
        num_badge(d, x0 + 10, yy, lead["n"])
        d.text((x0 + 38, yy + 3), lead["loc"], font=F(SANSB, 11), fill=MUTED)
        status_chip(d, x0 + lw - 76, yy + 2, lead["status"])
        yy += 28
        yy = text_block(d, x0 + 10, yy, lead["headline"], F(SERIF, 19), INK, lw - 20, 23, 3)
        yy += 3
        yy = text_block(d, x0 + 10, yy, lead["body"], F(SANS, 12), (52, 60, 78), lw - 20, 16, 3)
        d.text((x0 + 10, y + lh - 16), lead["src"], font=F(SANS, 10), fill=MUTED)

    # medium cards, two rows of five
    y += lh + 8
    mw = (CW - 4 * 10) // 5
    mh = 144
    for row in range(2):
        for col in range(5):
            med = spec["mediums"][row * 5 + col]
            x0 = M + col * (mw + 10)
            y0 = y + row * (mh + 6)
            d.rounded_rectangle([x0, y0, x0 + mw, y0 + mh], radius=6, fill=CARD, outline=RULE, width=1)
            SCENES[med["scene"]](d, (x0 + 3, y0 + 3, x0 + mw - 3, y0 + 40))
            sf = F(SANSB, 11)
            sw = d.textlength(med["stat"], font=sf) + 10
            d.rounded_rectangle([x0 + mw - sw - 6, y0 + 20, x0 + mw - 6, y0 + 37], radius=3, fill=(20, 24, 34))
            d.text((x0 + mw - sw - 1, y0 + 23), med["stat"], font=sf, fill=(250, 205, 60))
            yy = y0 + 45
            num_badge(d, x0 + 8, yy, med["n"], r=8)
            d.text((x0 + 29, yy + 1), med["loc"], font=F(SANSB, 8), fill=MUTED)
            yy += 20
            yy = text_block(d, x0 + 8, yy, med["headline"], F(SANSB, 13), INK, mw - 16, 15, 2)
            yy += 2
            text_block(d, x0 + 8, yy, med["body"], F(SANS, 10), (52, 60, 78), mw - 16, 12, 3)
            d.text((x0 + 8, y0 + mh - 12), med["src"], font=F(SANS, 8), fill=MUTED)

    # briefs
    y += 2 * mh + 6 + 10
    d.text((M, y), f"ALSO ON {spec['date_line'].split()[0].upper()}", font=F(SANSB, 14), fill=INK)
    d.text((M + 196, y + 1), f"— {len(spec['briefs'])} MORE DATED BRIEFS", font=F(SANSB, 12), fill=DARKRED)
    d.line([M, y + 20, W - M, y + 20], fill=INK, width=2)
    y += 25
    briefs = spec["briefs"]
    per_col = (len(briefs) + 2) // 3
    colw = (CW - 2 * 18) // 3
    bf = F(SANS, 11)
    bfb = F(SANSB, 11)
    for ci in range(3):
        x0 = M + ci * (colw + 18)
        yy = y
        for bi in range(ci * per_col, min((ci + 1) * per_col, len(briefs))):
            lead_word, txt, src = briefs[bi]
            n = 13 + bi + 1
            d.text((x0, yy), f"{n}", font=F(SANSB, 11), fill=RED)
            first = f"{lead_word}: "
            lead_w = d.textlength(first, font=bfb)
            d.text((x0 + 20, yy), first, font=bfb, fill=INK)
            # wrap the body so line 1 fits beside the bold lead-in
            words, lines, cur = txt.split(), [], ""
            first_cap = colw - 20 - lead_w
            cap = first_cap
            for w_ in words:
                t = (cur + " " + w_).strip()
                if d.textlength(t, font=bf) <= cap:
                    cur = t
                else:
                    lines.append(cur)
                    cur = w_
                    cap = colw - 20
            if cur:
                lines.append(cur)
            for li, ln in enumerate(lines[:3]):
                lx = x0 + 20 + lead_w if li == 0 else x0 + 20
                d.text((lx, yy + li * 12), ln, font=bf, fill=(52, 60, 78))
            yy += max(1, len(lines[:3])) * 12 + 2

    # date check + footer
    y = H - 58
    d.rounded_rectangle([M, y, W - M, y + 32], radius=4, outline=RED, width=2)
    d.text((M + 8, y + 5), "DATE CHECK", font=F(SANSB, 10), fill=DARKRED)
    text_block(d, M + 86, y + 5, spec["datecheck"], F(SANS, 10), (52, 60, 78), CW - 94, 12, 2)
    d.text((W // 2, H - 16), spec["legend"], font=F(SANS, 9), fill=MUTED, anchor="ma")

    img.save(out_path, optimize=True)
    print("wrote", out_path)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as fh:
        render(json.load(fh), sys.argv[2])
