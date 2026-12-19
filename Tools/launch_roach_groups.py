"""Reuse the pinned six-profile job guard without changing historical checksums."""
from pathlib import Path
from hashlib import sha256


def launcher():
    original = Path("Tools/validate_six_bounded.ps1").read_bytes()
    if sha256(original).hexdigest() != "8b64564dff2b54fdbf513610a4378dadfc73dbc7adb45ccac2d5a21ba598df4c":
        raise RuntimeError("Review changed bounded launcher")
    worker = b"Tools/validate_six_dev.py"
    if original.count(worker) != 1:
        raise RuntimeError("Unexpected worker selection")
    return original.replace(worker, b"Tools/replay_roach_groups.py")


if __name__ == "__main__":
    data = launcher()
    path = Path(".codex-tmp") / ("validate-"+sha256(data).hexdigest()[:16]+".ps1")
    if path.resolve() != Path.cwd()/path:
        raise ValueError("Unexpected script destination")
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        with path.open("xb") as stream:
            stream.write(data)
    if path.read_bytes() != data:
        raise RuntimeError("Launcher mismatch")
    print(path.resolve())




