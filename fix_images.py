#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix incorrect images using exact Commons filenames."""
import json
import urllib.request
import urllib.parse
import os

UA = "StudyPageBot/1.0 (admin@ascendhold.com)"
API = "https://commons.wikimedia.org/w/api.php"
OUT = "imatges"

# Use Unicode escapes to avoid any encoding issues in transit
fixes = [
    ("franco.jpg",          "File:Francisco_franco.jpg"),
    ("constitucio.jpg",     "File:Constitución_Española_de_1978.jpg"),
    ("clara-campoamor.jpg", "File:Clara_Campoamor.jpg"),
    ("surrealisme.jpg",     "File:Dali_The_Persistence_of_Memory_1931.jpg"),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def search(query):
    params = {"action": "query", "list": "search", "srnamespace": "6",
              "srsearch": query, "srlimit": "10", "format": "json"}
    url = API + "?" + urllib.parse.urlencode(params)
    data = json.loads(fetch(url))
    return [r["title"] for r in data.get("query", {}).get("search", [])]


def thumb(title, width=600):
    params = {"action": "query", "titles": title, "prop": "imageinfo",
              "iiprop": "url", "iiurlwidth": str(width), "format": "json"}
    url = API + "?" + urllib.parse.urlencode(params)
    data = json.loads(fetch(url))
    for p in data.get("query", {}).get("pages", {}).values():
        if "missing" in p:
            return None
        ii = p.get("imageinfo", [])
        if ii:
            return ii[0].get("thumburl") or ii[0].get("url")
    return None


# Search candidates for each topic in case exact name fails
searches = {
    "franco.jpg":          ["Francisco Franco 1969", "Francisco Franco portrait"],
    "constitucio.jpg":     ["Spanish Constitution 1978 document", "Constitution Spain 1978 cover"],
    "clara-campoamor.jpg": ["Clara Campoamor portrait", "Clara Campoamor 1934"],
    "surrealisme.jpg":     ["Persistence of Memory Dali", "Dali melting clocks"],
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for local, title in fixes:
        print(f"\n[{local}] Trying exact: {title}")
        url = thumb(title, 600)
        if not url:
            print(f"  Not found. Searching...")
            for q in searches.get(local, []):
                print(f"    Query: {q}")
                results = search(q)
                for r in results[:5]:
                    print(f"      Candidate: {r}")
                    # Skip PDFs and obvious non-matches
                    if r.lower().endswith(".pdf"):
                        continue
                    url = thumb(r, 600)
                    if url:
                        print(f"      -> using this")
                        break
                if url:
                    break
        if not url:
            print(f"  FAILED")
            continue
        clean = url.split("?")[0]
        data = fetch(clean)
        out_path = os.path.join(OUT, local)
        with open(out_path, "wb") as f:
            f.write(data)
        print(f"  Saved {len(data)} bytes from {clean}")


if __name__ == "__main__":
    main()
