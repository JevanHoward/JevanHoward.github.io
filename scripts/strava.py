"""Bring the activities Jevan has chosen from Strava into the Fitness tab.

Only these activities are taken, never the rest of his training:
  * ones Strava itself marks as a Race (the "Race" run or ride type);
  * ones with a tag in the title or description: #race, #fight, #pb,
    #longrun, #feat (the tag says which kind it is, and is hidden on the site);
  * ones listed in _data/fitness.yml with a strava_id (that list always wins).
An activity listed in _data/fitness.yml with `hidden: true` is never shown.
Activities that are private, or visible to "Only you" or "Followers", are never
picked up on their own; list one in _data/fitness.yml to show it anyway.

For privacy it keeps no map, route line, start or end point, city or segment:
only the name, date, sport, numbers, best efforts and photos. Photos are saved
in assets/img/fitness/ with their hidden camera data (EXIF, which can hold
GPS) removed.

Needs three secrets from a Strava API app (see the README): STRAVA_CLIENT_ID,
STRAVA_CLIENT_SECRET and STRAVA_REFRESH_TOKEN. Without them it leaves
_data/strava.json as it is and stops without an error, so the site still builds.

Run: python3 scripts/strava.py [--full]
  --full  look through every activity, not just the last 45 days
Standard library only.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.strava.com/api/v3"
TOKEN_URL = "https://www.strava.com/oauth/token"
OUT = "_data/strava.json"
PICKS = "_data/fitness.yml"
IMG_DIR = "assets/img/fitness"
LOOKBACK_DAYS = 45          # how far back each run looks for new races and tags
DESC_DAYS = 21              # how far back it reads descriptions (one request each)
MAX_PHOTOS = 4

KIND_TAGS = {"#race": "event", "#fight": "fight", "#pb": "pb",
             "#longrun": "long-run", "#feat": "feat", "#achievement": "achievement"}
TAG_RE = re.compile(r"(?<!\w)#(race|fight|pb|longrun|feat|achievement)\b", re.I)
RACE_TYPES = {1, 11}        # Strava workout_type: 1 = Race (run), 11 = Race (ride)


def log(*a):
    print(*a, flush=True)


def request(url, token=None, data=None):
    headers = {"User-Agent": "jevanhoward.com fitness tab"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read()
        ctype = r.headers.get("Content-Type", "")
    return json.loads(raw) if "json" in ctype else raw


def read_picks():
    """{strava_id: hidden} for each entry in _data/fitness.yml (a tiny reader
    for the flat list that file uses, so no YAML library is needed)."""
    picks, cur = {}, None
    if not os.path.exists(PICKS):
        return picks
    for line in open(PICKS, encoding="utf-8"):
        if re.match(r"^-\s", line):
            cur = {}
        m = re.match(r"^(?:-\s+|\s+)(strava_id|hidden)\s*:\s*[\"']?([0-9A-Za-z]+)", line)
        if m and cur is not None:
            cur[m.group(1)] = m.group(2)
            if cur.get("strava_id"):
                picks[cur["strava_id"]] = cur.get("hidden", "").lower() == "true"
    return picks


def clock(seconds):
    if not seconds:
        return ""
    seconds = int(round(seconds))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def pace(sport, metres, seconds):
    if not metres or not seconds:
        return ""
    if "Ride" in sport:
        return f"{metres / seconds * 3.6:.1f} km/h"
    if "Swim" in sport:
        return clock(seconds / (metres / 100)) + " /100 m"
    return clock(seconds / (metres / 1000)) + " /km"


def strip_tags(text):
    return re.sub(r"\s{2,}", " ", TAG_RE.sub("", text or "")).strip()


def kind_for(act, detail=None):
    text = (act.get("name") or "") + " " + ((detail or {}).get("description") or "")
    for tag in TAG_RE.findall(text):
        return KIND_TAGS["#" + tag.lower()]
    if act.get("workout_type") in RACE_TYPES:
        return "event"
    return None


def guess_kind(detail):
    """for an activity listed by hand without a kind"""
    k = kind_for(detail, detail)
    if k:
        return k
    if any(e.get("pr_rank") == 1 for e in detail.get("best_efforts") or []):
        return "pb"
    if "Run" in (detail.get("sport_type") or "") and (detail.get("distance") or 0) >= 15000:
        return "long-run"
    return "feat"


def strip_exif(jpeg):
    """drop APP1 (EXIF/XMP, can hold GPS) segments from a JPEG"""
    if not jpeg.startswith(b"\xff\xd8"):
        return jpeg
    out, i = bytearray(b"\xff\xd8"), 2
    while i + 4 <= len(jpeg) and jpeg[i] == 0xFF:
        marker = jpeg[i + 1]
        if marker == 0xDA:          # start of scan: the rest is image data
            break
        size = int.from_bytes(jpeg[i + 2:i + 4], "big")
        if marker != 0xE1:
            out += jpeg[i:i + 2 + size]
        i += 2 + size
    return bytes(out + jpeg[i:])


def photos(aid, token):
    saved = []
    try:
        items = request(f"{API}/activities/{aid}/photos?size=1200&photo_sources=true", token)
    except urllib.error.HTTPError as e:
        log(f"  photos for {aid}: {e}")
        return saved
    os.makedirs(IMG_DIR, exist_ok=True)
    for n, p in enumerate([p for p in items if not p.get("video_url")][:MAX_PHOTOS], 1):
        url = (p.get("urls") or {}).get("1200") or next(iter((p.get("urls") or {}).values()), None)
        if not url:
            continue
        path = f"{IMG_DIR}/{aid}-{n}.jpg"
        if not os.path.exists(path):
            try:
                data = request(url)
                open(path, "wb").write(strip_exif(data))
            except Exception as e:  # keep going without that photo
                log(f"  photo {url}: {e}")
                continue
        saved.append("/" + path)
    return saved


def keep(detail, token):
    """only the fields the site shows; nothing about where"""
    sport = detail.get("sport_type") or detail.get("type") or ""
    efforts = [{"name": e.get("name"), "time": clock(e.get("moving_time"))}
               for e in detail.get("best_efforts") or [] if e.get("pr_rank") == 1]
    return {
        "name": strip_tags(detail.get("name")),
        "date": (detail.get("start_date_local") or "")[:10],
        "sport": re.sub(r"(?<=[a-z])(?=[A-Z])", " ", sport),
        "distance_km": round((detail.get("distance") or 0) / 1000, 2),
        "time": clock(detail.get("moving_time")),
        "elapsed": clock(detail.get("elapsed_time")),
        "pace": pace(sport, detail.get("distance"), detail.get("moving_time")),
        "elevation_m": round(detail.get("total_elevation_gain") or 0),
        "avg_hr": round(detail["average_heartrate"]) if detail.get("average_heartrate") else None,
        "max_hr": round(detail["max_heartrate"]) if detail.get("max_heartrate") else None,
        "best_efforts": efforts,
        "achievements": detail.get("achievement_count") or 0,
        "description": strip_tags(detail.get("description")),
        "kind": guess_kind(detail),
        "photos": photos(detail["id"], token) if detail.get("total_photo_count") else [],
    }


def main():
    full = "--full" in sys.argv
    cid, secret, refresh = (os.environ.get(k, "").strip() for k in
                            ("STRAVA_CLIENT_ID", "STRAVA_CLIENT_SECRET", "STRAVA_REFRESH_TOKEN"))
    if not (cid and secret and refresh):
        log("No Strava secrets set yet, so nothing to fetch. _data/strava.json is unchanged.")
        return 0

    old = {"updated": None, "activities": {}, "auto": []}
    if os.path.exists(OUT):
        try:
            old.update(json.load(open(OUT)))
        except ValueError:
            pass
    picks = read_picks()

    try:
        tok = request(TOKEN_URL, data={"client_id": cid, "client_secret": secret,
                                       "grant_type": "refresh_token", "refresh_token": refresh})
    except urllib.error.HTTPError as e:
        log(f"Strava refused the sign-in ({e.code}). Check the three STRAVA_ secrets. Nothing changed.")
        return 0
    token = tok["access_token"]
    if tok.get("refresh_token") and tok["refresh_token"] != refresh:
        log("Note: Strava issued a new refresh token. Update the STRAVA_REFRESH_TOKEN secret if runs start failing.")

    now = dt.datetime.now(dt.timezone.utc)
    after = 0 if full else int((now - dt.timedelta(days=LOOKBACK_DAYS)).timestamp())
    summaries, page = [], 1
    try:
        while True:
            batch = request(f"{API}/athlete/activities?after={after}&per_page=100&page={page}", token)
            summaries += batch
            if len(batch) < 100:
                break
            page += 1
    except urllib.error.HTTPError as e:
        log(f"Could not list activities ({e.code}). Nothing changed.")
        return 0

    found = {}
    desc_after = now - dt.timedelta(days=DESC_DAYS)
    for a in summaries:
        aid = str(a["id"])
        if aid in picks:
            continue
        if a.get("private") or a.get("visibility") in ("only_me", "followers_only"):
            continue
        k = kind_for(a)
        detail = None
        if not k and dt.datetime.fromisoformat(a["start_date"].replace("Z", "+00:00")) >= desc_after:
            detail = request(f"{API}/activities/{a['id']}", token)
            k = kind_for(a, detail)
        if k:
            found[aid] = (k, detail)

    activities = dict(old.get("activities") or {})
    # older auto picks outside this run's window stay; ones inside it are redone
    window_start = dt.datetime.fromtimestamp(after, dt.timezone.utc).date().isoformat()
    auto = [x for x in old.get("auto") or [] if x["strava_id"] not in picks and (full is False and x["date"] < window_start)]
    for aid, (k, detail) in found.items():
        if aid not in activities or detail is not None:
            detail = detail or request(f"{API}/activities/{aid}", token)
            activities[aid] = keep(detail, token)
        auto.append({"strava_id": aid, "date": activities[aid]["date"], "kind": k})
        log(f"  picked {aid} {activities[aid]['name']!r} as {k}")
    for aid, hidden in picks.items():
        if hidden:
            activities.pop(aid, None)
            continue
        if aid not in activities:
            try:
                activities[aid] = keep(request(f"{API}/activities/{aid}", token), token)
                log(f"  added listed {aid} {activities[aid]['name']!r}")
            except urllib.error.HTTPError as e:
                log(f"  listed activity {aid}: {e.code} (is it yours and not private?)")
    used = {x["strava_id"] for x in auto} | {k for k, h in picks.items() if not h}
    activities = {k: v for k, v in activities.items() if k in used}
    auto.sort(key=lambda x: x["date"], reverse=True)

    new = {"updated": old.get("updated"), "activities": activities, "auto": auto}
    if new["activities"] != old.get("activities") or new["auto"] != old.get("auto"):
        new["updated"] = now.strftime("%Y-%m-%d")
        json.dump(new, open(OUT, "w"), indent=1, sort_keys=True)
        open(OUT, "a").write("\n")
        log(f"Saved {len(activities)} activities ({len(auto)} picked up from Strava).")
    else:
        log("No changes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
