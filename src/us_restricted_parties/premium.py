"""Client for the optional paid screening API at https://feed.tensorust.com/v1/ (standard library only).

The free feed and this package's loader are unchanged and need no key. These calls need a key, read from the
``key=`` argument or the ``US_RESTRICTED_PARTIES_KEY`` environment variable. Get one (card, self-serve):
https://tensorust.com/restricted-parties/checkout?src=pypi

    from us_restricted_parties import premium
    premium.screen(["Hikvison Digital Technology", "Sistema Finans"])      # scored matches, reasons, ownership path
    premium.as_of("Hikvision", "2026-12-01")                               # was it listed on that date, signed evidence
    premium.exposure("Sistema Finance JSC")                                # OFAC 50% / BIS Affiliates Rule exposure
    premium.watch([{"name": "Acme Trading Co", "reference": "V-1001"}])    # register counterparties
    premium.alerts(cursor=0)                                               # new hits since the cursor

From the command line::

    us-restricted-parties screen "Hikvison Digital Technology" "Sistema Finans"
    us-restricted-parties screen --csv vendors.csv --out results.csv
    us-restricted-parties screen --as-of 2026-12-01 "Hikvision"
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Iterable, List, Optional, Union, cast

API = "https://feed.tensorust.com/v1/"
KEY_ENV = "US_RESTRICTED_PARTIES_KEY"
CHECKOUT = "https://tensorust.com/restricted-parties/checkout"

__all__ = ["API", "KEY_ENV", "CHECKOUT", "PremiumError", "NoKey", "screen", "screen_csv", "as_of", "exposure", "watch", "watchlist",
           "unwatch", "alerts", "main"]


class PremiumError(RuntimeError):
    """The API refused the call (status and message from the server)."""

    def __init__(self, status: int, message: str):
        super().__init__(f"HTTP {status}: {message}")
        self.status = status


class NoKey(PremiumError):
    def __init__(self, src: str = "pypi"):
        super().__init__(401, f"no key: set {KEY_ENV} or pass key=. Self-serve key: {CHECKOUT}?src={src}")


def _key(key: Optional[str], src: str = "pypi") -> str:
    k = key or os.environ.get(KEY_ENV, "")
    if not k:
        raise NoKey(src)
    return k


def _call(method: str, path: str, key: Optional[str], params: Optional[Dict[str, Any]] = None, body: Optional[Union[bytes, Dict[str, Any]]] = None,
          content_type: str = "application/json", timeout: float = 90, raw: bool = False) -> Any:
    from . import __version__
    qs = urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v is not None})
    url = API + path + ("?" + qs if qs else "")
    data = json.dumps(body).encode() if isinstance(body, dict) else body
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": "Bearer " + _key(key), "User-Agent": f"us-restricted-parties/{__version__} (python)",
        **({"Content-Type": content_type} if data is not None else {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            text = r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        try:
            msg = json.loads(msg).get("error", msg)
        except ValueError:
            pass
        raise PremiumError(e.code, msg) from None
    return text if raw else json.loads(text)


def screen(names: Iterable[Union[str, Dict[str, Any]]], key: Optional[str] = None, threshold: Optional[float] = None) -> Dict[str, Any]:
    """Screen names (or dicts with name, reference, country): decision hit/review/clear per row, scored matches with
    the reasons for each score (aliases, transliteration, legal forms, spelling), and ownership exposure with the path."""
    rows = [{"name": n} if isinstance(n, str) else dict(n) for n in names]
    return cast(Dict[str, Any], _call("POST", "screen/batch", key, {"threshold": threshold}, {"entities": rows}))


def screen_csv(csv_text: str, key: Optional[str] = None, threshold: Optional[float] = None) -> str:
    """Screen a CSV (header with a name column; optional reference, country) and return the CSV answer."""
    return cast(str, _call("POST", "screen/batch", key, {"format": "csv", "threshold": threshold}, csv_text.encode("utf-8"), "text/csv", raw=True))


def as_of(name: str, date: str, key: Optional[str] = None) -> Dict[str, Any]:
    """Was the entity on any list on ``date`` (YYYY-MM-DD)? One sealed evidence record per hit (list, entry as it stood,
    dates, release hashes, Ed25519 signature; public key at API + "evidence-key")."""
    return cast(Dict[str, Any], _call("GET", "as-of", key, {"name": name, "date": date}))


def exposure(name: str, key: Optional[str] = None) -> Dict[str, Any]:
    """OFAC 50 Percent Rule and BIS Affiliates Rule exposure through known ownership chains, with the path."""
    return cast(Dict[str, Any], _call("GET", "exposure", key, {"name": name}))


def watch(entities: Iterable[Union[str, Dict[str, Any]]], key: Optional[str] = None) -> Dict[str, Any]:
    """Add entities to the key's watchlist; returns each one's baseline screen."""
    return cast(Dict[str, Any], _call("POST", "watchlist", key, body={"entities": [{"name": e} if isinstance(e, str) else dict(e) for e in entities]}))


def watchlist(key: Optional[str] = None) -> Dict[str, Any]:
    return cast(Dict[str, Any], _call("GET", "watchlist", key))


def unwatch(ids: Iterable[Union[int, str]], key: Optional[str] = None) -> Dict[str, Any]:
    return cast(Dict[str, Any], _call("DELETE", "watchlist", key, {"id": ",".join(str(i) for i in ids)}))


def alerts(cursor: int = 0, key: Optional[str] = None, limit: int = 500) -> Dict[str, Any]:
    """New hits on the watchlist since ``cursor``; keep ``next_cursor`` for the next call."""
    return cast(Dict[str, Any], _call("GET", "alerts", key, {"cursor": cursor, "limit": limit}))


def main(argv: Optional[List[str]] = None) -> int:
    """``us-restricted-parties screen ...``: exit 0 all clear, 1 a hit or review, 2 usage, key or API error."""
    import argparse
    ap = argparse.ArgumentParser(prog="us-restricted-parties screen",
                                 description="Paid screening API (key in $" + KEY_ENV + "). Get a key: " + CHECKOUT + "?src=cli")
    ap.add_argument("names", nargs="*", help="business names")
    ap.add_argument("--csv", help="CSV file with a name column (optional reference, country)")
    ap.add_argument("--out", help="write the CSV answer here (with --csv)")
    ap.add_argument("--as-of", dest="as_of", help="YYYY-MM-DD: point-in-time answer with signed evidence")
    ap.add_argument("--exposure", action="store_true", help="ownership exposure (OFAC 50%% / BIS Affiliates Rule) with the path")
    ap.add_argument("--threshold", type=float)
    ap.add_argument("--key", help="key (default: $" + KEY_ENV + ")")
    a = ap.parse_args(argv)
    if not a.names and not a.csv:
        ap.print_usage(sys.stderr)
        return 2
    try:
        if a.csv:
            with open(a.csv, encoding="utf-8-sig") as f:
                out = screen_csv(f.read(), a.key, a.threshold)
            if a.out:
                with open(a.out, "w", encoding="utf-8", newline="") as f:
                    f.write(out)
            else:
                sys.stdout.write(out)
            return 1 if any(line.split(",")[2:3] in (["hit"], ["review"]) for line in out.splitlines()[1:]) else 0
        if a.as_of:
            flagged = False
            for n in a.names:
                r = as_of(n, a.as_of, a.key)
                flagged |= bool(r.get("any_on_list"))
                for x in r.get("results", []):
                    print(f"{n}\t{x.get('answer')}\t{x.get('list')}\tevidence {x.get('evidence_sha256')}")
                if not r.get("results"):
                    print(f"{n}\tno match in recorded history")
            return 1 if flagged else 0
        if a.exposure:
            for n in a.names:
                for e in exposure(n, a.key).get("entities", []):
                    for rule, v in (e.get("ownership") or {}).items():
                        print(f"{n}\t{e['name']}\t{rule}\t{v['verdict']}\t{v.get('aggregate_pct')}%\t{v.get('path_text', '')}")
            return 0
        r = screen(a.names, a.key, a.threshold)
        for x in r.get("results", []):
            h = (x.get("hits") or [{}])[0]
            print(f"{x['query']['name']}\t{x['decision']}\t{h.get('name', '')}\t{h.get('score', '')}\t{'; '.join(x.get('why', []))}")
        return 1 if any(x["decision"] != "clear" for x in r.get("results", [])) else 0
    except NoKey:
        print(f"no key: set {KEY_ENV} or pass --key. Self-serve key (card): {CHECKOUT}?src=cli", file=sys.stderr)
        return 2
    except PremiumError as e:
        print(str(e), file=sys.stderr)
        return 2
