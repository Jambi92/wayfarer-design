"""Certify that new pose keys leave the previously validated hips identical."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC

name, bodies, previous, candidate, results_folder, output = sys.argv[1:]
body = json.loads((Path(bodies) / 'bodies.json').read_text())['bodies'][name]
rig, _ = BL.rig_of(name, body, bodies)
old, new = CC.Correctives.load(rig, previous), CC.Correctives.load(rig, candidate)
assert list(old.F) == list(new.F)
for key, a in old.F.items():
    b = new.F[key]
    assert all(a[k] == b[k] for k in ('bone','axis','pivot','samples'))
    assert all(np.array_equal(x,y) for da,db in zip(a['D'],b['D']) for x,y in zip(da,db))
assert [k for k in new.PK if k in old.PK] == list(old.PK)
for key, a in old.PK.items():
    b = new.PK[key]
    assert a['drivers'] == b['drivers'] and a.get('width') == b.get('width')
    assert np.array_equal(a['idx'],b['idx']) and np.array_equal(a['d'],b['d'])
extra = [new.PK[k] for k in new.PK if k not in old.PK]
assert extra
records = []
for pose in ('hip_flex70_xpos','hip_flex70_xneg'):
    result_path = Path(results_folder) / 'dense' / pose / 'dense_merged.json'
    result = json.loads(result_path.read_text())
    assert result['coverage_complete'] and result['clean']
    fractions = json.loads(result_path.with_name('dense_fractions.json').read_text())
    fractions = sorted(set(fractions + [round(i/240,6) for i in range(241)]))
    spec = rig.suite('anat')[pose]
    for fraction in fractions:
        transform = rig.pose(rig.scaled(spec,fraction))
        assert all(new.pk_weight(transform,key) == 0 for key in extra), (pose,fraction)
    for fraction in (.25,.5,1):
        transform = rig.pose(rig.scaled(spec,fraction))
        assert np.array_equal(old.delta(transform),new.delta(transform))
    records.append(dict(pose=pose, dense_samples=result['n_samples'],
                        tested_fractions=len(fractions), new_key_activation_exactly_zero=True,
                        dense_result=str(result_path), dense_result_sha256=hashlib.sha256(result_path.read_bytes()).hexdigest()))
record = dict(scope='Unchanged-pose certificate, not a new direct geometry run',
              previous=previous, previous_sha256=hashlib.sha256(Path(previous).read_bytes()).hexdigest(),
              candidate=candidate, candidate_sha256=hashlib.sha256(Path(candidate).read_bytes()).hexdigest(),
              common_coefficients_and_order_identical=True, extra_keys=len(extra), records=records,
              conclusion='The added trunk key is exactly inactive on every previously tested hip fraction. Common coefficients and order are identical, so the existing hip geometry and motion results remain applicable.')
Path(output).parent.mkdir(parents=True,exist_ok=True)
Path(output).write_text(json.dumps(record,indent=2))
print('certified unchanged hips:',sum(r['dense_samples'] for r in records),'dense samples',flush=True)
