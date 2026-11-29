"""Collect exact extra-diagnostic crease locations, without changing a gate."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import sa6_common as C

reference_file, candidate_file, body_file, output = sys.argv[1:]
reference = dict(np.load(reference_file))
candidate = dict(np.load(candidate_file))
assert np.array_equal(reference['ev'], candidate['ev'])
body = dict(np.load(body_file))
Q = C.load()['Q']
points = body['pts']
zone = cKDTree(points).query(body['Vs'][candidate['ev']].mean(1))[0] <= 1 if len(points) else np.zeros(len(candidate['ev']), bool)
ref_pose = np.array([n.rsplit('@',1)[0] for n in reference['names']])
ref_f = np.array([float(n.rsplit('@',1)[1]) for n in reference['names']])
selected = np.zeros(len(candidate['ev']), bool)
frames = []
for row, (name, angle) in enumerate(zip(candidate['names'], candidate['X'])):
    pose, fraction = name.rsplit('@',1); fraction=float(fraction)
    envelope=reference['X'][(ref_pose==pose)&(np.abs(ref_f-fraction)<=.0125+1e-7)].astype(float).max(0)
    inherited=np.unpackbits(candidate['XL'][row])[:len(zone)].astype(bool)
    allowed=~candidate['arm'] & ~candidate['mouth'] & ~(zone & inherited)
    flagged=(angle>90)&((envelope<88)|(angle>envelope+2))&allowed
    selected |= flagged
    if flagged.any():frames.append(dict(pose=pose,fraction=fraction,edges=np.flatnonzero(flagged).tolist()))
edges = candidate['ev'][selected]
vertices = np.unique(edges)
quads = np.flatnonzero(np.isin(Q,vertices).any(1))
support = np.unique(Q[quads])
# These are seed-quad connectivity groups, not an independence certificate.
# Adjacent quads outside this first expansion can still couple the groups.
parent = {int(v):int(v) for v in support}
def root(v):
    while parent[v]!=v:
        parent[v]=parent[parent[v]];v=parent[v]
    return v
for quad in Q[quads]:
    a=root(int(quad[0]))
    for vertex in quad[1:]: parent[root(int(vertex))]=a
components={}
for vertex in support:components.setdefault(root(int(vertex)),[]).append(int(vertex))
record=dict(reference=reference_file,candidate=candidate_file,unique_flagged_edges=int(selected.sum()),
            target_edges=edges.tolist(),seed_vertices=vertices.tolist(),expanded_support=support.tolist(),
            support_components=sorted(components.values(),key=len,reverse=True),
            component_scope='Expanded seed-quad connectivity only; groups are not certified independent for fitting',frames=frames)
Path(output).write_text(json.dumps(record,indent=2))
print('flagged edges',len(edges),'seed vertices',len(vertices),'support',len(support),'component sizes',[len(x) for x in record['support_components']],flush=True)
