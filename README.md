# US Restricted Parties: Screened against sanctions. But which lists?

[![build](https://github.com/Mattbusel/us-restricted-parties/actions/workflows/build.yml/badge.svg)](https://github.com/Mattbusel/us-restricted-parties/actions/workflows/build.yml)
[![test](https://github.com/Mattbusel/us-restricted-parties/actions/workflows/test.yml/badge.svg)](https://github.com/Mattbusel/us-restricted-parties/actions/workflows/test.yml)
[![latest data](https://img.shields.io/github/release-date/Mattbusel/us-restricted-parties?label=latest%20data)](https://github.com/Mattbusel/us-restricted-parties/releases/latest)

**A green build is not a clean screen. *A screen is only as good as its lists.*** "Screened against sanctions" usually means screened against the lists that were easy to download. This feed rebuilds the five US restricted lists that sit outside OFAC and the Consolidated Screening List every day, and its coverage check fails any screen that is missing a list, running stale or loaded without names. One of GitHub's most-starred dashboards already pulls it.

| **184,000+** | **95,140★** | **31 of 31** | **Daily** |
|---|---|---|---|
| [release downloads of the daily files (GitHub API)](https://github.com/Mattbusel/us-restricted-parties/releases) | [World Monitor loads the feed in production](https://github.com/koala73/worldmonitor/pull/10998) | [open-source sanctions screens failed the coverage check](https://github.com/Mattbusel/us-restricted-parties/blob/main/docs/coverage.md) | [rebuilt every day, with a manifest of what changed](https://github.com/Mattbusel/us-restricted-parties/releases/latest) |

```yaml
- uses: Mattbusel/us-restricted-parties@v0.8.4
```

DoD 1260H · Section 889 · FCC Covered List · UFLPA · BIOSECURE · Senzing JSON Lines and CSV · free for commercial use, CC BY 4.0 · not legal advice

**Already done.**

- **A 95,000-star dashboard found 153 entities it was missing.** Before [the merged fix](https://github.com/koala73/worldmonitor/pull/10998), World Monitor returned no match for 153 of 190 UFLPA entities. It now loads this feed.
- **It fixed a standard screening engine.** Through moov-io/watchman's loader, all 207 DoD 1260H entities loaded with empty names and the job went green. [Merged fix.](https://github.com/moov-io/watchman/pull/1019)
- **31 open-source screens checked. 31 failed.** 22 had none of DoD 1260H, the FCC Covered List or the UFLPA Entity List. 20 never screen the BIS Entity List.
- **184,000 downloads and counting.** Every daily build is a public release at a fixed URL, with counts, hashes and a changelog of names added and removed.

**Where this goes.**

- **Coverage as a build requirement.** Built so a screen that silently drops a list fails in CI, the way a broken test does.
- **Evidence, not just matches.** Every answer traceable to the day a party was listed, ready for an auditor.
- **Ownership, not just names.** Where this goes: exposure followed through every chain of control, not stopped at the first name.

> **Tensorust screening:** Scored matches with the reason for every score, OFAC 50 Percent Rule and BIS Affiliates Rule exposure through ownership chains, point-in-time answers with signed evidence, watchlist alerts, and the global sanctions lists. [See plans and trial](https://tensorust.com/restricted-parties)

Project site: https://mattbusel.github.io/us-restricted-parties/

## Quick look

```yaml
- uses: actions/checkout@v4
  with: { fetch-depth: 0 }
- uses: Mattbusel/us-restricted-parties@v0.8.4   # OFAC SDN + non-SDN, CSL, BIS EL/MEU/UVL, 1260H, 889, FCC, UFLPA
  with: { path: . }
```

| File | List | Records |
|---|---|---|
| `us_dod_1260h.jsonl` | DoD Chinese Military Companies (Section 1260H), with every named subsidiary | 174 |
| `us_far_889.jsonl` | Section 889 covered telecom and video surveillance companies (Huawei, ZTE, Hytera, Hikvision, Dahua) | 5 |
| `us_fcc_covered.jsonl` | FCC Covered List, named companies | 13 |
| `us_dhs_uflpa.jsonl` | UFLPA Entity List (forced labor import ban) | 190 |
| `us_biosecure.jsonl` | BIOSECURE biotechnology companies of concern, interim (the 1260H biotech listings until OMB publishes its list) | 10 |
| `all.jsonl` | all of the above | 392 |
| `all.csv` | all of the above as CSV, one row per name (primary name and each alias): `RECORD_ID,NAME,NAME_TYPE,DATA_SOURCE,LIST_NAME,LISTED_ON,PARENT_NAME,SOURCE_URL`, for screening tools that load one name per row | one row per name |
| `affiliates.senzing.jsonl` | companies listed parties own or control (OFAC 50 Percent Rule, BIS Affiliates Rule), with proof paths; evidence, not determination ([docs](docs/affiliates.md)) | varies |

```
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_dod_1260h.jsonl
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_far_889.jsonl
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_fcc_covered.jsonl
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_dhs_uflpa.jsonl
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_biosecure.jsonl
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/all.jsonl
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/all.csv
https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/manifest.json
```

## Why

If you sell to the US government, take federal grant money, import into the US, or bank someone who does, these lists decide whether a counterparty is a problem. None of them is in OFAC's list or the Consolidated Screening List. This feed turns them into records a screening engine can load: parents and every named subsidiary linked, aliases kept, later removals applied, counts and hashes in `manifest.json`, and a release that never goes empty because one agency site was down.


## Use it with moov-io/watchman

Watchman loads Senzing lists by URL and refreshes them every 12 hours:

```yaml
Watchman:
  Download:
    Senzing:
      - SourceList: "us_dod_1260h"
        Location: "https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_dod_1260h.jsonl"
      - SourceList: "us_dhs_uflpa"
        Location: "https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_dhs_uflpa.jsonl"
      - SourceList: "us_fcc_covered"
        Location: "https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_fcc_covered.jsonl"
      - SourceList: "us_far_889"
        Location: "https://github.com/Mattbusel/us-restricted-parties/releases/latest/download/us_far_889.jsonl"
```

More detail, including how aliases load, in [docs/watchman.md](docs/watchman.md). Loading the files from Python or Go, pinning a
dated release and checking hashes: [docs/integration.md](docs/integration.md).

## Load it from Python or Go

```
pip install "us-restricted-parties @ https://github.com/Mattbusel/us-restricted-parties/releases/download/v0.7.1/us_restricted_parties-0.7.1-py3-none-any.whl"
```

```python
from us_restricted_parties import latest_release, load
tag = latest_release()                                   # pin one release per run and keep the tag
for rec in load("us_dhs_uflpa", release=tag, verify=True, cache_dir=".urp-cache"):
    print(rec["NAME_ORG"], rec["SOURCE_URL"])
```

Standard library only, typed. Go: `go get github.com/Mattbusel/us-restricted-parties/go`. Details, including the
affiliates and hash checks, in [docs/integration.md](docs/integration.md); release history and provenance in
[docs/maintenance.md](docs/maintenance.md).
Freshness: every daily run, even with no new release, writes
[status.json](https://raw.githubusercontent.com/Mattbusel/us-restricted-parties/status/status.json) with the run time and each
agency's pull result ([docs/status.md](docs/status.md)).

## Use it with Senzing or anything else

Each line is one Senzing record:

```json
{"DATA_SOURCE": "US_DOD_1260H", "RECORD_ID": "us_dod_1260h-bgi-genomics-co-ltd", "RECORD_TYPE": "ORGANIZATION",
 "NAME_ORG": "BGI Genomics Co., Ltd.",
 "NAMES": [{"NAME_TYPE": "PRIMARY", "NAME_ORG": "BGI Genomics Co., Ltd."}, {"NAME_TYPE": "ALIAS", "NAME_ORG": "BGI"}],
 "LIST_NAME": "DoD Chinese Military Companies (Section 1260H)", "LISTED_ON": "2026-06-10",
 "SOURCE_URL": "https://www.federalregister.gov/documents/2026/06/10/2026-11571/...", "SOURCE_DOC": "2026-11571",
 "SOURCE_TEXT": "BGI Group (and BGI Group subsidiaries: ...)", "PARENT_NAME": "BGI Group",
 "RELATIONSHIPS": [{"REL_POINTER_DOMAIN": "US_DOD_1260H", "REL_POINTER_KEY": "us_dod_1260h-bgi-group", "REL_POINTER_ROLE": "SUBSIDIARY_OF"}]}
```

`NAME_ORG` at the top level is the primary name, so readers that ignore `NAMES` still get it. `RECORD_ID`s are derived from the name and stay stable from build to build. `INCLUDES_AFFILIATES: true` marks entries whose listing covers unnamed subsidiaries or affiliates (Section 889, Hoshine, XPCC): screen those by ownership, not by name alone.

## Check your screen's coverage

```
us-restricted-parties coverage path/to/screening-tool      # config, list directory, index dump or source tree
us-restricted-parties coverage lists/ --skip far_889 --report coverage.json
```

Exit 1 when a required list is `missing`, `stale` or has `empty_names`; OpenSanctions scopes and topic filters are expanded to the lists they really return. Details, statuses and where the agency dates come from: [docs/coverage.md](docs/coverage.md).

## Check your own list

Screen a CSV of company names against the current files in one command (Python 3.9+, standard library only):

```
curl -sLO https://raw.githubusercontent.com/Mattbusel/us-restricted-parties/main/tools/check_names.py
python check_names.py vendors.csv            # first column = name; --column NAME to pick one
```

Each hit prints the list, the listed name, the parent for a named subsidiary and the government source URL.
`tools/watchman_gap.py` asks a running Watchman for every record in these files and reports which ones your current
lists already match, so you can see the gap before loading anything.

## Limits

- The FCC Covered List also covers whole product categories (foreign-made drones, routers, power inverters, robotic devices). Those have no company name, so they are listed in `manifest.json` under `notes.category_entries` instead of as records.
- `us_biosecure.jsonl` is interim. The statute (FY2026 NDAA sec. 851) makes 1260H biotechnology companies companies of concern, and OMB's own list is due Dec 18 2026. `manifest.json` reports it once OMB publishes.
- Names only. These lists do not publish addresses or identifiers for most entities.

## Ownership beyond the list

The lists name parents and a few subsidiaries. The US companies that actually sign contracts and receive federal money are often several layers down. Tensorust's paid screening follows each listed parent down to the companies it owns or controls, with the path, and scores federal awards and purchases against these lists. This feed stays free.

Premium (paid, optional): the same files with LEI/UEI/EIN/CIK identifiers and the companies under listed parties: https://tensorust.com/restricted-parties

## License

Data: CC BY 4.0, see [LICENSE-DATA](LICENSE-DATA). Credit "US Restricted Parties feed by Tensorust LLC". Code: MIT, see [LICENSE](LICENSE).

Not legal advice. Confirm every match against the record's `SOURCE_URL`.

Maintained by Matthew Busel (Tensorust LLC).
