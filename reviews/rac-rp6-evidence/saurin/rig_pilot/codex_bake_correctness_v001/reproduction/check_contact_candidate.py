"""Native integrity plus a signed-separation check independent of pass labels."""
import json
import runpy
import sys
from pathlib import Path
import numpy as np
import igl
import sa6_correctives as CC
import sa6_fit as FT

name, bodies, original, candidate, output, baseline = sys.argv[1:]
tools = Path(__file__).resolve().parents[1] / 'wayfarer-design/tools/rac/rp/saurin_rp6_v001'
out = Path(output)
out.mkdir(parents=True, exist_ok=True)
sys.argv = ['sa6_bake_integrity.py', name, bodies, str(Path(candidate).parent), output]
native = runpy.run_path(str(tools / sys.argv[0]), run_name='__main__')
rig, body, initialization = native['R'], native['z'], native['P0']
keys = [('before_contact_adjustment', CC.Correctives.load(rig, baseline)), ('candidate', native['K'])]
vertex = 62286
face = np.array([4524, 52247, 33089])
triangles = np.r_[rig.Q[:, [0, 1, 2]], rig.Q[:, [0, 2, 3]]].astype(np.int64)
comp = body['comp']
noncomp = np.r_[rig.Q[~comp][:, [0, 1, 2]], rig.Q[~comp][:, [0, 2, 3]]].astype(np.int64)
contact_quads = np.flatnonzero(np.isin(rig.Q, face).sum(1) == 3)
spec = rig.suite('anat')['hip_flex70_xneg']
rows = []
for fraction in (.195, .1975, .2175):
    transform = rig.pose(rig.scaled(spec, fraction))
    for label, correction in keys:
        posed = rig.skin(transform, rig.V + initialization.delta(transform) + correction.delta(transform))
        normal = np.cross(posed[face[1]] - posed[face[0]], posed[face[2]] - posed[face[0]])
        normal /= np.linalg.norm(normal)
        query = posed[[vertex]] - FT.PEN_TOL * igl.per_vertex_normals(posed, triangles)[[vertex]]
        rows.append(dict(fraction=fraction, variant=label,
                         signed_plane_distance_cm=float((posed[vertex] - posed[face[0]]) @ normal),
                         query_winding_full=float(igl.fast_winding_number(posed, triangles, query)[0]),
                         query_winding_noncomposition=float(igl.fast_winding_number(posed, noncomp, query)[0])))
audit = dict(scope='Signed distance to the recorded opposing triangle and winding diagnostic; not a triangle-intersection proof',
             vertex=vertex, face=face.tolist(), opposing_quad_composition=comp[contact_quads].tolist(), rows=rows)
(out / 'contact_signed_separation.json').write_text(json.dumps(audit, indent=2))
print(json.dumps(audit), flush=True)
sys.argv = ['compare_bake_response.py', name, bodies, original, candidate, str(out / 'response_comparison.json')]
runpy.run_path(str(Path(__file__).with_name(sys.argv[0])), run_name='__main__')
