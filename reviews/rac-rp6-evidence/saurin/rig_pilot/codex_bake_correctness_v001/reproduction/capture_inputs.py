"""Verify the approved package files actually used by these rechecks."""
import json
import os
import platform
import subprocess
import sys
import hashlib
from pathlib import Path
import numpy
import scipy
import sa6_common as C
import sa6_layer_harness as H

meta = json.loads(Path('coarse_both_heldout_fahi/BK_c1-FAHI@0.625.json').read_text())['initialised_from']
pkg = Path(H.PKG)
base = json.loads((pkg / C.BASE_CORR).read_text())
layers = json.loads((pkg / H.LAYERS).read_text())
records = {}
def record(path, expected=None):
    actual = C.sha(str(path))
    records[str(path)] = dict(sha256=actual, expected=expected, match=actual == expected if expected else None)
    if expected:
        assert actual == expected, path

record(pkg / H.LAYERS, meta['layers_sha256'])
record(pkg / C.BASE_CORR)
for cfg, file in base['arrays'].items():
    record(pkg / file, meta['base_arrays_sha256'][cfg])
for file in (layers['arrays'] if isinstance(layers['arrays'], dict) else [layers['arrays']]):
    expected = layers.get('array_sha256', {})
    record(pkg / file, expected.get(file) if isinstance(expected, dict) else expected)
for cfg in ('M', 'F'):
    record(Path(C.jp_path(cfg)))
    record(Path(C.w_path(cfg)))
for file in sorted(Path(C.RIGDIR).glob('SA_RP6_skeleton*.json')):
    record(file)
repo = Path(__file__).resolve().parents[1] / 'wayfarer-design'
manifest_path = 'reviews/rac-rp6-evidence/saurin/rig_pilot/rig_v002/SA_RP6_rig_manifest_v002.json'
manifest_bytes = subprocess.check_output(['git', 'show', '619fa60:' + manifest_path], cwd=repo)
canonical = json.loads(manifest_bytes)
for path, info in records.items():
    entry = canonical['files'][Path(path).relative_to(pkg).as_posix()]
    info['main_manifest_sha256'] = entry['sha256']
    info['main_manifest_match'] = info['sha256'] == entry['sha256']
    assert info['main_manifest_match'], path
out = dict(status='Read-only input package verification; not an RP6 acceptance',
           runtime=dict(python=sys.version, numpy=numpy.__version__, scipy=scipy.__version__, system=platform.system(), logical_cpus=os.cpu_count()),
           canonical_manifest=dict(commit='619fa6022be4f5526a344b5f55530cb3056b9652', path=manifest_path, sha256=hashlib.sha256(manifest_bytes).hexdigest()),
           inputs=records, expected_hashes_match=True, main_manifest_all_match=True)
output_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('input_package_verification.json')
output_path.write_text(json.dumps(out, indent=2))
print('verified', len(records), 'input files; expected package hashes match', flush=True)
