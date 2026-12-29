"""Exercise VioletClip's real SQLite schema in a disposable profile."""
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

DESKTOP = Path(__file__).resolve().parents[1] / "desktop"
sys.path.insert(0, str(DESKTOP))
import cloud_sync


class SyncTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        with patch.dict(os.environ, {"LOCALAPPDATA": temp.name}):
            self.app = runpy.run_path(str(DESKTOP / "violetclip.pyw"))
        self.db = self.app["VaultDB"]()
        self.addCleanup(self.db.conn.close)

    def test_exports_only_pinned_text_and_snippets(self):
        db = self.db
        db.add_text_history("unshared")
        db.toggle_pin(db.add_text_history("shared"))
        db.conn.execute("INSERT INTO private_vault VALUES (1,'private','unshared',1)")
        db.conn.execute("INSERT INTO history (kind, content, content_hash, pinned, created_at) VALUES ('file','unshared','x',1,1)")
        db.set_setting("token", "unshared")
        result = cloud_sync.build_sync_payload(db)
        self.assertNotIn("unshared", json.dumps(result))
        self.assertEqual([c["content_text"] for c in result["pinned_clips"]], ["shared"])
        self.assertEqual(cloud_sync.merge_sync_payload(db, result)["pinned_added"], 0)

    def test_merge_from_mobile(self):
        payload = {
            "pinned_clips": [{"item_type":"url","content_text":"https://example.org","content_hash":"mobile"}],
            "snippets": [{"title":"test","content":"one","updated_at":5}],
            "link_rules": {"keep_school_work":False}
        }
        self.assertEqual(cloud_sync.merge_sync_payload(self.db,payload)["pinned_added"],1)
        payload["snippets"][0].update(content="two",updated_at=10)
        stats = cloud_sync.merge_sync_payload(self.db,payload)
        self.assertEqual(stats["snippets_updated"],1)
        self.assertEqual(stats["pinned_added"],0)
        self.assertEqual(self.db.list_history("pinned")[0]["kind"],"link")
        self.assertFalse(self.db.get_link_rules()["keep_school"])
        self.assertEqual(self.db.list_snippets(query="test")[0]["content"],"two")

    def test_requires_https_and_key(self):
        with self.assertRaises(ValueError):
            cloud_sync.base44_pull("http://example.org","bearer","example")
        with self.assertRaises(ValueError):
            cloud_sync.base44_pull("https://example.org","x-api-key","")


if __name__ == "__main__":
    unittest.main()
