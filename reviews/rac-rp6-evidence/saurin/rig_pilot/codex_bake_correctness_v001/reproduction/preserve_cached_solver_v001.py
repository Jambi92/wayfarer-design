"""Recover the earlier helper exactly and verify it against launch hashes."""
import hashlib
import json
from pathlib import Path

path=Path('fit_cached_all_frames.py')
data=path.read_text().replace('import json\nimport os\n','import json\n')
new="""    key_name=os.environ.get('RP6_NEW_KEY_PREFIX','all_frame_constrained_')+meta['pose']+'@%.4f'%centre
    if key_name in keys.PK:raise ValueError('Additive model cannot overwrite an existing key: '+key_name)
    keys.PK[key_name]=dict(meta['keys'][i],idx=model['support'],d=model['fields'](x)[i])"""
old="    keys.PK['all_frame_constrained_'+meta['pose']+'@%.4f'%centre]=dict(meta['keys'][i],idx=model['support'],d=model['fields'](x)[i])"
assert new in data
data=data.replace(new,old)
recorded={json.loads(p.read_text()).get('entrypoint_sha256') for p in Path('run_records').glob('*.json')
          if Path(json.loads(p.read_text())['arguments'][0]).name=='fit_cached_all_frames.py'}
choices=[data.encode(),data.replace('\n','\r\n').encode()]
matching=[b for b in choices if hashlib.sha256(b).hexdigest() in recorded]
assert len(matching)==1, 'Earlier exact source could not be independently recovered'
Path('fit_cached_all_frames_v001.py').write_bytes(matching[0])
out=dict(path='fit_cached_all_frames_v001.py',sha256=hashlib.sha256(matching[0]).hexdigest(),
         method='Reverse the explicitly recorded key-naming/overwrite-guard-only edit; bytes verified against earlier entrypoint_sha256 launch record',
         earlier_source_identity_verified=True)
Path('cached_solver_v001_provenance.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=1))
