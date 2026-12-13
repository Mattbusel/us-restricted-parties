#!/usr/bin/env python3
"""Release notes for a data release: dist/CHANGES.md plus one line naming the optional premium feed.

    python tools/release_notes.py dist/CHANGES.md > release-notes.md

The build workflow passes the output to `gh release create --notes-file`. CHANGES.md itself, which is also attached to
the release, and every data file stay exactly as build.py and affiliates.py wrote them: the premium line exists only in
the release description, the same line the CLI and the coverage Action print after their human-readable output, with
?src=release on the checkout URL so the checkout page can tell a sale from the release notes apart from one from the CLI.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
from us_restricted_parties import CHECKOUT_URL, PREMIUM_NOTE  # noqa: E402

RELEASE_LINE = PREMIUM_NOTE.replace(CHECKOUT_URL, CHECKOUT_URL + '?src=release')


def notes(changes: str) -> str:
    return changes.rstrip('\n') + '\n\n' + RELEASE_LINE + '\n'


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print('usage: release_notes.py <CHANGES.md>', file=sys.stderr)
        return 2
    sys.stdout.write(notes(Path(argv[0]).read_text(encoding='utf8')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
