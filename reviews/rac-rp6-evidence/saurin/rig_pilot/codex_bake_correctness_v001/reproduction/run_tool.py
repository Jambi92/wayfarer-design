import os
import runpy
import sys
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

pc = Path("E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2")
defaults = {
    "RP6_RIG": "v002",
    "RP6_REPO": str(pc / "repo9"),
    "SA_W": str(pc / "data"),
    "RP6_WD": str(pc / "data"),
    "RP6_LAYERS": "SA_RP6_creator_layers_v006.json",
    "RP6_BASE_CORR": "SA_RP6_correctives_v004.json",
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
}
for key, value in defaults.items():
    os.environ.setdefault(key, value)
if os.name == "nt":
    import ctypes
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)
tools_dir = Path(__file__).resolve().parents[1] / "wayfarer-design/tools/rac/rp/saurin_rp6_v001"
sys.path.insert(0, str(tools_dir))
tool = sys.argv[1]
sys.argv = [str(tools_dir / tool), *sys.argv[2:]]
journal = Path(__file__).resolve().parent / "run_records"
journal.mkdir(exist_ok=True)
(journal / f"{os.getpid()}.json").write_text(json.dumps({
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "arguments": sys.argv,
    "launcher_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "entrypoint_sha256": hashlib.sha256(Path(sys.argv[0]).read_bytes()).hexdigest(),
    "environment": {key: value for key, value in os.environ.items()
                    if key.startswith(("BAKE_", "PLEAT_", "RP6_", "SA_W", "FAIR_", "ROUNDS", "OMP_", "OPENBLAS_", "MKL_", "MOTION_", "GATES_", "DENSE_", "SWEEP_", "PK_"))},
    "tools": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in tools_dir.glob("sa6_*.py")},
}, indent=2))
runpy.run_path(sys.argv[0], run_name="__main__")
