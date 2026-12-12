"""Save your newest public Pixelfed posts to _data/pixelfed.json.

The home page's Photos section reads that file, including the caption
you wrote for each post, so an edited caption shows up on the next run. A GitHub Action
(.github/workflows/pixelfed.yml) runs this every few hours, so a new
public post shows up on the site without you touching anything.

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

        posts.append({
            "url": link,
            "image": image,
            "alt": alt or caption or "Photo from Pixelfed",
            "caption": caption,
            "date": text(entry.find(f"{ATOM}updated"))[:10],
        })
        if len(posts) >= limit:
            break
    return posts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", default="pixelfed.social")
    ap.add_argument("--user", default="JustcallmeJev")
    ap.add_argument("--out", default="_data/pixelfed.json")
    ap.add_argument("--limit", type=int, default=6)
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

    new = json.dumps(posts, indent=2, ensure_ascii=False) + "\n"
    try:
        old = open(a.out, encoding="utf-8").read()
    except FileNotFoundError:
        old = ""
    if new != old:
        open(a.out, "w", encoding="utf-8").write(new)
        print(f"Saved {len(posts)} photo(s) to {a.out}")
    else:
        print("No new photos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
