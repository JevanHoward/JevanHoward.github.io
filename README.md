# Jevan Howard — personal site (GitHub Pages + Jekyll)

A portfolio + blog. GitHub builds it for you automatically — **no software to install.**
You only edit text files; GitHub turns them into a website.

## What each file does

| File / folder | What it is |
|---|---|
| `_config.yml` | Site settings: your name, tagline, nav, social links. **Start here.** |
| `index.html` | The home page: the map, then your featured project, latest build, latest press appearance, latest writing and latest photos, strung along a dotted route that a drifting leaf follows as you scroll. Each fills itself in from its tab's files. |
| `projects.html` | Your projects page (map theme). The projects themselves are in `_data/projects.yml`. |
| `_data/projects.yml` | Your projects, for the Projects tab and the home page's Featured project. You edit this one. |
| `builds.html` | Lists every hardware build in `_builds/` (cyberpunk theme). |
| `_builds/` | Your build posts. One Markdown file per build. |
| `photos.html`, `photos/` | The photo gallery and its three albums: Astronomy, Nature and Fauna. |
| `blog.html` | Lists every post in `_posts/`, newest first, grouped by year. |
| `reading.html` | The Reading tab: books you're reading now and books you've finished, with their covers. |
| `press.html` | The Press tab: newspapers, magazines, articles, interviews and posts where you've appeared, set as a newspaper front page. |
| `fitness.html` | The Fitness tab ("The Crucible"): your races, bouts and chosen training feats. |
| `_data/fitness.yml` | The entries you add to the Fitness tab by hand, and Strava activities you choose to show or hide. You edit this one. |
| `_data/strava.json`, `assets/img/fitness/` | What the Strava job brought in (only the activities you chose) and their photos. Filled in automatically, no need to edit. |
| `.github/workflows/strava.yml` | The daily job that brings in your chosen Strava activities. Needs the setup below. |
| `about.html` | Your bio. Edit the text + CV link. |
| `_posts/` | Your blog posts. One Markdown file per post. |
| `_layouts/` | The shared page frame (header/footer). Rarely needs editing. |
| `assets/css/style.css` | Colors and styling. The color variables are at the top. |
| `assets/js/site.js` | The site's one script, with no libraries: the phone menu, the home page's route and leaf, the data layers that lift apart, and the footer's "Pause motion" switch. With "reduce motion" on, nothing moves; with JavaScript off, everything still shows. |
| `_includes/` | The drawings: the home map's contours, trees, brain (circuits and branches) and compass, the Projects circuit board, the album and Builds banners, the About trees with the sword, the leaf on the home page's route (`leaf.svg`), and the project data layers (`layer-sheet.html`). |
| `_includes/sigil.svg`, `favicon.ico`, `assets/img/icons/` | Your logo, the warrior poet sigil: the small drawing beside your name, the browser tab icon, and the pictures phones use on the home screen. |
| `_data/reading.yml` | Your books, for the Reading tab. You edit this one. |
| `_data/press.yml` | Your public appearances for the Press tab, one block each. You edit this one; the notes at the top say what each entry needs. |
| `assets/img/press/` | Optional pictures for Press entries. |
| `_data/book_covers.json`, `assets/img/books/` | The covers found for your books. Filled in automatically, no need to edit. |
| `_data/pixelfed.json` | Your Pixelfed photos for the gallery and the home page. Updated automatically, no need to edit. |
| `_data/photo_albums.yml` | Optional: put a photo in an album by hand, without a hashtag. |
| `.github/workflows/pixelfed.yml` | The scheduled job that refreshes those photos. |
| `.github/workflows/books.yml` | Finds book covers whenever you change `_data/reading.yml`. |
| `scripts/` | The small Python scripts that drew the art (`art.py` for the album and Builds banners and the Projects map, `emblem.py` for the About sword, `sword_mark.py` for the same sword on the Fitness tab, `layers.py` for the project data layers, `sigil.py` for the logo beside your name and in the browser tab), read your chosen Strava activities (`strava.py`), read the Pixelfed feed, and find book covers (`books.rb`). Not part of the site. |
| `CNAME` | Your custom domain. **Delete this file if you are NOT using jevanhoward.com.** |
| `Gemfile` | Only for previewing locally. Ignore unless you install Ruby. |

---

## Fitness tab and Strava

Nothing from Strava shows unless you choose it. Two ways to put something on the tab:

1. **On Strava:** mark a run or ride as a **Race**, or put a tag in its title or description:
   `#race`, `#fight`, `#pb`, `#longrun` or `#feat`. The tag decides which kind it is and is hidden on the site.
   Activities set to "Only you" or "Followers" are never picked up this way.
2. **In `_data/fitness.yml`:** add an entry. With a `strava_id` (the number at the end of the activity's Strava link) the
   numbers and photos come from Strava; without one, type the details yourself. `hidden: true` keeps a Race or tagged
   activity off the site.

No maps, route lines, start points or segments are ever saved, and the hidden camera data (which can hold GPS) is removed
from photos.

**Connecting Strava (once).** This uses Strava's own free API, not a paid subscription.
1. On Strava, open **Settings > My API Application** (strava.com/settings/api) and create an app. Use `jevanhoward.com` as the
   website and `localhost` as the Authorization Callback Domain. Note the **Client ID** and **Client Secret**.
2. In your browser, open this address with your Client ID in place of `ID`:
   `https://www.strava.com/oauth/authorize?client_id=ID&response_type=code&redirect_uri=http://localhost&approval_prompt=force&scope=activity:read`
3. Press **Authorize**. The next page won't load; that's expected. Copy the `code=` value from its address bar.
4. In a terminal, swap the code for a refresh token (put in your own three values):
   ```bash
   curl -X POST https://www.strava.com/oauth/token -d client_id=ID -d client_secret=SECRET -d code=CODE -d grant_type=authorization_code
   ```
   Copy the `refresh_token` from the answer.
5. In this repository on GitHub: **Settings > Secrets and variables > Actions > New repository secret**. Add
   `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET` and `STRAVA_REFRESH_TOKEN`. Keep these to yourself; they never go in a file.
6. Open **Actions > Refresh Strava picks > Run workflow**, tick **full** once, and run it. After that it runs by itself every
   morning and whenever you change `_data/fitness.yml`.

---

## Step 1 — Create the GitHub repository

1. Make a free account at <https://github.com> if you don't have one.
2. Click **New repository**.
3. Name it **exactly** `YOURUSERNAME.github.io` (e.g. `jevanhoward.github.io`).
   - This special name makes it a personal site served at `https://YOURUSERNAME.github.io`.
4. Set it to **Public**, then **Create repository**.

## Step 2 — Upload these files

**Easiest (no Git needed):**
1. On the new repo page, click **uploading an existing file**.
2. Drag in **everything inside this `jevanhoward-site` folder** (the files, not the folder itself — so `_config.yml`, `index.html`, the `_layouts`, `_posts`, `assets` folders, etc.).
3. Click **Commit changes**.

**Or with Git (good coding practice):**
```bash
cd "jevanhoward-site"
git init
git add .
git commit -m "Initial site"
git branch -M main
git remote add origin https://github.com/YOURUSERNAME/YOURUSERNAME.github.io.git
git push -u origin main
```

## Step 3 — Turn on GitHub Pages

1. In the repo: **Settings → Pages**.
2. Under **Build and deployment → Source**, choose **Deploy from a branch**.
3. Branch: **main**, folder: **/ (root)**. Save.
4. Wait ~1–2 minutes, then visit **https://YOURUSERNAME.github.io**. Done.

## Step 4 — (Optional) Connect jevanhoward.com

Only after you've bought the domain.

1. **Settings → Pages → Custom domain** → enter `jevanhoward.com` → Save.
   (This is what the `CNAME` file already sets — keep it.)
2. At your domain registrar's DNS settings, add the following (these point your domain at GitHub):
   - Four **A records** for the apex (`@`) pointing to GitHub's IPs:
     - `185.199.108.153`
     - `185.199.109.153`
     - `185.199.110.153`
     - `185.199.111.153`
   - One **CNAME record**: host `www` → value `YOURUSERNAME.github.io`
3. Back in Settings → Pages, tick **Enforce HTTPS** once it becomes available (can take an hour or so).
   *(Always confirm the current IPs in GitHub's docs: <https://docs.github.com/pages> → "Managing a custom domain.")*

---

## How to add a blog post

1. In the `_posts` folder, add a file named `YEAR-MONTH-DAY-title.md`, e.g. `2026-08-01-flood-mapping-barbados.md`.
2. Start it with this block, then write in Markdown below:
   ```
   ---
   layout: post
   title: "Your post title"
   date: 2026-08-01
   ---

   Your writing here. **Bold**, [links](https://example.com), images, etc.
   ```
3. Commit. The new post appears at the top of the Blog page, which lists posts newest first by the
   date in the file name.

## How to add a build

1. Open the `_builds/` folder and copy `2026-01-01-build-template.md`.
2. Name the copy `YEAR-MONTH-DAY-short-title.md`, for example `2027-01-05-gpu-repaste.md`.
3. Fill in the lines at the top: `title`, `date`, `kind` (Build, Repair or Mod), `status`, a one-line
   `summary`, and if you like a `cover` photo and a `parts` list. Then delete the line `published: false`.
4. Write the post under the second `---`, like a blog post.
5. Put photos in `assets/img/builds/` and point `cover:` at them, for example `/assets/img/builds/gpu.jpg`.
6. Commit. The Builds page updates itself.

## How to add a project

Open `_data/projects.yml` and copy one block (from `- title:` down to its last line), then edit the
title, start date, status, the short summary (home page), the longer description (Projects tab), the
two links (live map + code, left blank to hide them) and the data and tools lists. The notes at the
top of the file say what each line does.

The home page's Featured project is the latest thing you're working on: the newest project whose
status is `In progress`. Mark a project `Done` when you finish it, or give one `featured: true` to
pick it by hand.

## The home page

Under the map, the home page shows the newest of each tab, in this order: Featured project, Latest
build, Latest press appearance, Latest writing and Latest photos. There's nothing to edit on the home
page itself: add a project, build, press entry, post or photo and the home page follows.

## Change the look

In `assets/css/style.css`, edit the color variables at the top (`--paper`, `--paper-2`, `--ink`,
`--contour`, `--sea`, `--seal`, `--rule`). `--accent` sets the link and button color.

The contour lines on the home page live in `_includes/topo.svg`, the two trees behind your name in
`_includes/trees.svg`, the brain with its circuits and leafy branches in `_includes/brain.svg`, with a smaller copy for phones in `_includes/brain-small.svg` (both made by `scripts/brain.py`) and the compass rose in
`_includes/compass.svg`. Each inner page has its own banner: a circuit board for Projects
(`_includes/circuits.svg`) and the two trees
with a sword for About (`_includes/about-emblem.svg`, made by `scripts/emblem.py`). The album banners
(`stars.svg`, `fern.svg`, `tracks.svg`), the Builds skyline (`skyline.svg`) and the Projects map
(`assets/img/projects-map.svg`) are made by `scripts/art.py`. All are decorative, so you can leave them alone. The two places on the
home page map (Jamaica and Barbados) and their coordinates are in `index.html`.

## Reading

The Reading tab shows the books you're reading now, with big covers, and a shelf of the books
you've finished, in the order they appear in the file. Keep the newest at the top. The home page doesn't show the reading list.

Edit `_data/reading.yml`. Only a title, an author and a status are needed:

```yaml
- title: The Book Title
  author: Author Name
  status: Reading          # or Read once you finish
  finished: 2026-12-01     # optional, the day you finished
  isbn: "9780000000000"    # optional, picks the exact edition's cover
  note: One line about it  # optional
```

When you commit the change, a GitHub Action (*Find book covers*) looks up each new book's cover, first on
[Open Library](https://openlibrary.org) and then on Google Books, saves it in `assets/img/books/` and
rebuilds the site. It takes a few minutes. If no cover turns up, a plain cloth-style cover with the title
shows instead; adding the ISBN usually fixes that. To use your own picture, set `cover:` to its link.

## Photos (from Pixelfed)

The Photos tab is the gallery of your **public** Pixelfed posts (`pixelfed.social/JustcallmeJev`), and the
home page shows the six newest. Nothing to do when you post: a GitHub Action checks your Pixelfed feed
every hour, saves any new photos to `_data/pixelfed.json`, and the site rebuilds on its own. Older photos
stay in the gallery after they drop out of the feed. Each photo's caption is the caption you
wrote on Pixelfed, so if you edit a caption there, the site picks it up on the next check. Until
there are public posts, the section shows three empty frames.

- **Albums:** add one of your album hashtags to the Pixelfed caption: `#AdAstra` for Astronomy, `#Nature`
  for Nature, `#Fauna` for Fauna. Capitals don't matter. The photo moves into its album on the next
  hourly check. A photo with none of these shows under All photos only. The tags are set at the top of
  `scripts/pixelfed.py`. To place a photo without a hashtag, add its number (the last part of its
  Pixelfed link) to `_data/photo_albums.yml`.
- **Refresh now:** Actions tab → *Refresh Pixelfed photos* → *Run workflow*.
- **Change account:** edit `pixelfed:` in `_config.yml` and `PIXELFED_USER` in `.github/workflows/pixelfed.yml`.
- **Posts must be public.** Only public posts appear in the Pixelfed feed.
- GitHub pauses scheduled jobs in a repository that has had no activity for 60 days. If the photos
  stop updating, open the Actions tab and re-enable the workflow.
  
  Maintained by Jevan Howard, GIS professional 
