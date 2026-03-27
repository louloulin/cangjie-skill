#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

def detect_repo_root() -> Path:
    env_root = os.environ.get("CANGJIE_DOCS_ROOT")
    if env_root:
        return Path(env_root).resolve()

    current = Path.cwd().resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "skills" / "cangjie").exists():
            return candidate
        if (candidate / "docs").exists() and (candidate / "release-notes").exists():
            return candidate

    # fallback: derive from script location
    return Path(__file__).resolve().parents[3]


REPO_ROOT = detect_repo_root()
LOCAL_SEARCH_DIRS = [
    REPO_ROOT / "docs",
    REPO_ROOT / "release-notes",
    REPO_ROOT / "skills" / "cangjie" / "references",
]


def run_rg(query: str, limit: int) -> list[dict]:
    hits: list[dict] = []
    for base in LOCAL_SEARCH_DIRS:
        if not base.exists():
            continue
        proc = subprocess.run(
            ["rg", "-n", "--max-count", str(limit), query, str(base)],
            text=True,
            capture_output=True,
            check=False,
        )
        if proc.returncode not in (0, 1):
            continue
        for line in proc.stdout.splitlines():
            parts = line.split(":", 3)
            if len(parts) < 4:
                continue
            file_path, lineno, _, text = parts
            hits.append(
                {
                    "source": "local",
                    "path": file_path,
                    "line": int(lineno),
                    "text": text,
                }
            )
            if len(hits) >= limit:
                return hits
    return hits


def fetch_text(url: str, timeout: int = 12) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; cangjie-skill-search/1.0)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def search_engine(domain: str, query: str, limit: int) -> list[dict]:
    q = f"site:{domain} {query}"
    url = "https://duckduckgo.com/html/?" + urllib.parse.urlencode({"q": q})
    try:
        html = fetch_text(url)
    except Exception as exc:
        return [{"source": "web-error", "domain": domain, "error": str(exc)}]

    pattern = re.compile(
        r'<a[^>]+class="result__a"[^>]+href="(?P<href>[^"]+)"[^>]*>(?P<title>.*?)</a>',
        re.I | re.S,
    )
    results: list[dict] = []
    for match in pattern.finditer(html):
        title = re.sub(r"<.*?>", "", match.group("title")).strip()
        href = urllib.parse.unquote(match.group("href"))
        results.append(
            {
                "source": "web",
                "domain": domain,
                "title": title,
                "url": href,
            }
        )
        if len(results) >= limit:
            break
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    local_hits = run_rg(args.query, args.limit)
    payload = {
        "query": args.query,
        "local_hits": local_hits,
        "official_doc_hits": [],
        "registry_hits": [],
    }

    if not local_hits:
        payload["official_doc_hits"] = search_engine("cangjie-lang.cn", args.query, 5)
        payload["official_doc_hits"] += search_engine("docs.cangjie-lang.cn", args.query, 5)
        payload["registry_hits"] = search_engine("pkg.cangjie-lang.cn", args.query, 5)

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    print(f"query: {args.query}")
    if local_hits:
        print("== local hits ==")
        for hit in local_hits:
            print(f"{hit['path']}:{hit['line']}  {hit['text']}")
        return

    print("== official doc hits ==")
    for hit in payload["official_doc_hits"]:
        print(hit)
    print("== registry hits ==")
    for hit in payload["registry_hits"]:
        print(hit)


if __name__ == "__main__":
    main()
