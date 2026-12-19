"""Prepare the existing guarded training launcher for the fixed source-isolated experiment."""
from pathlib import Path
from hashlib import sha256


def launcher():
    original = Path("Tools/train_six_transfer_bounded.ps1").read_bytes()
    if sha256(original).hexdigest() != "80ba5749b5f4b48a7eb9aa0821e82b423986f51b298c519a8a06bac28096e367":
        raise RuntimeError("Review changed training guard")
    preset = b"^((statue|pet|bugs|room|plant|tree)(-716)?|(room|plant)-indoor|room-dining)(-smoke)?$"
    worker = b"Tools/train_six_transfer.py"
    if original.count(worker) != 2 or original.count(preset) != 1:
        raise RuntimeError("Launcher layout")
    return original.replace(worker,b"Tools/train_bugs_source.py").replace(preset,b"^bugs-source(-smoke)?$")


if __name__ == "__main__":
    data = launcher()
    path = Path(".codex-tmp") / ("fit-"+sha256(data).hexdigest()[:16]+".ps1")
    if path.resolve() != Path.cwd()/path:
        raise ValueError("Unexpected destination")
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        with path.open("xb") as stream:
            stream.write(data)
    if path.read_bytes() != data:
        raise RuntimeError("Launcher mismatch")
    print(path.resolve())
