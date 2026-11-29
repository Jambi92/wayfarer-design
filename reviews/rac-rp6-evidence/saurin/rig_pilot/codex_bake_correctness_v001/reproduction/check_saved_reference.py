"""Measure a saved candidate and compare against a retained native reference."""
import hashlib
import json
import os
import runpy
import sys
from pathlib import Path

name, bodies, candidate, poses, output, reference = sys.argv[1:]
tools = Path(__file__).resolve().parents[1] / 'wayfarer-design/tools/rac/rp/saurin_rp6_v001'
out = Path(output)
out.mkdir(parents=True, exist_ok=True)
os.environ['PLEAT_FRACS'] = ','.join(str(i / 80) for i in range(81))
os.environ['PLEAT_ONLY'] = poses
os.environ['BAKE_ART'] = candidate
sys.argv = ['sa6_pleat_audit.py', 'measure', 'body', name, bodies, str(out / 'pleats_candidate.npz')]
runpy.run_path(str(tools / sys.argv[0]), run_name='__main__')
sys.argv = ['compare_local_pleats.py', reference, str(out / 'pleats_candidate.npz'), str(out / 'local_pleats_vs_original_v002.json'), str(Path(bodies) / (name + '.npz'))]
runpy.run_path(str(Path(__file__).with_name(sys.argv[0])), run_name='__main__')
provenance = {label: dict(path=path, sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())
              for label, path in [('reference', reference), ('candidate', candidate), ('candidate_arrays', str(Path(candidate).with_suffix('.npz')))]}
(out / 'crease_reference_provenance.json').write_text(json.dumps(provenance, indent=2))
