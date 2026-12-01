#!/usr/bin/env python3
"""Search and download free music and sound effects for edits.

Sources
  openverse  Openverse API (CC-licensed audio from Freesound, Jamendo, Wikimedia). No key needed.
             Optional: OPENVERSE_CLIENT_ID + OPENVERSE_CLIENT_SECRET for higher rate limits.
  freesound  Freesound API v2 (huge SFX library). Needs a free key in FREESOUND_API_KEY
             (get one at https://freesound.org/apiv2/apply). Downloads the HQ MP3 preview.
  commons    Wikimedia Commons (free audio, no key, separate rate limits). Good fallback
             when Openverse is rate-limited.

Examples
  python tools/media_search.py search "whoosh" --type sfx
  python tools/media_search.py search "upbeat corporate" --type music --max-duration 180
  python tools/media_search.py search "door slam" --source freesound
  python tools/media_search.py search "thunder" --source commons
  python tools/media_search.py download openverse:<id>        # -> assets/sfx or assets/music
  python tools/media_search.py download freesound:<id> --to assets/sfx

Every download gets a <file>.LICENSE.txt next to it with title, author, license and the
attribution line to paste into your video description.

Stdlib only (no pip install needed).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPENVERSE = "https://api.openverse.org/v1"
FREESOUND = "https://freesound.org/apiv2"
COMMONS = "https://commons.wikimedia.org/w/api.php"
UA = "video-workspace-media-search/1.0"
# Licenses that allow commercial use (safe default for monetized videos).
COMMERCIAL = "cc0,pdm,by,by-sa"


def _get(url: str, headers: dict | None = None, data: bytes | None = None, retries: int = 3) -> bytes:
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            # Back off briefly on short-term rate limits; give up on long throttles (e.g. daily quota).
            wait = int(e.headers.get("Retry-After") or 2 ** (attempt + 1)) if e.code == 429 else 0
            if not wait or wait > 30 or attempt == retries:
                raise
            time.sleep(wait)
    raise RuntimeError("unreachable")


def _json(url: str, headers: dict | None = None, data: bytes | None = None) -> dict:
    return json.loads(_get(url, headers, data))


# --------------------------------------------------------------------------- Openverse
def _openverse_headers() -> dict:
    cid, secret = os.environ.get("OPENVERSE_CLIENT_ID"), os.environ.get("OPENVERSE_CLIENT_SECRET")
    if not (cid and secret):
        return {}
    body = urllib.parse.urlencode(
        {"client_id": cid, "client_secret": secret, "grant_type": "client_credentials"}
    ).encode()
    tok = _json(f"{OPENVERSE}/auth_tokens/token/", data=body)["access_token"]
    return {"Authorization": f"Bearer {tok}"}


def openverse_search(q: str, kind: str, n: int, max_dur: int | None, any_license: bool) -> list[dict]:
    params = {"q": q, "page_size": n}
    # Openverse's `category` field is mostly empty, so filter by source instead:
    # Freesound = sound effects, Jamendo = music.
    if kind == "sfx":
        params["source"] = "freesound"
    elif kind == "music":
        params["source"] = "jamendo"
    if not any_license:
        params["license"] = COMMERCIAL
    if max_dur:
        params["length"] = "short" if max_dur <= 30 else ("medium" if max_dur <= 120 else "long")
    d = _json(f"{OPENVERSE}/audio/?{urllib.parse.urlencode(params)}", _openverse_headers())
    out = []
    for r in d.get("results", []):
        dur = (r.get("duration") or 0) / 1000
        if max_dur and dur and dur > max_dur:
            continue
        out.append({
            "id": f"openverse:{r['id']}",
            "title": r.get("title") or "",
            "author": r.get("creator") or "",
            "duration": dur,
            "license": f"{r.get('license', '').upper()} {r.get('license_version') or ''}".strip(),
            "source": r.get("source") or r.get("provider") or "",
            "category": kind if kind != "any" else (r.get("category") or ""),
        })
    return out


def openverse_download(oid: str, dest_dir: Path | None) -> Path:
    r = _json(f"{OPENVERSE}/audio/{oid}/", _openverse_headers())
    kind = "music" if r.get("category") == "music" or r.get("source") == "jamendo" else "sfx"
    ext = (r.get("filetype") or Path(urllib.parse.urlparse(r["url"]).path).suffix.lstrip(".") or "mp3")
    meta = {
        "title": r.get("title"), "author": r.get("creator"), "source": r.get("source"),
        "license": f"{r.get('license', '').upper()} {r.get('license_version') or ''}".strip(),
        "license_url": r.get("license_url"), "page": r.get("foreign_landing_url"),
        "attribution": r.get("attribution"),
    }
    return _save(r["url"], {}, dest_dir or ROOT / "assets" / kind, r.get("title") or oid, ext, meta)


# --------------------------------------------------------------------------- Freesound
def _fs_headers() -> dict:
    key = os.environ.get("FREESOUND_API_KEY")
    if not key:
        sys.exit("Freesound needs a free API key: https://freesound.org/apiv2/apply  then  export FREESOUND_API_KEY=...")
    return {"Authorization": f"Token {key}"}


def freesound_search(q: str, kind: str, n: int, max_dur: int | None, any_license: bool) -> list[dict]:
    filt = []
    if max_dur:
        filt.append(f"duration:[0 TO {max_dur}]")
    if not any_license:
        filt.append('license:("Creative Commons 0" OR "Attribution")')
    params = {"query": q, "page_size": n, "fields": "id,name,username,duration,license,tags"}
    if filt:
        params["filter"] = " ".join(filt)
    d = _json(f"{FREESOUND}/search/text/?{urllib.parse.urlencode(params)}", _fs_headers())
    return [{
        "id": f"freesound:{r['id']}", "title": r["name"], "author": r["username"],
        "duration": r["duration"], "license": _fs_license(r["license"]), "source": "freesound",
        "category": kind,
    } for r in d.get("results", [])]


def _fs_license(url: str) -> str:
    if "zero" in url or "publicdomain" in url:
        return "CC0"
    m = re.search(r"licenses/([a-z-]+)/([\d.]+)", url)
    return f"CC {m.group(1).upper()} {m.group(2)}" if m else url


def freesound_download(fid: str, dest_dir: Path | None) -> Path:
    h = _fs_headers()
    r = _json(f"{FREESOUND}/sounds/{fid}/?fields=id,name,username,license,url,previews,duration", h)
    lic = _fs_license(r["license"])
    meta = {
        "title": r["name"], "author": r["username"], "source": "freesound", "license": lic,
        "license_url": r["license"], "page": r["url"],
        "attribution": f'"{r["name"]}" by {r["username"]} ({r["url"]}), licensed under {lic}',
    }
    return _save(r["previews"]["preview-hq-mp3"], h, dest_dir or ROOT / "assets" / "sfx", r["name"], "mp3", meta)


# --------------------------------------------------------------------------- Wikimedia Commons
def _strip_html(x: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x or "")).strip()


def _commons_query(**params) -> dict:
    base = {"action": "query", "format": "json", "prop": "imageinfo",
            "iiprop": "url|size|extmetadata|mediatype",
            "iiextmetadatafilter": "LicenseShortName|Artist|LicenseUrl|ObjectName"}
    return _json(f"{COMMONS}?{urllib.parse.urlencode({**base, **params})}")


def commons_search(q: str, kind: str, n: int, max_dur: int | None, any_license: bool) -> list[dict]:
    d = _commons_query(generator="search", gsrsearch=f"{q} filetype:audio",
                       gsrnamespace=6, gsrlimit=min(50, n * 4))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    out = []
    for p in pages:
        if p["title"].startswith("File:LL-"):  # Lingua Libre word pronunciations, not SFX/music
            continue
        ii = (p.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        if not any_license and re.search(r"\bNC\b|\bND\b|fair use", lic, re.I):
            continue
        dur = ii.get("duration") or 0
        if max_dur and dur > max_dur:
            continue
        out.append({"id": f"commons:{p['pageid']}", "title": p["title"].removeprefix("File:"),
                    "author": _strip_html(m.get("Artist", {}).get("value", "")), "duration": dur,
                    "license": lic, "source": "wikimedia-commons", "category": kind})
        if len(out) >= n:
            break
    return out


def commons_download(pageid: str, dest_dir: Path | None) -> Path:
    p = next(iter(_commons_query(pageids=pageid)["query"]["pages"].values()))
    ii = p["imageinfo"][0]
    m = ii.get("extmetadata", {})
    title = p["title"].removeprefix("File:")
    lic = m.get("LicenseShortName", {}).get("value", "")
    author = _strip_html(m.get("Artist", {}).get("value", ""))
    meta = {"title": title, "author": author, "source": "wikimedia-commons", "license": lic,
            "license_url": m.get("LicenseUrl", {}).get("value"), "page": ii.get("descriptionurl"),
            "attribution": f'"{title}" by {author} ({ii.get("descriptionurl")}), {lic}'}
    ext = Path(urllib.parse.urlparse(ii["url"]).path).suffix.lstrip(".") or "ogg"
    return _save(ii["url"], {}, dest_dir or ROOT / "assets" / "sfx", Path(title).stem, ext, meta)


# --------------------------------------------------------------------------- common
def _save(url: str, headers: dict, dest_dir: Path, title: str, ext: str, meta: dict) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", (title or "audio").lower()).strip("-")[:60] or "audio"
    path = dest_dir / f"{slug}.{ext}"
    i = 2
    while path.exists():
        path = dest_dir / f"{slug}-{i}.{ext}"
        i += 1
    path.write_bytes(_get(url, headers))
    lines = [f"{k}: {v}" for k, v in meta.items() if v]
    path.with_suffix(path.suffix + ".LICENSE.txt").write_text("\n".join(lines) + "\n")
    return path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--type", choices=["sfx", "music", "any"], default="any")
    s.add_argument("--source", choices=["openverse", "freesound", "commons"], default="openverse")
    s.add_argument("-n", type=int, default=10)
    s.add_argument("--max-duration", type=int, help="seconds")
    s.add_argument("--any-license", action="store_true",
                   help="include non-commercial / no-derivatives licenses (default: commercial-safe only)")
    s.add_argument("--json", action="store_true")
    d = sub.add_parser("download")
    d.add_argument("ids", nargs="+", help="openverse:<id>, freesound:<id> or commons:<id> from search results")
    d.add_argument("--to", type=Path, help="destination folder (default assets/sfx or assets/music)")
    a = ap.parse_args()

    try:
        if a.cmd == "search":
            fn = {"openverse": openverse_search, "freesound": freesound_search,
                  "commons": commons_search}[a.source]
            res = fn(a.query, a.type, a.n, a.max_duration, a.any_license)
            if a.json:
                print(json.dumps(res, indent=2))
                return
            if not res:
                print("No results.")
            for r in res:
                print(f"{r['id']:<50} {r['duration']:6.1f}s  {r['license']:<12} {r['title'][:40]!s:<40}  by {r['author'][:20]} [{r['source']}]")
        else:
            for i in a.ids:
                src, _, rid = i.partition(":")
                dl = {"openverse": openverse_download, "freesound": freesound_download,
                      "commons": commons_download}.get(src)
                if not dl:
                    sys.exit(f"Unknown id {i!r}: use openverse:, freesound: or commons:<id>")
                p = dl(rid, a.to)
                print(f"saved {p.relative_to(ROOT) if p.is_relative_to(ROOT) else p}  (+ license file)")
    except urllib.error.HTTPError as e:
        if e.code == 429 and "openverse" in (e.url or ""):
            sys.exit("Rate limited (HTTP 429). Openverse anonymous limit is 100/min and 1000/day per IP; "
                     "set OPENVERSE_CLIENT_ID/OPENVERSE_CLIENT_SECRET for more, or use --source freesound.")
        sys.exit(f"HTTP {e.code} from {e.url}: {e.read()[:300].decode(errors='replace')}")


if __name__ == "__main__":
    main()
