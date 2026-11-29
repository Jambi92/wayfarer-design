"""Measure native per-edge creases; compare without an all-pose union."""
import os
import runpy
import sys
from pathlib import Path

name, bodies, original, candidate, pose, output, extra_reference = sys.argv[1:]
tools = Path(__file__).resolve().parents[1] / 'wayfarer-design/tools/rac/rp/saurin_rp6_v001'
out = Path(output)
out.mkdir(parents=True, exist_ok=True)
os.environ['PLEAT_FRACS'] = ','.join(str(i / 80) for i in range(81))
os.environ['PLEAT_ONLY'] = pose
for label, artifact in [('original', original), ('candidate', candidate)]:
    os.environ['BAKE_ART'] = artifact
    sys.argv = ['sa6_pleat_audit.py', 'measure', 'body', name, bodies, str(out / ('pleats_' + label + '.npz'))]
    runpy.run_path(str(tools / sys.argv[0]), run_name='__main__')
for label, reference in [('original_v002', str(out / 'pleats_original.npz'))] + ([('initialization_v001', extra_reference)] if extra_reference else []):
    sys.argv = ['compare_local_pleats.py', reference, str(out / 'pleats_candidate.npz'), str(out / ('local_pleats_vs_' + label + '.json')), str(Path(bodies) / (name + '.npz'))]
    runpy.run_path(str(Path(__file__).with_name(sys.argv[0])), run_name='__main__')
