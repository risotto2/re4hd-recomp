# Staged files are the publication boundary. Check blobs, including staged deletions
# and replacements, independently of untracked local game files.
import subprocess
from pathlib import PurePosixPath

ALLOWED_EXTENSIONS = {".md", ".txt", ".toml", ".json", ".cpp", ".h", ".py", ".cmd", ".yml", ".cmake"}
ALLOWED_NAMES = {"LICENSE", ".gitignore", ".gitattributes"}
LOCAL_DIRS = {"assets", "generated", "out", "build", ".local", ".rexglue"}

def main():
    staged = subprocess.check_output(["git", "ls-files", "--stage", "-z"])
    for entry in staged.split(b"\0"):
        if not entry:
            continue
        meta, raw = entry.split(b"\t", 1)
        mode, oid, stage = meta.split()
        path = PurePosixPath(raw.decode())
        if mode not in (b"100644", b"100755") or stage != b"0":
            raise SystemExit(f"Unexpected Git entry: {path}")
        if path.parts[0] in LOCAL_DIRS or (
            path.name not in ALLOWED_NAMES and path.suffix.lower() not in ALLOWED_EXTENSIONS
        ):
            raise SystemExit(f"Review unexpected publish path: {path}")
        size = int(subprocess.check_output(["git", "cat-file", "-s", oid]))
        if size > 256 * 1024:
            raise SystemExit(f"Review oversized source file: {path}")
        blob = subprocess.check_output(["git", "cat-file", "blob", oid])
        if b"\0" in blob or blob.startswith((b"MZ", b"XEX2")):
            raise SystemExit(f"Binary content in {path}")
    print("Staged paths and blobs passed the source checks.")


if __name__ == "__main__":
    main()
