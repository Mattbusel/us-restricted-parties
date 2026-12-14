# Premium feed (optional, paid)

This feed is free and stays free: same URLs, same files, same daily build, CC BY 4.0. Tensorust also runs a separate,
paid feed built on top of it, for screens that have to catch the companies under the listed parties. Plans, trial and
terms: <https://tensorust.com/restricted-parties>.

Self-serve by card at <https://tensorust.com/restricted-parties/checkout>:

- Screening key, $49/mo billed yearly ($588): the screen API below with the premium rows, fair use 500 businesses a
  month. For a small exporter or a reseller that screens its own counterparties.
- Full feed, $499/mo (or $4,990/yr): the premium files below, the change feed, history and the screen API.

## What it adds

- Point-in-time screening: was an entity on any of these lists on a given date, answered from every data release since
  the first one, with an evidence record per hit (list, entry as it stood, when it entered and left, release hashes),
  hashed and signed with Ed25519. A removed entry is gone from today's files; only the recorded history shows it.
- Ownership exposure: OFAC 50 Percent Rule and BIS Affiliates Rule arithmetic through known ownership chains (aggregate
  shares of listed and covered owners, indirect holdings), with the path from the listed party and the source of each
  share. Control without ownership is reported as such and never counted as covered.
- Matching: aliases, Cyrillic and Greek transliteration, legal forms in several languages, misspellings and stated
  acronyms, each hit scored with the reasons for the score; batch screening from CSV or JSON.
- Watchlist monitoring: register counterparties, then pull new hits since a cursor (list changes, new companies under a
  watched entity, Federal Register documents on the public inspection desk that name one).
- Identifiers on listed records (LEI, UEI, EIN, SEC CIK, FCC FRN) and rows for companies under listed parties in the
  same list files, marked `LISTED: false` with a `RELATIONSHIPS` pointer to the listed record.

From Python or the command line (`pip install us-restricted-parties`, key in `US_RESTRICTED_PARTIES_KEY`):

```
us-restricted-parties screen "Hikvison Digital Technology" "Sistema Finans"
us-restricted-parties screen --csv vendors.csv --out results.csv
us-restricted-parties screen --as-of 2026-12-01 "Hikvision"
```

## Switching

The premium files use the same names and the same `manifest.json` schema (`lists.<id>.file`, `sha256`, `records`,
`fetched_at`, `errors`), so a reader of this feed switches by changing one base URL and sending a key:

```
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/<file>   free, no key
https://feed.tensorust.com/v1/latest/<file>                                          premium, Authorization: Bearer <key>
```

Watchman: [docs/watchman.md](watchman.md#premium-feed). Every free `manifest.json` carries a `premium` entry with these
links; readers that do not know the key ignore it.

Nothing in this repo phones home. The CLI and the coverage Action print one line naming the premium feed after their
human-readable output (never in `--json`, `--format jsonl/csv/ftm` or data files).
