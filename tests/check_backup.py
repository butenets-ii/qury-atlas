"""Round-trip a task attachment through the public SQLite maintenance CLI."""
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent

# Each subprocess sees exactly one data directory from the start of import.
CREATE = """
import storage
storage.initialize()
with storage.transaction(True) as db:
    storage.api(db, 'owner', dict(p='P-STUDIO', t='T-101', rev=1, run=1,
                op='attach', name='sample.txt', content='YWJj'))
"""
READ = """
import base64, hashlib, storage
key = dict(p='P-STUDIO', t='T-101')
with storage.transaction() as db:
    task = storage.api(db, 'owner', dict(key, op='task'))['task']
    info, = task['files']
    file = storage.api(db, 'owner', dict(key, op='download', id=info['id']))
    assert file['name'] == 'sample.txt'
    assert base64.b64decode(file['content'], validate=True) == b'abc'
    row = db.execute("SELECT content, sha256 FROM attachments WHERE p=? AND t=? AND id=?",
                     (key['p'], key['t'], info['id'])).fetchone()
    assert row['content'] == b'abc'
    assert row['sha256'] == hashlib.sha256(row['content']).hexdigest()
    print(info['id'])
"""


class BackupCheck(unittest.TestCase):
    def test_restore_attachment_in_empty_directory(self):
        with tempfile.TemporaryDirectory(dir=TESTS, prefix="qa-backup-") as folder:
            work = Path(folder).resolve()
            self.assertEqual(work.parent, TESTS)
            source, target = work / "source", work / "restored"
            backup = work / "copy.sqlite3"

            def run(data, *args, ok=True):
                env = dict(os.environ, ATLAS_DATA=str(data),
                           ATLAS_CONNECTIONS="", ATLAS_EMPTY="0")
                result = subprocess.run([sys.executable, "-B", "-E", "-X", "utf8", *args],
                                        cwd=ROOT, env=env, capture_output=True, timeout=20)
                self.assertEqual(result.returncode == 0, ok, result.stderr.decode("utf-8", "replace"))
                return result.stdout

            run(source, "-c", CREATE)
            original = run(source, "-c", READ)
            run(source, "storage.py", "backup", backup)
            run(source, "storage.py", "backup", backup, ok=False)

            occupied = work / "occupied"
            occupied.mkdir()
            (occupied / "keep.txt").write_bytes(b"leave intact")
            run(occupied, "storage.py", "restore", backup, ok=False)
            self.assertEqual((occupied / "keep.txt").read_bytes(), b"leave intact")
            self.assertFalse((occupied / "atlas.sqlite3").exists())

            corrupt = work / "corrupt.sqlite3"
            corrupt.write_bytes(backup.read_bytes())
            with closing(sqlite3.connect(corrupt)) as db, db:
                db.execute("UPDATE attachments SET content=?", (b"xyz",))
            run(work / "invalid", "storage.py", "restore", corrupt, ok=False)
            self.assertFalse((work / "invalid" / "atlas.sqlite3").exists())

            target.mkdir()
            run(target, "storage.py", "restore", backup)
            self.assertTrue((target / "atlas.sqlite3").is_file())
            self.assertEqual(run(target, "-c", READ), original)
            with closing(sqlite3.connect(target / "atlas.sqlite3")) as db:
                self.assertEqual(db.execute("SELECT paused FROM controls").fetchone(), (1,))
                self.assertEqual(db.execute(
                    "SELECT kind FROM events WHERE p='P-STUDIO' ORDER BY id DESC LIMIT 1"
                ).fetchone(), ("restore",))
            run(target, "storage.py", "restore", backup, ok=False)
            self.assertEqual(run(target, "-c", READ), original)


if __name__ == "__main__":
    unittest.main()
