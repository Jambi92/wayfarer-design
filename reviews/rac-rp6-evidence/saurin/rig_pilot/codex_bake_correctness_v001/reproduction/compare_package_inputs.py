"""Bind the before/after checks of the actual read-only package dependencies."""
import hashlib
import json
from pathlib import Path

paths = [Path(p) for p in ('input_package_pre_updates.json', 'input_package_verification.json', 'input_package_post_work.json')]
records = [json.loads(p.read_text()) for p in paths]
expected = {p: r['sha256'] for p, r in records[0]['inputs'].items()}
assert len(expected) == 17
for record in records:
    assert record['main_manifest_all_match'] and record['expected_hashes_match']
    assert {p: r['sha256'] for p, r in record['inputs'].items()} == expected
out = dict(scope='Before/after identity of the 17 actual package dependencies; no claim to hash every file on E:',
           unchanged=True, n_inputs=17,
           records=[dict(path=str(p), sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths])
Path('input_package_unchanged.json').write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=1))
