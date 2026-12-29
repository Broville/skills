#!/usr/bin/env python3
"""Synthetic offline package parity tests; never contact or create a Site."""
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path
from check_sites_bundle import BASELINE, verify


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.archive = self.root / "candidate.tar.gz"
        self.manifest = json.dumps({"project_id": "appgprj_fixture", "d1": "DB", "capabilities": ["mcp"]}).encode()
        self.sql = "\n".join("CREATE TABLE IF NOT EXISTS " + t + " (id INTEGER);" for t in sorted(BASELINE)).encode()
        self.journal = json.dumps({"entries": [{"idx": 0, "tag": "0000_workbench"}]}).encode()
        self.worker = b"export default { fetch() { return new Response('synthetic'); } };"
        self.files = {
            "dist/.openai/hosting.json": self.manifest,
            "dist/.openai/drizzle/0000_workbench.sql": self.sql,
            "dist/.openai/drizzle/meta/_journal.json": self.journal,
            "dist/server/index.js": self.worker,
            "dist/drizzle/0000_workbench.sql": self.sql,
            "dist/drizzle/meta/_journal.json": self.journal,
        }
        sources = {
            ".openai/hosting.json": self.manifest, "drizzle/0000_workbench.sql": self.sql,
            "drizzle/meta/_journal.json": self.journal, "dist/server/index.js": self.worker,
        }
        for name, data in sources.items():
            target = self.source / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

    def tearDown(self):
        self.temp.cleanup()

    def pack(self, files, duplicates=()):
        with tarfile.open(self.archive, "w:gz") as tar:
            for name, data in [*files.items(), *duplicates]:
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))

    def test_exact_parity(self):
        self.pack(self.files)
        result = verify(self.source, self.archive, "appgprj_fixture")
        self.assertEqual(result["baseline_tables"], 12)
        self.assertEqual(result["migration_count"], 1)

    def test_build_copy_only_is_not_sidecar(self):
        self.pack({k: v for k, v in self.files.items() if not k.startswith("dist/.openai/drizzle/")})
        with self.assertRaises(ValueError):
            verify(self.source, self.archive, "appgprj_fixture")

    def test_missing_journal_fails(self):
        self.pack({k: v for k, v in self.files.items() if k != "dist/.openai/drizzle/meta/_journal.json"})
        with self.assertRaises(ValueError):
            verify(self.source, self.archive, "appgprj_fixture")

    def test_wrong_target_fails(self):
        self.pack(self.files)
        with self.assertRaises(ValueError):
            verify(self.source, self.archive, "appgprj_other")

    def test_changed_worker_or_migration_fails(self):
        for name in ("dist/server/index.js", "dist/.openai/drizzle/0000_workbench.sql", "dist/.openai/drizzle/meta/_journal.json"):
            self.pack({**self.files, name: self.files[name] + b" "})
            with self.assertRaises(ValueError):
                verify(self.source, self.archive, "appgprj_fixture")

    def test_duplicate_archive_path_fails(self):
        self.pack(self.files, [("dist/server/index.js", self.worker)])
        with self.assertRaises(ValueError):
            verify(self.source, self.archive, "appgprj_fixture")


if __name__ == "__main__":
    unittest.main()
