import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'tools'))

import release_notes  # noqa: E402
from us_restricted_parties import CHECKOUT_URL, PREMIUM_NOTE  # noqa: E402

CHANGES = """# Build 2026-12-12

- us_dod_1260h: 186 records, 97 aliases

No names added or removed since the previous build.

## Affiliates (derived, evidence not determination)

- changes: none
"""


class ReleaseNotes(unittest.TestCase):
    def test_one_premium_line_at_the_end(self):
        out = release_notes.notes(CHANGES)
        self.assertTrue(out.startswith(CHANGES.rstrip('\n')))
        self.assertEqual(out.rstrip('\n').splitlines()[-1], release_notes.RELEASE_LINE)
        self.assertEqual(out.count(CHECKOUT_URL), 1)
        self.assertTrue(out.rstrip().endswith(CHECKOUT_URL + '?src=release'))
        self.assertEqual(release_notes.RELEASE_LINE.replace('?src=release', ''), PREMIUM_NOTE)
        self.assertEqual(out.count('Premium (optional, paid)'), 1)

    def test_premium_line_names_both_self_serve_prices_and_ends_with_the_checkout_url(self):
        self.assertIn('$49/mo', PREMIUM_NOTE)
        self.assertIn('$499/mo', PREMIUM_NOTE)
        self.assertTrue(PREMIUM_NOTE.endswith(CHECKOUT_URL))
        self.assertTrue(CHECKOUT_URL.startswith('https://'))

    def test_changes_file_is_not_modified(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'CHANGES.md'
            p.write_bytes(CHANGES.encode())
            before = p.read_bytes()
            r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'release_notes.py'), str(p)], capture_output=True, text=True,
                               encoding='utf8')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(p.read_bytes(), before)
            self.assertTrue(r.stdout.rstrip().endswith(CHECKOUT_URL + '?src=release'))

    def test_usage(self):
        self.assertEqual(release_notes.main([]), 2)


if __name__ == '__main__':
    unittest.main()
