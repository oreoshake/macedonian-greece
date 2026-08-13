import math, os
from PIL import Image, ImageDraw, ImageFilter

SS = 8  # supersample

def canvas(px):
    return Image.new("L", (px*SS, px*SS), 0)

def finish(mask, px, color=(255,255,255)):
    mask = mask.resize((px, px), Image.LANCZOS)
    img = Image.new("RGBA", (px, px), color + (0,))
    img.putalpha(mask)
    return img

def P(pts, px):
    return [(x*px*SS, y*px*SS) for x, y in pts]

def thick_line(d, p0, p1, w, px, fill=255):
    (x0,y0),(x1,y1) = p0, p1
    dx, dy = x1-x0, y1-y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy/L*w/2, dx/L*w/2
    d.polygon(P([(x0+nx,y0+ny),(x1+nx,y1+ny),(x1-nx,y1-ny),(x0-nx,y0-ny)], px), fill=fill)

def diamond(d, cx, cy, w, h, ang, px, fill=255):
    # leaf-shaped spear head pointing along ang
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(dx, dy):
        return (cx + dx*ca - dy*sa, cy + dx*sa + dy*ca)
    pts = [rot(h/2,0), rot(0,w/2), rot(-h/2,0), rot(0,-w/2)]
    d.polygon(P(pts, px), fill=fill)

def circle(d, cx, cy, r, px, fill=255):
    d.ellipse(P([(cx-r,cy-r),(cx+r,cy+r)], px), fill=fill)

# ---------------------------------------------------------------- Phalangite
def phalangite(px):
    m = canvas(px); d = ImageDraw.Draw(m)
    # two sarissas crossed in an X behind the shield
    for (bx, by, tx, ty) in ((0.14,0.94,0.78,0.08), (0.86,0.94,0.22,0.08)):
        ang = math.atan2(ty-by, tx-bx)
        thick_line(d, (bx,by), (tx,ty), 0.052, px)
        diamond(d, tx, ty, 0.072, 0.165, ang, px)
    # aspis shield with concentric grooves
    circle(d, 0.5, 0.63, 0.30, px, 255)
    circle(d, 0.5, 0.63, 0.245, px, 0)
    circle(d, 0.5, 0.63, 0.215, px, 255)
    circle(d, 0.5, 0.63, 0.115, px, 0)
    circle(d, 0.5, 0.63, 0.075, px, 255)
    return finish(m, px)

# --------------------------------------------------------------- Pezhetairoi
HORSE = [
    (0.200,0.955),(0.645,0.955),(0.628,0.800),(0.618,0.700),
    (0.700,0.650),(0.800,0.610),(0.885,0.585),(0.955,0.560),
    (0.975,0.500),(0.958,0.442),(0.870,0.425),(0.780,0.400),
    (0.706,0.360),(0.668,0.286),(0.628,0.196),
    (0.648,0.075),(0.575,0.150),(0.548,0.045),(0.487,0.168),
    (0.430,0.200),
    (0.360,0.250),(0.395,0.300),(0.310,0.360),(0.345,0.420),
    (0.265,0.480),(0.300,0.545),(0.232,0.620),(0.258,0.700),
    (0.205,0.790),(0.215,0.880),
]
def pezhetairoi(px):
    m = canvas(px); d = ImageDraw.Draw(m)
    d.polygon(P(HORSE, px), fill=255)
    circle(d, 0.700, 0.430, 0.026, px, 0)   # eye
    circle(d, 0.915, 0.505, 0.018, px, 0)   # nostril
    return finish(m, px)

# -------------------------------------------------------------- Vergina Sun
def vergina(px, rays=16):
    m = canvas(px); d = ImageDraw.Draw(m)
    cx = cy = 0.5
    r_in, r_out = 0.175, 0.475
    half = math.pi/rays * 0.74
    for i in range(rays):
        a = 2*math.pi*i/rays - math.pi/2
        tip  = (cx + r_out*math.cos(a),        cy + r_out*math.sin(a))
        l_in = (cx + r_in*math.cos(a-half),    cy + r_in*math.sin(a-half))
        r_inp= (cx + r_in*math.cos(a+half),    cy + r_in*math.sin(a+half))
        mid  = 0.72
        l_md = (cx + r_out*mid*math.cos(a-half*0.42), cy + r_out*mid*math.sin(a-half*0.42))
        r_md = (cx + r_out*mid*math.cos(a+half*0.42), cy + r_out*mid*math.sin(a+half*0.42))
        d.polygon(P([l_in, l_md, tip, r_md, r_inp], px), fill=255)
    circle(d, cx, cy, 0.215, px, 255)
    circle(d, cx, cy, 0.150, px, 0)
    circle(d, cx, cy, 0.085, px, 255)
    return finish(m, px)

def civ_backdrop(w, h):
    """Civ background art: deep gradient, large Vergina Sun watermark, sarissa rays.
    Deliberately abstract - procedural art cannot match Firaxis' painted civ backdrops,
    but it reads as intentional rather than missing."""
    bg = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / (h - 1)
        # deep navy at the top easing into a warm bronze floor
        d.line([(0, y), (w, y)],
               fill=(int(14 + 52*t*t), int(18 + 40*t*t), int(30 + 26*t*t)))
    # sarissa hint: faint diagonal shafts
    shafts = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(shafts)
    step = max(w, h) // 9
    for i in range(-h, w + h, step):
        sd.line([(i, h), (i + int(h * 0.42), 0)], fill=16, width=max(2, w // 420))
    bg.paste(Image.new("RGB", (w, h), (226, 198, 140)), (0, 0), shafts)
    # Vergina Sun watermark, centred and generously sized
    side = int(min(w, h) * 0.82)
    sun = vergina(512).resize((side, side), Image.LANCZOS)
    a = sun.split()[3].point(lambda v: int(v * 0.16))
    tint = Image.new("RGBA", sun.size, (231, 193, 106, 0))
    tint.putalpha(a)
    bg.paste(tint, ((w - side)//2, (h - side)//2), tint)
    return bg

def panel_bg(w=1024, h=1024):
    """Dark civ backdrop with a large, faint Vergina Sun watermark."""
    bg = Image.new("RGB", (w, h), (16, 20, 30))
    # vertical gradient toward a warmer base
    grad = Image.new("RGB", (1, h))
    gd = ImageDraw.Draw(grad)
    for y in range(h):
        t = y / (h - 1)
        gd.point((0, y), fill=(int(16 + 30*t), int(20 + 26*t), int(30 + 22*t)))
    bg = Image.blend(bg, grad.resize((w, h)), 0.85)
    sun = vergina(min(w, h)).resize((int(w*0.78), int(w*0.78)), Image.LANCZOS)
    a = sun.split()[3].point(lambda v: int(v * 0.13))
    sun.putalpha(a)
    tint = Image.new("RGBA", sun.size, (214, 176, 94, 0))
    tint.putalpha(a)
    bg.paste(tint, ((w - sun.width)//2, (h - sun.height)//2), tint)
    return bg

OUT = os.environ.get("OUTDIR", ".")
os.makedirs(OUT, exist_ok=True)
jobs = [
    ("unitflag_phalangite.png",  phalangite, 128),
    ("fi_unit_phalangite_64.png",phalangite, 64),
    ("unitflag_pezhetairoi.png", pezhetairoi,128),
    ("fi_unit_pezhetairoi_64.png",pezhetairoi,64),
    ("civ_sym_macedon.png",      vergina,    256),
]
for name, fn, px in jobs:
    fn(px).save(os.path.join(OUT, name))
    print("wrote", name, px)
_bg = panel_bg()
for n in ("bg_panel_macedon.png", "bg-panel-macedon.png"):
    _bg.save(os.path.join(OUT, n))
    print("wrote", n, _bg.size)
for name, w, h in (("lsbg_macedon_1080.png", 1920, 1080),
                   ("lsbg_macedon_720.png", 1280, 720),
                   ("cg_macedon_vert.png", 768, 1152)):
    img = civ_backdrop(w, h)
    img.save(os.path.join(OUT, name))
    print("wrote", name, img.size)
