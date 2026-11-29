# sa6_correctives.py : Saurin RP6 bounded pose-space corrective shapes (order a407015 §8-§10).
#   A corrective FAMILY = one joint degree of freedom (bone, local axis).  Its driver = the swing-twist TWIST angle of the bone's LOCAL rotation
#   (R_parent^T R_bone) about that axis -- read from the posed armature only (never from the pose name).  A family holds signed angle samples
#   s_1 < ... < s_n with rest-space vertex deltas; the implicit sample 0 has delta 0.  Activation = piecewise-linear hat interpolation over the samples,
#   held at the outermost sample (bounded: never extrapolated).  Neutral (all twists 0) -> every key 0 -> the neutral mesh is untouched exactly.
#   Shape-key semantics = Blender / UE morph-before-skinning: posed = sum_b w_b (R_b (v + d) + t_b).
#   SOLVER (per pose / fraction): current = LBS + existing correctives; region = vertices whose bone blend is non-rigid (rotation spread) or that
#   touch a flipped quad, dilated 3 rings; boundary ring held at current; interior solved by ARAP (uniform quad-edge + diagonal weights, rotations
#   initialised to the polar factor of the blended LBS matrix, 12 local/global iterations).  Posed residual -> rest delta d = M_v^-1 (P* - P_cur)
#   (M_v = sum w_b R_b, exact inverse of the shape-key-through-LBS map) -> added to the sample of the family whose pivot is nearest the vertex.
import sys, os, json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def twist(R, a):
    q = Rot.from_matrix(R).as_quat(); a = np.asarray(a, float); a = a / np.linalg.norm(a); t = 2 * np.degrees(np.arctan2(q[:3] @ a, q[3]))
    return (t + 180) % 360 - 180
def fam_key(b, ax, layer=None): ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); return ('%s:' % layer if layer else '') + b + '|' + ','.join('%.5f' % x for x in ax)
#   layer families (rig v002, order 07a3f24c §2): f['layer'] = 'muscle' marks an authored elbow-driven muscle family (sa6_muscle.py).  It evaluates like any
#   family (same driver, hat interpolation, Blender shape keys) but is never chosen by resolve(): the fit adds its corrections to its own families on top.
class Correctives:
    def __init__(self, rig, snap=4.0): self.r = rig; self.F = {}; self.snap = snap; self.PK = {}          # key -> dict(bone, axis, pivot, samples[list], D[list of (idx, delta)])
    def driver(self, T, f):
        p = self.r.par[f['bone']]; R = T[f['bone']][0]; Rp = T[p][0] if p else np.eye(3); return twist(Rp.T @ R, f['axis'])
    def hat(self, s, x):
        """weights over samples s (sorted, implicit 0) at driver x -> list of (k, w)"""
        pts = sorted([(v, k) for k, v in enumerate(s)] + [(0.0, -1)]); xs = [p[0] for p in pts]
        if x <= xs[0]: return [(pts[0][1], 1.0)] if pts[0][1] >= 0 else []
        if x >= xs[-1]: return [(pts[-1][1], 1.0)] if pts[-1][1] >= 0 else []
        i = np.searchsorted(xs, x) - 1; t = (x - xs[i]) / (xs[i + 1] - xs[i]); out = []
        if pts[i][1] >= 0 and t < 1: out.append((pts[i][1], 1 - t))
        if pts[i + 1][1] >= 0 and t > 0: out.append((pts[i + 1][1], t))
        return out
    def delta(self, T, detail=False):
        d = np.zeros_like(self.r.V); act = {}
        for key, f in self.F.items():
            x = self.driver(T, f); ws = self.hat(f['samples'], x)
            for k, w in ws:
                idx, dd = f['D'][k]; d[idx] += w * dd
            act[key] = (x, ws)
        for name, pk in self.PK.items():                       # pose keys: product of per-joint tents (exactly 0 when any driving joint is at rest)
            w = self.pk_weight(T, pk)
            if w > 0: d[pk['idx']] += w * pk['d']
            act['PK:' + name] = (w, [(0, w)] if w > 0 else [])
        return (d, act) if detail else d
    def pk_weight(self, T, pk):
        """Product of driver tents, with their inner edge clipped to neutral."""
        w = 1.0; wd = pk.get('width')
        for j, (b, ax, s) in enumerate(pk['drivers']):
            x = self.driver(T, dict(bone=b, axis=ax))
            if x * s <= 0: return 0.0
            width = abs(wd[j]) if wd else abs(s)
            # A widened key still ramps from exactly zero at the reference pose.
            activation = min(x / s, 1.0 - abs(x - s) / width)
            w *= max(0.0, activation)
            if w == 0: break
        return w
    def rehat(self, bone, axis):
        """rig v002 fits (PK_HAT_EXACT=1): the single-driver fraction keys on one joint axis form a partition of unity over the driver angle: each key's
        half-width = the distance to its nearer neighbouring key on the same side of 0 (the first key: its own angle).  With the girdle coupling the humeral
        angles of shoulder_abd90 fractions are not proportional to the fraction (22.5 / 40.2 / 55.3 / 70.4 deg), so step x |s| / f still overlapped by ~20 %
        and the 75 % / 100 % solves kept alternating; exact neighbour spacing removes the overlap."""
        a = np.asarray(axis, float) / np.linalg.norm(axis); grp = []
        for k, pk in self.PK.items():
            if '@' in k and len(pk['drivers']) == 1 and pk['drivers'][0][0] == bone and abs(float(np.dot(np.asarray(pk['drivers'][0][1], float) / np.linalg.norm(pk['drivers'][0][1]), a))) > 0.9999:
                grp.append((float(pk['drivers'][0][2]) * float(np.sign(np.dot(pk['drivers'][0][1], a))), k))
        for sg in (1, -1):
            ss = sorted((abs(v), k) for v, k in grp if np.sign(v) == sg and abs(v) > 1e-6)
            for i, (v, k) in enumerate(ss):
                lo = v - (ss[i - 1][0] if i else 0.0); hi = (ss[i + 1][0] - v) if i + 1 < len(ss) else lo
                self.PK[k]['width'] = [max(1e-3, min(lo, hi))]
    def add_pose_key(self, name, drivers, idx, dd):
        """pose-space key (resolves conflicts between poses that share joint angles but need different local shapes): driver = product over its driving
        joints of tent(x_j; 0 -> s_j -> 2 s_j), s_j = the joint's measured twist in the owning pose."""
        if name not in self.PK and os.environ.get('PK_MERGE_SAME', '1') == '1':
            # an existing key with the same drivers (same joints / axes / angles) is the same pose under another name (rig v002: shoulder_abd45 at 1.0 =
            # shoulder_abd90 at 0.5, total 45 deg): a second key would double-apply at that pose and the two names' solves ping-pong -> add to the existing key
            dn = [(b, np.asarray(a, float) / np.linalg.norm(a), float(s_)) for b, a, s_ in drivers]
            for k_, pk_ in self.PK.items():
                if len(pk_['drivers']) == len(dn) and all(b1 == b2 and abs(float(np.dot(np.asarray(a1, float) / np.linalg.norm(a1), a2))) > 0.9999 and abs(s1 - s2) < 0.05
                                                          for (b1, a1, s1), (b2, a2, s2) in zip(pk_['drivers'], dn)):
                    name = k_; break
        if name not in self.PK:
            self.PK[name] = dict(drivers=[(b, list(np.asarray(a, float)), float(s_)) for b, a, s_ in drivers], idx=np.zeros(0, np.int64), d=np.zeros((0, 3)))
            hs = float(os.environ.get('PK_HAT_STEP', '0.25' if __import__('sa6_common').RIGV != 'v001' else '0'))
            if hs > 0 and '@' in name:
                # rig v002 fits: a fraction key 'pose@f' spans to the neighbouring fraction samples (half-width = step x |s| / f), like the per-body bake keys.
                # The default 0 -> s -> 2s tent made the 75 % and 100 % keys of shoulder_abd90 overlap (weights 0.73 / 0.79 at each other's angle): the creator-
                # state fits alternated between them for 8 rounds (17 of 19 states unconverged).
                try: fr = float(name.rsplit('@', 1)[1])
                except ValueError: fr = 0.0
                if fr > 0: self.PK[name]['width'] = [abs(float(s_)) * hs / fr for _, _, s_ in drivers]
                if os.environ.get('PK_HAT_EXACT') == '1' and len(drivers) == 1: self.rehat(drivers[0][0], drivers[0][1])
        pk = self.PK[name]; full = np.zeros((self.r.nv, 3)); full[pk['idx']] = pk['d']; full[idx] += dd; nz = np.nonzero(np.abs(full).sum(1) > 1e-9)[0]; pk['idx'] = nz; pk['d'] = full[nz]
        return name
    def interp_at(self, f, x):
        n = self.r.nv; d = np.zeros((n, 3))
        for k, w in self.hat(f['samples'], x):
            idx, dd = f['D'][k]; d[idx] += w * dd
        return d
    def resolve(self, bone, axis, tol_deg=30.0):
        """family for a driving (bone, axis): an existing family of the same bone whose axis is within tol_deg (either sign) is reused (one driver per
        joint degree of freedom: nearly parallel axes would double-activate), else a new family key."""
        a = np.asarray(axis, float); a = a / np.linalg.norm(a)
        for k, f in self.F.items():
            if f.get('layer'): continue
            if f['bone'] == bone and abs(np.dot(f['axis'], a)) > np.cos(np.radians(tol_deg)): return k, np.asarray(f['axis'])
        return fam_key(bone, a), a
    def add(self, key, bone, axis, pivot, x, idx, dd):
        if key not in self.F: self.F[key] = dict(bone=bone, axis=list(np.asarray(axis, float) / np.linalg.norm(axis)), pivot=list(pivot), samples=[], D=[])
        f = self.F[key]
        near = sorted([k for k, s in enumerate(f['samples']) if abs(s - x) < self.snap], key=lambda k: abs(f['samples'][k] - x))   # snap to an existing sample
        if near: k = near[0]
        else:                                                    # new sample: initialise with the current interpolated value (no change), then add
            cur = self.interp_at(f, x); nz = np.nonzero(np.abs(cur).sum(1) > 0)[0]; f['samples'].append(float(x)); f['D'].append((nz, cur[nz])); k = len(f['samples']) - 1
        i0, d0 = f['D'][k]; full = np.zeros((self.r.nv, 3)); full[i0] = d0; full[idx] += dd; nz = np.nonzero(np.abs(full).sum(1) > 1e-9)[0]; f['D'][k] = (nz, full[nz])
    def save(self, path, meta):
        out = dict(meta); out['families'] = []
        arrays = {}
        for j, (key, f) in enumerate(sorted(self.F.items())):
            pre = 'MU' if f.get('layer') == 'muscle' else 'CF'
            o = order = np.argsort(f['samples']); rec = dict(id='%s%03d' % (pre, j), bone=f['bone'], axis_parent_frame=f['axis'], pivot_rest_cm=f['pivot'], samples_deg=[f['samples'][k] for k in o], keys=[])
            if f.get('layer'): rec['layer'] = f['layer']; rec['layer_params'] = f.get('layer_params', {})
            for k in o:
                idx, dd = f['D'][k]; nm = '%s_%s_%+.1f' % ('%s%03d' % (pre, j), f['bone'], f['samples'][k]); arrays[nm + '_idx'] = idx.astype(np.int32); arrays[nm + '_d'] = dd.astype(np.float32)
                rec['keys'].append(dict(name=nm, sample_deg=f['samples'][k], n_vertices=int(len(idx)), max_delta_cm=float(np.linalg.norm(dd, axis=1).max()) if len(idx) else 0.0,
                                        mean_delta_cm=float(np.linalg.norm(dd, axis=1).mean()) if len(idx) else 0.0))
            out['families'].append(rec)
        out['pose_keys'] = []
        for j, (name, pk) in enumerate(sorted(self.PK.items())):
            nm = 'PK%03d_%s' % (j, name.replace(':', '_').replace(' ', '_')); arrays[nm + '_idx'] = pk['idx'].astype(np.int32); arrays[nm + '_d'] = pk['d'].astype(np.float32)
            out['pose_keys'].append(dict(name=nm, pose=name, drivers=[dict(bone=b, axis_parent_frame=a, sample_deg=s_, **({'width_deg': pk['width'][i]} if pk.get('width') else {})) for i, (b, a, s_) in enumerate(pk['drivers'])], n_vertices=int(len(pk['idx'])),
                                         max_delta_cm=float(np.linalg.norm(pk['d'], axis=1).max()) if len(pk['idx']) else 0.0))
        np.savez_compressed(path.replace('.json', '.npz'), **arrays); json.dump(out, open(path, 'w'), indent=1)
    @classmethod
    def load(cls, rig, path):
        c = cls(rig); js = json.load(open(path)); z = np.load(path.replace('.json', '.npz'))
        for f in js['families']:
            key = fam_key(f['bone'], f['axis_parent_frame'], f.get('layer'))
            c.F[key] = dict(bone=f['bone'], axis=f['axis_parent_frame'], pivot=f['pivot_rest_cm'], samples=[k['sample_deg'] for k in f['keys']],
                            D=[(z[k['name'] + '_idx'].astype(np.int64), z[k['name'] + '_d'].astype(np.float64)) for k in f['keys']])
            if f.get('layer'): c.F[key]['layer'] = f['layer']; c.F[key]['layer_params'] = f.get('layer_params', {})
        for pk in js.get('pose_keys', []):
            c.PK[pk['pose']] = dict(drivers=[(d_['bone'], d_['axis_parent_frame'], d_['sample_deg']) for d_ in pk['drivers']], idx=z[pk['name'] + '_idx'].astype(np.int64), d=z[pk['name'] + '_d'].astype(np.float64), name=pk['name'])
            if all('width_deg' in d_ for d_ in pk['drivers']): c.PK[pk['pose']]['width'] = [d_['width_deg'] for d_ in pk['drivers']]
        return c
# ---------------- solver ----------------
_BP = {}
def base_protect(cfg):
    """the base configuration's protected set (vertex ids, carried to every creator body by topology)"""
    if cfg not in _BP:
        import sa6_pose as _SP, sa6_common as _C
        _BP[cfg] = Solver(_SP.Rig(cfg, _C.w_path(cfg))).protect.copy()
    return _BP[cfg]
PLEAT_GATE = os.environ.get('PLEAT_GATE', '0') == '1'; PLEAT_DEG = float(os.environ.get('PLEAT_DEG', 90)); PLEAT_MOUTH = ('head', 'rostrum_cap')   # rig v002 pass 9 (Solver.pleat_edges)
PLEAT_ARM = os.environ.get('PLEAT_ARM', '0') == '1'; PLEAT_ARM_BONES = ('clavicle_', 'upperarm_', 'forearm_')   # pass 9b: gate scope = the pleat audit's regression scope
class Solver:
    def __init__(self, rig):
        self.r = rig; Q = rig.Q; nv = rig.nv
        E = np.r_[Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]], Q[:, [0, 2]], Q[:, [1, 3]]]; E = np.unique(np.sort(E, 1), axis=0); self.E = E
        self.A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(nv, nv)).tocsr()
        Qe = np.unique(np.sort(np.r_[Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]], 1), axis=0)
        self.A1 = sp.coo_matrix((np.ones(2 * len(Qe)), (np.r_[Qe[:, 0], Qe[:, 1]], np.r_[Qe[:, 1], Qe[:, 0]])), shape=(nv, nv)).tocsr()
        self.rigid = rig.W.max(1) > 0.999
        # PROTECTED set (RP6 v002): never moved by any corrective -- (a) the rigid head unit (head weight >= 0.999: cranium, rostrum, eyes, display),
        # (b) rigid claw caps, (c) every rigid landmark vertex + 2 quad rings (rigid part only): measurement anchors of the frozen anatomy.
        # Contacts against these parts are resolved on the soft side only.
        import sa6_common as _C
        lab = np.zeros(nv, bool); lab[Q[np.isin(rig.ql, ('claw cap',))].ravel()] = True
        lmv = np.zeros(nv, bool)
        for p_ in rig.LM.values(): lmv[int(np.argmin(np.linalg.norm(rig.V - np.asarray(p_), axis=1)))] = True if rig.cfg == 'M' else False
        if rig.cfg != 'M':
            import sa6_skeleton as _SK
            for p_ in rig.LM.values(): lmv[int(np.argmin(np.linalg.norm(rig.V - _SK.transfer(p_, rig.V), axis=1)))] = True
        self.protect = (rig.W[:, rig.bi['head']] > 0.999) | (lab & self.rigid)
        m_ = lmv & self.rigid
        for _ in range(2): m_ = m_ | (self.A1 @ m_.astype(np.float32) > 0)
        self.protect |= m_ & self.rigid
        # rig v002: on a creator state / body rig (landmarks re-found on its own geometry) ALSO protect the BASE configuration's set by vertex id -- the
        # set every rigidity gate measures (sa6_blend.rigid_ids); without it a state-layer or bake fit can move base-protected vertices it does not know
        # are rigid (found by the v002 END_MUFAHI bake: blend rigid 0.139 cm at hip_flex70 / tail poses).
        bc = getattr(rig, 'base_cfg', None)
        if rig.cfg == 'state' and bc and _C.RIGV == 'v002': self.protect |= base_protect(bc)
    TEAR_RATIO, TEAR_CM = 2.5, 0.75
    def tear_edges(self, P):
        """tension tears: quad edges stretched beyond TEAR_RATIO x rest AND by more than TEAR_CM (weight-seam / contact-projection artifacts)"""
        if not hasattr(self, '_E1'):
            Q = self.r.Q; self._E1 = np.unique(np.sort(np.r_[Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]], 1), axis=0)
            self._L0 = np.linalg.norm(self.r.V[self._E1[:, 0]] - self.r.V[self._E1[:, 1]], axis=1)
        L = np.linalg.norm(P[self._E1[:, 0]] - P[self._E1[:, 1]], axis=1); m = (L > self.TEAR_RATIO * self._L0) & (L - self._L0 > self.TEAR_CM)
        if PLEAT_GATE: m = m | self.pleat_edges(P)
        return m, L - self._L0
    def pleat_edges(self, P):
        """PLEAT GATE (rig v002 pass 9, PLEAT_GATE=1; regression found by sa6_pleat_audit.py): a quad edge whose dihedral angle changes by more than
        PLEAT_DEG from rest is a pleat -- two neighbouring quads folded against each other into a sharp ridge while each stays short of the flip test
        (relcos > 0).  Counted with the tension tears (same masks, allowances and repair: seeded local ARAP + fold align), over the _E1 edge list.
        Scope (pass 9b) = the audit's regression scope: edges dominated by the corrected systems (clavicle / upperarm / forearm) are not gated (PLEAT_ARM=0;
        the audit reports them for visual review: a deep skin fold, e.g. F-N shoulder_abd90 at the upperarm / spine_02 seam, plain LBS 67-75 deg + 21 flips,
        layer ~100 deg, which smoothing only deepens), and edges the accepted reference already pleats at the pose being solved are allowed (_pallow, set per
        pose by sa6_pd2_fit from PLEAT_ALLOW = the rig v001 state's pleat masks: v001 knuckle creases in fist / hand_opposition, 2-4 edges of 3-18).
        Not gated: edges of the mouth slit (both quads labelled head / rostrum_cap AND pleated by plain LBS in a jaw pose, Solver._slit) -- the slit's lip
        quads turn > 90 deg when the jaw opens under plain LBS (the opening itself, accepted on rig v001); the pleat audit (sa6_pleat_audit.py) checks the
        mouth against plain LBS of each pose.
        Per-body bakes (PLEAT_ALLOW_UNION = sa6_pleat_union.py npz): the bake tools evaluate poses without a pose name, so the allowance there is the union over
        all poses of the edges the body's rig v001 references (base configuration + every state in the body's weights) turn > 88 deg (crease edges: knuckles,
        lip corners, the heavy belly fold); the per-pose verdict is the pleat audit of the baked artifact against the same references."""
        if not hasattr(self, '_E1'): self.tear_edges(P)
        if not hasattr(self, '_pq'):
            Q = self.r.Q; E = {}
            for qi, q in enumerate(Q):
                for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): E.setdefault((min(q[a], q[b]), max(q[a], q[b])), []).append(qi)
            ks = [k for k, v in E.items() if len(v) == 2]; self._pq = np.array([E[k] for k in ks]); ev = np.array(ks)
            key = lambda e: e[:, 0].astype(np.int64) * (self.r.nv + 1) + e[:, 1]; k1 = key(self._E1); o = np.argsort(k1)
            self._pe = o[np.searchsorted(k1[o], key(ev))]; self._d0 = self._dih(self.r.V)
            ql = np.asarray(self.r.ql); mq = np.isin(ql, PLEAT_MOUTH); self._pmouth = mq[self._pq].all(1) & self._slit()
            dom = self.r.W[ev].mean(1).argmax(1); self._parm = np.array([self.r.DB[i].startswith(PLEAT_ARM_BONES) for i in dom]) & (not PLEAT_ARM); self._pev = ev
            self._punion = None
            if os.environ.get('PLEAT_ALLOW_UNION'):   # per-body bakes (sa6_bake*.py: pose-agnostic tools): edges the rig v001 references of the body pleat at ANY pose
                U = np.load(os.environ['PLEAT_ALLOW_UNION']); assert (U['ev'] == ev).all(), 'pleat union edge order differs'   # (sa6_pleat_union.py)
                self._punion = np.unpackbits(U['P'])[:len(ev)].astype(bool)
        x = np.abs(self._dih(P) - self._d0) > PLEAT_DEG; x &= ~self._pmouth & ~self._parm
        if getattr(self, '_pallow', None) is not None: x &= ~self._pallow
        if self._punion is not None: x &= ~self._punion
        m = np.zeros(len(self._E1), bool); m[self._pe[x]] = True; return m
    def unpleat(self, P, ring=3, it=20, lam=0.5):
        """PLEAT REPAIR (rig v002 pass 9b): umbrella smoothing of the posed surface on the pleated quads + ring quad rings (protected / pinned vertices fixed).
        A pleat is an angle defect between two quads, not a stretch: the tear fix (edge-length ARAP) and the fold align (relcos) keep it (found on F-N
        shoulder_abd90_xneg: plain LBS 67-75 deg at the upperarm / spine_02 seam, layer 99-111 deg, unchanged by every cascade variant)."""
        defects = self.tear_edges(P)[0]
        x = defects[self._pe] & self.pleat_edges(P)[self._pe]
        m = np.zeros(self.r.nv, bool); m[self.r.Q[self._pq[x].ravel()].ravel()] = True
        if not m.any(): return P
        m = self.dilate(m, ring) & ~self.protect & ~(self.rigid & getattr(self, 'pin', True)); deg = np.asarray(self.A1.sum(1)).ravel(); P = P.copy()
        for _ in range(it): P[m] += lam * ((self.A1 @ P)[m] / deg[m, None] - P[m])
        return P
    def _slit(self):
        """the mouth slit proper: head / rostrum_cap edges that plain LBS pleats in some jaw pose (anatomical suite + special gates, at 0.25 / 0.5 / 0.75 / 1.0).
        Pass 9 first exempted every head / rostrum_cap edge (25k edges); the pleat audit then found 10 new head pleats beside the slit at gate:jaw_open_32
        on LT90 that plain LBS does not have.  The slit itself is 83 edges."""
        import sa6_gates as GT
        PS = dict(self.r.suite('anat')); PS.update(GT.gate_poses(self.r)); s = np.zeros(len(self._pq), bool)
        for pn, spec in PS.items():
            if 'jaw' not in pn: continue
            for fr in (0.25, 0.5, 0.75, 1.0):
                T = self.r.pose(self.r.scaled(spec, fr)); s |= np.abs(self._dih(self.r.skin(T)) - self._d0) > PLEAT_DEG
        return s
    def _dih(self, P):
        Q = self.r.Q; n = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        return np.degrees(np.arccos(np.clip((n[self._pq[:, 0]] * n[self._pq[:, 1]]).sum(1), -1, 1)))
    def tear_verts(self, P):
        m, _ = self.tear_edges(P); v = np.zeros(self.r.nv, bool); v[self._E1[m].ravel()] = True; return v
    def tear_fix(self, T, P, relcos, ring=12, iters=4):
        """local ARAP seeded on the tearing edges' vertices (rigid / protected pinned) + unfold: restores rest edge lengths across a torn seam"""
        tv = self.tear_verts(P)
        if not tv.any(): return P
        self.pin = True; Ps, _, _ = self.solve(T, P, np.zeros(0, int), iters=iters, ring=ring, spread_tol=1e-4, local=True, seed=tv)
        Ps, _ = self.unfold(T, Ps, relcos); return Ps
    def dilate(self, m, k):
        for _ in range(k): m = m | (self.A1 @ m.astype(np.float32) > 0)
        return m
    def solve(self, T, Pcur, flips, iters=12, ring=3, spread_tol=2e-3, smooth=0, local=False, seed=None):
        r = self.r; W = r.W; Rb = np.stack([T[b][0] for b in r.DB]); M = np.einsum('vb,bij->vij', W, Rb)
        spread = np.zeros(r.nv)                                                               # sum_b w_b ||R_b - M_v|| (bone loop: memory-bounded)
        for j in range(len(r.DB)):
            m_ = W[:, j] > 0
            if m_.any(): spread[m_] += W[m_, j] * np.linalg.norm(Rb[j][None] - M[m_], axis=(1, 2))
        reg = (spread > spread_tol) if not local else np.zeros(r.nv, bool)      # local mode: only the folds / contacts and `ring` rings around them
        fm = np.zeros(r.nv, bool); fm[r.Q[flips].ravel()] = True
        if seed is not None: fm |= seed
        reg |= self.dilate(fm, 2)
        reg = self.dilate(reg, ring)
        if getattr(self, 'pin', True):                # rigid vertices (one bone >= 0.999) stay exactly rigid unless they carry a fold / contact themselves
            reg &= ~(self.rigid & ~self.dilate(fm, 1))
        reg &= ~self.protect                          # protected vertices are boundary (held at the current state)
        bnd = self.dilate(reg, 1) & ~reg
        I = np.nonzero(reg)[0]; B = np.nonzero(bnd)[0]; gi = -np.ones(r.nv, np.int64); gi[I] = np.arange(len(I))
        sel = reg[self.E[:, 0]] | reg[self.E[:, 1]]; E = self.E[sel]
        if smooth:                                        # smoother rotation field across the crease: Laplacian-average the blended matrices inside the region
            M9 = M.reshape(-1, 9).copy(); deg1 = np.asarray(self.A1.sum(1)).ravel()
            for _ in range(smooth): M9[I] = 0.5 * M9[I] + 0.5 * ((self.A1 @ M9)[I] / deg1[I, None])
            M = M9.reshape(-1, 3, 3)
        U, S, Vt = np.linalg.svd(M[I]); Ri = U @ Vt; dn = np.linalg.det(Ri) < 0; U[dn, :, -1] *= -1; Ri = U @ Vt
        Rall = np.repeat(np.eye(3)[None], r.nv, 0); Rall[I] = Ri
        # boundary rotations: polar of their own blend
        Ub, Sb, Vtb = np.linalg.svd(M[B]); Rall[B] = Ub @ Vtb
        V0 = r.V; P = Pcur.copy()
        # Laplacian over interior
        a, b = E[:, 0], E[:, 1]; nI = len(I)
        rows, cols, vals = [], [], []
        for x, y in ((a, b), (b, a)):
            m = reg[x]; rows.append(gi[x[m]]); cols.append(gi[x[m]]); vals.append(np.ones(m.sum()))
            m2 = m & reg[y]; rows.append(gi[x[m2]]); cols.append(gi[y[m2]]); vals.append(-np.ones(m2.sum()))
        L = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(nI, nI)).tocsc()
        fac = spl.splu(L)
        for it in range(iters):
            rhs = np.zeros((nI, 3))
            for x, y in ((a, b), (b, a)):
                m = reg[x]; e = V0[x[m]] - V0[y[m]]; Rm = 0.5 * (Rall[x[m]] + Rall[y[m]]); c = np.einsum('kij,kj->ki', Rm, e)
                fixed = m & ~reg[y]; c2 = c.copy(); c2[fixed[m]] += P[y[m]][fixed[m]]          # boundary neighbours move to rhs
                np.add.at(rhs, gi[x[m]], c2)
            P[I] = fac.solve(rhs)
            # local step
            Sx = np.zeros((r.nv, 3, 3))
            for x, y in ((a, b), (b, a)):
                m = reg[x]; e0 = V0[x[m]] - V0[y[m]]; e1 = P[x[m]] - P[y[m]]; np.add.at(Sx, x[m], np.einsum('ki,kj->kij', e0, e1))
            u, s_, vt = np.linalg.svd(Sx[I]); Rn = np.einsum('kji,klj->kil', vt, u)  # R = V U^T
            dn = np.linalg.det(Rn) < 0; vt[dn, -1, :] *= -1; Rn = np.einsum('kji,klj->kil', vt, u); Rall[I] = Rn
        return P, I, M
    def align(self, T, P, ring=6, margin=0.15, mu=20.0, nu=0.05, it=300):
        """FOLD ALIGN (rig v002, order 07a3f24c §1/§3): residual folds on a SMOOTH stretched sheet (the right posterior axillary fold at shoulder_abd90:
        quads whose posed normal has turned just past 90 deg from their dominant bone's frame, relcos -0.03 .. -0.2, which the ARAP / Laplacian cascade cannot
        clear -- Laplacian relaxation shrinks the sheet and adds folds) and tension tears around them.  Local L-BFGS on the vertices of the flipped quads and
        tearing edges dilated `ring` rings (protected vertices fixed):  sum_q max(0, margin - cos_q)^2  (cos_q = the same relcos as the fold test)
        + mu sum_e ((L - Lc) / Lc)^2 (edge lengths held at their current value, capped below the tear limit) + 50 sum_e (max(0, L - Lmax) / L0)^2 (Lmax =
        0.97 x the tear limit) + nu |P - P_start|^2.  The fold / tear thresholds themselves are unchanged; the caller keeps the result only if it scores better."""
        r = self.r
        if not hasattr(self, '_E1'): self.tear_edges(P)
        if not hasattr(r, '_dom'): r.relcos(P, T)
        fl = np.nonzero(r.relcos(P, T) < 0)[0]; m0 = self.tear_verts(P); m0[r.Q[fl].ravel()] = True
        if not m0.any(): return P
        m = self.dilate(m0, ring) & ~self.protect; fv = np.nonzero(m)[0]
        if not len(fv): return P
        qs = np.nonzero(m[r.Q].any(1))[0]; Qs = r.Q[qs]
        Rq = np.stack([T[r.DB[b]][0] for b in range(len(r.DB))])[r._dom[qs]]; ref = np.einsum('qij,qj->qi', Rq, r.n0[qs]); ref /= np.linalg.norm(ref, axis=1)[:, None]
        es = np.nonzero(m[self._E1].any(1))[0]; Es = self._E1[es]; L0 = self._L0[es]
        Lmax = np.maximum(0.97 * self.TEAR_RATIO * L0, L0 + 0.97 * self.TEAR_CM); Lc = np.minimum(np.linalg.norm(P[Es[:, 0]] - P[Es[:, 1]], axis=1), Lmax)
        def f(x):
            Q_ = P.copy(); Q_[fv] = x.reshape(-1, 3); G = np.zeros_like(Q_)
            a = Q_[Qs[:, 2]] - Q_[Qs[:, 0]]; b = Q_[Qs[:, 3]] - Q_[Qs[:, 1]]; n = np.cross(a, b); nn = np.linalg.norm(n, axis=1) + 1e-12; c = (ref * n).sum(1) / nn
            h = np.maximum(0, margin - c); e = (h ** 2).sum(); g = (-2 * h)[:, None] * (ref - c[:, None] * n / nn[:, None]) / nn[:, None]
            ga = np.cross(b, g); gb = np.cross(g, a)
            np.add.at(G, Qs[:, 2], ga); np.add.at(G, Qs[:, 0], -ga); np.add.at(G, Qs[:, 3], gb); np.add.at(G, Qs[:, 1], -gb)
            d = Q_[Es[:, 0]] - Q_[Es[:, 1]]; L = np.linalg.norm(d, axis=1) + 1e-12; rr = (L - Lc) / Lc; t = np.maximum(0, L - Lmax) / L0
            e += mu * (rr ** 2).sum() + 50 * (t ** 2).sum(); ge = (2 * mu * rr / Lc / L + 100 * t / L0 / L)[:, None] * d
            np.add.at(G, Es[:, 0], ge); np.add.at(G, Es[:, 1], -ge)
            dp = Q_[fv] - P[fv]; e += nu * (dp ** 2).sum(); G[fv] += 2 * nu * dp
            return e, G[fv].ravel()
        from scipy.optimize import minimize
        res = minimize(f, P[fv].ravel(), jac=True, method='L-BFGS-B', options=dict(maxiter=it))
        Pn = P.copy(); Pn[fv] = res.x.reshape(-1, 3); return Pn
    def unfold(self, T, P, relcos, rounds=40, it=10, grow=2, lam=0.5, pin_rigid=True):
        """flip removal: uniform-Laplacian relaxation restricted to the flipped quads' vertices (dilated by `grow`, growing each round the flips
        persist); everything else held.  Returns P, remaining flips."""
        r = self.r; P = P.copy(); deg = np.asarray(self.A1.sum(1)).ravel(); g = grow
        for k in range(rounds):
            fl = np.nonzero(relcos(P, T) < 0)[0]
            if not len(fl): return P, fl
            m0 = np.zeros(r.nv, bool); m0[r.Q[fl].ravel()] = True; m = self.dilate(m0, g)
            if pin_rigid: m &= ~(self.rigid & ~m0)
            m &= ~self.protect
            idx = np.nonzero(m)[0]
            for _ in range(it):
                avg = (self.A1 @ P) / deg[:, None]; P[idx] = (1 - lam) * P[idx] + lam * avg[idx]
            if k % 5 == 4: g += 1
        return P, np.nonzero(relcos(P, T) < 0)[0]
    def contact_plane(self, T, P, bone, pivot, eps=0.05):
        """single-hinge contact corrective: the bisector plane between the child bone's rest line carried by the parent (reversed) and its posed line, through the posed pivot; on the flexion side only,
        child-subtree-owned vertices lying past the plane on the parent side (and vice versa) are projected onto the plane (+-eps): the two tissue
        masses meet on a flat contact surface instead of interpenetrating."""
        r = self.r; p = r.par[bone]; R0, t0 = T[bone]; piv = R0 @ np.asarray(pivot) + t0
        Rp, tp = T[p]; dr = r.Tl(bone) - r.H(bone); u = -(Rp @ dr); v = R0 @ dr; u /= np.linalg.norm(u); v /= np.linalg.norm(v)   # parent side = the child's own rest line, reversed
        n = u - v
        if np.linalg.norm(n) < 1e-6: return P, 0
        n /= np.linalg.norm(n); inner = u + v
        if np.linalg.norm(inner) < 1e-6: return P, 0
        inner /= np.linalg.norm(inner)
        wc = r.W[:, [r.bi[b] for b in r.sub(bone) if b in r.bi]].sum(1)
        x = P - piv; s = x @ n; lim = 0.5 * min(np.linalg.norm(r.Tl(p) - r.H(p)), np.linalg.norm(r.Tl(bone) - r.H(bone)))
        flex = (x @ inner > 0) & (np.linalg.norm(x, axis=1) < lim)
        a = flex & (wc > 0.5) & (s > -eps); b = flex & (wc <= 0.5) & (s < eps)
        a &= ~self.protect; b &= ~self.protect
        P = P.copy(); P[a] -= (s[a] + eps)[:, None] * n; P[b] -= (s[b] - eps)[:, None] * n
        return P, int(a.sum() + b.sum())
    def contact_general(self, P, pen, rex=2.0, eps=0.05, k=200):
        """general contact corrective (digit-palm, digit-digit, any non-hinge contact): every vertex found inside another part of the posed body is
        moved onto the surface it penetrates (+eps outward), using the nearest posed quad of a different body part (REST position > rex cm away, or
        another digit), never the vertex's own neighbourhood.  Both contacting sides are treated -> they meet on a shared contact surface."""
        from scipy.spatial import cKDTree
        r = self.r; Q = r.Q; idx = np.nonzero(pen)[0]
        if not len(idx): return P, 0
        cq = P[Q].mean(1); rc = r.V[Q].mean(1); dist, ii = cKDTree(cq).query(P[idx], k=k)
        if not hasattr(self, 'part'):                                   # digit membership (each digit = its own part; -1 elsewhere)
            import sa6_common as _C
            self.part = np.full(r.nv, -1); [self.part.__setitem__(v, j) for j, v in enumerate(_C.digit_components().values())]
        pv = self.part[idx][:, None]; pq = self.part[Q[ii, 0]]
        far = (np.linalg.norm(rc[ii] - r.V[idx][:, None], axis=2) > rex) | ((pq != pv) & ((pq >= 0) | (pv >= 0)))   # another body part: far at rest, or another digit
        ok = far.any(1); first = far.argmax(1); q = ii[np.arange(len(idx)), first]
        n = np.cross(P[Q[q, 2]] - P[Q[q, 0]], P[Q[q, 3]] - P[Q[q, 1]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        s = ((P[idx] - cq[q]) * n).sum(1); mv = ok & (s < eps) & ~self.protect[idx]; P = P.copy(); P[idx[mv]] += ((eps - s[mv]))[:, None] * n[mv]
        return P, int(mv.sum())
    def body_volume(self, P):
        Q = self.r.Q; a, b, c, d = (P[Q[:, k]] for k in range(4)); return (np.einsum('ij,ij->i', a, np.cross(b, c)) + np.einsum('ij,ij->i', a, np.cross(c, d))).sum() / 6
    def volume_fix(self, T, P, V0, iters=4, tol=1.0):
        """bounded volume-preservation corrective: the closed-body volume lost (or gained) by the deformation is restored inside the joints' blend zones
        only (vertices whose bone blend is non-rigid; weight = the normalised rotation spread, so the correction fades to 0 at the rigid parts), by a
        displacement along the posed vertex normals: dP = alpha * w_v * n_v with alpha = -dV / sum(w_v A_v) (first-order exact), iterated."""
        r = self.r; W = r.W; Rb = np.stack([T[b][0] for b in r.DB]); M = W @ Rb.reshape(len(r.DB), 9); M = M.reshape(-1, 3, 3)
        spread = np.zeros(r.nv)
        for j in range(len(r.DB)):
            m_ = W[:, j] > 0
            if m_.any(): spread[m_] += W[m_, j] * np.linalg.norm(Rb[j][None] - M[m_], axis=(1, 2))
        if spread.max() < 1e-6: return P, 0.0
        wv = np.clip(spread / max(np.percentile(spread[spread > 1e-6], 95), 1e-9), 0, 1); wv[self.rigid | self.protect] = 0; wv = 3 * wv ** 2 - 2 * wv ** 3
        excl = [r.bi[b] for b in r.DB if b == 'jaw' or b.startswith(('finger', 'thumb', 'toe', 'meta'))]
        wv[W[:, excl].sum(1) > 0] = 0                      # never inflate the mouth / jaw or the digits
        Q_ = r.Q
        def varea(P_):
            a_ = np.zeros(r.nv); qa = 0.5 * np.linalg.norm(np.cross(P_[Q_[:, 2]] - P_[Q_[:, 0]], P_[Q_[:, 3]] - P_[Q_[:, 1]]), axis=1)
            for k in range(4): np.add.at(a_, Q_[:, k], qa / 4)
            return a_
        comp = np.clip(1.0 - varea(P) / np.maximum(varea(r.V), 1e-12), 0, 1)   # tissue bulges where the surface is compressed, not where it stretches
        deg1 = np.asarray(self.A1.sum(1)).ravel()
        for _ in range(10): comp = 0.5 * comp + 0.5 * (self.A1 @ comp) / deg1
        wv = wv * np.clip(comp / max(comp[wv > 0].max() if (wv > 0).any() else 1, 1e-9), 0, 1)
        P = P.copy(); Q = r.Q; dV0 = self.body_volume(P) - V0
        U_, _, Vt_ = np.linalg.svd(M); Mr = U_ @ Vt_                                             # polar rotation of the blend
        n_rest = np.zeros_like(r.V)
        for k in range(4): np.add.at(n_rest, Q[:, k], np.cross(r.V[Q[:, (k + 1) % 4]] - r.V[Q[:, k]], r.V[Q[:, (k + 3) % 4]] - r.V[Q[:, k]]))
        for _ in range(iters):
            dV = self.body_volume(P) - V0
            if abs(dV) < tol: break
            n = np.zeros_like(P)
            for k in range(4): np.add.at(n, Q[:, k], np.cross(P[Q[:, (k + 1) % 4]] - P[Q[:, k]], P[Q[:, (k + 3) % 4]] - P[Q[:, k]]) / 2)
            A = np.linalg.norm(n, axis=1) / 4                                                   # vertex area (posed)
            n = np.einsum('vij,vj->vi', Mr, n_rest)                                              # push along the REST outward normal carried by the blended
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12                                # rotation (not the crease normal: no push into the opposite wall)
            den = (wv * A * 4).sum()
            if den < 1e-9: break
            P += (-dV / den) * wv[:, None] * n
        return P, float(dV0)
    def bulge_safe(self, T, P, V0, bad, rounds=8, grow=3, **kw):
        """bulge with self-masking: after each trial the vertices of quads it newly folded / made interpenetrate (bad(P) -> vertex mask) are dilated
        `grow` rings and removed from the bulge field; the volume is re-solved on what remains.  Returns the first clean trial (or the cleanest)."""
        mask = np.zeros(self.r.nv, bool); bad0 = bad(P); best = None
        for k in range(rounds):
            Pt = self.bulge(T, P, V0, exclude=mask, **kw); b = bad(Pt) & ~bad0; nb = int(b.sum())
            if best is None or nb < best[0]: best = (nb, Pt)
            if nb == 0: return Pt, 0
            mask |= self.dilate(b, grow)
        return best[1], best[0]
    def bulge(self, T, P, V0, smooth=150, iters=6, tol=5.0, exclude=None, crease_thr=0.85, tension=None, taper=0, soft_exclude=False):
        """RP6 v002 volume corrective (replaces the concentrated volume_fix as first choice): restores the closed-body volume by a BROAD, smooth flesh
        bulge around the joint -- weight = blend-zone smoothstep(rotation spread) x (1 - crease), crease = surface compressed below 85 %% area (the
        fold itself is never pushed), the weight field Laplacian-smoothed `smooth` times (no local spikes), rigid / jaw / digit vertices 0; direction =
        rest outward normal carried by the blend's polar rotation; magnitude by a secant solve on the exact closed volume."""
        r = self.r; W = r.W; Rb = np.stack([T[b][0] for b in r.DB]); M = (W @ Rb.reshape(len(r.DB), 9)).reshape(-1, 3, 3)
        spread = np.zeros(r.nv)
        for j in range(len(r.DB)):
            m_ = W[:, j] > 0
            if m_.any(): spread[m_] += W[m_, j] * np.linalg.norm(Rb[j][None] - M[m_], axis=(1, 2))
        if spread.max() < 1e-6: return P
        wv = np.clip(spread / max(np.percentile(spread[spread > 1e-6], 95), 1e-9), 0, 1); wv = 3 * wv ** 2 - 2 * wv ** 3
        excl = W[:, [r.bi[b] for b in r.DB if b == 'jaw' or b.startswith(('finger', 'thumb', 'toe', 'meta'))]].sum(1) > 0; wv[excl] = 0
        Q = r.Q; deg = np.asarray(self.A1.sum(1)).ravel()
        def varea(P_):
            a_ = np.zeros(r.nv); qa = 0.5 * np.linalg.norm(np.cross(P_[Q[:, 2]] - P_[Q[:, 0]], P_[Q[:, 3]] - P_[Q[:, 1]]), axis=1)
            for k in range(4): np.add.at(a_, Q[:, k], qa / 4)
            return a_
        crease = np.clip((crease_thr - varea(P) / np.maximum(varea(r.V), 1e-12)) / 0.25, 0, 1)
        for _ in range(5): crease = 0.5 * crease + 0.5 * (self.A1 @ crease) / deg
        g = wv * (1 - crease)
        if tension is not None:    # RP6 v003: skin already under high tension (edges stretched toward the tear limit) is not pushed further outward
            self.tear_edges(P); rat = np.linalg.norm(P[self._E1[:, 0]] - P[self._E1[:, 1]], axis=1) / np.maximum(self._L0, 1e-9); vr = np.zeros(r.nv)
            np.maximum.at(vr, self._E1[:, 0], rat); np.maximum.at(vr, self._E1[:, 1], rat); tw = np.clip((tension - vr) / 0.4, 0, 1)
            for _ in range(5): tw = 0.5 * tw + 0.5 * (self.A1 @ tw) / deg
            g = g * tw
        if exclude is not None and soft_exclude: g[exclude] = 0      # closure v002: excluded band zeroed BEFORE smoothing too (no step at its border)
        for _ in range(smooth): g = 0.5 * g + 0.5 * (self.A1 @ g) / deg
        g[self.rigid | excl | self.protect] = 0
        if exclude is not None: g[exclude] = 0
        if taper:                  # RP6 v003: fade the field to 0 over `taper` rings toward pinned vertices (rigid landmarks at the olecranon / patella
            pin = self.rigid | excl | self.protect | (exclude if (exclude is not None and soft_exclude) else False); ring_ = pin.copy(); fall = np.ones(r.nv)   # sit on the most stretched skin: an abrupt pin tears)
            for k in range(1, taper + 1):
                nxt = self.dilate(ring_, 1); fall[nxt & ~ring_] = k / (taper + 1.0); ring_ = nxt
            g = g * fall
        U_, _, Vt_ = np.linalg.svd(M); Mr = U_ @ Vt_
        n = np.zeros_like(r.V)
        for k in range(4): np.add.at(n, Q[:, k], np.cross(r.V[Q[:, (k + 1) % 4]] - r.V[Q[:, k]], r.V[Q[:, (k + 3) % 4]] - r.V[Q[:, k]]))
        n = np.einsum('vij,vj->vi', Mr, n); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; dirn = g[:, None] * n
        P = P.copy()
        for _ in range(iters):
            dV = self.body_volume(P) - V0
            if abs(dV) < tol: break
            dd = (self.body_volume(P + 1e-3 * dirn) - self.body_volume(P)) / 1e-3
            if abs(dd) < 1e-9: break
            P += (-dV / dd) * dirn
        return P
    def segment_bulge(self, T, P, V0, seg, clear=6.0, smooth=60, iters=8, tol=5.0):
        """RP6 closure v002 volume corrective for CONTACT-LIMITED poses (heavy creator states at deep flexion: resolving the biceps / forearm contact
        removes the overlap volume): broad flesh bulge over the whole two segments the joint connects (seg mask, single-bone flesh included -- only the
        PROTECTED landmark set stays fixed), excluding every vertex closer than `clear` cm to another body part (no push back into contact), the field
        Laplacian-smoothed inside the allowed set; direction = posed vertex normal; magnitude by the same secant solve on the exact closed volume."""
        from scipy.spatial import cKDTree
        r = self.r; Q = r.Q; deg = np.asarray(self.A1.sum(1)).ravel(); dom = r.W.argmax(1)
        near = np.full(r.nv, np.inf)
        for b in np.unique(dom[seg]):
            own = seg & (dom == b); oth = ~own
            if own.any() and oth.any(): near[own] = cKDTree(P[oth & ~self.dilate(own, 2)]).query(P[own])[0]
        keep = seg & (near > clear) & ~self.protect
        if not keep.any(): return P
        g = keep.astype(float)
        for _ in range(smooth): g = 0.5 * g + 0.5 * (self.A1 @ g) / deg; g[~keep] = 0
        n = np.zeros_like(P)
        for k in range(4): np.add.at(n, Q[:, k], np.cross(P[Q[:, (k + 1) % 4]] - P[Q[:, k]], P[Q[:, (k + 3) % 4]] - P[Q[:, k]]))
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; dirn = g[:, None] * n; P = P.copy()
        for _ in range(iters):
            dV = self.body_volume(P) - V0
            if abs(dV) < tol: break
            dd = (self.body_volume(P + 1e-3 * dirn) - self.body_volume(P)) / 1e-3
            if abs(dd) < 1e-9: break
            P += (-dV / dd) * dirn
        return P
    def rest_delta(self, Pstar, Pcur, I, M):
        return I, np.linalg.solve(M[I], (Pstar[I] - Pcur[I])[:, :, None])[:, :, 0]
