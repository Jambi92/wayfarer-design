"""Join direct native motion checks with an exact-zero-K identity certificate.

This is a coverage ledger, not a replacement excursion evaluator. Excursions
on identity-only poses remain unmeasured, and unchanged-artifact reuse is named.
"""
import hashlib
import json
import sys
from pathlib import Path

name, artifact, identity_file, plan_file, output, *sources = sys.argv[1:]

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

identity = json.loads(Path(identity_file).read_text())
plan = json.loads(Path(plan_file).read_text())
assert identity['name'] == plan['name'] == name
assert sha(artifact) == identity['artifact_sha256']
assert sha(Path(artifact).with_suffix('.npz')) == identity['arrays_sha256']
expected = set(plan['anatomical'])
assert len(expected) == 34 and set(identity['poses']) == expected
records = {}
for pose in identity['zero_poses']:
    record = identity['poses'][pose]
    assert record['exact_zero'] and record['max_absolute_K_cm'] == 0
    records[pose] = dict(method='exact zero K at every native motion sample',
                         source=identity_file, source_sha256=sha(identity_file),
                         pass_by_identity=True, n_samples=record['n_samples'],
                         initialization_excursion_cm=None, bake_excursion_cm=None)
source_records = []
for source in sources:
    data = json.loads(Path(source).read_text())
    assert data['name'] == name
    source_records.append(dict(path=source, sha256=sha(source)))
    for pose, result in data['poses'].items():
        assert pose in expected and pose not in records, (pose, 'duplicate or unexpected')
        records[pose] = dict(method='native sa6_bake_motion', source=source,
                             source_sha256=sha(source), pass_native=result['pass'],
                             result=result)
assert set(records) == expected, sorted(expected-set(records))

reuse = None
if name == 'c1-FAHI@0.625':
    certificate = Path(artifact).parent/'hip_identity_certificate.json'
    reuse = json.loads(certificate.read_text())
    assert reuse['candidate_sha256'] == sha(artifact)
    assert reuse['common_coefficients_and_order_identical']
    for item in reuse['records']:
        assert item['new_key_activation_exactly_zero']
        record = records[item['pose']]
        assert 'reference_repair_heldout_fahi' in record['source']
        record['method'] = 'native prior-artifact motion, retained by exact inactive-addition certificate'
        record['reuse_certificate'] = str(certificate)
        record['reuse_certificate_sha256'] = sha(certificate)

clean = all(r.get('pass_by_identity', r.get('pass_native', False)) for r in records.values())
out = dict(scope='34-pose local motion coverage; direct evaluations and identity proofs are distinguished',
           name=name, artifact=artifact, artifact_sha256=sha(artifact),
           artifact_npz_sha256=sha(Path(artifact).with_suffix('.npz')),
           coverage_complete=True, clean=clean, poses=dict(sorted(records.items())),
           identity_count=len(identity['zero_poses']), native_count=len(expected)-len(identity['zero_poses']),
           sources=source_records,
           limits=['This does not claim measured excursions on identity-only poses.',
                   'Sampling matches the existing native motion collector, including its coverage limits.',
                   'Geometry, tail criterion and visual playback require their own evidence.'])
Path(output).write_text(json.dumps(out, indent=2))
print(name, 'motion coverage', len(records), 'clean', clean, 'identity', out['identity_count'], 'native', out['native_count'], flush=True)
