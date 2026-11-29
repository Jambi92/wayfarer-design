import json
import sys
from pathlib import Path

import numpy as np

reference = dict(np.load(sys.argv[1]))
candidate = dict(np.load(sys.argv[2]))
assert np.array_equal(reference["ev"], candidate["ev"])
reference_fractions = np.array([float(name.rsplit("@", 1)[1]) for name in reference["names"]])
records = []
composition_zone = None
if len(sys.argv) > 4:
    from scipy.spatial import cKDTree
    body = np.load(sys.argv[4])
    points = body['pts']; vertices = body['Vs']
    composition_zone = cKDTree(points).query(vertices[candidate['ev']].mean(1))[0] <= 1.0 if len(points) else np.zeros(len(candidate['ev']), bool)
for row_index, (name, angles) in enumerate(zip(candidate["names"], candidate["X"])):
    pose, fraction = name.rsplit("@", 1)
    fraction = float(fraction)
    matches = np.array([n.rsplit("@", 1)[0] == pose for n in reference["names"]])
    matches &= np.abs(reference_fractions - fraction) <= 0.0125 + 1e-7
    assert matches.any(), name
    envelope = reference["X"][matches].astype(float).max(axis=0)
    outside = ~candidate["arm"] & ~candidate["mouth"]
    if composition_zone is not None:
        inherited = np.unpackbits(candidate['XL'][row_index])[:len(outside)].astype(bool)
        outside &= ~(composition_zone & inherited)
    new_edge = (angles > 90) & (envelope < 88) & outside
    worsened = (angles > 90) & (angles > envelope + 2.0) & outside
    if new_edge.any() or worsened.any():
        records.append(dict(
            pose=pose, fraction=fraction, new_edges=int(new_edge.sum()),
            worsened_edges=int(worsened.sum()),
            max_increase_deg=float((angles.astype(float) - envelope)[worsened].max()) if worsened.any() else 0,
        ))
report = dict(reference=sys.argv[1], candidate=sys.argv[2], angular_neighborhood_fraction=0.0125, tolerance_deg=2.0, composition_ownership_applied=composition_zone is not None, findings=records)
print(json.dumps(dict(poses_measured=len(candidate['names']), poses_with_findings=len(records), new_edge_sum=sum(r['new_edges'] for r in records), worsened_edge_sum=sum(r['worsened_edges'] for r in records), findings=records[:4]), indent=2))
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(json.dumps(report, indent=2))
