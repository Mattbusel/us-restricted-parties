"""MCP server (stdio) over the free US Restricted Parties feed.

    us-restricted-parties mcp            # or: uvx us-restricted-parties mcp

Standard library only. Tools:

- ``screen_names``: check up to 200 company names against DoD 1260H, Section 889, the FCC Covered List,
  UFLPA, BIOSECURE and the derived affiliates, and get each hit with its list, record id and source.
- ``list_status``: the release in use, record counts per list and when the data was built.
- ``get_record``: one record by ``RECORD_ID``, unchanged.

The feed is loaded once from the latest data release and kept for the session (``URP_RELEASE`` pins a
release tag, ``URP_FEED`` points at a local all.jsonl, ``URP_CACHE_DIR`` keeps the files between runs).
"""
import json
import os
import re
import sys
import unicodedata
from typing import Any, Dict, List, Optional, Tuple

from . import AFFILIATES, CHECKOUT_URL, LISTS, PREMIUM_NOTE, __version__, latest_release, load, manifest, names, parent_id, verdicts

NOTE = PREMIUM_NOTE.replace(CHECKOUT_URL, CHECKOUT_URL + "?src=mcp")
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
MAX_NAMES = 200

_SUFFIXES = {
    "co", "company", "corp", "corporation", "inc", "incorporated", "ltd", "limited", "llc", "plc", "group",
    "holding", "holdings", "sa", "ag", "gmbh", "bv", "nv", "jsc", "pjsc", "oao", "ooo", "pte", "pty", "srl",
    "spa", "kk", "the",
}
_TOKEN = re.compile(r"[0-9a-zЀ-ӿ一-鿿]+")

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "screen_names",
        "description": (
            "Check company names against the US lists most sanctions screens skip: DoD 1260H Chinese military "
            "companies, FAR Section 889, the FCC Covered List, the UFLPA Entity List, BIOSECURE, and companies those "
            "parties own or control (affiliates). Matching ignores case, punctuation, accents and legal suffixes "
            "(Inc, Ltd, Co...); a hit is an exact normalized match or one name containing every word of the other. "
            "Each hit returns the list, record id, matched name, parent and source document. Review hits before "
            "acting on them."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "names": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": MAX_NAMES,
                          "description": "Company names to check (up to 200)."},
                "lists": {"type": "array", "items": {"type": "string", "enum": list(LISTS) + ["affiliates"]},
                          "description": "Limit to these lists; all lists and affiliates by default."},
            },
            "required": ["names"],
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": True},
    },
    {
        "name": "list_status",
        "description": "The data release in use, record counts per list, when each source was fetched, and any fetch errors.",
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "openWorldHint": True},
    },
    {
        "name": "get_record",
        "description": "One feed record by RECORD_ID (from a screen_names hit), unchanged: names, aliases, list, dates, source text.",
        "inputSchema": {"type": "object", "properties": {"record_id": {"type": "string"}}, "required": ["record_id"]},
        "annotations": {"readOnlyHint": True, "openWorldHint": True},
    },
]


def normalize(name: str) -> Tuple[str, ...]:
    """Case-, accent- and punctuation-free tokens of a company name without legal suffixes."""
    s = "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c))
    toks = [t for t in _TOKEN.findall(s.casefold().replace(".", "").replace("&", " and "))]
    core = [t for t in toks if t not in _SUFFIXES]
    return tuple(core or toks)


class Feed:
    def __init__(self) -> None:
        self.release: Optional[str] = None
        self.records: List[Dict[str, Any]] = []
        self.index: List[Tuple[Tuple[str, ...], str, Dict[str, Any]]] = []
        self.by_id: Dict[str, Dict[str, Any]] = {}
        self.man: Dict[str, Any] = {}

    def ensure(self) -> None:
        if self.records:
            return
        feed = os.environ.get("URP_FEED")
        cache = os.environ.get("URP_CACHE_DIR")
        if feed:
            recs = load("all", feed)
            aff = os.path.join(os.path.dirname(os.path.abspath(feed)), "affiliates.jsonl")
            if os.path.exists(aff):
                recs += load("affiliates", aff)
            self.release = "local:" + feed
        else:
            self.release = os.environ.get("URP_RELEASE") or latest_release()
            recs = load("all", release=self.release, cache_dir=cache) + load("affiliates", release=self.release, cache_dir=cache)
            try:
                self.man = manifest(release=self.release, cache_dir=cache)
            except (ValueError, OSError):
                self.man = {}
        for r in recs:
            rid = str(r.get("RECORD_ID"))
            if rid in self.by_id:
                continue
            self.by_id[rid] = r
            self.records.append(r)
            for n in names(r):
                toks = normalize(n)
                if toks:
                    self.index.append((toks, n, r))


FEED = Feed()


def _group(rec: Dict[str, Any]) -> str:
    ds = str(rec.get("DATA_SOURCE", ""))
    return ds.lower() if ds.lower() in LISTS else "affiliates"


def screen(names_in: List[str], lists: Optional[List[str]] = None) -> Dict[str, Any]:
    FEED.ensure()
    want = set(lists or (list(LISTS) + ["affiliates"]))
    results = []
    for q in names_in[:MAX_NAMES]:
        qt = normalize(str(q))
        hits: Dict[str, Dict[str, Any]] = {}
        if qt:
            qs = set(qt)
            for toks, matched, rec in FEED.index:
                g = _group(rec)
                if g not in want:
                    continue
                if toks == qt:
                    kind = "exact"
                elif len(qt) >= 2 and len(toks) >= 2 and (qs <= set(toks) or set(toks) <= qs):
                    kind = "contains"
                else:
                    continue
                rid = str(rec.get("RECORD_ID"))
                prev = hits.get(rid)
                if prev and prev["match"] == "exact":
                    continue
                hit = {
                    "record_id": rid, "list": g, "list_name": rec.get("LIST_NAME", ""), "name": rec.get("NAME_ORG"),
                    "matched_name": matched, "match": kind, "listed_on": rec.get("LISTED_ON", ""),
                    "parent_record_id": parent_id(rec), "parent_name": rec.get("PARENT_NAME", ""),
                    "source_url": rec.get("SOURCE_URL", ""),
                }
                v = verdicts(rec)
                if v:
                    hit["ownership_verdicts"] = v
                hits[rid] = hit
        ordered = sorted(hits.values(), key=lambda h: (h["match"] != "exact", h["list"], str(h["name"])))
        results.append({"query": q, "hit": bool(ordered), "matches": ordered[:25]})
    return {
        "release": FEED.release,
        "lists_checked": sorted(want),
        "screened": len(results),
        "with_hits": sum(1 for r in results if r["hit"]),
        "results": results,
        "data_license": "CC BY 4.0, US Restricted Parties feed by Tensorust LLC",
        "note": NOTE,
    }


def status() -> Dict[str, Any]:
    FEED.ensure()
    counts: Dict[str, int] = {}
    for r in FEED.records:
        g = _group(r)
        counts[g] = counts.get(g, 0) + 1
    out: Dict[str, Any] = {"release": FEED.release, "records": counts, "total": len(FEED.records)}
    for k in ("built_at", "generated_at", "build_time", "errors", "stale"):
        if k in FEED.man:
            out[k] = FEED.man[k]
    out["note"] = NOTE
    return out


def call(name: str, args: Dict[str, Any]) -> Any:
    if name == "screen_names":
        ns = args.get("names")
        if not isinstance(ns, list) or not ns:
            raise ValueError("names: give a list of 1 to 200 company names")
        lists = args.get("lists")
        if lists is not None:
            bad = [x for x in lists if x not in LISTS and x != "affiliates"]
            if bad:
                raise ValueError(f"unknown list(s): {', '.join(map(str, bad))}")
        return screen([str(x) for x in ns], lists)
    if name == "list_status":
        return status()
    if name == "get_record":
        FEED.ensure()
        rid = str(args.get("record_id", ""))
        rec = FEED.by_id.get(rid)
        if rec is None:
            raise ValueError(f"no record {rid!r} in release {FEED.release}")
        return rec
    raise ValueError(f"unknown tool {name!r}")


def handle(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    method = msg.get("method")
    mid = msg.get("id")
    if mid is None:
        return None  # notification
    params = msg.get("params") or {}
    if method == "initialize":
        asked = params.get("protocolVersion")
        result: Dict[str, Any] = {
            "protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "us-restricted-parties", "version": __version__},
            "instructions": ("Screen company names against US restricted lists (DoD 1260H, Section 889, FCC Covered "
                             "List, UFLPA, BIOSECURE) and their owned affiliates with screen_names. Data: CC BY 4.0."),
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        try:
            data = call(str(params.get("name")), params.get("arguments") or {})
            result = {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=1)}],
                      "structuredContent": data if isinstance(data, dict) else {"value": data}, "isError": False}
        except (ValueError, OSError) as e:
            result = {"content": [{"type": "text", "text": f"error: {e}"}], "isError": True}
    elif method in ("resources/list", "prompts/list"):
        result = {method.split("/")[0]: []}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def serve(argv: Optional[List[str]] = None) -> int:
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            out.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}) + "\n")
            out.flush()
            continue
        reply = handle(msg) if isinstance(msg, dict) else None
        if reply is not None:
            out.write(json.dumps(reply, ensure_ascii=False) + "\n")
            out.flush()
    return 0
