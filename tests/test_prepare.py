"""Exercise the preparation workflow using synthetic files only."""

import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools import prepare


class PreparationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.iso = self.root / "example [test].iso"
        self.iso.write_bytes(b"example image")
        reference = self.root / "reference"
        self.extract(reference)
        revision = {
            "iso_bytes": self.iso.stat().st_size,
            "iso_sha256": prepare.digest(self.iso).hex(),
            "xex_sha256": prepare.digest(reference / "Default.xex").hex(),
            "tree_sha256": prepare.tree_digest(reference),
        }
        self.enterContext(patch.object(prepare, "REVISION", revision))
        self.sdk = self.enterContext(patch.object(prepare, "setup_sdk", return_value="rexglue"))
        self.run = self.enterContext(patch.object(subprocess, "run", side_effect=self.dump))

    @staticmethod
    def extract(path):
        path.mkdir()
        (path / "Default.xex").write_bytes(b"synthetic executable")
        (path / "data").write_bytes(b"synthetic asset")

    def dump(self, argv, check):
        self.assertEqual(argv[:4], ["rexglue", "vfs", "dump", self.iso.resolve()])
        self.assertTrue(check)
        self.extract(argv[-1])

    def test_extract_verify_and_reuse(self):
        prepare.prepare(self.iso, self.root)
        prepare.prepare(self.iso, self.root)
        self.assertEqual(self.run.call_count, 1)
        (self.root / "assets" / "data").write_bytes(b"edited")
        with self.assertRaisesRegex(ValueError, "tree"):
            prepare.prepare(self.iso, self.root)
        self.assertEqual(self.run.call_count, 1)

    def test_wrong_revision_precedes_download(self):
        self.iso.write_bytes(b"x" * self.iso.stat().st_size)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            prepare.prepare(self.iso, self.root)
        self.sdk.assert_not_called()

    def test_partial_dump_does_not_become_assets(self):
        def interrupt(argv, check):
            self.extract(argv[-1])
            raise subprocess.CalledProcessError(1, argv)

        self.run.side_effect = interrupt
        with self.assertRaises(subprocess.CalledProcessError):
            prepare.prepare(self.iso, self.root)
        self.assertFalse((self.root / "assets").exists())
        self.run.side_effect = self.dump
        prepare.prepare(self.iso, self.root)

    def test_tree_digest_covers_names_and_contents(self):
        directory = self.root / "reference"
        parts = []
        for name in ("Default.xex", "data"):
            parts.append(name.encode() + b"\0" + hashlib.sha256((directory / name).read_bytes()).digest())
        self.assertEqual(prepare.tree_digest(directory), hashlib.sha256(b"".join(parts)).hexdigest())
        (directory / "data").rename(directory / "renamed")
        self.assertNotEqual(prepare.tree_digest(directory), prepare.REVISION["tree_sha256"])


if __name__ == "__main__":
    unittest.main()
