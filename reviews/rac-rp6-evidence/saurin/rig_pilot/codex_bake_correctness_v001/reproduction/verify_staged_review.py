"""Ensure the Git index preserves every manifested evidence byte exactly."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

repo=Path(__file__).resolve().parents[1]/'wayfarer-design'
relative='reviews/rac-rp6-evidence/saurin/rig_pilot/codex_bake_correctness_v001'
plain=repo/relative
root=Path('//?/'+str(plain)) if os.name=='nt' else plain
manifest=json.loads((root/'MANIFEST.json').read_text())
raw=subprocess.check_output(['git','ls-files','--stage','-z','--',relative],cwd=repo)
indexed={}
for item in raw.split(b'\0'):
    if not item:continue
    meta,path=item.split(b'\t',1);mode,oid,stage=meta.split()
    assert stage==b'0'
    indexed[path.decode()]=oid.decode()
expected={relative+'/'+p for p in manifest['files']}|{relative+'/MANIFEST.json'}
assert set(indexed)==expected, 'Staged evidence coverage differs from manifest'
for path,oid in indexed.items():
    data=(root/path[len(relative)+1:]).read_bytes()
    actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert actual==oid, 'Git transformed evidence bytes: '+path
for file,expected_hash in manifest['committed_tools'].items():
    data=subprocess.check_output(['git','show',manifest['code_commit']+':tools/rac/rp/saurin_rp6_v001/'+file],cwd=repo)
    assert hashlib.sha256(data).hexdigest()==expected_hash
print(json.dumps(dict(evidence_git_blobs_verified=len(indexed),canonical_core_sources_verified=len(manifest['committed_tools']),byte_preserving=True),indent=1))
