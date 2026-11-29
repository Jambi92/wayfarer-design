import json
import sys
from pathlib import Path

folder, count = Path(sys.argv[1]), int(sys.argv[2])
shards = [json.loads((folder / ('anat_s%d.json' % i)).read_text()) for i in range(count)]
reference = shards[0]['anatomical_shard']
poses = {}
for i, shard in enumerate(shards):
    meta = shard['anatomical_shard']
    assert meta['index'] == i and meta['count'] == count
    assert all(meta[k] == reference[k] for k in ('all_poses','fractions','artifact_sha256'))
    assert not (set(poses) & set(shard['poses']))
    for name, rows in shard['poses'].items():
        assert set(map(float,rows)) == set(reference['fractions'])
    poses.update(shard['poses'])
assert set(poses) == set(reference['all_poses'])
record = dict(scope='All34 anatomical poses at four fractions; special gates, dense and motion are separate checks',
              artifact_sha256=reference['artifact_sha256'], coverage_complete=True,
              n_poses=len(poses), n_samples=sum(len(rows) for rows in poses.values()),
              clean=all(s['clean'] for s in shards), poses=poses)
(folder / 'merged.json').write_text(json.dumps(record, indent=1))
print('anatomical complete', record['n_poses'], 'poses', record['n_samples'], 'samples', 'clean', record['clean'], flush=True)
