"""Compare the actual E: baseline bakes with the pinned main-tree artifacts."""
import hashlib
import json
import subprocess
from pathlib import Path

root=Path(__file__).resolve().parent;repo=root.parent/'wayfarer-design'
commit='619fa6022be4f5526a344b5f55530cb3056b9652'
tree=subprocess.check_output(['git','ls-tree','-r',commit,'reviews/rac-rp6-evidence'],cwd=repo,text=True).splitlines()
paths={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2] for line in tree}
sources=[('END_FAHI','feasible_end_fahi'),('END_MUFAHI','refined_basis_end_mufahi'),
         ('c1-FAHI@0.625','reference_repair_heldout_fahi'),('c1-MUFAHI@0.875','outward_extended_heldout_mufahi')]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def git_oid(path):return subprocess.check_output(['git','hash-object','--no-filters',str(path)],cwd=repo,text=True).strip()
records=[]
for name,folder in sources:
    original=Path(json.loads((root/folder/'final_checks/response_comparison.json').read_text())['original'])
    source_hash=sha(original);array_hash=sha(original.with_suffix('.npz'))
    source_oid=git_oid(original);array_oid=git_oid(original.with_suffix('.npz'))
    matches=[]
    for relative in paths:
        if not relative.endswith('/BK_'+name+'.npz'):continue
        if paths[relative]==array_oid:
            matches.append(dict(path=relative,arrays_identical=True,json_identical=paths.get(str(Path(relative).with_suffix('.json')).replace('\\','/'))==source_oid))
    records.append(dict(name=name,source=str(original),source_json_sha256=source_hash,source_npz_sha256=array_hash,source_json_git_oid=source_oid,source_npz_git_oid=array_oid,main_matches=matches))
record=dict(base_commit=commit,scope='Actual baseline archives compared by Git blob identity with the pinned main tree; no checkout or network fetch needed',
            all_baseline_archives_match_main=all(r['main_matches'] for r in records),records=records)
(root/'baseline_artifact_verification.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record,indent=1))
