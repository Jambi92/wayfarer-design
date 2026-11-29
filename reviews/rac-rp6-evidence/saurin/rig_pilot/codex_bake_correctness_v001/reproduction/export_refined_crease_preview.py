"""Export paired, cropped posed meshes for author review; source mesh is read-only."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import sa6_blend as BL
import sa6_correctives as CC
import sa6_layer_harness as H

pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2')
name='END_MUFAHI'; bodies=pc/'bodies'
body=json.loads((bodies/'bodies.json').read_text())['bodies'][name]
rig,z=BL.rig_of(name,body,str(bodies))
initialization=H.Blend(H.load_base(rig,body['cfg']),[(w,H.load_state(rig,s)[0]) for s,w in body['w'].items()])
original=pc/'out_std_b9f3b808_u2/END_MUFAHI/it3/BK_END_MUFAHI.json'
candidate=Path('refined_basis_end_mufahi/BK_END_MUFAHI.json')
old,new=CC.Correctives.load(rig,str(original)),CC.Correctives.load(rig,str(candidate))
A=dict(np.load('pleat_reference/END_MUFAHI_transfer_hip_xpos_v002.npz'))
B=dict(np.load('refined_basis_end_mufahi/final_checks/pleats_candidate.npz'))
rf=np.array([float(n.rsplit('@',1)[1]) for n in A['names']])
near=cKDTree(z['pts']).query(rig.V[B['ev']].mean(1))[0]<=1
out=Path('refined_crease_preview');out.mkdir(exist_ok=True)
summary=[]
for fraction in (.5,.65):
    row=next(i for i,n in enumerate(B['names']) if abs(float(n.rsplit('@',1)[1])-fraction)<1e-7)
    envelope=A['X'][np.abs(rf-fraction)<=.0125+1e-7].astype(float).max(0)
    outside=~B['arm']&~B['mouth']&~(near&np.unpackbits(B['XL'][row])[:len(near)].astype(bool))
    flagged=(B['X'][row]>90)&((envelope<88)|(B['X'][row]>envelope+2))&outside
    edges=B['ev'][flagged]
    assert len(edges)
    transform=rig.pose(rig.scaled(rig.suite('anat')['hip_flex70_xpos'],fraction))
    base=initialization.delta(transform)
    before=rig.skin(transform,rig.V+base+old.delta(transform))
    after=rig.skin(transform,rig.V+base+new.delta(transform))
    focus=np.r_[before[edges.ravel()],after[edges.ravel()]]
    centre=(focus.min(0)+focus.max(0))/2
    extent=np.maximum((focus.max(0)-focus.min(0))/2+5.,7.)
    inside=((after>=centre-extent)&(after<=centre+extent)).all(1)
    quads=rig.Q[inside[rig.Q].any(1)]
    vertices=np.unique(quads)
    inverse=np.full(rig.nv,-1,dtype=np.int64);inverse[vertices]=np.arange(len(vertices))
    file=out/('hip_%03d.npz'%round(fraction*1000))
    np.savez_compressed(file,before=before[vertices],after=after[vertices],quads=inverse[quads],edges=inverse[edges],centre=centre,extent=extent,fraction=fraction)
    summary.append(dict(fraction=fraction,full_hip_degrees=70*fraction,flagged_edges=len(edges),cropped_quads=len(quads),file=str(file),sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
record=dict(status='Diagnostic preview of experimental candidates; not approved',name=name,
            original=str(original),original_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
            candidate=str(candidate),candidate_sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),
            notes='Identical rig/body/package; gray paired meshes with the same crop and view. Red marks the additional per-edge diagnostic findings. Cropping is for display only.',views=summary)
(out/'geometry_provenance.json').write_text(json.dumps(record,indent=2))
print(json.dumps(summary),flush=True)
