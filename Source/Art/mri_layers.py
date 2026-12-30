"""Cuts the MRI into game layers: base, table, straps, cover, and the masks of the parts that light up."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [HERE+"/mri_model.py", "/tmp/mri/L", "1040", "x", "soft"]
exec(open(HERE+"/mri_model.py").read().split("for v in VIEWS")[0])
MOVES = {"table", "mat", "pillow", "handle"}
def part(o):
    g = o["grp"]
    if g in MOVES: return "table"
    if g.startswith(("strap", "clip")):
        y = np.mean([(o.matrix_world @ v.co).y for v in o.data.vertices])
        return "strap" if y > -.7 else "table"
    return "body"
ANG = {"south": 0, "east": 90, "north": 180, "west": 270}
def shot(view, want):
    sc = S.reset(); bpy.data.lights["sun"].energy = 1.15; parts = build(); bpy.context.view_layer.update()
    for o in parts: o.hide_render = part(o) != want
    S.face(S.group(parts), view)
    t = math.radians(S.TILT); up = Vector((0, math.cos(t), math.sin(t))); look = Vector((0, math.sin(t), -math.cos(t)))
    cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.sensor_fit = "HORIZONTAL"; cam.ortho_scale = FRAME; cam.clip_end = 100
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co)
    co.location = up*(UP*math.cos(t)) - look*30; co.rotation_euler = (t, 0, 0); sc.camera = co
    H = round(PX*math.cos(t)); sc.render.resolution_x = PX; sc.render.resolution_y = H; sc.cycles.samples = 40
    f = "/tmp/mri/L/raw.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    im = np.asarray(Image.open(f).convert("RGBA").resize((PX, PX), Image.LANCZOS)).astype(np.float32)
    groups = sorted({o["grp"] for o in parts})
    # where every pixel is in space (rgb), and which part it belongs to (alpha would be lost, so a second pass)
    def flat(node):
        for o in parts:
            m = bpy.data.materials.new("p"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            e = nt.nodes.new("ShaderNodeEmission"); w = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], w.inputs[0]); node(nt, e, o)
            o.data.materials.clear(); o.data.materials.append(m)
    sc.view_settings.view_transform = "Raw"; sc.render.dither_intensity = 0; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = .01
    sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"
    def grab():
        g = "/tmp/mri/L/p.exr"; sc.render.filepath = g; bpy.ops.render.render(write_still=True)
        i = bpy.data.images.load(g, check_existing=False); i.colorspace_settings.name = "Non-Color"
        a = np.empty(PX*H*4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i)
        return a.reshape(H, PX, 4)[::-1][(np.arange(PX)*H/PX).astype(int)]
    def pos(nt, e, o):
        g = nt.nodes.new("ShaderNodeNewGeometry"); a = nt.nodes.new("ShaderNodeVectorMath"); a.inputs[1].default_value = (5, 5, 5)
        nt.links.new(g.outputs["Position"], a.inputs[0]); nt.links.new(a.outputs[0], e.inputs[0])
    flat(pos); p = grab(); sil = p[..., 3] > .5; P = p[..., :3] - 5
    a = -math.radians(ANG[view]); c, s = math.cos(a), math.sin(a)
    M = np.dstack([P[..., 0]*c - P[..., 1]*s, P[..., 0]*s + P[..., 1]*c, P[..., 2]])
    rank = {g: i+1 for i, g in enumerate(groups)}
    for o in parts:
        if not o["grp"]: o.hide_render = True
    flat(lambda nt, e, o: e.inputs[0].__setattr__("default_value", (rank[o["grp"]]/100, 0, 0, 1)))
    key = np.rint(grab()[..., 0]*100).astype(int)
    cell = PX/FRAME
    edge = (nd.maximum_filter(key, 3) != nd.minimum_filter(key, 3)) & sil
    line = np.clip(cell*.0095 - nd.distance_transform_edt(~edge) + .5, 0, 1)[..., None]*.45
    rgb = im[..., :3]*(1-line) + 74*line; A = nd.gaussian_filter(sil.astype(np.float32), .7)
    if want == "body":
        black = np.clip(cell*.045 - nd.distance_transform_edt(~sil) + .5, 0, 1); rgb = rgb*A[..., None]; A = np.maximum(A, black); rgb = rgb/np.maximum(A, 1e-3)[..., None]
    names = np.array([""] + groups)[np.where(key > len(groups), 0, key)]
    return np.dstack([rgb, A*255]).clip(0, 255).astype(np.uint8), M, sil, names
def save(a, n): Image.fromarray(a, "RGBA").save("/tmp/mri/L/%s.png" % n)
for view in ("south", "north", "east", "west"):
    body, M, sil, names = shot(view, "body")
    save(body, "base_"+view)
    # the cover: every bit of the machine that stands between the camera and the channel the patient slides along
    t = math.radians(S.TILT); d = np.array([0, -math.sin(t), math.cos(t)])          # towards the camera
    a = -math.radians(ANG[view]); d = np.array([d[0]*math.cos(a)-d[1]*math.sin(a), d[0]*math.sin(a)+d[1]*math.cos(a), d[2]])
    lo, hi = np.array([-.46, -1.95, .60]), np.array([.46, 1.41, 1.32])
    near = np.zeros(sil.shape); far = np.full(sil.shape, 1e9)
    for i in range(3):
        if abs(d[i]) < 1e-6:
            out = (M[..., i] < lo[i]) | (M[..., i] > hi[i]); far = np.where(out, -1, far); continue
        t1, t2 = (lo[i]-M[..., i])/d[i], (hi[i]-M[..., i])/d[i]
        near = np.maximum(near, np.minimum(t1, t2)); far = np.minimum(far, np.maximum(t1, t2))
    cov = sil & (M[..., 2] > .26) & ~(far > near + 1e-4)
    cov = nd.binary_opening(cov, iterations=6)
    outline = (body[..., 3] > 0) & ~sil & (nd.distance_transform_edt(~cov) < PX/FRAME*.06)
    m = np.maximum(nd.gaussian_filter(cov.astype(np.float32), .6), outline)
    cb = body.copy(); cb[..., 3] = (body[..., 3]*m).astype(np.uint8); save(cb, "cover_"+view)
    r = np.hypot(M[..., 0], M[..., 2]-.97)
    shell = sil & np.isin(names, ("ring", "collar", "liner")) & (M[..., 1] < 1.43)
    band = sil & (names == "ring") & (np.abs(M[..., 1]-.42) < .035) & (r > .755) & (r < .80)
    ring = sil & (names == "collar")
    scr = sil & (names == "glass2") | (sil & (M[..., 1] < .235) & (np.abs(M[..., 0]-.7675) < .1475) & (np.abs(M[..., 2]-1.185) < .155) & (M[..., 1] > .21))
    np.savez_compressed("/tmp/mri/L/m_%s.npz" % view, band=band, ring=ring, shell=shell, cov=cov, scr=scr, th=np.arctan2(M[..., 0], M[..., 2]-.97).astype(np.float32), M=M.astype(np.float32))
    for w in ("table", "strap"):
        im, M2, s2, _ = shot(view, w)
        im[..., 3] = np.where(nd.binary_dilation(s2 & (M2[..., 1] > .68), iterations=3), 0, im[..., 3])
        save(im, w+"_"+view)
    print("done", view, cov.sum(), band.sum(), ring.sum(), scr.sum(), flush=True)
