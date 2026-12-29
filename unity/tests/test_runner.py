# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import tempfile
import unittest
import zipfile
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import run

class RunnerTests(unittest.TestCase):
    def test_data_only_copy_preserves_metadata(self):
        with tempfile.TemporaryDirectory() as td:
            a=Path(td)/"a"; b=Path(td)/"b"; a.mkdir()
            (a/"Nested").mkdir()
            (a/"Nested"/"thing.prefab").write_text("synthetic")
            (a/"Nested"/"thing.prefab.meta").write_text("guid: exact")
            run.install_submission(a,b)
            self.assertEqual((b/"Nested"/"thing.prefab.meta").read_text(),"guid: exact")
            self.assertEqual((b/"Nested"/"thing.prefab").read_text(),"synthetic")

    def test_reject_scripts_before_any_copy(self):
        with tempfile.TemporaryDirectory() as td:
            a=Path(td)/"a"; b=Path(td)/"b"; a.mkdir()
            (a/"ok.prefab").write_text("synthetic")
            (a/"malicious.cs").write_text("definitely not asset data")
            with self.assertRaises(RuntimeError): run.install_submission(a,b)
            self.assertFalse(b.exists())

    def test_reject_dll(self):
        with tempfile.TemporaryDirectory() as td:
            a=Path(td)/"a"; b=Path(td)/"b"; a.mkdir()
            (a/"p.dll").write_bytes(b"test")
            with self.assertRaises(RuntimeError): run.install_submission(a,b)

    def test_path_traversal_rejected_in_archive(self):
        with tempfile.TemporaryDirectory() as td:
            z=Path(td)/"z.zip"; d=Path(td)/"dst"
            with zipfile.ZipFile(z,"w") as f: f.writestr("../escape","no")
            with self.assertRaises(RuntimeError): run.extract(z,d)
            self.assertFalse((Path(td)/"escape").exists())

    def test_sha256(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"x"
            p.write_bytes(b"abc")
            self.assertEqual(run.sha256(p),hashlib.sha256(b"abc").hexdigest())

    def test_fresh_never_overwrites(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)/"x"; d.mkdir(); f=d/"keep"; f.write_text("keep")
            with self.assertRaises(RuntimeError): run.fresh(d)
            self.assertEqual(f.read_text(),"keep")

if __name__=="__main__":
    unittest.main()
