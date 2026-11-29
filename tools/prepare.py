"""Prepare the pinned ReXGlue SDK and local game files. Requires Python 3.11+."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REVISION = json.loads((ROOT / "revision.json").read_text(encoding="utf-8"))
SDK_VERSION = "0.12.0"
SDK_URL = (
    f"https://github.com/rexglue/rexglue-sdk/releases/download/v{SDK_VERSION}/"
    f"rexglue-sdk-{SDK_VERSION}-win-amd64.zip"
)
SDK_SHA256 = "5883139e3309ae0591e180cd3c1a1b54496ead24322994669afda795da02a87d"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").digest()


def check_digest(path, expected):
    actual = digest(path).hex()
    if actual != expected:
        raise ValueError(f"{path.name} SHA-256 is {actual}, expected {expected}")


def tree_digest(root):
    result = hashlib.sha256()
    names = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    for name in names:
        result.update(name.encode("utf-8") + b"\0" + digest(root / name))
    return result.hexdigest()


def verify_assets(root):
    check_digest(root / "Default.xex", REVISION["xex_sha256"])
    if tree_digest(root) != REVISION["tree_sha256"]:
        raise ValueError("The extracted file tree differs from the reference disc.")


def install_tree(stage, destination):
    # Windows scanners can hold newly written binaries open briefly.
    for delay in (0.1, 0.25, 0.5, 1, 2, 4):
        try:
            stage.rename(destination)
            return
        except PermissionError:
            time.sleep(delay)
    stage.rename(destination)


def setup_sdk(local):
    directory = local / "sdk" / "win-amd64"
    exe = directory / "bin" / "rexglue.exe"
    if not directory.exists():
        directory.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=local) as work:
            archive = Path(work) / "sdk.zip"
            print(f"Downloading ReXGlue {SDK_VERSION} for Windows x64", flush=True)
            with urllib.request.urlopen(SDK_URL, timeout=120) as response, archive.open("wb") as out:
                shutil.copyfileobj(response, out)
            check_digest(archive, SDK_SHA256)
            with zipfile.ZipFile(archive) as package:
                package.extractall(work)
            install_tree(Path(work) / "win-amd64", directory)
    version = subprocess.check_output([exe, "--version"], text=True).strip()
    if SDK_VERSION not in version.split():
        raise ValueError(f"Unexpected SDK version: {version}")
    return exe


def prepare(iso, root):
    if iso.stat().st_size != REVISION["iso_bytes"]:
        raise ValueError("Disc size differs from the supported revision. See revision.json.")
    check_digest(iso, REVISION["iso_sha256"])
    local = root / ".local"
    local.mkdir(exist_ok=True)
    rex = setup_sdk(local)
    assets = root / "assets"
    if assets.exists():
        verify_assets(assets)
    else:
        with tempfile.TemporaryDirectory(dir=local) as work:
            stage = Path(work) / "assets"
            subprocess.run([rex, "vfs", "dump", iso.resolve(), stage], check=True)
            verify_assets(stage)
            install_tree(stage, assets)
    print("Verified the disc and all extracted files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path, help="path to your supported Xbox 360 disc image")
    args = parser.parse_args()
    try:
        prepare(args.iso, ROOT)
    except (OSError, ValueError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Preparation failed: {exc}\n")


if __name__ == "__main__":
    main()
