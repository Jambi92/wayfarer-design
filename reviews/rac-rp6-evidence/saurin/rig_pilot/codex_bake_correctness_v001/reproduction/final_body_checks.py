"""Reopen a diagnostic candidate, run native integrity and response checks."""
import runpy
import sys
from pathlib import Path

name, bodies, original, candidate, output = sys.argv[1:]
tools = Path(__file__).resolve().parents[1] / 'wayfarer-design/tools/rac/rp/saurin_rp6_v001'
out = Path(output)
out.mkdir(parents=True, exist_ok=True)
sys.argv = ['sa6_bake_integrity.py', name, bodies, str(Path(candidate).parent), output]
runpy.run_path(str(tools / sys.argv[0]), run_name='__main__')
sys.argv = ['compare_bake_response.py', name, bodies, original, candidate, str(out / 'response_comparison.json')]
runpy.run_path(str(Path(__file__).with_name(sys.argv[0])), run_name='__main__')
