#!/usr/bin/env python3
"""Descarga imágenes desde Wikimedia Commons usando su API oficial."""
import json
import urllib.request
import urllib.parse
import os
import sys

UA = "StudyPageBot/1.0 (admin@ascendhold.com)"
API = "https://commons.wikimedia.org/w/api.php"
OUT = "imatges"

images = [
    ("alfons-xiii.jpg",      "File:Alfonso_XIII_of_Spain_Portrait_(cropped).jpg"),
    ("primo-de-rivera.jpg",  "File:Miguel_Primo_de_Rivera,_1930.jpg"),
    ("republica-bandera.png","File:Flag_of_the_Second_Spanish_Republic.svg"),
    ("guernica.jpg",         "File:Mural_del_Gernika.jpg"),
    ("franco.jpg",           "File:Francisco_Franco_1969b.jpg"),
    ("constitucio.jpg",      "File:Constitución_española_de_1978,_2.JPG"),
    ("clara-campoamor.jpg",  "File:Clara_Campoamor_1934.jpg"),
    ("maquina-vapor.jpg",    "File:Maquina_vapor_Watt_ETSIIM.jpg"),
    ("neoclassicisme.jpg",   "File:Jacques-Louis_David_-_Oath_of_the_Horatii_-_Google_Art_Project.jpg"),
    ("romanticisme-goya.jpg","File:El_Tres_de_Mayo,_by_Francisco_de_Goya,_from_Prado_thin_black_margin.jpg"),
    ("realisme.jpg",         "File:Jean-François_Millet_(II)_001.jpg"),
    ("impressionisme.jpg",   "File:Joaquín_Sorolla_y_Bastida_-_Niños_en_la_playa.jpg"),
    ("postimpressionisme.jpg","File:Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg"),
    ("modernisme.jpg",       "File:Sagrada_Familia_01.jpg"),
    ("expressionisme.jpg",   "File:Edvard_Munch,_1893,_The_Scream,_oil,_tempera_and_pastel_on_cardboard,_91_x_73_cm,_National_Gallery_of_Norway.jpg"),
    ("futurisme.jpg",        "File:Boccioni-Dynamism_of_a_Cyclist.jpg"),
    ("surrealisme.jpg",      "File:The_Persistence_of_Memory.jpg"),
    ("abstracte.jpg",        "File:Vassily_Kandinsky,_1913_-_Composition_7.jpg"),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def search_file(query):
    """Search Commons and return the first File: result."""
    params = {
        "action": "query", "list": "search", "srnamespace": "6",
        "srsearch": query, "srlimit": "5", "format": "json",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    data = json.loads(fetch(url))
    for r in data.get("query", {}).get("search", []):
        return "File:" + r["title"].removeprefix("File:")
    return None


def get_thumb_url(title, width=600):
    params = {
        "action": "query", "titles": title, "prop": "imageinfo",
        "iiprop": "url", "iiurlwidth": str(width), "format": "json",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    data = json.loads(fetch(url))
    pages = data.get("query", {}).get("pages", {})
    for p in pages.values():
        if "missing" in p:
            return None
        ii = p.get("imageinfo", [])
        if ii:
            return ii[0].get("thumburl") or ii[0].get("url")
    return None


def main():
    os.makedirs(OUT, exist_ok=True)
    ok, fail = 0, 0
    for local, title in images:
        out_path = os.path.join(OUT, local)
        if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
            print(f"  [skip] {local} (already exists)")
            ok += 1
            continue
        print(f"  [fetch] {local} <- {title}")
        try:
            url = get_thumb_url(title, 600)
            if not url:
                # Try search fallback
                search_q = title.replace("File:", "").replace("_", " ").rsplit(".", 1)[0]
                found = search_file(search_q)
                if found:
                    print(f"          searched, found: {found}")
                    url = get_thumb_url(found, 600)
            if not url:
                print(f"          ERROR: not found")
                fail += 1
                continue
            # Strip tracking params for cleaner URL
            clean_url = url.split("?")[0]
            data = fetch(clean_url)
            with open(out_path, "wb") as f:
                f.write(data)
            print(f"          OK ({len(data)} bytes)")
            ok += 1
        except Exception as e:
            print(f"          ERROR: {e}")
            fail += 1
    print(f"\nTotal: {ok} OK, {fail} failed")


if __name__ == "__main__":
    main()
