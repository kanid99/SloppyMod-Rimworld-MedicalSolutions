"""Renders every frame of each machine at work, in layers: the machine, what stands in front of the person, and the glass.
   python3 animate.py <out folder> <views> [machine ...]     out/<machine>_<view>.npz"""
import sys, math, os, time
import machines as M
import numpy as np
from scipy import ndimage as nd
S = M.S
N = {"life_support": 20, "dialysis": 16, "surgical_robot": 30, "defibrillator": 24, "sterilizer": 12, "incubator": 16, "radiotherapy": 21, "hyperbaric": 3, "rehab": 6, "vaccine_lab": 10, "bed": 1}
LOCK = {"sterilizer": 6, "hyperbaric": 6}           # frames of the door wheels turning, between idle and the loop
WHO = {"radiotherapy": "lie", "rehab": "stand"}
ANG = {"south": 0, "east": 90, "north": 180, "west": 270}
def cover(name, view, P, sil):
    if WHO[name] == "stand":                                 # standing on the belt: whatever is nearer the camera
        a = math.radians(ANG[view]); y = -.27*math.sin(a) + 0*math.cos(a)
        return sil & (P[..., 1] < y - .16) & (P[..., 2] > .25)
    a = -math.radians(ANG[view]); c, s = math.cos(a), math.sin(a); Q = np.dstack([P[..., 0]*c-P[..., 1]*s, P[..., 0]*s+P[..., 1]*c, P[..., 2]])
    t = math.radians(S.TILT); d = np.array([0, -math.sin(t), math.cos(t)]); d = np.array([d[0]*c-d[1]*s, d[0]*s+d[1]*c, d[2]])
    lo, hi = np.array([-.42, -1.6, .74]), np.array([.42, .46, 1.10]); near = np.zeros(sil.shape); far = np.full(sil.shape, 1e9)
    for i in range(3):
        if abs(d[i]) < 1e-6: far = np.where((Q[..., i] < lo[i]) | (Q[..., i] > hi[i]), -1, far); continue
        t1, t2 = (lo[i]-Q[..., i])/d[i], (hi[i]-Q[..., i])/d[i]; near = np.maximum(near, np.minimum(t1, t2)); far = np.minimum(far, np.maximum(t1, t2))
    return sil & (Q[..., 2] > .9) & ~(far > near + 1e-4)
def run(OUT, name, view, phases=None):
    F, U = M.BIG.get(name, (3.2, .32)); PX = int(round(F*160)); H = round(PX*math.cos(math.radians(S.TILT))); out = {}; body, lits, cov = [], [], []
    soft = lambda m: nd.gaussian_filter(m.astype(np.float32), .6); dome = None; n = N[name]
    ph = phases if phases is not None else [None] + [("lock", (i+1)/(LOCK[name]+1)) for i in range(LOCK.get(name, 0))] + [i/n if name != "radiotherapy" else i/(n-1) for i in range(n)]
    for i, p in enumerate(ph):
        q = p[1] if isinstance(p, tuple) else 0; sc, k = M.stage(name, view, 0.0 if q else p or 0.0, p is not None and not q, q); sc.render.resolution_x = PX; sc.render.resolution_y = H
        isd = lambda o: o["grp"].startswith("dome")
        if dome is None and any(isd(o) for o in k.P):
            rd, sd, ld, _, _ = M.layer(sc, k.P, isd, "a_dome", PX, H, 20); dome = (rd, sd, ld)
        rgb, sil, _, lit, P = M.layer(sc, k.P, lambda o: not isd(o), "a_body", PX, H, 20, name in WHO)
        whole = sil | dome[1] if dome else sil
        blk = np.clip(PX/F*.045 - nd.distance_transform_edt(~whole) + .5, 0, 1); a = soft(sil); b2 = np.where(whole & ~sil, 0, blk); A = np.maximum(a, b2)
        body.append(np.dstack([rgb*a[..., None]/np.maximum(A, 1e-3)[..., None], A*255]).clip(0, 255).astype(np.uint8)); lits.append(lit)
        if name in WHO:
            c = nd.binary_opening(cover(name, view, P, sil), iterations=1); o = (blk > 0) & ~sil & (nd.distance_transform_edt(~c) < PX/F*.06); cov.append((np.maximum(soft(c), o)*255).astype(np.uint8))
    out = {"body": np.array(body), "lit": np.array(lits), "frame": F, "up": U}
    if cov: out["cover"] = np.array(cov)
    if dome:
        rd, sd, ld = dome; port = (rd.min(-1) > 175) & (rd.max(-1)-rd.min(-1) < 22); edge = nd.distance_transform_edt(sd) < PX/F*.03
        base = body[0][..., 3] > 128; ad = soft(sd)*np.where(port | (ld > .4), .9, np.where(edge, .7, np.where(base, .30, .82))); out["dome"] = np.dstack([rd, ad*255]).clip(0, 255).astype(np.uint8)
    np.savez_compressed("%s/%s_%s.npz" % (OUT, name, view), **out)
if __name__ == "__main__":
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    TEST = os.environ.get("TEST")
    for n in sys.argv[3:] or N:
        for v in sys.argv[2].split(","):
            if os.path.exists("%s/%s_%s.npz" % (OUT, n, v)) and not TEST: continue
            t = time.time(); run(OUT, n, v, [None, .30, .78] if TEST else None); print("done", n, v, round(time.time()-t), flush=True)
