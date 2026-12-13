# Premium feed (optional, paid)

This feed is free and stays free: same URLs, same files, same daily build, CC BY 4.0. Tensorust also runs a separate,
paid feed built on top of it, for screens that have to catch the companies under the listed parties. Plans, trial and
terms: <https://tensorust.com/restricted-parties>.

Self-serve by card at <https://tensorust.com/restricted-parties/checkout>:

- Screening key, $49/mo billed yearly ($588): the screen API below with the premium rows, fair use 500 businesses a
  month. For a small exporter or a reseller that screens its own counterparties.
- Full feed, $499/mo (or $4,990/yr): the premium files below, the change feed, history and the screen API.

## What it adds

- Identifiers on listed records: LEI, UEI, EIN, SEC CIK and FCC FRN where public records have them, as Senzing
  `IDENTIFIERS` (`TRUSTED_ID_TYPE` / `TRUSTED_ID_NUMBER`), which Watchman reads as government IDs.
- Rows for companies under a listed party, in the same list file, marked `LISTED: false` with a `RELATIONSHIPS` pointer
  to the listed record: companies it owns or controls (OFAC 50 Percent Rule and BIS Affiliates Rule, proof path from
  GLEIF Level 2), US subsidiaries by USAspending parent, and US companies registered under the listed name.
- `ALSO_ON`: the same entity on OFAC's SDN or Non-SDN CMIC list.
- A change feed with Federal Register documents from the agencies that keep these lists while they are on the public
  inspection desk, usually the day before they publish, and the history of every record since the first release.
- A screen API and an SLA.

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
