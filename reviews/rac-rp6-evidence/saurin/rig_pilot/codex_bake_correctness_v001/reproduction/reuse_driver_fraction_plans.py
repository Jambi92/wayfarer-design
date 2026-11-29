"""Retain driver-based sample lists only when ALL driver metadata is identical."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

old,new=sys.argv[1:];old=Path(old);new=Path(new)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def signature(meta):
    families=sorted((f['bone'],tuple(map(float,f['axis_parent_frame'])),tuple(map(float,f['samples_deg']))) for f in meta['families'])
    pose_keys=sorted(tuple((d['bone'],tuple(map(float,d['axis_parent_frame'])),float(d['sample_deg']),float(d['width_deg'])) for d in p['drivers']) for p in meta['pose_keys'])
    return families,pose_keys
old_file=next(old.glob('BK_*.json'));new_file=next(new.glob('BK_*.json'))
assert signature(json.loads(old_file.read_text()))==signature(json.loads(new_file.read_text()))
records=[]
for path in sorted((old/'dense').glob('*/fraction_plan.json')):
    plan=json.loads(path.read_text());assert plan['artifact_sha256']==sha(old_file)
    folder=new/'dense'/path.parent.name;folder.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(path.parent/'dense_fractions.json',folder/'dense_fractions.json')
    plan.update(artifact_sha256=sha(new_file),artifact_npz_sha256=sha(new_file.with_suffix('.npz')),
                 retained_fraction_source=str(path),retained_fraction_source_sha256=sha(path),
                 driver_metadata_identical=True)
    (folder/'fraction_plan.json').write_text(json.dumps(plan,indent=2))
    records.append(dict(pose=plan['pose'],n_samples=plan['n_samples'],fraction_sha256=sha(folder/'dense_fractions.json')))
(new/'transition_plan_reuse.json').write_text(json.dumps(dict(
    old_artifact_sha256=sha(old_file),new_artifact_sha256=sha(new_file),driver_metadata_identical=True,
    scope='Driver-based make_pose_fractions lists and native motion transitions. This does not certify legacy name-filtered collectors.',records=records),indent=2))
print('Retained driver-identical fraction plans',len(records),flush=True)
