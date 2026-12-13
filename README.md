# Jevan Howard — personal site (GitHub Pages + Jekyll)

A portfolio + blog. GitHub builds it for you automatically — **no software to install.**
You only edit text files; GitHub turns them into a website.

## What each file does

| File / folder | What it is |
|---|---|
| `_config.yml` | Site settings: your name, tagline, nav, social links. **Start here.** |
| `index.html` | The home page (hero + featured projects + latest posts). |
| `projects.html` | Your projects page. Add a card per project. |
| `blog.html` | Auto-lists every post in `_posts/`. |
| `about.html` | Your bio. Edit the text + CV link. |
| `_posts/` | Your blog posts. One Markdown file per post. |
| `_layouts/` | The shared page frame (header/footer). Rarely needs editing. |
| `assets/css/style.css` | Colors and styling. The color variables are at the top. |
| `_includes/` | The drawings: the home map's contours, trees, brain (circuits and branches) and compass, the Projects circuit board, the Blog contours and the About sword. |
| `_data/reading.yml` | The books in "What I'm reading" on the home page. You edit this one. |
| `_data/pixelfed.json` | Your newest Pixelfed photos for the Photo reel. Updated automatically, no need to edit. |
| `.github/workflows/pixelfed.yml` | The scheduled job that refreshes those photos. |
| `scripts/` | The small Python scripts that drew the map art and read the Pixelfed feed. Not part of the site. |
| `CNAME` | Your custom domain. **Delete this file if you are NOT using jevanhoward.com.** |
| `Gemfile` | Only for previewing locally. Ignore unless you install Ruby. |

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
3. Commit. The blog page updates itself.

## How to add a project

Open `projects.html` and copy one `<article class="project"> ... </article>` block, then edit the
title, description, the two links (live map + code), and the `<dd>` lines that list the data and tools.

## Change the look

In `assets/css/style.css`, edit the color variables at the top (`--paper`, `--paper-2`, `--ink`,
`--contour`, `--sea`, `--seal`, `--rule`). `--accent` sets the link and button color.

The contour lines on the home page live in `_includes/topo.svg`, the two trees behind your name in
`_includes/trees.svg`, the brain with its circuits and leafy branches in `_includes/brain.svg`, with a smaller copy for phones in `_includes/brain-small.svg` (both made by `scripts/brain.py`) and the compass rose in
`_includes/compass.svg`. Each inner page has its own banner: a circuit board for Projects
(`_includes/circuits.svg`), contours at dusk for Blog (`_includes/topo-blog.svg`) and the two trees
with a sword for About (`_includes/sword.svg`). All are decorative, so you can leave them alone. The two places on the
home page map (Jamaica and Barbados) and their coordinates are in `index.html`.

## What I'm reading

Add books to `_data/reading.yml`: a title, an author and the ISBN. The cover is fetched from
[Open Library](https://openlibrary.org) using the ISBN, so you don't need an image. If Open Library has
no cover, a plain cloth-style cover with the title shows instead. The section is hidden while the list
is empty. Example:

```yaml
- title: The Book Title
  author: Author Name
  isbn: "9780000000000"
  status: Reading
```

## Photos (from Pixelfed)

The home page shows your six newest **public** posts from Pixelfed (`pixelfed.social/JustcallmeJev`).
Nothing to do when you post: a GitHub Action checks your Pixelfed feed every three hours, saves any
new photos to `_data/pixelfed.json`, and the site rebuilds on its own. Each photo's caption is the caption you
wrote on Pixelfed, so if you edit a caption there, the site picks it up on the next check. Until
there are public posts, the section shows three empty frames.

- **Refresh now:** Actions tab → *Refresh Pixelfed photos* → *Run workflow*.
- **Change account:** edit `pixelfed:` in `_config.yml` and `PIXELFED_USER` in `.github/workflows/pixelfed.yml`.
- **Posts must be public.** Only public posts appear in the Pixelfed feed.
- GitHub pauses scheduled jobs in a repository that has had no activity for 60 days. If the photos
  stop updating, open the Actions tab and re-enable the workflow.
