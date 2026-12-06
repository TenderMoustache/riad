#!/usr/bin/env python3
"""Build the riad.

Two kinds of pages:
  - detail pages (src/<slug>.html): plain English, reachable from the top menu;
  - room views (src/rooms/<slug>.html): a drawing of one room of the riad whose
    furniture links to the detail pages. The home page plan links to these.

Letters (the blog) live in src/letters/ and start with three comment lines:

    <!-- title: The 7:30 to Austin -->
    <!-- date: 2024-01-09 -->
    <!-- lang: en -->

Run `python3 build.py` from this folder. No dependencies.
"""
import csv
import html
import json
import subprocess
import re
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

import scenes
import trees

ROOT = Path(__file__).parent
SRC = ROOT / "src"
SITE_URL = "https://mohamedberrada.com"
AUTHOR = "Mohamed Berrada"
AUTHOR_AR = "محمد برادة"
LICENCE = "https://creativecommons.org/licenses/by-nc/4.0/"
# Commercial AI training crawlers, kept out by robots.txt. Left out on purpose: search engines, assistants fetching a page
# because a person asked (ChatGPT-User, Claude-User), and non-profit research crawlers (AI2Bot).
AI_CRAWLERS = ["GPTBot", "ClaudeBot", "anthropic-ai", "CCBot", "Google-Extended", "Applebot-Extended", "Bytespider",
               "Meta-ExternalAgent", "Amazonbot", "cohere-training-data-crawler", "Diffbot", "Omgilibot", "PanguBot"]
# under every poem and photo, so the name travels with the work when it is copied
BYLINE = (f'<p class="byline small muted">{AUTHOR} · <a rel="license" href="{LICENCE}">CC BY-NC 4.0</a>: '
          f'share and adapt it, not for profit, with my name on it.</p>')

# Room views: slug, Arabic name, English name, what it holds. Rooms are shown by name only (Arabic + English);
# what they hold is left for visitors to find, and used only in the page description.
ROOMS = {
    "skifa":       ("السقيفة",    "the entrance",           "about · CV"),
    "mrah":        ("المراح",     "the courtyard",          "CV"),
    "wast-ed-dar": ("وسط الدار",  "the heart of the house", "publications · letters"),
    "matbakh":     ("المطبخ",     "the kitchen",            "projects · data & code"),
    "bit-jlas":    ("بيت الجلاس", "the sitting room",       "talks · teaching · media"),
    "stah":        ("السطح",      "the roof",               "poetry · photographs"),
}
# rooms that hold a single thing open it directly, without a room view
ROOM_VIEWS = ["skifa", "wast-ed-dar", "matbakh", "bit-jlas", "stah"]

# Detail pages: slug, menu label (None = not in the top menu, found by wandering the rooms),
# page title, description, room it sits in. Menu order follows this list.
PAGES = [
    ("about",        "About",        "About",        "Who I am and how to reach me.", "skifa"),
    ("cv",           "CV",           "CV",           "Curriculum vitae.", "mrah"),
    ("publications", "Publications", "Publications", "Papers, books and working papers.", "wast-ed-dar"),
    ("projects",     "Projects",     "Projects",     "Current work, data and code, and ideas on ice.", "matbakh"),
    ("talks",        "Talks",        "Talks & media", "Talks and media.", "bit-jlas"),
    ("teaching",     "Teaching",     "Teaching",     "Teaching and coaching.", "bit-jlas"),
    ("letters",      None,           "Letters",      "Letters, roughly monthly.", "wast-ed-dar"),
]

FONTS = ("https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Fraunces:opsz,wght@9..144,400;9..144,500"
         "&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&display=swap")


def page(title, description, active, body, depth=0, lang="en"):
    body = re.sub(r"<!--.*?-->\n?", "", body, flags=re.S)  # notes in src/ never ship
    up = "../" * depth
    nav = "\n".join(
        f'      <a href="{up}{slug}.html"' + (' aria-current="page"' if slug == active else "") + f">{label}</a>"
        for slug, label, _, _, _ in PAGES if label
    )
    season = trees.SEASONS[(datetime.now().month % 12) // 3]  # Dec-Feb winter, ...; site.js refreshes it client-side
    full_title = f"{AUTHOR} · {AUTHOR_AR}" if active == "index" else f"{title} · {AUTHOR}"
    return f"""<!doctype html>
<html lang="{lang}" data-season="{season}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="tdm-reservation" content="1">
<meta name="tdm-policy" content="{SITE_URL}/about.html#ai">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{up}assets/style.css">
<link rel="alternate" type="application/rss+xml" title="Mohamed Berrada · Letters" href="{up}feed.xml">
<script src="{up}assets/site.js"></script>
</head>
<body>
<header class="site-head">
  <div class="wrap-wide">
    <a class="site-name" href="{up}index.html">{AUTHOR} <span lang="ar">{AUTHOR_AR}</span></a>
    <nav class="top-nav" aria-label="Main">
{nav}
    </nav>
  </div>
</header>
{body}
<footer class="site-foot">
  <div class="wrap-wide">
    <span>Mohamed Berrada · Casablanca &amp; Doha · <a data-mail="contact|mohamedberrada.com" href="{up}about.html#contact">email</a> · <a href="{up}feed.xml">RSS</a></span>
    <span>Writing and photographs <a rel="license" href="{LICENCE}">CC BY-NC 4.0</a> unless noted. No trackers, no algorithms. <button class="theme-toggle" type="button">light / dark</button></span>
  </div>
</footer>
</body>
</html>
"""


def crumb(room, up):
    """Where you are in the house: الدار › room."""
    name, en, _ = ROOMS[room]
    href = f"{up}rooms/{room}.html" if room in ROOM_VIEWS else f"{up}index.html"
    return (f'<p class="crumb"><a href="{up}index.html"><bdi lang="ar">الدار</bdi> <span class="en">the house</span></a> › '
            f'<a href="{href}"><bdi lang="ar">{name}</bdi> <span class="en">{en}</span></a></p>')


def read_post(path):
    text = path.read_text(encoding="utf-8")
    meta = dict(re.findall(r"<!--\s*(\w+):\s*(.*?)\s*-->", text[:500]))
    body = re.sub(r"^(\s*<!--.*?-->\s*)+", "", text, count=1, flags=re.S)
    return {
        "slug": path.stem,
        "title": meta.get("title", path.stem),
        "date": meta.get("date", "1970-01-01"),
        "lang": meta.get("lang", "en"),
        "body": body,
        "undated": meta.get("undated") == "yes",  # poems with no known year show none
    }


def anchor(slug):
    """2021-01-25-savage-pride -> savage-pride"""
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", slug)


def read_photos():
    """src/photos.csv: file,title,caption,place,year; images live in assets/photos/.
    title is the short name on the clothesline (falls back to the caption).
    Thumbnails for the roof are made with macOS `sips` when missing."""
    path = SRC / "photos.csv"
    if not path.exists():
        return []
    photos = []
    thumbs = ROOT / "assets" / "photos" / "thumbs"
    thumbs.mkdir(parents=True, exist_ok=True)
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if not row.get("file"):
                continue
            thumb = thumbs / row["file"]
            if not thumb.exists():
                subprocess.run(["sips", "-Z", "240", str(ROOT / "assets" / "photos" / row["file"]), "--out", str(thumb)],
                               check=True, capture_output=True)
            photos.append({**row, "slug": re.sub(r"[^a-z0-9]+", "-", Path(row["file"]).stem.lower()).strip("-")})
    return photos


def nice_date(iso):
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%-d %B %Y")


LAB_CHROME = """.lab-top, .lab-foot { max-width: 1320px; margin: 0 auto; color: var(--ink-2, var(--muted)); font-family: "Newsreader", Georgia, serif; }
.lab-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 6px 16px;
  border-bottom: 1px solid var(--rule); padding-bottom: 10px; margin-bottom: 18px; font-size: 15px; }
.lab-top a { color: inherit; text-decoration: none; }
.lab-top a:hover { text-decoration: underline; }
.lab-top .ar { font-family: "Amiri", serif; font-size: 1.1em; }
.lab-top .en { font-style: italic; }
.lab-top .who { font-family: "Fraunces", Georgia, serif; color: var(--ink); }
.lab-foot { border-top: 1px solid var(--rule); padding-top: 12px; margin-top: 8px; font-size: 14px; display: grid; gap: 6px; }
.lab-foot p { margin: 0; }
.lab-foot button { font: inherit; font-size: 13px; color: inherit; background: none; border: 1px solid var(--rule); border-radius: 4px; padding: 2px 8px; cursor: pointer; }"""


def build_labs():
    """src/labs/*.html are whole interactive pages; the build adds the house's frame around them."""
    out = ROOT / "labs"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.html"):
        old.unlink()
    labs = sorted((SRC / "labs").glob("*.html"))
    for path in labs:
        text = re.sub(r"<!--.*?-->\n?", "", path.read_text(encoding="utf-8"), flags=re.S)
        text = (text
            .replace("{{LABHEAD}}", f'<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                                     f'<link rel="stylesheet" href="{FONTS}">\n<script src="../assets/site.js"></script>')
            .replace("{{LABCHROME}}", LAB_CHROME)
            .replace("{{LABTOP}}", '<header class="lab-top"><nav aria-label="Where you are"><a href="../index.html"><span class="ar" lang="ar">الدار</span> '
                                    '<span class="en">the house</span></a> › <a href="../rooms/matbakh.html"><span class="ar" lang="ar">المطبخ</span> '
                                    '<span class="en">the kitchen</span></a> › <a href="../projects.html#labs">labs</a></nav>'
                                    f'<a class="who" href="../index.html">{AUTHOR} <span class="ar" lang="ar">{AUTHOR_AR}</span></a></header>')
            .replace("{{LABFOOT}}", f'<footer class="lab-foot"><p>{AUTHOR} · <a rel="license" href="{LICENCE}">CC BY-NC 4.0</a>: '
                                    'share and adapt it, not for profit, with my name on it.</p>'
                                    '<p>Built with the help of Claude (Anthropic). Questions, or found a bug? '
                                    '<a data-mail="contact|mohamedberrada.com" href="../about.html#contact">Write to me</a>.</p>'
                                    '<p><a href="../projects.html#labs">← back to the labs</a> · <button class="theme-toggle" type="button">light / dark</button></p></footer>'))
        assert "{{" not in text, path
        (out / path.name).write_text(text, encoding="utf-8")
    return labs


def build():
    for d in ("letters", "rooms", "poems"):
        (ROOT / d).mkdir(exist_ok=True)
    posts = sorted((read_post(p) for p in (SRC / "letters").glob("*.html")),
                   key=lambda p: p["date"], reverse=True)

    for p in posts:
        body = f"""<main class="wrap" lang="{p['lang']}">
  {crumb('wast-ed-dar', '../')}
  <h1>{html.escape(p['title'])}</h1>
  <p class="post-date">{nice_date(p['date'])} · <a href="../letters.html">all letters</a></p>
{p['body']}
</main>"""
        (ROOT / "letters" / f"{p['slug']}.html").write_text(
            page(p["title"], f"{p['title']}: a letter.", "letters", body, depth=1, lang=p["lang"]),
            encoding="utf-8")

    listing = "\n".join(
        f'    <li><a class="work-title" href="letters/{p["slug"]}.html">{html.escape(p["title"])}</a>'
        f'<div class="work-meta">{nice_date(p["date"])}</div></li>'
        for p in posts) or '    <li class="muted">The tea is brewing. First letter soon.</li>'

    # Poems live one to a page and are reached only from the roof's clotheslines: no listing, no contents.
    poems = [read_post(p) for p in sorted((SRC / "poems").glob("*.html"))]
    for old in (ROOT / "poems").glob("*.html"):
        old.unlink()
    for p in poems:
        year = "" if p["undated"] else f'  <p class="post-date">{p["date"][:4]}</p>\n'
        body = f"""<main class="wrap">
  {crumb('stah', '../')}
  <article lang="{p['lang']}">
  <h1>{html.escape(p['title'])}</h1>
{year}{p['body']}
  {BYLINE}
  </article>
  <p class="another"><a href="../rooms/stah.html">back up to the roof →</a></p>
</main>"""
        (ROOT / "poems" / f"{anchor(p['slug'])}.html").write_text(
            page(p["title"], f"{p['title']}: a poem.", None, body, depth=1, lang=p["lang"]), encoding="utf-8")
    # Photographs, likewise: one to a page, reached only from the roof.
    photos = read_photos()
    (ROOT / "photos").mkdir(exist_ok=True)
    for old in (ROOT / "photos").glob("*.html"):
        old.unlink()
    for ph in photos:
        name = ph.get("title") or ph["caption"]
        where = ", ".join(x for x in (ph.get("place"), ph.get("year")) if x)
        body = f"""<main class="wrap">
  {crumb('stah', '../')}
  <figure class="photo">
    <img src="../assets/photos/{ph['file']}" alt="{html.escape(ph['caption'])}">
    <figcaption><h1>{html.escape(name)}</h1>
      {('<p>' + html.escape(ph['caption']) + '</p>') if ph.get('title') and ph['caption'] else ''}
      {('<p class="small muted">' + html.escape(where) + '</p>') if where else ''}</figcaption>
  </figure>
  {BYLINE}
  <p class="small muted">If you are in this photograph and would like it taken down,
    <a data-mail="contact|mohamedberrada.com" href="../about.html#contact">write to me</a> and I will.</p>
  <p class="another"><a href="../rooms/stah.html">back up to the roof →</a></p>
</main>"""
        (ROOT / "photos" / f"{ph['slug']}.html").write_text(
            page(name, f"{name}: a photograph.", None, body, depth=1), encoding="utf-8")
    roof = ([{"type": "poem", "title": p["title"], "href": f"../poems/{anchor(p['slug'])}.html"} for p in poems]
            + [{"type": "photo", "title": ph.get("title") or ph["caption"], "href": f"../photos/{ph['slug']}.html",
                "src": f"../assets/photos/thumbs/{ph['file']}"} for ph in photos])

    # home
    body = trees.expand((SRC / "index.html").read_text(encoding="utf-8"))
    (ROOT / "index.html").write_text(
        page(AUTHOR, "Economist, writer, former gym owner. A house with rooms.", "index", body), encoding="utf-8")

    # detail pages
    for slug, _, title, desc, room in PAGES:
        body = (SRC / f"{slug}.html").read_text(encoding="utf-8")
        body = body.replace("{{LETTERS}}", listing)
        body = body.replace("{{HEAD}}", f"{crumb(room, '')}\n  <h1>{html.escape(title)}</h1>")
        (ROOT / f"{slug}.html").write_text(page(title, desc, slug, body), encoding="utf-8")

    # room views
    for room in ROOM_VIEWS:
        name, en, holds = ROOMS[room]
        body = scenes.expand((SRC / "rooms" / f"{room}.html").read_text(encoding="utf-8"), f"{name}, {en}")
        body = body.replace("{{ROOF_DATA}}", json.dumps(roof, ensure_ascii=False).replace("</", "<\\/"))
        body = body.replace("{{HEAD}}", f'<p class="crumb"><a href="../index.html">← back to <bdi lang="ar">الدار</bdi> <span class="en">the house</span></a></p>\n'
                                        f'  <h1 class="room-name" lang="ar">{name}</h1>\n'
                                        f'  <p class="room-holds">{en}</p>')
        (ROOT / "rooms" / f"{room}.html").write_text(page(en.capitalize(), f"{en.capitalize()}, a room in the riad: {holds}.", None, body, depth=1),
                                                     encoding="utf-8")

    # AI: rights reserved for text and data mining (EU DSM Art. 4, TDMRep), policy in words on about.html#ai
    (ROOT / ".well-known").mkdir(exist_ok=True)
    (ROOT / ".well-known" / "tdmrep.json").write_text(json.dumps(
        [{"location": "/*", "tdm-reservation": 1, "tdm-policy": f"{SITE_URL}/about.html#ai"}], indent=2) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "# Commercial AI training is not permitted here: see about.html#ai\n"
        + "".join(f"User-agent: {bot}\n" for bot in AI_CRAWLERS) + "Disallow: /\n\n"
        + "User-agent: *\nAllow: /\n", encoding="utf-8")

    items = "\n".join(f"""  <item>
    <title>{html.escape(p['title'])}</title>
    <link>{SITE_URL}/letters/{p['slug']}.html</link>
    <guid>{SITE_URL}/letters/{p['slug']}.html</guid>
    <pubDate>{format_datetime(datetime.strptime(p['date'], '%Y-%m-%d').replace(tzinfo=timezone.utc))}</pubDate>
    <description>{html.escape(p['body'])}</description>
  </item>""" for p in posts)
    (ROOT / "feed.xml").write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0">
<channel>
  <title>Mohamed Berrada · Letters</title>
  <link>{SITE_URL}/letters.html</link>
  <description>Letters, roughly monthly. No algorithm in between.</description>
{items}
</channel>
</rss>
""", encoding="utf-8")
    labs = build_labs()
    print(f"built home, {len(labs)} labs, {len(PAGES)} pages, {len(ROOM_VIEWS)} rooms, {len(posts)} letters, {len(poems)} poems, {len(photos)} photos")


if __name__ == "__main__":
    build()
