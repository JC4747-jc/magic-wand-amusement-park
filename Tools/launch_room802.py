"""Reuse the pinned six-profile job guard without changing historical checksums."""
from pathlib import Path
from hashlib import sha256


def launcher():
    original = Path("Tools/compare_six_bounded.ps1").read_bytes()
    if sha256(original).hexdigest() != "adc7f0d542f56cc10c3652fa5526e7f2d1a6a94646ea62f0225a8418fdebaed0":
        raise RuntimeError("Review changed bounded launcher")
    worker = b"Tools/detail_probe.py"
    if original.count(worker) != 1:
        raise RuntimeError("Unexpected worker selection")
    return original.replace(worker, b"Tools/probe_room802.py")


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
