import base64
import json
import sys
from pathlib import Path, PurePosixPath

source = Path("nginx")
target = PurePosixPath("/etc/nginx")

if not (source / "nginx.conf").is_file():
    sys.exit("Missing nginx/nginx.conf")

directories = {}
for path in sorted(source.rglob("*")):
    if path.is_symlink():
        sys.exit(f"Symlinks are not supported: {path}")
    if not path.is_file():
        continue

    relative = path.relative_to(source)
    directory = str(target / relative.parent.as_posix())
    directories.setdefault(directory, []).append({
        "name": path.name,
        "contents": base64.b64encode(path.read_bytes()).decode("ascii"),
    })

json.dump({
    "conf_path": str(target / "nginx.conf"),
    "configs": [
        {"name": name, "files": files}
        for name, files in sorted(directories.items())
    ],
}, sys.stdout)
