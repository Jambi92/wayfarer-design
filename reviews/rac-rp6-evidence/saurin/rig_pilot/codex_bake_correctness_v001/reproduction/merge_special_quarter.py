"""Check the full special-quarter scope, preserve shards, then native merge."""
import hashlib
import json
import runpy
import shutil
import sys
from pathlib import Path

name, artifact_dir, plan_file, folder, count = sys.argv[1:]
folder=Path(folder);count=int(count)
plan=json.loads(Path(plan_file).read_text())
assert plan['name']==name and len(plan['special'])==56
expected=set(plan['special']);fractions={.25,.5,.75,1.}
artifact=Path(artifact_dir)/('BK_'+name+'.json')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
records=[];poses=set();raw=folder/'raw_shards';raw.mkdir(exist_ok=True)
for index in range(count):
    path=folder/('GT_%s.s%dof%d.json'%(name,index,count))
    data=json.loads(path.read_text())
    assert data['artifact_sha256']==sha(artifact)
    assert set(data['all_poses'])==expected and not data['transitions']
    assert set(data['fractions'])==fractions
    assert not poses.intersection(data['poses'])
    for rows in data['poses'].values():assert set(map(float,rows))==fractions
    poses.update(data['poses'])
    records.append(dict(file=path.name,sha256=sha(path)))
    shutil.copyfile(path,raw/path.name)
assert poses==expected
sys.argv=['sa6_bake_gates_merge.py',name,str(folder),str(count)]
tool=Path(__file__).resolve().parents[1]/'wayfarer-design/tools/rac/rp/saurin_rp6_v001/sa6_bake_gates_merge.py'
runpy.run_path(str(tool),run_name='__main__')
result=json.loads((folder/('GT_'+name+'.json')).read_text())
record=dict(name=name,artifact_sha256=sha(artifact),artifact_npz_sha256=sha(artifact.with_suffix('.npz')),
            coverage_complete=True,n_poses=len(poses),n_samples=4*len(poses),
            fractions=sorted(fractions),clean_geometry=result['clean'],raw_shards=records,
            scope='56 implemented special poses at four fractions; neutral is separate integrity evidence',
            limits='Native special metrics are recorded. This merge does not newly validate the provisional tail concentration criterion or required visual playback.')
(folder/'coverage.json').write_text(json.dumps(record,indent=2))
print('special quarter coverage',len(poses),4*len(poses),'clean geometry',result['clean'],flush=True)
