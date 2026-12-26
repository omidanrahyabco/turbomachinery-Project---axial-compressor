import csv
import hashlib
from pathlib import Path
import shutil
import sys
import zipfile

folder = Path(sys.argv[1])
with (folder / "parts.csv").open(newline="") as manifest:
    parts = list(csv.DictReader(manifest))
for entry in parts:
    part = folder / entry["part"]
    with part.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if part.stat().st_size != int(entry["bytes"]) or digest != entry["sha256"]:
        raise ValueError(f"Invalid part {part}")
output = folder.with_suffix(".zip")
with output.open("xb") as archive:
    for entry in parts:
        with (folder / entry["part"]).open("rb") as handle:
            shutil.copyfileobj(handle, archive)
with zipfile.ZipFile(output) as archive:
    bad_member = archive.testzip()
    if bad_member:
        raise ValueError(f"Invalid archive member {bad_member}")
print(output)
