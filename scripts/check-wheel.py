"""Inspect a built wheel offline, before handing it to a publishing service."""
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
reviewed = json.loads((root / "scripts/reviewed.json").read_text(encoding="utf-8"))
source = {"aura_fhe/__init__.py", "aura_fhe/client.py"}
meta = {"METADATA", "WHEEL", "top_level.txt", "RECORD"}
prefix = "aura_fhe-0.3.0.dist-info/"
expected = source | {prefix + name for name in meta}


def require(condition):
    if not condition:
        raise SystemExit("Wheel rejected. Check against the private review record.")


require(len(sys.argv) == 2)
with ZipFile(sys.argv[1]) as wheel:
    require(len(wheel.namelist()) == len(expected) and set(wheel.namelist()) == expected)
    require(not wheel.comment)
    for item in wheel.infolist():
        require(item.file_size < 1048576 and not item.comment and not item.extra)
        require((item.external_attr >> 16) & 0o170000 in (0, 0o100000))
        data = wheel.read(item)
        require(b"\0" not in data)
        data.decode("utf-8")
        require(hashlib.sha256(data).hexdigest() == reviewed["wheel"][item.filename])
print("Wheel matches the reviewed release.")
