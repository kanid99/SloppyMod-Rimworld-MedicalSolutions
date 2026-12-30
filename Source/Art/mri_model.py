"""MRI scanner, modelled from the user's picture. Fixed RimWorld camera; only the machine turns. 2x4 cells, front = -Y."""
import sys, math, random
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0]))); os.makedirs("/tmp/mri/L", exist_ok=True)
import bpy, bmesh
import numpy as np
from mathutils import Vector
from PIL import Image
from scipy import ndimage as nd
import scene3d as S
OUT = sys.argv[1]; PX = int(sys.argv[2]); VIEWS = sys.argv[3].split(",")
FRAME, UP = 5.2, .40
GAP = .008
PLAIN = len(sys.argv) > 4 and sys.argv[4] == "none"      # no seams or bolts at all

def lathe(name, prof, cz, mat, seg=96):
    """A closed profile of (radius, y) turned about the machine's long axis."""
    bm = bmesh.new(); rings = []
    for r, y in prof:
        rings.append([bm.verts.new((r*math.sin(2*math.pi*k/seg), y, cz + r*math.cos(2*math.pi*k/seg))) for k in range(seg)])
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k+1) % seg], b[(k+1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35))
    ob = bpy.data.objects.new(name, me); me.materials.append(mat)
    return S._link(ob)

def build():
    M = lambda n, c, r=.7: S.mat(n, c, rough=r)
    white, shell, panel = M("white", (226, 225, 223)), M("shell", (216, 215, 213)), M("panel", (196, 197, 196))
    mid, dark, skirt = M("mid", (160, 160, 158)), M("dark", (92, 92, 92)), M("skirt", (128, 136, 137))
    seam, rivet, black = M("seam", (184, 185, 184)), M("rivet", (180, 181, 180)), M("screen", (30, 30, 30))
    pad, strap, hose = M("pad", (214, 214, 214), .95), M("strap", (188, 188, 188)), M("hose", (172, 172, 170))
    amber = M("amber", (224, 150, 40))
    P = []                      # (object, line group): lines are drawn where groups meet
    def add(o, g): o["grp"] = g; P.append(o); return o
    lift = [0]
    def B(g, n, x0, y0, z0, x1, y1, z1, m, b=.02):
        if n == "seam":
            if PLAIN: return
            lift[0] += 1; e = lift[0]*.00012              # never level with another seam where they cross
            z1 += e; x0 -= e; x1 += e
        add(S.box(n, x0, y0, z0, x1, y1, z1, m, bevel=b), g)
    def dot(x, y, z, axis="z", r=.017):
        if PLAIN: return
        e = {"z": (0, 0, .006), "y": (0, .006, 0), "x": (.006, 0, 0)}[axis]
        add(S.cylinder("rivet", (x-e[0], y-e[1], z-e[2]), (x+e[0], y+e[1], z+e[2]), r, rivet, 16), "")
    # --- base: a skirt with a raised deck, panel seams, rivets
    bz = .20
    B("base", "skirt", -.98, -1.96, 0, .98, 1.96, bz-.03, skirt, .05)
    B("base", "deck", -.98, -1.96, bz-.05, .98, 1.96, bz, panel, .03)
    for x in (-.70, .70): B("", "seam", x-GAP, -1.93, bz-.01, x+GAP, .3, bz+.004, seam, 0)
    for s in (-1, 1):
        B("", "seam", min(s*.40, s*.95), -.98-GAP, bz-.01, max(s*.40, s*.95), -.98+GAP, bz+.004, seam, 0)
        for y in (-1.80, -1.06, -.90):
            dot(s*.90, y, bz+.004)
            if y < 0: dot(s*.78, y, bz+.004)
    # --- gantry: a fat ring on a cradle
    cz, R, r0, yf, yb = .97, .77, .50, .22, 1.43
    B("cradle", "cradle", -.77, yf+.05, bz, .77, yb-.05, .92, mid, .03)
    add(lathe("ring", [(R-.07, yf), (R-.015, yf+.035), (R, yf+.09), (R, yb-.09), (R-.015, yb-.035), (R-.07, yb),
                       (r0+.03, yb), (r0, yb-.03), (r0, yf+.03), (r0+.03, yf)], cz, white), "ring")
    for s, y in ((-1, yf),):       # the stepped collar round the bore, both ends
        add(lathe("collar", [(r0+.13, y), (r0+.12, y+s*.03), (r0+.02, y+s*.03), (r0+.005, y+s*.01), (r0+.005, y-s*.03), (r0+.13, y-s*.03)], cz, panel), "collar")
        add(lathe("groove", [(r0+.145, y-s*.02), (r0+.145, y+s*.006), (r0+.125, y+s*.006), (r0+.125, y-s*.02)], cz, seam), "")
    add(lathe("liner", [(r0-.004, yf+.05), (r0-.004, yb-.05), (r0-.02, yb-.05), (r0-.02, yf+.05)], cz, dark), "liner")
    for y in () if PLAIN else (yf+.20, yb-.20):             # rings round the shell
        add(lathe("band", [(R+.004, y-GAP), (R+.004, y+GAP), (R-.02, y+GAP), (R-.02, y-GAP)], cz, seam), "")
    for a in (-22, 22):                    # and the seams along it
        a = math.radians(a); x, z = math.sin(a)*R, cz+math.cos(a)*R
        if PLAIN: break
        add(S.cylinder("seam", (x, yf+.2, z-.008), (x, yb-.2, z-.008), .010, seam, 12), "")
        a2 = a*1.22; x, z = math.sin(a2)*R, cz+math.cos(a2)*R
        for y in (yf+.27, yb-.27):
            add(S.ellipsoid("rivet", (x, y, z), (.017, .017, .009), rivet), "")
    add(S.cylinder("cap", (0, yb-.12, cz), (0, yb-.002, cz), R-.075, white, 96), "ring")     # solid at the back
    # --- side housings, and the control screen on the right one
    for s in (-1, 1):
        x0, x1 = sorted((s*.62, s*.95))
        B("side%d" % s, "housing", x0, .49, bz, x1, 1.44, .98, shell, .03)
        for y in (.57, 1.34): dot(s*.951, y, .90, "x"); dot(s*.951, y, .30, "x")
        B("", "seam", min(s*.945, s*.956), .52, .60-GAP, max(s*.945, s*.956), 1.40, .60+GAP, seam, 0)
        dot(s*.87, .488, .90, "y"); 
    fy = .25
    B("console", "console", .56, fy, .97, .97, .95, 1.40, white, .025)
    B("glass", "bezel", .595, fy-.012, 1.005, .94, fy+.01, 1.365, mid, .01)
    B("glass2", "screen", .62, fy-.02, 1.03, .915, fy, 1.34, black, 0)
    for z, cells in ((1.295, ((.645, .70), (.72, .80), (.82, .89))), (1.24, ((.645, .76), (.80, .87))), (1.185, ((.645, .72), (.75, .79)))):
        for a, b in cells: B("", "text", a, fy-.026, z-.012, b, fy-.01, z+.012, amber, 0)
    for x in (.70, .77, .84): add(S.cylinder("lamp", (x, fy-.028, 1.085), (x, fy-.01, 1.085), .017, amber, 16), "")
    # --- the patient table, running into the bore
    B("ped", "pedestal", -.29, -1.34, bz, .29, .35, .64, mid, .04)
    B("table", "table", -.40, -1.50, .62, .40, 1.0, .76, white, .045)
    B("mat", "mattress", -.325, -1.34, .75, .325, .9, .83, pad, .035)
    B("pillow", "pillow", -.22, .02, .82, .22, .29, .90, strap, .035)
    B("strap1", "strap", -.335, -.42, .75, .335, -.32, .845, strap, .012)
    for s in (-1, 1):
        x0, x1 = sorted((s*.07, s*.335)); B("strap2%d" % s, "strap", x0, -1.14, .75, x1, -1.04, .845, strap, .012)
        for y in (-.37, -1.09): B("clip%d%f" % (s, y), "clip", min(s*.335, s*.415), y-.05, .66, max(s*.335, s*.415), y+.05, .785, strap, .01)
    add(S.curve_path("handle", [(-.20, -1.44, .70), (-.20, -1.54, .72), (-.20, -1.55, .80), (-.12, -1.55, .82), (.12, -1.55, .82), (.20, -1.55, .80), (.20, -1.54, .72), (.20, -1.44, .70)], .022, hose), "handle")
    # --- hoses: right housing to the deck, left box to the cradle
    add(S.curve_path("hoseR", [(.86, 0.520, .80), (.86, 0.410, .80), (.86, 0.370, .70), (.86, 0.370, .30), (.86, 0.330, .235), (.86, 0.050, .235), (.84, -0.030, .235), (.66, -0.030, .235), (.60, -0.010, .235), (.60, 0.170, .235), (.60, 0.250, .26), (.60, 0.290, .40), (.60, 0.370, .42)], .027, hose), "hoseR")
    B("jbox", "junction", -.92, 0.44, .45, -.82, 0.50, .75, strap, .012)
    add(S.curve_path("hoseL", [(-.87, 0.450, .52), (-.87, 0.400, .50), (-.87, 0.390, .30), (-.87, 0.350, .235), (-.87, 0.230, .235), (-.80, 0.180, .235), (-.66, 0.180, .235), (-.62, 0.230, .25), (-.62, 0.350, .34)], .025, hose), "hoseL")
    # --- the cabinet: a solid box behind the ring, the full width of the base, to its back edge
    x1, y0, y1, zt = .96, 1.42, 1.92, 1.30
    B("cabinet", "cabinet", -x1, y0, bz-.02, x1, y1, zt, shell, .045)
    B("", "seam", -GAP, y0+.02, zt-.01, GAP, y1-.05, zt+.004, seam, 0)              # top: seam and rivets
    for s in (-1, 1):
        for x in (.10, .84):
            for y in (1.52, 1.83): dot(s*x, y, zt+.003)
        # the sides: two panels and a louvred vent
        X = s*x1; a, b = sorted((X-s*.01, X+s*.004))
        for y in (1.50, 1.84):
            for z in (.32, 1.18): dot(X, y, z, "x")
        a, b = sorted((X-s*.01, X+s*.012)); B("vent%d" % s, "vent", a, 1.51, .46, b, 1.83, .84, mid, .006)
        for k in range(4):
            a, b = sorted((X-s*.01, X+s*.018)); z = .53+k*.08; B("", "slat", a, 1.54, z-.014, b, 1.80, z+.014, dark, 0)
        # the back: a door each side
        a, b = sorted((s*.06, s*.86)); B("door%d" % s, "door%d" % s, a, y1-.01, .32, b, y1+.012, 1.16, white, .008)
        for z in (.40, 1.08): dot(s*.78, y1+.014, z, "y"); dot(s*.14, y1+.014, z, "y")
        a, b = sorted((s*.115, s*.155)); B("grip%d" % s, "grip", a, y1, .62, b, y1+.022, .86, mid, .01)
        for k in range(3):
            a, b = sorted((s*.32, s*.70)); z = .50+k*.09; B("", "slat", a, y1, z-.015, b, y1+.018, z+.015, dark, 0)
    return P

def shoot(view):
    sc = S.reset(); bpy.data.lights["sun"].energy = 1.15; parts = build(); S.face(S.group(parts), view)
    t = math.radians(S.TILT); up = Vector((0, math.cos(t), math.sin(t))); look = Vector((0, math.sin(t), -math.cos(t)))
    cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.sensor_fit = "HORIZONTAL"; cam.ortho_scale = FRAME; cam.clip_end = 100
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co)
    co.location = up*(UP*math.cos(t)) - look*30; co.rotation_euler = (t, 0, 0); sc.camera = co
    sc.render.resolution_x = PX; sc.render.resolution_y = round(PX*math.cos(t)); sc.cycles.samples = 40; sc.render.threads_mode = "AUTO"
    f = "/tmp/mri/%s_raw.png" % view; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    # which part is where, for the line work
    groups = sorted({o["grp"] for o in parts}); random.seed(3)
    col = {g: (0, (i*37 % 250 + 5)/255, (i*91 % 250 + 5)/255) for i, g in enumerate(groups)}
    for o in parts:
        if not o["grp"]: o.hide_render = True; continue
        m = bpy.data.materials.new("id"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col[o["grp"]], 1)
        w = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], w.inputs[0])
        o.data.materials.clear(); o.data.materials.append(m)
    sc.view_settings.view_transform = "Raw"; sc.render.dither_intensity = 0; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = .01
    g = "/tmp/mri/%s_id.png" % view; sc.render.filepath = g; bpy.ops.render.render(write_still=True)
    im = np.asarray(Image.open(f).convert("RGBA").resize((PX, PX), Image.LANCZOS)).astype(np.float32)
    ids = np.asarray(Image.open(g).convert("RGBA").resize((PX, PX), Image.NEAREST)).astype(np.int32)
    key = ids[..., 1]*256 + ids[..., 2]; sil = nd.binary_opening(ids[..., 3] > 127, iterations=1)
    cell = PX/FRAME
    edge = (nd.maximum_filter(key, 3) != nd.minimum_filter(key, 3)) & sil
    d = nd.distance_transform_edt(~edge); line = np.clip(cell*.0095 - d + .5, 0, 1)
    ring = nd.distance_transform_edt(~sil); black = np.clip(cell*.045 - ring + .5, 0, 1)      # the outline, outside the shape
    rgb = im[..., :3]*(1 - line[..., None]*.45) + np.array([74, 74, 74.])*line[..., None]*.45
    a = sil.astype(np.float32); a = nd.gaussian_filter(a, .7)
    rgb = rgb*a[..., None]
    A = np.maximum(a, black)
    Image.fromarray(np.dstack([rgb/np.maximum(A, 1e-3)[..., None], A*255]).clip(0, 255).astype(np.uint8), "RGBA").save(OUT + "/mri_%s.png" % view)

for v in VIEWS: shoot(v)
