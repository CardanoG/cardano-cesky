"""Render Grok's daily briefings into static HTML.

Grok uploads HTML fragments to briefing/. This script turns them into
content that is visible without JavaScript:

- today's briefings and the full archive go straight into index.html
  (Czech, the main edition) and en/index.html (English),
- every issue gets its own page: /zpravy/YYYY-MM-DD/ and /en/news/YYYY-MM-DD/,
- sitemap.xml lists the homepages and daily issues,
- issues older than a year are deleted (Grok's files and the day pages).

Grok's HTML is untrusted, so it is rebuilt from a short list of tags with
no attributes except https links, the same rules as site.js uses.

Run from the repository root: python tools/render_news.py
"""
import html
import json
import os
import re
import shutil
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://45b.cz"
KEEP_DAYS = 365  # issues older than a year are deleted

KEEP = {"h1", "h2", "h3", "h4", "p", "ul", "ol", "li", "strong", "b", "em", "i", "br", "a", "blockquote"}
DROP = {"script", "style", "iframe", "object", "embed", "noscript", "template", "svg", "math", "form",
        "input", "button", "img", "video", "audio", "link", "meta", "head", "title", "textarea", "select"}
VOID = {"br", "img", "input", "link", "meta", "hr", "wbr", "source", "area", "base", "col", "embed", "param", "track"}

LANGS = {
    "en": {
        "page": "en/index.html",
        "home": "/en/",
        "day_url": "/en/news/{d}/",
        "news_hash": "#news",
        "feeds": {"x": "briefing/en/", "a": "briefing/en/altcoins/", "k": "briefing/en/crypto/", "m": "briefing/en/macro/",
                  "r": "briefing/en/regulation/"},
        "tab": {"x": "Cardano + Midnight", "a": "Altcoins", "k": "Crypto", "m": "Macro", "r": "Regulation"},
        "fallback": {"x": "Today’s briefing", "a": "Today’s altcoin briefing", "k": "Today’s crypto briefing", "m": "Today’s crypto macro briefing",
                     "r": "Today’s regulation briefing"},
        "published": "Published",
        "permalink": "permanent link",
        "no_archive": "No older issues are available in the archive yet.",
        "unavailable": "Today’s briefing is not available yet.",
        "weekdays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "months": ["January", "February", "March", "April", "May", "June", "July", "August",
                   "September", "October", "November", "December"],
        "month_names": ["January", "February", "March", "April", "May", "June", "July", "August",
                        "September", "October", "November", "December"],
        "skip": "Skip to content",
        "language_label": "Language",
        "site": "Cardano in Focus",
        "back": "All daily news",
        "day_title": "Daily news",
        "macro_note": "Price outlooks are the opinions of the named authors, not facts or investment advice. "
                      "Prices may move very differently.",
        "disclaimer": "Grok writes and publishes all daily briefings using discussions on X and other public sources. "
                      "Social media sentiment may be inaccurate, and the briefings are neither verified facts nor investment advice.",
    },
    "cs": {
        "page": "index.html",
        "home": "/",
        "day_url": "/zpravy/{d}/",
        "news_hash": "#zpravy",
        "feeds": {"x": "briefing/", "a": "briefing/alty/", "k": "briefing/krypto/", "m": "briefing/makro/",
                  "r": "briefing/regulace/"},
        "tab": {"x": "Cardano + Midnight", "a": "Alty", "k": "Krypto", "m": "Makro", "r": "Regulace"},
        "fallback": {"x": "Dnešní analýza", "a": "Dnešní analýza altů", "k": "Dnešní krypto přehled", "m": "Dnešní kryptomakro",
                     "r": "Dnešní přehled regulace"},
        "published": "Vydáno",
        "permalink": "trvalý odkaz",
        "no_archive": "V archivu zatím nejsou starší analýzy.",
        "unavailable": "Dnešní analýza zatím není k dispozici.",
        "weekdays": ["pondělí", "úterý", "středa", "čtvrtek", "pátek", "sobota", "neděle"],
        "months": ["ledna", "února", "března", "dubna", "května", "června", "července", "srpna",
                   "září", "října", "listopadu", "prosince"],
        "month_names": ["leden", "únor", "březen", "duben", "květen", "červen", "červenec", "srpen",
                        "září", "říjen", "listopad", "prosinec"],
        "skip": "Přeskočit na obsah",
        "language_label": "Jazyk",
        "site": "Cardano pod lupou",
        "back": "Všechny denní zprávy",
        "day_title": "Denní zprávy",
        "macro_note": "Cenové výhledy jsou názory uvedených autorů, ne fakta ani investiční doporučení. "
                      "Ceny se mohou vyvíjet úplně jinak.",
        "disclaimer": "Všechny analýzy každé ráno sám píše a nahrává model Grok podle dění na X a ve veřejných zdrojích. "
                      "Nálada na sociální síti není fakt ani investiční doporučení a analýza může obsahovat chyby.",
    },
}
OTHER = {"en": "cs", "cs": "en"}
FEEDS = ("x", "a", "k", "m")  # homepage tabs: Cardano + Midnight, altcoins, crypto, crypto macro
AUDIO_FEEDS = {"x": "cardano-midnight", "m": "makro"}
AUDIO_BASE = "https://cardanog.github.io/45b-audio/"  # only today's files, see tools/generate_audio_gemini.py
# Day pages also show the regulation briefing, a former tab kept for its archive (1 December 2026).
DAY_FEEDS = ("x", "a", "k", "r", "m")


# ---------------------------------------------------------------- time

def prague_now():
    """Current time in Europe/Prague without needing a tz database (EU summer time rules)."""
    utc = datetime.now(timezone.utc)
    year = utc.year

    def last_sunday(month):
        d = datetime(year, month, 31 if month in (3, 10) else 30, 1, tzinfo=timezone.utc)
        return d - timedelta(days=(d.weekday() + 1) % 7)

    summer = last_sunday(3) <= utc < last_sunday(10)
    return utc + timedelta(hours=2 if summer else 1)


def long_date(lang, d):
    t = LANGS[lang]
    if lang == "cs":
        return f"{t['weekdays'][d.weekday()]} {d.day}. {t['months'][d.month - 1]}"
    return f"{t['weekdays'][d.weekday()]} {d.day} {t['months'][d.month - 1]}"


# ---------------------------------------------------------------- sanitizer

class Node:
    def __init__(self, tag=None, text=None, href=None):
        self.tag, self.text, self.href, self.children = tag, text, href, []


class Cleaner(HTMLParser):
    """Rebuild untrusted HTML as a tree of allowed tags only."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]
        self.drop = 0
        self.issue_date = ""

    def handle_starttag(self, tag, attrs):
        if self.drop:
            if tag in DROP and tag not in VOID:
                self.drop += 1
            return
        if tag in DROP:
            if tag not in VOID:
                self.drop = 1
            return
        if tag == "h1" and not self.issue_date:
            self.issue_date = dict(attrs).get("data-issue-date") or ""
        if tag not in KEEP:
            return
        href = None
        if tag == "a":
            href = (dict(attrs).get("href") or "").strip()
            if not re.match(r"^https://", href, re.I):
                return
        node = Node(tag, href=href)
        self.stack[-1].children.append(node)
        if tag != "br":
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and not self.drop:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.drop:
            if tag in DROP:
                self.drop -= 1
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if not self.drop:
            self.stack[-1].children.append(Node(text=data))


def serialize(node):
    if node.tag is None:
        return html.escape(node.text, quote=False)
    inner = "".join(serialize(c) for c in node.children)
    if node.tag == "br":
        return "<br>"
    if node.tag == "a":
        return f'<a href="{html.escape(node.href)}" target="_blank" rel="noopener noreferrer nofollow">{inner}</a>'
    return f"<{node.tag}>{inner}</{node.tag}>"


def text_of(node):
    if node.tag is None:
        return node.text
    return "".join(text_of(c) for c in node.children)


def pretty(title):
    title = re.sub(r"\s+", " ", title or "").strip()
    title = re.sub(r"^(?:ČÁST|PART)\s*\d+\s*[—–-]\s*", "", title, flags=re.I)
    if " " in title and title == title.upper():  # keep one-word acronyms like EU, USA
        title = title[0] + title[1:].lower()
    return title


def parse(raw):
    """Split a briefing into title, intro (before the first h2) and one part per h2."""
    cleaner = Cleaner()
    cleaner.feed(raw)
    cleaner.close()
    res = {"title": "", "issue_date": "", "intro": [], "parts": []}
    if re.match(r"^\d{4}-\d{2}-\d{2}$", cleaner.issue_date):
        res["issue_date"] = cleaner.issue_date
    current = None
    for n in cleaner.root.children:
        if n.tag is None and not n.text.strip():
            continue
        if n.tag == "h1" and not res["title"]:
            res["title"] = re.sub(r"\s+", " ", text_of(n)).strip()
            continue
        if n.tag == "h2":
            current = {"title": pretty(text_of(n)), "nodes": []}
            res["parts"].append(current)
            continue
        if n.tag is None or n.tag in ("strong", "b", "em", "i", "a", "br"):
            wrapper = Node("p")
            wrapper.children.append(n)
            n = wrapper
        (current["nodes"] if current else res["intro"]).append(n)
    return res


# A card that opens by saying there is no news ("Dnes nic nového.", "Za posledních 24 hodin žádná
# technická novinka…", "No technical news in the last 48 hours…") is not shown. Same rule as site.js.
NO_NEWS = re.compile(
    r"^(?:dnes\s*:?\s*|today\s*:?\s*|za\s+posledních\s+\d+\s+hodin\s*,?\s*|in\s+the\s+(?:last|past)\s+\d+\s+hours\s*,?\s*)?"
    r"(?:nic\s+nového|nic\s+podstatného|žádn\w*\s+(?:\w+\s+){0,3}novink\w*|bez\s+(?:\w+\s+){0,2}novinek"
    r"|nothing\s+new|no\s+(?:\w+\s+){0,3}(?:news|updates|developments))",
    re.I)


def has_news(part):
    text = " ".join("".join(text_of(n) for n in part["nodes"]).split())
    return bool(text) and not NO_NEWS.match(text)


def render_brief(b, empty_text):
    out = []
    if b["intro"]:
        out.append('<div class="brief brief-key">' + "".join(serialize(n) for n in b["intro"]) + "</div>")
    parts = [p for p in b["parts"] if has_news(p)]
    if parts:
        cards = []
        for part in parts:
            cls = "brief brief-card brief-night" if re.search("midnight", part["title"], re.I) else "brief brief-card"
            cards.append(f'<article class="{cls}"><h2>{html.escape(part["title"], quote=False)}</h2>'
                         + "".join(serialize(n) for n in part["nodes"]) + "</article>")
        out.append('<div class="brief-grid">' + "".join(cards) + "</div>")
    if not out:
        out.append(f"<p>{html.escape(empty_text)}</p>")
    return "\n".join(out)


# ---------------------------------------------------------------- data

def read(path):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None


def issues(folder):
    """Dated issues in a briefing folder: {date: raw html}."""
    found = {}
    full = os.path.join(ROOT, folder)
    if not os.path.isdir(full):
        return found
    for name in os.listdir(full):
        m = re.match(r"^(\d{4}-\d{2}-\d{2})\.html$", name)
        if m:
            raw = read(folder + name)
            if raw and raw.strip():
                found[m.group(1)] = raw
    return found


def latest(folder, dated, today):
    """Today's issue: latest.html, dated by its h1 attribute, a matching dated file, or today."""
    raw = read(folder + "latest.html")
    newest = max((d for d in dated if d <= today.isoformat()), default=None)
    if not raw or not raw.strip():
        # Grok sometimes skips latest.html: fall back to the newest dated issue.
        return (newest, dated[newest]) if newest else (None, None)
    b = parse(raw)
    day = b["issue_date"]
    if not day:
        same = [d for d, r in dated.items() if r.strip() == raw.strip()]
        day = max(same) if same else today.isoformat()
    if day > today.isoformat():
        # A date in the future is a typo: never publish a day page ahead of time.
        day = today.isoformat()
    if newest and newest > day:
        # latest.html was not updated but a newer dated issue exists: show that one.
        return newest, dated[newest]
    return day, raw


# ---------------------------------------------------------------- page edits

def replace_region(page, name, content):
    pattern = re.compile(r"(<!--render:%s-->).*?(<!--/render:%s-->)" % (re.escape(name), re.escape(name)), re.S)
    if not pattern.search(page):
        raise SystemExit(f"render marker {name} missing")
    return pattern.sub(lambda m: m.group(1) + "\n" + content + "\n" + m.group(2), page, count=1)


def replace_text(page, element_id, text, attrs=None):
    """Set the text of a simple element <tag id="..."> ... </tag> (no nested tag of the same name)."""
    pattern = re.compile(r'(<(\w+)\b[^>]*\bid="%s"[^>]*>)(.*?)(</\2>)' % re.escape(element_id), re.S)
    m = pattern.search(page)
    if not m:
        raise SystemExit(f"element #{element_id} missing")
    return page[:m.start(3)] + text + page[m.end(3):]


def set_attr(page, element_id, attr, value):
    pattern = re.compile(r'(<\w+\b[^>]*\bid="%s"[^>]*>)' % re.escape(element_id))
    m = pattern.search(page)
    if not m:
        raise SystemExit(f"element #{element_id} missing")
    tag = m.group(1)
    if re.search(r'\b%s="[^"]*"' % attr, tag):
        new = re.sub(r'\b%s="[^"]*"' % attr, f'{attr}="{value}"', tag)
    else:
        new = tag[:-1] + f' {attr}="{value}">'
    return page[:m.start(1)] + new + page[m.end(1):]


def stylesheet_href():
    """The stylesheet URL with the same ?v= cache key as the homepage, so day pages get the current CSS."""
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        m = re.search(r'href="(/site\.css\?v=\d+)"', f.read())
    if not m:
        raise SystemExit("index.html has no /site.css?v= link")
    return m.group(1)


def head_for(lang, title, description, url, alternate):
    t = LANGS[lang]
    # hreflang lists every language version including this page; x-default points to the Czech one.
    versions = {lang: url}
    if alternate:
        versions[OTHER[lang]] = alternate
    alt = "".join(f'<link rel="alternate" hreflang="{code}" href="{SITE}{path}">\n'
                  for code, path in sorted(versions.items()))
    alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}{versions.get("cs", url)}">\n'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; media-src 'self' https://cardanog.github.io; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#060A1A">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="64x64" href="/assets/cardano-favicon.png">
<link rel="stylesheet" href="/fonts/fonts.css?v=1">
<link rel="stylesheet" href="{stylesheet_href()}">
<link rel="canonical" href="{SITE}{url}">
{alt}</head>
"""


def audio_file(feed, day):
    """Path of an audio edition relative to the site's audio directory."""
    return f"{AUDIO_FEEDS[feed]}/{day}.m4a"


_AUDIO_MANIFEST = []


def audio_manifest():
    """Today's audio files: audio.json on the CardanoG/45b-audio Pages site, written by its daily Action.

    Fetched once per run; AUDIO_MANIFEST_FILE=<path> reads a local file instead (tests). No manifest means
    no players, the site works the same without audio."""
    if not _AUDIO_MANIFEST:
        data = {}
        try:
            local = os.environ.get("AUDIO_MANIFEST_FILE")
            if local:
                with open(local, encoding="utf-8") as f:
                    data = json.load(f)
            else:
                with urllib.request.urlopen(AUDIO_BASE + "audio.json", timeout=15) as r:
                    data = json.loads(r.read().decode("utf-8"))
        except Exception:
            data = {}
        _AUDIO_MANIFEST.append(data if isinstance(data, dict) else {})
    return _AUDIO_MANIFEST[0]


def render_audio(lang, feed, day):
    if lang != "cs" or feed not in AUDIO_FEEDS:
        return ""
    manifest = audio_manifest()
    rel = (manifest.get("files") or {}).get(feed)
    base = str(manifest.get("base") or "")
    if manifest.get("day") != day or not rel or not base.startswith(AUDIO_BASE):
        return ""
    url = html.escape(base + rel)
    heading = html.escape(LANGS[lang]["tab"][feed])
    title_id = f"daily-audio-title-{feed}"
    return f"""<figure class="stack" style="gap: 8px; margin: 0">
<figcaption id="{title_id}"><strong>Poslechnout přehled · {heading}</strong><br>
<span class="small muted">Audiopřehled vytvořený pomocí AI v NotebookLM</span></figcaption>
<audio controls preload="none" style="width: 100%; max-width: 32rem" aria-labelledby="{title_id}">
<source src="{url}" type="audio/mp4">
<a href="{url}">Stáhnout audio</a>
</audio>
</figure>"""


def render_briefing_with_audio(lang, feed, day, briefing):
    audio = render_audio(lang, feed, day)
    content = render_brief(briefing, LANGS[lang]["unavailable"])
    return audio + "\n" + content if audio else content


def day_page(lang, day, briefs, alternate):
    t = LANGS[lang]
    d = date.fromisoformat(day)
    dated = f"{long_date(lang, d)} {d.year}"
    dated = dated[0].upper() + dated[1:]
    heading = f"{t['day_title']} · {dated}"
    first = next((b for b in briefs.values() if b["title"]), None)
    description = first["title"] if first else heading
    home = t["home"]
    switch_en = alternate if lang == "cs" else LANGS["en"]["day_url"].format(d=day)
    switch_cs = alternate if lang == "en" else LANGS["cs"]["day_url"].format(d=day)
    sections = []
    for px in DAY_FEEDS:
        b = briefs.get(px)
        if not b:
            continue
        note = (f'\n<p class="small muted" style="max-width: 52em">{html.escape(t["macro_note"])}</p>'
                if px == "m" else "")
        sections.append(f"""<section class="stack news-feed day-issue">
<h2 class="section-title">{html.escape(t['tab'][px])}</h2>
<h3 class="day-issue-title">{html.escape(b['title'] or t['fallback'][px])}</h3>{note}
<div class="stack news-brief">
{render_briefing_with_audio(lang, px, day, b)}
</div>
</section>""")
    nav = []
    for code, label, href in (("cs", "CZ", switch_cs), ("en", "EN", switch_en)):
        if href:
            current = ' aria-current="true"' if lang == code else ""
            nav.append(f'<a href="{href}" hreflang="{code}" lang="{code}"{current}>{label}</a>')
    return (head_for(lang, f"{heading} · {t['site']}", description, t["day_url"].format(d=day), alternate)
            + f"""<body>
<a class="skip-link" href="#obsah">{t['skip']}</a>
<div class="dc">
<header class="site-header">
  <div class="wrap">
    <a class="site-brand" href="{home}">{html.escape(t['site'])}</a>
    <nav class="language-switch" aria-label="{t['language_label']}">{''.join(nav)}</nav>
  </div>
</header>
<main id="obsah">
<section class="sec page">
<div class="wrap stack" style="gap: 32px">
<header class="page-intro">
<div class="stack">
<div class="eyebrow"><a href="{home}{t['news_hash']}">{html.escape(t['back'])}</a></div>
<h1 class="page-title">{html.escape(dated)}</h1>
</div>
</header>
{chr(10).join(sections)}
<p class="small muted" style="max-width: 52em">{html.escape(t['disclaimer'])}</p>
</div>
</section>
</main>
</div>
</body>
</html>
""")


def remove_expired(cutoff):
    """Delete issues older than a year: Grok's dated files and the generated day pages."""
    removed = 0
    for t in LANGS.values():
        for folder in t["feeds"].values():
            full = os.path.join(ROOT, folder)
            if not os.path.isdir(full):
                continue
            for name in os.listdir(full):
                m = re.match(r"^(\d{4}-\d{2}-\d{2})\.html$", name)
                if m and m.group(1) < cutoff:
                    os.remove(os.path.join(full, name))
                    removed += 1
    # Day pages, including the redirect pages left at the old addresses.
    for folder in ("zpravy", os.path.join("en", "news"), "news", os.path.join("cs", "zpravy")):
        full = os.path.join(ROOT, folder)
        if not os.path.isdir(full):
            continue
        for name in os.listdir(full):
            if re.match(r"^\d{4}-\d{2}-\d{2}$", name) and name < cutoff:
                shutil.rmtree(os.path.join(full, name))
                removed += 1
    if removed:
        print(f"removed {removed} issues older than {cutoff}")


def main():
    now = prague_now()
    today = now.date()
    pages_for_sitemap = {"en": [], "cs": []}
    cutoff = (today - timedelta(days=KEEP_DAYS)).isoformat()
    remove_expired(cutoff)
    data = {}
    for lang, t in LANGS.items():
        data[lang] = {}
        for px, folder in t["feeds"].items():
            dated = issues(folder)
            day, raw = latest(folder, dated, today)
            if day and day not in dated:
                dated[day] = raw
            data[lang][px] = {"dated": dated, "latest_day": day, "latest_raw": raw}

    # One page per issue day, with every tab that has an issue that day.
    for lang, t in LANGS.items():
        days = sorted(set(d for px in data[lang] for d in data[lang][px]["dated"] if d <= today.isoformat()))
        other_days = set(d for px in data[OTHER[lang]] for d in data[OTHER[lang]][px]["dated"])
        for day in days:
            briefs = {px: parse(data[lang][px]["dated"][day]) for px in DAY_FEEDS if day in data[lang][px]["dated"]}
            alternate = LANGS[OTHER[lang]]["day_url"].format(d=day) if day in other_days else None
            url = t["day_url"].format(d=day)
            path = os.path.join(ROOT, url.strip("/").replace("/", os.sep), "index.html")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(day_page(lang, day, briefs, alternate))
            pages_for_sitemap[lang].append((url, day, alternate))

    # Today's briefings, archive and live values on the main pages.
    for lang, t in LANGS.items():
        path = os.path.join(ROOT, t["page"])
        with open(path, encoding="utf-8") as f:
            page = f.read()
        for px in FEEDS:
            feed = data[lang][px]
            day, raw = feed["latest_day"], feed["latest_raw"]
            if raw:
                b = parse(raw)
                page = replace_region(page, px + "-brief", render_briefing_with_audio(lang, px, day, b))
                page = replace_text(page, px + "-today-title", html.escape(b["title"] or t["fallback"][px], quote=False))
                url = t["day_url"].format(d=day)
                page = replace_text(page, px + "-updated",
                                    f'{t["published"]} {long_date(lang, date.fromisoformat(day))} · <a href="{url}">{t["permalink"]}</a>')
                page = set_attr(page, px + "-brief", "data-issue-date", day)
                stale = date.fromisoformat(day) < today - timedelta(days=2)
                page = re.sub(r'(<p id="%s-stale")( hidden)?' % px, r"\1" + ("" if stale else " hidden"), page, count=1)
            else:
                page = replace_region(page, px + "-brief", f"<p>{html.escape(t['unavailable'])}</p>")
                page = replace_text(page, px + "-updated", "")
                # No issue: drop an old date so site.js tries to load the feed live.
                page = re.sub(r'(<\w+\b[^>]*\bid="%s-brief"[^>]*?) data-issue-date="[^"]*"' % px, r"\1", page, count=1)
                day = None
            # Every older issue, newest first, grouped by month; the latest month starts open.
            months = {}
            for d in sorted(feed["dated"], reverse=True):
                if d == day or d > today.isoformat() or feed["dated"][d].strip() == (raw or "").strip():
                    continue
                months.setdefault(d[:7], []).append(
                    f'<a class="arch-link" href="{t["day_url"].format(d=d)}">{long_date(lang, date.fromisoformat(d))}</a>')
            links = []
            for i, (month, items) in enumerate(months.items()):
                year, mon = month.split("-")
                label = f'{t["month_names"][int(mon) - 1]} {year}'
                links.append(f'<details class="arch-month"{" open" if i == 0 else ""}><summary>{label} '
                             f'<span class="muted">({len(items)})</span></summary>\n' + "\n".join(items) + "\n</details>")
            page = replace_region(page, px + "-archive", "\n".join(links))
            page = replace_text(page, px + "-archive-note", "" if links else html.escape(t["no_archive"]))
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(page)

    # Sitemap with language alternates.
    rows = []

    def url_entry(loc, alternates, lastmod=None):
        alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{u}"/>' for l, u in alternates)
        mod = f"\n    <lastmod>{lastmod}</lastmod>" if lastmod else ""
        return f"  <url>\n    <loc>{SITE}{loc}</loc>{mod}{alt}\n  </url>"

    home_alt = [(lang, LANGS[lang]["home"]) for lang in ("cs", "en")]
    rows.append(url_entry("/", home_alt, today.isoformat()))
    rows.append(url_entry("/en/", home_alt, today.isoformat()))
    for lang in ("cs", "en"):
        for url, day, alternate in sorted(pages_for_sitemap[lang], reverse=True):
            alts = [(lang, url)] + ([(OTHER[lang], alternate)] if alternate else [])
            rows.append(url_entry(url, alts, day))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                + "\n".join(rows) + "\n</urlset>\n")
    print(f"day pages en={len(pages_for_sitemap['en'])} cs={len(pages_for_sitemap['cs'])}")


if __name__ == "__main__":
    sys.exit(main())
