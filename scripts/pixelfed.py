"""Save your public Pixelfed posts to _data/pixelfed.json.

The Photos gallery and the home page's Photos section read that file,
including the caption you wrote for each post, so an edited caption shows
up on the next run. A GitHub Action (.github/workflows/pixelfed.yml) runs
this every hour, so a new public post shows up on the site by itself.

Pixelfed's feed only lists your most recent posts, so older photos that
have dropped off the feed are kept in the file. That way the gallery keeps
growing. A post you delete on Pixelfed is dropped while it is still recent
enough to be in the feed.

Albums: each photo gets an album from the hashtags in its caption
(see ALBUM_TAGS below). You can also put a photo in an album by hand in
_data/photo_albums.yml, which wins over the hashtags.

Run it yourself with:
    python3 scripts/pixelfed.py --instance pixelfed.social --user JustcallmeJev

It only uses Python's standard library. If the feed can't be read, it
leaves the saved photos as they are, so the site never goes blank.
"""
import argparse
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

ATOM = "{http://www.w3.org/2005/Atom}"
MEDIA = "{http://search.yahoo.com/mrss/}"


# Hashtags that put a photo in each album. The first album that matches wins,
# in this order, so a bird photo tagged #nature and #birds goes to Fauna.
ALBUM_TAGS = {
    "astronomy": {"astronomy", "astrophotography", "astro", "astrophoto", "telescope",
                  "moon", "lunar", "planets", "planet", "stars", "nightsky", "deepsky",
                  "deepspace", "milkyway", "nebula", "galaxy", "space", "jupiter",
                  "saturn", "mars", "sun", "solar", "eclipse", "comet"},
    "fauna": {"fauna", "wildlife", "animal", "animals", "bird", "birds", "birding",
              "birdphotography", "insect", "insects", "butterfly", "butterflies",
              "lizard", "reptile", "reptiles", "frog", "fish", "marinelife", "mammal",
              "mammals", "bug", "bugs", "macro"},
    "nature": {"nature", "landscape", "environment", "flowers", "flower", "flora",
               "plants", "plant", "trees", "tree", "forest", "mountains", "mountain",
               "beach", "ocean", "sea", "river", "waterfall", "sky", "clouds",
               "sunset", "sunrise", "outdoors", "naturephotography", "hiking", "caribbean"},
}
ALBUM_ORDER = ["astronomy", "fauna", "nature"]
KEEP = 500  # most photos to keep in the file


def album_for(tags):
    for album in ALBUM_ORDER:
        if ALBUM_TAGS[album] & set(tags):
            return album
    return ""


def text(el):
    return (el.text or "").strip() if el is not None else ""


def clean(s):
    """Turn feed HTML into plain text: decode entities, drop tags, tidy spaces."""
    s = html.unescape(s)
    s = re.sub(r"<br\s*/?>", " ", s)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    return re.sub(r"\s+", " ", s).strip()


def parse(feed_xml, limit):
    root = ET.fromstring(feed_xml)
    posts = []
    for entry in root.findall(f"{ATOM}entry"):
        link = ""
        for l in entry.findall(f"{ATOM}link"):
            if l.get("rel", "alternate") == "alternate":
                link = l.get("href", "")
                break
        content = text(entry.find(f"{ATOM}content"))

        image = ""
        for m in entry.findall(f"{MEDIA}content"):
            if m.get("medium", "image") == "image" and m.get("url"):
                image = m.get("url")
                break
        if not image:
            m = re.search(r'<img[^>]+src="([^"]+)"', content)
            image = html.unescape(m.group(1)) if m else ""
        if not image.startswith("https://") or not link.startswith("https://"):
            continue  # skip text-only posts and anything odd

        alt_match = re.search(r'<img[^>]+alt="([^"]*)"', content)
        alt = html.unescape(alt_match.group(1)).strip() if alt_match else ""
        # the caption you wrote on Pixelfed: the feed's summary holds it in
        # full; the title is a fallback
        caption = clean(text(entry.find(f"{ATOM}summary"))) or clean(text(entry.find(f"{ATOM}title")))

        tags = [t.lower() for t in re.findall(r"#(\w+)", caption)]
        # show the caption without the hashtags at the end
        shown = re.sub(r"(\s*#\w+)+\s*$", "", caption).strip() or caption
        pid = link.rstrip("/").rsplit("/", 1)[-1]

        posts.append({
            "id": pid,
            "url": link,
            "image": image,
            "alt": alt or shown or "Photo from Pixelfed",
            "caption": shown,
            "tags": tags,
            "album": album_for(tags),
            "date": text(entry.find(f"{ATOM}updated"))[:10],
        })
        if len(posts) >= limit:
            break
    return posts


def merge(fresh, saved):
    """Newest first: everything in the feed, then saved photos older than the
    feed reaches (so deleted recent posts go, old ones stay)."""
    if not fresh:
        return saved
    oldest = min(p["date"] for p in fresh)
    seen = {p["url"] for p in fresh}
    older = [p for p in saved if p.get("url") not in seen and p.get("date", "") < oldest]
    for p in older:  # older files may lack the newer fields
        p.setdefault("id", p.get("url", "").rstrip("/").rsplit("/", 1)[-1])
        p.setdefault("tags", [])
        p.setdefault("album", album_for(p["tags"]))
    out = fresh + older
    out.sort(key=lambda p: p.get("date", ""), reverse=True)
    return out[:KEEP]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", default="pixelfed.social")
    ap.add_argument("--user", default="JustcallmeJev")
    ap.add_argument("--out", default="_data/pixelfed.json")
    ap.add_argument("--limit", type=int, default=100, help="most posts to read from the feed")
    ap.add_argument("--file", help="read a saved feed instead of downloading (for testing)")
    a = ap.parse_args()

    try:
        if a.file:
            raw = open(a.file, "rb").read()
        else:
            url = f"https://{a.instance}/users/{a.user}.atom"
            req = urllib.request.Request(url, headers={"User-Agent": "personal-site-photo-reel"})
            with urllib.request.urlopen(req, timeout=30) as r:
                raw = r.read()
        posts = parse(raw, a.limit)
    except Exception as e:  # keep the old photos if anything goes wrong
        print(f"Could not read the Pixelfed feed, keeping the saved photos: {e}", file=sys.stderr)
        return 0

    try:
        old = open(a.out, encoding="utf-8").read()
        saved = json.loads(old) if old.strip() else []
    except (FileNotFoundError, ValueError):
        old, saved = "", []
    posts = merge(posts, saved)
    new = json.dumps(posts, indent=2, ensure_ascii=False) + "\n"
    if new != old:
        open(a.out, "w", encoding="utf-8").write(new)
        print(f"Saved {len(posts)} photo(s) to {a.out}")
    else:
        print("No new photos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
