#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, urllib.request, urllib.parse, os

UA = "StudyPageBot/1.0 (admin@ascendhold.com)"
API = "https://commons.wikimedia.org/w/api.php"
OUT = "imatges"

fixes = [
    ("franco.jpg",      "File:Francisco Franco circa 1939.jpg"),
    ("constitucio.jpg", "File:BOE Constitucion Espanola 1978.jpg"),
    ("surrealisme.jpg", "File:Yves Tanguy. Objects, the Tranquility and the Boredom of the Infinite (1934).jpg"),
]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=30).read()

def thumb(title, width=600):
    p = {"action":"query","titles":title,"prop":"imageinfo",
         "iiprop":"url","iiurlwidth":str(width),"format":"json"}
    d = json.loads(fetch(API + "?" + urllib.parse.urlencode(p)))
    for pg in d.get("query",{}).get("pages",{}).values():
        if "missing" in pg: return None
        ii = pg.get("imageinfo", [])
        if ii: return ii[0].get("thumburl") or ii[0].get("url")
    return None

for local, title in fixes:
    print(f"[{local}] {title}")
    url = thumb(title, 600)
    if not url:
        print("  MISSING")
        continue
    clean = url.split("?")[0]
    data = fetch(clean)
    with open(os.path.join(OUT, local), "wb") as f:
        f.write(data)
    print(f"  OK {len(data)} bytes -> {clean}")
