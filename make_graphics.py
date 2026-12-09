from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, sys

S = 2  # supersample
W, H = 1600 * S, 1200 * S
NAVY = (15, 42, 74); BLUE = (47, 107, 255); ORANGE = (255, 122, 69)
LIGHT = (234, 240, 250); WHITE = (255, 255, 255); MID = (22, 54, 95)
GREY = (205, 214, 228); TEAL = (45, 212, 191)
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FM = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"


def f(p, s): return ImageFont.truetype(p, int(s * S))


def new(dark):
    bg = NAVY if dark else LIGHT
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    col = (255, 255, 255, 0)
    dc = (40, 72, 112) if dark else (205, 216, 236)
    for x in range(0, W, 60 * S):
        for y in range(0, H, 60 * S):
            d.ellipse([x - 3 * S, y - 3 * S, x + 3 * S, y + 3 * S], fill=dc)
    # soft glow blobs
    gl = Image.new("RGB", (W, H), bg)
    g = ImageDraw.Draw(gl)
    g.ellipse([W * .55, -H * .2, W * 1.1, H * .5], fill=(47, 107, 255) if dark else (200, 218, 255))
    g.ellipse([-W * .15, H * .6, W * .35, H * 1.15], fill=(255, 122, 69) if dark else (255, 224, 210))
    gl = gl.filter(ImageFilter.GaussianBlur(220 * S))
    im = Image.blend(im, gl, .55 if dark else .6)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 60 * S):
        for y in range(0, H, 60 * S):
            d.ellipse([x - 3 * S, y - 3 * S, x + 3 * S, y + 3 * S], fill=dc)
    return im


def shadow(im, box, r, blur=40, off=24, alpha=70):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0 + off * S, x1, y1 + off * S], r, fill=(8, 20, 50, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur * S))
    im.paste(sh, (0, 0), sh)


def rr(im, x, y, w, h, fill=WHITE, r=36, sh=True, outline=None):
    box = (x * S, y * S, (x + w) * S, (y + h) * S)
    if sh: shadow(im, box, r * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, r * S, fill=fill, outline=outline, width=2 * S if outline else 0)
    return d


def bar(d, x, y, w, h=14, fill=GREY):
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], h * S // 2, fill=fill)


def text(d, x, y, t, size, fill=NAVY, font=FB, anchor="la"):
    d.text((x * S, y * S), t, font=f(font, size), fill=fill, anchor=anchor)


def grad_tile(im, x, y, w, h, c0=BLUE, c1=(30, 70, 200), r=44):
    t = Image.new("RGB", (w * S, h * S))
    td = ImageDraw.Draw(t)
    for i in range(h * S):
        k = i / (h * S)
        td.line([(0, i), (w * S, i)], fill=tuple(int(c0[j] * (1 - k) + c1[j] * k) for j in range(3)))
    m = Image.new("L", t.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * S, h * S], r * S, fill=255)
    shadow(im, (x * S, y * S, (x + w) * S, (y + h) * S), r * S, 36, 22, 90)
    im.paste(t, (x * S, y * S), m)


def line(d, pts, w=14, fill=WHITE):
    d.line([(a * S, b * S) for a, b in pts], fill=fill, width=int(w * S), joint="curve")
    for a, b in (pts[0], pts[-1]):
        d.ellipse([a * S - w * S / 2, b * S - w * S / 2, a * S + w * S / 2, b * S + w * S / 2], fill=fill)


def badge(im, cx, cy, r, big, small, fill=ORANGE, ring=WHITE):
    d = ImageDraw.Draw(im)
    for k in range(40):
        a = k / 40 * 2 * math.pi
        x = cx + (r + 22) * math.cos(a); y = cy + (r + 22) * math.sin(a)
        d.ellipse([(x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S], fill=ring)
    shadow(im, ((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), r * S, 24, 14, 80)
    d = ImageDraw.Draw(im)
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=fill)
    text(d, cx, cy - 12, big, 62, WHITE, FX, "mm")
    text(d, cx, cy + 40, small, 24, WHITE, FM, "mm")


def chip(im, x, y, label, fill=WHITE, fg=NAVY, dot=ORANGE):
    ft = f(FB, 26)
    w = int(ImageDraw.Draw(im).textlength(label, font=ft) / S) + 80
    rr(im, x, y, w, 64, fill, 32)
    d = ImageDraw.Draw(im)
    d.ellipse([(x + 24) * S, (y + 24) * S, (x + 40) * S, (y + 40) * S], fill=dot)
    text(d, x + 54, y + 32, label, 26, fg, FB, "lm")
    return w


def hub(im, icon, dark, cx=800, cy=600, size=380):
    # concentric rings
    d = ImageDraw.Draw(im, "RGBA")
    for rad, a in ((560, 40), (450, 60)):
        d.ellipse([(cx - rad) * S, (cy - rad * .8) * S, (cx + rad) * S, (cy + rad * .8) * S],
                  outline=(255, 255, 255, a) if dark else (47, 107, 255, a), width=3 * S)
    grad_tile(im, cx - size // 2, cy - size // 2, size, size, r=84)
    d = ImageDraw.Draw(im)
    icon(d, cx, cy)


# ---------- icons (centered at cx, cy) ----------
def i_monitor(d, cx, cy):
    d.rounded_rectangle([(cx - 120) * S, (cy - 96) * S, (cx + 120) * S, (cy + 52) * S], 22 * S, outline=WHITE, width=14 * S)
    line(d, [(cx, cy + 52), (cx, cy + 100)], 14); line(d, [(cx - 54, cy + 104), (cx + 54, cy + 104)], 14)
    line(d, [(cx - 56, cy - 24), (cx - 82, cy - 4), (cx - 56, cy + 16)], 12, ORANGE)
    line(d, [(cx + 56, cy - 24), (cx + 82, cy - 4), (cx + 56, cy + 16)], 12, ORANGE)


def i_code(d, cx, cy):
    line(d, [(cx - 50, cy - 90), (cx - 130, cy), (cx - 50, cy + 90)], 18)
    line(d, [(cx + 50, cy - 90), (cx + 130, cy), (cx + 50, cy + 90)], 18)
    line(d, [(cx + 22, cy - 100), (cx - 22, cy + 100)], 16, ORANGE)


def i_layers(d, cx, cy):
    for k, c in enumerate((WHITE, WHITE, ORANGE)):
        o = (k - 1) * 62
        pts = [(cx, cy + o - 70), (cx + 120, cy + o), (cx, cy + o + 70), (cx - 120, cy + o)]
        line(d, pts + [pts[0]], 14, c)


def i_phone(d, cx, cy):
    d.rounded_rectangle([(cx - 76) * S, (cy - 130) * S, (cx + 76) * S, (cy + 130) * S], 36 * S, outline=WHITE, width=14 * S)
    line(d, [(cx - 22, cy - 100), (cx + 22, cy - 100)], 10)
    d.ellipse([(cx - 14) * S, (cy + 84) * S, (cx + 14) * S, (cy + 112) * S], fill=ORANGE)
    d.rounded_rectangle([(cx - 40) * S, (cy - 50) * S, (cx + 40) * S, (cy + 10) * S], 14 * S, fill=ORANGE)


def i_bot(d, cx, cy):
    d.rounded_rectangle([(cx - 110) * S, (cy - 60) * S, (cx + 110) * S, (cy + 90) * S], 40 * S, outline=WHITE, width=14 * S)
    line(d, [(cx, cy - 60), (cx, cy - 110)], 12)
    d.ellipse([(cx - 20) * S, (cy - 134) * S, (cx + 20) * S, (cy - 94) * S], fill=ORANGE)
    for sx in (-45, 45):
        d.ellipse([(cx + sx - 18) * S, (cy - 8) * S, (cx + sx + 18) * S, (cy + 28) * S], fill=ORANGE)
    line(d, [(cx - 40, cy + 56), (cx + 40, cy + 56)], 12)


def i_nodes(d, cx, cy):
    a, b, c = (cx - 110, cy - 70), (cx + 110, cy - 70), (cx, cy + 100)
    line(d, [a, b], 12); line(d, [b, c], 12); line(d, [c, a], 12)
    for (x, y), col in ((a, WHITE), (b, ORANGE), (c, WHITE)):
        d.ellipse([(x - 40) * S, (y - 40) * S, (x + 40) * S, (y + 40) * S], fill=col, outline=NAVY, width=0)


def i_shield(d, cx, cy):
    pts = [(cx, cy - 120), (cx + 100, cy - 80), (cx + 90, cy + 40), (cx, cy + 120), (cx - 90, cy + 40), (cx - 100, cy - 80)]
    line(d, pts + [pts[0]], 14)
    line(d, [(cx - 44, cy), (cx - 8, cy + 38), (cx + 52, cy - 36)], 16, ORANGE)


def i_people(d, cx, cy):
    for sx, c in ((-70, WHITE), (70, WHITE), (0, ORANGE)):
        y = cy - 50 if sx == 0 else cy - 20
        d.ellipse([(cx + sx - 34) * S, (y - 34) * S, (cx + sx + 34) * S, (y + 34) * S], fill=c)
        d.pieslice([(cx + sx - 62) * S, (y + 46) * S, (cx + sx + 62) * S, (y + 190) * S], 180, 360, fill=c)


def i_steps(d, cx, cy):
    pts = [(cx - 120, cy + 100), (cx - 120, cy + 30), (cx - 40, cy + 30), (cx - 40, cy - 40), (cx + 40, cy - 40), (cx + 40, cy - 110), (cx + 120, cy - 110)]
    line(d, pts, 16)
    d.ellipse([(cx + 90) * S, (cy - 140) * S, (cx + 150) * S, (cy - 80) * S], fill=ORANGE)


def i_star(d, cx, cy):
    pts = []
    for k in range(10):
        r = 120 if k % 2 == 0 else 52
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) + 10))
    line(d, pts + [pts[0]], 14)
    d.ellipse([(cx - 20) * S, (cy - 10) * S, (cx + 20) * S, (cy + 30) * S], fill=ORANGE)


# ---------- scenes ----------
def mini_chart(im, x, y, w, h):
    d = rr(im, x, y, w, h)
    bar(d, x + 30, y + 28, 120, 14, GREY)
    hs = [40, 70, 55, 100, 85, 130]
    for k, v in enumerate(hs):
        bx = x + 34 + k * ((w - 70) // 6)
        d.rounded_rectangle([bx * S, (y + h - 30 - v) * S, (bx + 26) * S, (y + h - 30) * S], 8 * S, fill=BLUE if k < 5 else ORANGE)


def browser(im, x, y, w, h):
    d = rr(im, x, y, w, h, r=30)
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + 60) * S], 30 * S, fill=NAVY)
    d.rectangle([x * S, (y + 40) * S, (x + w) * S, (y + 60) * S], fill=NAVY)
    for k, c in enumerate((ORANGE, (255, 200, 80), TEAL)):
        d.ellipse([(x + 26 + k * 30) * S, (y + 22) * S, (x + 44 + k * 30) * S, (y + 40) * S], fill=c)
    bar(d, x + 40, y + 100, w * .5, 26, NAVY)
    bar(d, x + 40, y + 148, w * .7, 14); bar(d, x + 40, y + 176, w * .55, 14)
    d.rounded_rectangle([(x + 40) * S, (y + 214) * S, (x + 200) * S, (y + 262) * S], 24 * S, fill=ORANGE)
    d.rounded_rectangle([(x + w - 220) * S, (y + 100) * S, (x + w - 40) * S, (y + h - 40) * S], 24 * S, fill=LIGHT)
    d.ellipse([(x + w - 170) * S, (y + 140) * S, (x + w - 90) * S, (y + 220) * S], fill=BLUE)


def checklist(im, x, y, w, items):
    h = 40 + len(items) * 70
    d = rr(im, x, y, w, h)
    for k, t in enumerate(items):
        yy = y + 30 + k * 70
        d.ellipse([(x + 28) * S, (yy) * S, (x + 68) * S, (yy + 40) * S], fill=TEAL if k < len(items) - 1 else ORANGE)
        line(d, [(x + 38, yy + 21), (x + 46, yy + 29), (x + 60, yy + 12)], 5) if False else None
        text(d, x + 88, yy + 20, t, 28, NAVY, FB, "lm")
    return h


def scene(name, icon, dark, left_cards, right_cards, bdg, chips):
    im = new(dark)
    hub(im, icon, dark)
    left_cards(im); right_cards(im)
    badge(im, *bdg)
    y = 1040
    x = 90
    for c, col in chips:
        x += chip(im, x, y, c, dot=col) + 24
    im = im.resize((W // S, H // S), Image.LANCZOS)
    im.save(f"/home/claude/launchly/graphic-{name}.jpg", quality=88)


def L_web(im): browser(im, 70, 130, 480, 330)
def R_web(im): mini_chart(im, 1040, 700, 460, 260)


def L_sw(im): checklist(im, 80, 150, 430, ["Discovery", "Build", "Launch"])
def R_sw(im): mini_chart(im, 1060, 160, 440, 260)


def L_mob(im):
    rr(im, 90, 560, 330, 200); d = ImageDraw.Draw(im); bar(d, 120, 600, 200, 16, NAVY); bar(d, 120, 640, 260, 12); bar(d, 120, 668, 180, 12)
    d.rounded_rectangle([120 * S, 706 * S, 280 * S, 740 * S], 16 * S, fill=ORANGE)


def R_mob(im): mini_chart(im, 1080, 150, 420, 260)


def L_auto(im): checklist(im, 70, 150, 470, ["Capture lead", "Send quote", "Notify team"])
def R_auto(im): mini_chart(im, 1060, 700, 440, 260)


def L_int(im):
    d = rr(im, 80, 160, 420, 220); bar(d, 112, 196, 160, 16, NAVY)
    for k, c in enumerate((BLUE, ORANGE, TEAL)):
        d.ellipse([(112 + k * 110) * S, 250 * S, (180 + k * 110) * S, 318 * S], fill=c)


def R_int(im): mini_chart(im, 1060, 680, 440, 260)


def L_sup(im): checklist(im, 80, 140, 430, ["Updates", "Backups", "Monitoring"])
def R_sup(im):
    d = rr(im, 1060, 180, 420, 220); text(d, 1100, 230, "99.9%", 76, NAVY, FX); text(d, 1100, 330, "uptime this year", 28, GREY, FM)


def L_team(im):
    d = rr(im, 80, 200, 440, 240)
    for k, c in enumerate((BLUE, ORANGE, TEAL)):
        d.ellipse([(120 + k * 120) * S, 240 * S, (210 + k * 120) * S, 330 * S], fill=c)
    bar(d, 120, 370, 300, 16, NAVY)


def R_team(im): mini_chart(im, 1060, 160, 430, 260)


def L_proc(im): checklist(im, 80, 140, 430, ["Discover", "Design", "Develop", "Launch"])
def R_proc(im): mini_chart(im, 1060, 700, 440, 260)


def L_about(im): browser(im, 60, 150, 460, 320)
def R_about(im):
    d = rr(im, 1060, 180, 420, 220); text(d, 1100, 230, "100%", 76, NAVY, FX); text(d, 1100, 330, "built for you", 28, GREY, FM)


def L_duo(im): browser(im, 60, 150, 460, 320)
def R_duo(im):
    rr(im, 1080, 560, 300, 400, r=50); d = ImageDraw.Draw(im); bar(d, 1114, 610, 160, 16, NAVY)
    d.rounded_rectangle([1114 * S, 660 * S, 1346 * S, 780 * S], 24 * S, fill=LIGHT); bar(d, 1114, 810, 220, 12); bar(d, 1114, 836, 160, 12)
    d.rounded_rectangle([1114 * S, 880 * S, 1250 * S, 920 * S], 20 * S, fill=ORANGE)


B = lambda big, small, c=ORANGE: (1330, 330, 120, big, small, c)
scene("web", i_monitor, False, L_web, R_web, (1360, 330, 120, "48h", "to preview"), [("Custom design", ORANGE), ("Fast hosting", BLUE)])
scene("software", i_code, True, L_sw, R_sw, (1330, 800, 120, "100%", "custom"), [("Built for you", ORANGE), ("Your code", TEAL)])
scene("mobile", i_phone, False, L_mob, R_mob, (1300, 780, 120, "iOS", "+ Android"), [("One build", ORANGE), ("Two stores", BLUE)])
scene("automation", i_bot, True, L_auto, R_auto, (1330, 400, 120, "24/7", "working"), [("Less busywork", ORANGE), ("AI agents", TEAL)])
scene("integrations", i_nodes, False, L_int, R_int, (1330, 440, 120, "API", "connected"), [("Systems synced", ORANGE), ("No re-entry", BLUE)])
scene("support", i_shield, True, L_sup, R_sup, (1330, 740, 120, "24h", "response"), [("Secure", ORANGE), ("Monitored", TEAL)])
scene("team", i_people, False, L_team, R_team, (1330, 700, 120, "1:1", "support"), [("Real people", ORANGE), ("Real fast", BLUE)])
scene("process", i_steps, True, L_proc, R_proc, (1330, 400, 120, "4", "steps"), [("Simple", ORANGE), ("Transparent", TEAL)])
scene("about", i_star, False, L_about, R_about, (1330, 760, 120, "2023", "founded"), [("Design", ORANGE), ("Software", BLUE)])
scene("duo", i_layers, True, L_duo, R_duo, (1330, 330, 120, "Web", "+ Apps"), [("Websites", ORANGE), ("Software", TEAL)])
