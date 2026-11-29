"""Distinguish retained heavy-hip findings from fresh opposite-hip/trunk audits."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

root=Path(sys.argv[1]);baseline=Path('refined_basis_end_mufahi')
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
certificate=read(root/'added_keys_certificate.json')
artifact=root/'BK_END_MUFAHI.json'
assert certificate['candidate_sha256']==sha(artifact)
retained=next(r for r in certificate['retained_dense'] if r['pose']=='hip_flex70_xpos')
assert retained['new_contributions_exactly_zero']
old_path=baseline/'final_checks/local_pleats_vs_original_v002.json'
new_path=root/'final_checks/local_pleats_vs_original_v002.json'
old=read(old_path);new=read(new_path)
old_names=np.load(baseline/'final_checks/pleats_candidate.npz')['names']
new_names=np.load(root/'final_checks/pleats_candidate.npz')['names']
assert len(old_names)==81 and len(new_names)==162
assert {n.rsplit('@',1)[0] for n in old_names}=={'hip_flex70_xpos'}
assert {n.rsplit('@',1)[0] for n in new_names}=={'hip_flex70_xneg','trunk_twist_30'}
def summary(data):
    return dict(angles_with_findings=len(data['findings']),new_edge_occurrences=sum(r['new_edges'] for r in data['findings']),
                 worsened_edge_occurrences=sum(r['worsened_edges'] for r in data['findings']))
report=dict(name='END_MUFAHI',candidate_sha256=sha(artifact),candidate_npz_sha256=sha(artifact.with_suffix('.npz')),
    scope='Supplemental closer-crease quality audit; not a newly approved acceptance threshold',
    retained_angles=81,fresh_angles=162,retained=dict(path=str(old_path),sha256=sha(old_path),**summary(old)),
    fresh=dict(path=str(new_path),sha256=sha(new_path),**summary(new)),
    total_angles_with_findings=len(old['findings'])+len(new['findings']),
    total_new_edge_occurrences=sum(r['new_edges'] for r in old['findings']+new['findings']),
    total_worsened_edge_occurrences=sum(r['worsened_edges'] for r in old['findings']+new['findings']),
    retained_quality_proof='The added-key certificate explicitly checks all81 closer-comparison fractions as well as the420 dense hip fractions; new keys are exactly inactive there.',
    quality_layer_approved=False,visual_playback_required=True)
(root/'quality_coverage.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=1))
