"""Puts the rendered layers together as the game would: machine, person, what is in front of them, glass, glow.
   python3 preview.py <frames folder> all|sides out.mp4 [seconds for a still ...]"""
import sys, io, math, subprocess, numpy as np, cairosvg
from scipy import ndimage as nd
from PIL import Image, ImageFilter, ImageDraw, ImageFont
D, MODE, OUT = sys.argv[1:4]; STILL = [float(a) for a in sys.argv[4:]]
Q = 100; UPS = .577; FPS = 25                          # one tile is this many pixels, for every machine alike
T0, T1, END = 1.2, 9.6, 11.0                           # starts, stops, loops
LOOP = {"life_support": 2.8, "dialysis": 1.8, "surgical_robot": 3.6, "defibrillator": 3.6, "sterilizer": 2.4, "incubator": 1.8, "radiotherapy": 3.4, "hyperbaric": 1.5, "rehab": .7, "vaccine_lab": .8}
TITLE = {"life_support": "Life support", "dialysis": "Dialysis", "surgical_robot": "Surgical robot", "defibrillator": "Defibrillator", "sterilizer": "Sterilizer", "incubator": "Incubator", "radiotherapy": "Radiotherapy", "hyperbaric": "Hyperbaric chamber", "rehab": "Rehab station", "vaccine_lab": "Vaccine lab"}
def svg(s, w, h, cells):
    H = int(cells*Q); im = Image.open(io.BytesIO(cairosvg.svg2png(('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><g stroke="#111" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">%s</g></svg>' % (w, h, s)).encode(), output_height=H*4, output_width=H*4*w//h))); return im.convert("RGBA").resize((H*w//h, H), Image.LANCZOS)
BODY = '<path d="M58 118 Q42 122 40 160 L42 222 Q46 246 100 248 Q154 246 158 222 L160 160 Q158 122 142 118 Z" fill="{c}"/>'
FACE = '<ellipse cx="100" cy="68" rx="50" ry="52" fill="{s}"/>'
HAIR = '<path d="M50 66 Q46 10 100 10 Q154 10 150 66 Q140 40 118 38 Q84 48 62 40 Q54 50 50 66 Z" fill="{h}"/>'
def person(kind, c, s, h, cells=1.32):
    t = {"sleep": BODY+'<path d="M78 116 L100 142 L122 116" fill="none" stroke-width="5" stroke-opacity=".45"/>'+FACE+HAIR+'<path d="M72 74 Q80 80 88 74 M112 74 Q120 80 128 74 M91 98 L109 98" fill="none" stroke="#2a1a12" stroke-width="5"/>',
         "front": BODY+'<path d="M78 116 L100 142 L122 116" fill="none" stroke-width="5" stroke-opacity=".45"/>'+FACE+HAIR+'<circle cx="80" cy="74" r="4" fill="#111"/><circle cx="120" cy="74" r="4" fill="#111"/><path d="M89 98 L111 98" fill="none" stroke="#2a1a12" stroke-width="5"/>',
         "back": BODY+'<path d="M60 130 Q100 142 140 130" fill="none" stroke-width="5" stroke-opacity=".35"/>'+FACE+'<path d="M50 70 Q46 10 100 10 Q154 10 150 70 Q148 112 100 114 Q52 112 50 70 Z" fill="{h}"/>',
         "side": '<path d="M70 118 Q58 124 56 160 L60 222 Q64 246 100 248 Q138 246 140 222 L142 160 Q140 122 128 118 Z" fill="{c}"/><path d="M100 140 Q92 170 104 196" fill="none" stroke-width="5" stroke-opacity=".4"/>'+FACE+'<path d="M126 24 Q100 6 72 18 Q44 34 50 76 Q56 100 74 104 Q84 84 82 62 Q108 54 138 40 Z" fill="{h}"/><circle cx="132" cy="74" r="4" fill="#111"/><path d="M126 98 L142 98" fill="none" stroke="#2a1a12" stroke-width="5"/>'}[kind]
    return svg(t.format(c=c, s=s, h=h), 200, 260, cells)
BABY = svg('<path d="M52 104 Q40 170 70 206 Q100 220 130 206 Q160 170 148 104 Z" fill="#e9c46a"/><path d="M60 140 Q100 164 144 128 M62 172 Q100 190 140 164" fill="none" stroke-width="5" stroke-opacity=".4"/><ellipse cx="100" cy="66" rx="50" ry="50" fill="#dba988"/><path d="M88 20 Q100 6 110 20" fill="none" stroke="#5a3a26" stroke-width="7"/><path d="M72 72 Q80 78 88 72 M112 72 Q120 78 128 72 M94 92 L106 92" fill="none" stroke="#2a1a12" stroke-width="5"/>', 200, 226, .62)
G = "#8fb0a8"
WHO = {"radiotherapy": ("sleep", G, "#d9a884", "#5a3a26"), "hyperbaric": ("sleep", G, "#8a5a3c", "#1e1a18"), "rehab": ("", "#c9a34e", "#e6bd9c", "#8c3f22"), "life_support": ("sleep", G, "#e6bd9c", "#b98a4a"), "dialysis": ("sleep", G, "#8a5a3c", "#1e1a18"), "surgical_robot": ("sleep", G, "#d9a884", "#5a3a26"), "defibrillator": ("sleep", G, "#e0b896", "#4a4a4c")}
TURN = {"south": 0, "east": 90, "north": 180, "west": 270}
class Layers:
    def __init__(s, n, v):
        z = np.load("%s/%s_%s.npz" % (D, n, v)); s.up = float(z["up"]); s.w = w = int(round(float(z["frame"])*Q)); f = lambda a: Image.fromarray(a).resize((w, w), Image.LANCZOS)
        B, LT = z["body"].copy(), z["lit"].copy()
        if n == "radiotherapy" and v in ("east", "west"):         # the light on its back does not show from the side
            c = B.shape[2]//2; e = int(1.36*160); sl = slice(0, c-e) if v == "east" else slice(c+e, None)
            LT[:, :, sl] = False; q = B[:, :, sl]; q[..., :3] = np.where((q[..., 2:3].astype(int)-q[..., :1] > 40), 190, q[..., :3])
        s.body = [f(a) for a in B]; s.cover = [f(a) for a in z["cover"]] if "cover" in z else None; s.dome = f(z["dome"]) if "dome" in z else None; s.glow = []
        for b, l in zip(B, LT):                       # what shines, blurred: added on top as light
            a = b.astype(np.float32); e = a[..., :3]*l[..., None]; e = np.asarray(f(e.clip(0, 255).astype(np.uint8)), np.float32)
            hole = e*0
            for r, k in ((2.5, .35), (8, .95), (18, .8)): hole += k*nd.gaussian_filter(e, (r, r, 0))
            s.glow.append(hole)
S_ = {}
def L(n, v="south"):
    if (n, v) not in S_: S_[n, v] = Layers(n, v)
    return S_[n, v]
def index(n, t, count):
    lock = {"sterilizer": 6, "hyperbaric": 6}.get(n, 0)
    if t < T0 or t > T1: 
        u = t-T1
        return (lock-int(u/.12) if lock and 0 <= u < .12*lock else 0), 0
    u = t-T0
    if lock and u < .12*lock: return 1+int(u/.12), 0
    u -= .12*lock; m = count-1-lock; f = u/LOOP[n]
    if n == "radiotherapy": f = .5+f/2; f = f % 1; f = .5-.5*math.cos(2*math.pi*(f/1+.25)); i = round(f*(m-1))
    else: i = int(f*m) % m
    return 1+lock+i, min(u/.3, 1)*min((T1-t)/.2, 1)
def put(im, a, cx, cy, up=0): im.paste(a, (round(cx-a.width/2), round(cy-a.height/2)), a)
RNG = np.random.default_rng(4); PUFF = RNG.random((26, 4))
def puffs(im, box, t, k, col, up, size):
    a = Image.new("RGBA", im.size); d = ImageDraw.Draw(a); x0, y0, x1, y1 = box
    for px, py, ph, sp in PUFF:
        f = (t*(.35+.3*sp)+ph) % 1; r = size*(.5+f); x = x0+(x1-x0)*px; y = y0+(y1-y0)*py-up*f; d.ellipse((x-r, y-r, x+r, y+r), fill=col+(int(120*k*math.sin(math.pi*f)),))
    a = a.filter(ImageFilter.GaussianBlur(size*.45)); im.paste(a, (0, 0), a)
def machine(im, n, v, x, y, t):
    """x, y: the middle of its footprint on the floor."""
    l = L(n, v); i, on = index(n, t, len(l.body)); cy = y-l.up*Q; put(im, l.body[i], x, cy); a = math.radians(TURN[v]); back = v == "north"
    def at(px, py, z): return x+(px*math.cos(a)-py*math.sin(a))*Q, y-(px*math.sin(a)+py*math.cos(a)+z*UPS)*Q
    if n in ("radiotherapy", "hyperbaric"):
        p = person(*WHO[n]).rotate(TURN[v], expand=True, resample=Image.BICUBIC); c = at(0, -.42 if n == "radiotherapy" else .10, .84 if n == "radiotherapy" else 1.62); put(im, p, *c)
    if n == "rehab":
        k = {"south": "back", "north": "front"}.get(v, "side"); p = person(k, *WHO[n][1:]); 
        if v == "east": p = p.transpose(Image.FLIP_LEFT_RIGHT)
        step = 2*math.pi*t/.7; c = at(-.27, .0, .19); p = p.rotate(3.5*math.sin(step)*(on > 0), expand=True, resample=Image.BICUBIC); put(im, p, c[0], c[1]-.36*Q-(abs(math.sin(step))*.055*Q if on else 0))
    if n == "incubator": b = BABY.rotate(TURN[v]+3*math.sin(t*2), expand=True, resample=Image.BICUBIC); put(im, b, *at(0, .04, .74))
    if l.cover:
        b = l.body[i].copy(); m = np.minimum(np.asarray(l.cover[i]), np.asarray(b)[..., 3]); b.putalpha(Image.fromarray(m)); put(im, b, x, cy)
    if n == "hyperbaric" and on: 
        c0, c1 = at(-.3, -.7, 1.62), at(.3, .8, 1.62); puffs(im, (min(c0[0], c1[0]), min(c0[1], c1[1]), max(c0[0], c1[0]), max(c0[1], c1[1])), t, .75*on, (205, 240, 255), 8, 9)
    if l.dome: put(im, l.dome, x, cy)
    if n == "sterilizer" and v == "south":
        k = max(0, 1-abs(t-T1-.55)/.55); 
        if k: puffs(im, (x-.8*Q, y-.55*Q, x+.35*Q, y-.1*Q), t*1.5, 1.6*k, (245, 247, 250), 55, 11)
    g = l.glow[i]
    if on and g.any():
        a = np.asarray(im, np.float32).copy(); w = l.w; X, Y = round(x-w/2), round(cy-w/2); x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X+w, im.width), min(Y+w, im.height)
        k = (.8+.2*math.sin(t*4))*.75*on; h = g[y0-Y:y1-Y, x0-X:x1-X]; q = a[y0:y1, x0:x1]; a[y0:y1, x0:x1] = q+(255-q)*np.clip(h/255*k, 0, 1)
        im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
def bedside(im, n, x, y, t):
    l = L("bed"); put(im, l.body[0], x, y-l.up*Q); j = 0
    if n == "defibrillator" and T0 < t < T1:
        f = ((t-T0)/LOOP[n]) % 1; j = .09*math.exp(-((f-.80)/.05)**2)
    p = person(*WHO[n]); put(im, p, x, y-(.27+.5*UPS+j)*Q); b = np.asarray(l.body[1]).copy(); cut = round(l.w/2+(l.up-.32-.59*UPS)*Q); b[:cut] = 0; put(im, Image.fromarray(b, "RGBA"), x, y-l.up*Q)
try: F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
except OSError: F = ImageFont.load_default(26)
def floor(w, h):
    im = Image.new("RGB", (w, h), (104, 103, 100)); d = ImageDraw.Draw(im)
    for x in range(0, w, Q): d.line((x, 0, x, h), fill=(95, 94, 91), width=2)
    for y in range(0, h, Q): d.line((0, y, w, y), fill=(95, 94, 91), width=2)
    return im
def tag(im, x, y, s): d = ImageDraw.Draw(im); d.text((x, y), s, font=F, fill=(238, 238, 236), anchor="mm", stroke_width=4, stroke_fill=(45, 45, 44))
def every(t):
    im = floor(1000, 2000)                             # 10 x 20 tiles
    for n, x, y, bx in (("radiotherapy", 250, 250, 0), ("hyperbaric", 700, 250, 0), ("rehab", 200, 690, 0), ("vaccine_lab", 650, 650, 0), ("life_support", 200, 1050, 350), ("dialysis", 650, 1050, 750), ("surgical_robot", 200, 1400, 350), ("defibrillator", 650, 1400, 750), ("sterilizer", 200, 1750, 0), ("incubator", 700, 1750, 0)):
        if bx: bedside(im, n, bx, y, t)
        machine(im, n, "south", x, y, t); tag(im, (x+bx)/2 if bx else x, y+(165 if n in ("radiotherapy", "hyperbaric") else 185 if n == "rehab" else 130 if n == "vaccine_lab" else 100 if not bx else 135), TITLE[n])
    return im
def sides(t):
    im = floor(1200, 1700)
    for r, (n, y) in enumerate((("radiotherapy", 250), ("hyperbaric", 700), ("rehab", 1150), ("incubator", 1520))):
        for c, v in enumerate(("south", "east", "north", "west")): machine(im, n, v, 150+300*c, y, t)
        tag(im, 600, y+{"radiotherapy": 172, "hyperbaric": 198, "rehab": 190}.get(n, 105), TITLE[n])
    return im
fn = every if MODE == "all" else sides
if STILL:
    a = [fn(t) for t in STILL]; s = Image.new("RGB", (sum(i.width for i in a), a[0].height)); x = 0
    for i in a: s.paste(i, (x, 0)); x += i.width
    s.save(OUT)
else:
    a = fn(0); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % a.size, "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(int(END*FPS)): p.stdin.write(fn(f/FPS).tobytes())
    p.stdin.close(); print(p.wait())
