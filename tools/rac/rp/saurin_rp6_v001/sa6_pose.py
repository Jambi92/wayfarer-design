# sa6_pose.py : Saurin RP6 rig pilot -- forward kinematics, LBS, the EXACT RP5 34-pose suite (sa_deform4.py definitions, re-targeted to the RP6 bone names;
#   same pivots / axes / angles), flip metric (RP5 relcos: posed quad normal vs the rest normal rotated by the quad's dominant bone).
import os, json, numpy as np, scipy.sparse as sp
import sa6_common as C
X, Y, Z = np.eye(3)
GIRDLE = C.RIGV != 'v001' and os.environ.get('RP6_GIRDLE', '1') == '1'          # v002 shoulder-girdle coupling (RP6_GIRDLE=0: comparison without it)
GIRDLE_RATIO = float(os.environ.get('RP6_GIRDLE_RATIO', '0.5')); GIRDLE_START = float(os.environ.get('RP6_GIRDLE_START', '30'))
def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
class Rig:
    def __init__(self, cfg, wfile=None):
        d = C.load(); self.cfg = cfg; self.Q = d['Q']; self.V = (d['V1'] if cfg == 'M' else d['V2']).copy(); self.nv = len(self.V); self.ql = d['qlab']
        self.P = json.load(open(C.jp_path(cfg)))['bones']; self.LM = d['LM']
        self.DB = [b for b, v in self.P.items() if v['deform']]; self.bi = {b: i for i, b in enumerate(self.DB)}
        self.par = {b: v['parent'] for b, v in self.P.items()}
        self.kids_ = {b: [c for c in self.P if self.par[c] == b] for b in self.P}
        if wfile:
            z = np.load(wfile); S = sp.csr_matrix((z['data'], z['indices'], z['indptr']), shape=tuple(z['shape'])); assert list(z['bones']) == self.DB; self.W = S.toarray().astype(np.float64)
        self.n0 = self.qn(self.V)
    def H(self, b): return np.array(self.P[b]['head'])
    def Tl(self, b): return np.array(self.P[b]['tail'])
    def sub(self, b):
        out = [b]
        for c in self.kids_[b]: out += self.sub(c)
        return out
    def qn(self, P): Q = self.Q; return np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]])
    def girdle_split(self, bn, piv, ax, deg):
        """rig v002 shoulder-girdle coupling (shoulder / elbow correction order 07a3f24c §1).  A pose entry on upperarm_<t> gives the TOTAL arm rotation
        relative to the trunk (angle `deg` about `ax`, the pose definitions are unchanged).  It is realised as a clavicle rotation about the
        sterno-clavicular joint (clavicle head) plus a glenohumeral rotation about the corrected humeral pivot, about the same axis:
            girdle = GIRDLE_RATIO x max(0, swing(humeral) - GIRDLE_START)     (default 0.5 x (swing - 30 deg): above 30 deg the arm's elevation splits 2 : 1
                                                                               glenohumeral : girdle, the scapulohumeral rhythm)
            humeral + girdle = total.
        swing(humeral) = the angle the upper-arm axis (head -> tail) turns under the humeral rotation alone, so axial twist does not raise the girdle.
        The packaged rig drives the clavicle from the humeral swing with the same function (SA_RP6 v002 driver), so a given total pose evaluates identically.
        Returns [(clavicle entry), (upperarm entry)] or the entry unchanged."""
        t = bn.split('_')[-1]; cb = 'clavicle_' + t
        if not GIRDLE or cb not in self.P: return [(bn, piv, ax, deg)]
        u = self.Tl(bn) - self.H(bn); u = u / np.linalg.norm(u)
        # elevation only: the rhythm describes raising the arm (flexion / abduction).  k = 1 - max(0, -s.ANT), s = the direction the arm tip moves (axis x upper-arm
        # axis, rest frame), ANT = anterior (+y): k = 1 for flexion (s.ANT ~ +0.98) and abduction (0), ~0 for extension (the RP5-literal flex60 = backward 60 deg:
        # with the full rhythm the retracted clavicle drove a front-axilla crease no corrective could clear).  The packaged driver uses the same factor.
        sd = np.cross(np.asarray(ax, float), u) * (1.0 if deg >= 0 else -1.0); n_ = np.linalg.norm(sd); k_ = 1.0 - max(0.0, -(sd[1] / n_)) if n_ > 1e-9 else 1.0
        def g(th): sw = np.degrees(np.arccos(np.clip(u @ (rot(ax, th) @ u), -1, 1))); return k_ * GIRDLE_RATIO * max(0.0, sw - GIRDLE_START)
        lo, hi = 0.0, abs(float(deg))
        for _ in range(60):          # humeral angle h with h + g(h) = |total| (g is monotone, slope <= GIRDLE_RATIO)
            m = 0.5 * (lo + hi); lo, hi = (m, hi) if m + g(m) < abs(deg) else (lo, m)
        h = 0.5 * (lo + hi); sg = 1.0 if deg >= 0 else -1.0; gd = g(h)
        if gd <= 1e-9: return [(bn, piv, ax, deg)]
        return [(cb, self.H(cb), ax, sg * gd), (bn, piv, ax, sg * h)]
    def expand(self, spec):
        """the spec as realised by the rig version (v002: girdle coupling on upper-arm entries without an explicit clavicle entry for that side)"""
        if C.RIGV == 'v001': return list(spec)
        has = {e[0] for e in spec}; out = []
        for e in spec:
            if e[0].startswith('upperarm_') and 'clavicle_' + e[0].split('_')[-1] not in has: out += self.girdle_split(*e)
            else: out.append(e)
        return out
    def bones_of(self, spec):
        """bones the full pose actually rotates (v002: includes the coupled clavicle)"""
        return {e[0] for e in self.expand(spec)}
    def scaled(self, spec, f): return [(b, p, a, dg * f) for b, p, a, dg in spec]
    def fracs_at(self, spec, drv, vals, lo=0.0, hi=1.0, key=None):
        """fractions f of the pose (entries scaled by f) at which drv(self.pose(f x spec)) equals each value in vals.
        v001, or a v002 pose the coupling does not change: the driver is linear in f, f = v / drv(full) (the historical formula).
        v002 coupled pose: humeral and girdle angles are not linear in f; crossings are bracketed on a 1/960 grid and bisected (30 steps)."""
        x1 = drv(self.pose(spec))
        if abs(x1) < 1e-6: return []
        if C.RIGV == 'v001' or len(self.expand(spec)) == len(spec): return [v / x1 for v in vals]
        ck = (tuple((b, tuple(np.round(a, 9)), float(dg)) for b, _, a, dg in spec), key if key is not None else id(drv)); fc = self.__dict__.setdefault('_fc', {})
        if ck not in fc:
            F = np.linspace(0, 1, 961); fc[ck] = (F, np.array([drv(self.pose(self.scaled(spec, f))) for f in F]))
        F, D = fc[ck]; out = []
        for v in vals:
            s = D - v
            for i in np.nonzero((s[:-1] == 0) | (np.sign(s[:-1]) != np.sign(s[1:])))[0]:
                a, b = F[i], F[i + 1]; sa = s[i]
                for _ in range(30):
                    m = 0.5 * (a + b); sm = drv(self.pose(self.scaled(spec, m))) - v
                    a, b, sa = (m, b, sm) if np.sign(sm) == np.sign(sa) and sm != 0 else (a, m, sa)
                out.append(0.5 * (a + b))
        return out
    def pose(self, spec):
        T = {b: (np.eye(3), np.zeros(3)) for b in self.P}
        for bn, piv, ax, deg in self.expand(spec):
            R0p, t0p = T[bn]; piv = R0p @ np.asarray(piv, float) + t0p; ax = R0p @ np.asarray(ax, float); Rm = rot(ax, deg)
            for k in self.sub(bn): R0, t0 = T[k]; T[k] = (Rm @ R0, Rm @ (t0 - piv) + piv)
        return T
    def skin(self, T, P=None, W=None):
        P = self.V if P is None else P; W = self.W if W is None else W; out = np.zeros_like(P)
        # Scan the dense weights once, in contiguous order. nonzero returns
        # bone-major / vertex-major indices, preserving the original arithmetic
        # and accumulation order without revisiting every strided column.
        bone_indices, vertices = np.nonzero((W > 0).T.copy())
        cuts = np.searchsorted(bone_indices, np.arange(len(self.DB) + 1))
        for i, b in enumerate(self.DB):
            ids = vertices[cuts[i]:cuts[i + 1]]
            if not len(ids): continue
            R0, t0 = T[b]; out[ids] += W[ids, i:i + 1] * (P[ids] @ R0.T + t0)
        return out
    def dqs(self, T, P=None, W=None):
        """dual-quaternion skinning of P (rest + shape keys) -- used ONLY as a corrective TARGET generator (the shipped deformation stays LBS + baked
        correctives, UE-native): DQS keeps the blend-zone volume under twist / swing where LBS collapses toward the chord."""
        from scipy.spatial.transform import Rotation as Rot
        P = self.V if P is None else P; W = self.W if W is None else W
        def qm(a, b):
            w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
            return np.stack([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2], -1)
        q = np.array([np.roll(Rot.from_matrix(T[b][0]).as_quat(), 1) for b in self.DB]); t = np.array([T[b][1] for b in self.DB]); dq = 0.5 * qm(np.c_[np.zeros(len(t)), t], q)
        dom = W.argmax(1); sg = np.sign((q[None] * q[dom][:, None]).sum(-1)); sg[sg == 0] = 1; Wq = W * sg
        b0 = Wq @ q; be = Wq @ dq; n = np.linalg.norm(b0, axis=1, keepdims=True); b0 /= n; be /= n
        w, v = b0[:, 0:1], b0[:, 1:]; we, ve = be[:, 0:1], be[:, 1:]
        return P + 2 * np.cross(v, np.cross(v, P) + w * P) + 2 * (w * ve - we * v + np.cross(v, ve))
    def blendR(self, T, W=None):
        W = self.W if W is None else W; Rb = np.stack([T[b][0] for b in self.DB]); return np.einsum('vb,bij->vij', W, Rb)
    def relcos(self, Pp, T, W=None):
        if W is None:
            if not hasattr(self, '_dom'): self._dom = sum(self.W[self.Q[:, k]] for k in range(4)).argmax(1)       # dominant bone per quad (cached)
            W = self.W; dom = self._dom
        else: dom = W[self.Q].mean(1).argmax(1)
        Rq = np.stack([T[self.DB[b]][0] for b in range(len(self.DB))])[dom]
        n0r = np.einsum('qij,qj->qi', Rq, self.n0); n1 = self.qn(Pp); return (n0r * n1).sum(1) / (np.linalg.norm(n0r, axis=1) * np.linalg.norm(n1, axis=1) + 1e-12)
    # ---- the RP5 34-pose suite, re-targeted (sa_deform4.py) ----
    def palm_normal(self, s):
        d = C.load(); nm = d['names']; V = self.V
        pal = np.mean([V[nm['%s_f%d_P%s' % (s, k, c)]] for k in range(1, 5) for c in 'RU'], 0) - np.mean([V[nm['%s_f%d_D%s' % (s, k, c)]] for k in range(1, 5) for c in 'RU'], 0)
        return pal / np.linalg.norm(pal)
    def digit_flex(self, s, k, degs, thumb=False):
        t = C.side_tag(s); pal = self.palm_normal(s); out = []
        for j, dg in enumerate(degs, 1):
            bn = ('thumb_%02d_%s' % (j, t)) if thumb else ('finger_%d_%02d_%s' % (k, j, t)); a, c = self.H(bn), self.Tl(bn); out.append((bn, a, np.cross(c - a, pal), dg))
        return out
    def suite(self, kind='rp5'):
        """kind='rp5': the EXACT RP5 sa_deform4 definitions (signs as written).  kind='anat': the same poses with the sagittal signs set to the anatomical
        direction (+y = anterior): the RP5 literal sagittal signs move the jaw closed, the neck / lower axial into extension, the shoulder / hip into extension,
        the elbow / knee into hyper-extension and the ankle into plantar-flexion (RP5 assumed +y posterior).  Non-sagittal poses are identical in both."""
        P = self.suite_rp5()
        if kind == 'rp5': return P
        flip = ('jaw_open_20', 'neck_flex_30', 'lower_axial_flex_25', 'shoulder_flex60', 'elbow_90', 'elbow_130', 'hip_flex70', 'knee_90', 'ankle_dorsi20')
        out = {k: ([(b, p, a, -d) for b, p, a, d in v] if k.startswith(flip) else v) for k, v in P.items()}
        # tail-root poses: RP5 pivots them about the landmark tail_root_centre, 9-10 cm above / in front of the rig's tail_01 joint (tail-root ring
        # centroid).  A bone can only rotate about its own head, so the rig-realisable pose rotates tail_01 about its head (same axis / angle); the
        # literal RP5 pivot implies an extra 4-11 cm translation of the whole tail into the pelvis (-3.8 L) and is kept only in the rp5lit record.
        for k in ('tail_root_lateral_30', 'tail_root_vertical_25', 'tail_twist_30'):
            out[k] = [(b, self.H(b), a, d) for b, p, a, d in out[k]]
        return out
    def suite_rp5(self):
        POSES = {'jaw_open_20': [('jaw', self.H('jaw'), X, 20)], 'neck_flex_30': [('neck_01', self.H('neck_01'), X, 30)], 'neck_rot_40': [('neck_01', self.H('neck_01'), Z, 40)]}
        for s, sg in (('xpos', 1), ('xneg', -1)):
            t = C.side_tag(s); S, E_, Hh, K, A = self.H('upperarm_' + t), self.H('forearm_' + t), self.H('thigh_' + t), self.H('shin_' + t), self.H('foot_' + t)
            POSES.update({'shoulder_abd45_' + s: [('upperarm_' + t, S, Y, -sg * 45)], 'shoulder_abd90_' + s: [('upperarm_' + t, S, Y, -sg * 90)], 'shoulder_flex60_' + s: [('upperarm_' + t, S, X, -60)],
                          'elbow_90_' + s: [('forearm_' + t, E_, X, -90)], 'elbow_130_' + s: [('forearm_' + t, E_, X, -130)], 'hip_flex70_' + s: [('thigh_' + t, Hh, X, -70)],
                          'knee_90_' + s: [('shin_' + t, K, X, 90)], 'ankle_dorsi20_' + s: [('foot_' + t, A, X, -20)]})
            fist = sum([self.digit_flex(s, k, (75, 95, 60)) for k in range(1, 5)], []) + self.digit_flex(s, 0, (35, 30, 25), True)
            grasp = sum([self.digit_flex(s, k, (40, 50, 30)) for k in range(1, 5)], []) + self.digit_flex(s, 0, (25, 20, 15), True)
            tips = np.array([self.Tl('finger_%d_03_%s' % (k, t)) for k in range(1, 5)] + [self.Tl('thumb_03_' + t)]); hl = tips.mean(0) - self.H('hand_' + t)
            opp = [('thumb_01_' + t, self.H('thumb_01_' + t), hl, -sg * 50)] + self.digit_flex(s, 0, (30, 25, 20), True)
            toe = lambda k, deg: ('toe_%d_01_%s' % (k, t), self.H('toe_%d_01_%s' % (k, t)), np.cross(self.Tl('toe_%d_01_%s' % (k, t)) - self.H('toe_%d_01_%s' % (k, t)), [0, 0, -1]), deg)
            POSES.update({'fist_' + s: fist, 'grasp_' + s: grasp, 'thumb_opposition_' + s: opp, 'toe_flex30_' + s: [toe(k, 30) for k in range(1, 6)], 'toe_ext30_' + s: [toe(k, -30) for k in range(1, 6)]})
        import sa6_skeleton as SK
        tr = (lambda p: p) if self.cfg == 'M' else (lambda p: SK.transfer(p, self.V))
        trc = tr(self.LM['tail_root_centre']); tc4 = tr(self.LM['tail_chain_04'])          # RP5 pivot / axis landmarks (c2: same landmark transferred)
        POSES.update({'trunk_twist_30': [('spine_01', self.H('spine_01'), Z, 30)], 'lower_axial_flex_25': [('spine_01', self.H('spine_01'), X, 25)],
                      'tail_root_lateral_30': [('tail_01', trc, Z, 30)], 'tail_root_vertical_25': [('tail_01', trc, X, 25)], 'tail_twist_30': [('tail_01', trc, tc4 - trc, 30)]})
        return POSES
