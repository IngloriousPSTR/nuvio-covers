#!/usr/bin/python3 -I
"""Download up to 14 posters for one or more Nuvio/Stremio catalogs into Tools/posters/<name>/.

Usage:
  fetch_posters.py <name> <source>:<type>:<catalogId> [<source>:<type>:<catalogId> ...]
Example:
  fetch_posters.py watchlist meta:movie:mdblist.watchlist.movies meta:series:mdblist.watchlist.series

<source> is a key in Tools/sources.local.json, which maps short names to add-on base URLs
(the manifest URL without "/manifest.json"). That file is private (add-on links can carry
config secrets) and is git-ignored. Several catalogs under one <name> are interleaved.
"""
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(ROOT, "sources.local.json")
POSTERS = os.path.join(ROOT, "posters")


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=timeout).read()


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    name, specs = argv[0], argv[1:]
    sources = json.load(open(SOURCES))
    lists = []
    for spec in specs:
        src, typ, cat = spec.split(":", 2)
        base = sources[src].rstrip("/")
        metas = json.loads(get("%s/catalog/%s/%s.json" % (base, typ, cat))).get("metas", [])
        lists.append([m["poster"] for m in metas if m.get("poster")])
    merged = []
    for i in range(60):
        for posters in lists:
            if i < len(posters) and posters[i] not in merged:
                merged.append(posters[i])
    out = os.path.join(POSTERS, name)
    os.makedirs(out, exist_ok=True)
    jobs = []
    for i, url in enumerate(merged[:14]):
        url = url.replace("w600_and_h900_bestv2", "w342").replace("/poster/small/", "/poster/medium/")
        jobs.append((url, os.path.join(out, "p%02d.jpg" % i)))

    def fetch(job):
        try:
            data = get(job[0], 20)
            if len(data) < 3000:
                return 0
            with open(job[1], "wb") as f:
                f.write(data)
            return 1
        except Exception:
            return 0

    with ThreadPoolExecutor(8) as ex:
        ok = sum(ex.map(fetch, jobs))
    print("%s: %d posters" % (name, ok))
    if ok < 6:
        sys.exit("too few posters; the cover will look sparse")


if __name__ == "__main__":
    main(sys.argv[1:])
