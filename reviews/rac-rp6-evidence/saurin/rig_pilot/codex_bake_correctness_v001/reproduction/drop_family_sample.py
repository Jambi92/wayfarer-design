"""Diagnostic knot removal; serialization only, with no simulated Rig checks."""
import json
import sys
from pathlib import Path
import sa6_correctives as CC

name,source,output,bone,remove_index=sys.argv[1:]
remove_index=int(remove_index)
keys=CC.Correctives.load(None,source)
families=[f for f in keys.F.values() if f['bone']==bone]
assert len(families)==1
family=families[0];removed=float(family['samples'][remove_index])
del family['samples'][remove_index];del family['D'][remove_index]
meta=json.loads(Path(source).read_text())
meta.update(converged=False,diagnostic_only=True,dropped_family_knot_experiment=dict(
    source=source,bone=bone,removed_driver_degrees=removed,
    retained_driver_degrees=family['samples'],note='No native validation inferred from knot removal'))
out=Path(output);out.mkdir(parents=True,exist_ok=True)
keys.save(str(out/('BK_'+name+'.json')),meta)
print(json.dumps(meta['dropped_family_knot_experiment']),flush=True)
