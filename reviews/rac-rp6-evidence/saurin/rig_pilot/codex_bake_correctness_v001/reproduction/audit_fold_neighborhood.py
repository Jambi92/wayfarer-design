"""Describe spatial fold migration without changing any acceptance rule."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import sa6_common as C

reference_file,candidate_file,body_file,output=sys.argv[1:]
A=dict(np.load(reference_file));B=dict(np.load(candidate_file));body=np.load(body_file)
assert np.array_equal(A['ev'],B['ev'])
Q=np.load(Path(C.FZ)/'SA_RP5_full_cage_freeze_candidate_v001.npz')['Q']
ev=B['ev'];lookup={tuple(e):i for i,e in enumerate(ev)}
edge_quads=np.full((len(ev),2),-1,np.int32);quad_edges=np.full((len(Q),4),-1,np.int32)
for qi,q in enumerate(Q):
    for j,(a,b) in enumerate(((0,1),(1,2),(2,3),(3,0))):
        ei=lookup.get(tuple(sorted((q[a],q[b]))),-1)
        if ei>=0:
            quad_edges[qi,j]=ei
            slot=0 if edge_quads[ei,0]<0 else 1
            edge_quads[ei,slot]=qi
near=cKDTree(body['pts']).query(body['Vs'][ev].mean(1))[0]<=1
rest_length=np.linalg.norm(body['Vs'][ev[:,1]]-body['Vs'][ev[:,0]],axis=1)
rf=np.array([float(n.rsplit('@',1)[1]) for n in A['names']]);rp=np.array([n.rsplit('@',1)[0] for n in A['names']])
rows=[]
for i,(name,angles) in enumerate(zip(B['names'],B['X'])):
    pose,f=name.rsplit('@',1);f=float(f)
    match=(rp==pose)&(np.abs(rf-f)<=.0125+1e-7);assert match.any()
    envelope=A['X'][match].astype(float).max(0)
    outside=~B['arm']&~B['mouth']&~(near&np.unpackbits(B['XL'][i])[:len(ev)].astype(bool))
    flags=np.flatnonzero((angles>90)&((envelope<88)|(angles>envelope+2))&outside)
    if not len(flags):continue
    nearby=[];unexplained=[];worse=[]
    for ei in flags:
        quads=edge_quads[ei];quads=quads[quads>=0]
        neighbor=np.unique(quad_edges[quads]);neighbor=neighbor[neighbor>=0]
        limit=float(envelope[neighbor].max())
        if limit>=88:nearby.append(int(ei))
        else:unexplained.append(int(ei))
        if angles[ei]>max(90,limit+2):worse.append(int(ei))
    original=(envelope>90)&outside;current=(angles>90)&outside
    rows.append(dict(pose=pose,fraction=f,flags=len(flags),
                     flags_near_reference_fold=len(nearby),flags_away_from_reference_fold=len(unexplained),
                     flags_steeper_than_neighbor_envelope=len(worse),
                     reference_window_crease_edges=int(original.sum()),candidate_crease_edges=int(current.sum()),
                     reference_window_rest_edge_length_cm=float(rest_length[original].sum()),
                     candidate_rest_edge_length_cm=float(rest_length[current].sum())))
record=dict(scope='Additional fold-neighborhood diagnostic ONLY; no allowance or PASS is adopted',
            reference=reference_file,candidate=candidate_file,temporal_window_fraction=.0125,
            neighborhood='Edges sharing a quad with this edge; the current edge included',
            frames_with_original_edge_flags=len(rows),
            flagged_occurrences=sum(r['flags'] for r in rows),
            flagged_occurrences_away_from_reference_fold=sum(r['flags_away_from_reference_fold'] for r in rows),
            flagged_occurrences_steeper_than_neighbor_envelope=sum(r['flags_steeper_than_neighbor_envelope'] for r in rows),rows=rows)
Path(output).write_text(json.dumps(record,indent=2))
print(json.dumps({k:v for k,v in record.items() if k!='rows'}),flush=True)
