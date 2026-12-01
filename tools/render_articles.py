"""Render the articles section from src/articles/<id>/<lang>.html.

<id> is YYYY-MM-DD-short-name (the date is the publication date). Each language
file is an HTML fragment written by the site owner with Claude:

    <!-- slug: kvantova-odolnost -->      optional, default: <id> without the date
    <!-- layout: wide -->                 optional: full width for panels and tables
    <h1>Title</h1>
    <p class="lead">One or two sentences shown in the article list.</p>
    <p class="lead">More lead paragraphs may follow; only the first goes to the list.</p>
    ... article body ...

Output, in both editions:
- /clanky/ and /en/articles/: the list of articles, newest first,
- /clanky/<slug>/ and /en/articles/<slug>/: one page per article,
- articles-sitemap.xml,
- the "Články" / "Articles" menu item on both homepages, only while an article exists.

Run before tools/render_guide.py, which copies the homepage menu to the guide pages.
Run from the repository root: python tools/render_articles.py [--check]
"""

import argparse
import html
import re
import shutil
from pathlib import Path
from textwrap import shorten

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://45b.cz"
LANGS = ("cs", "en")
HOME = {"cs": "/", "en": "/en/"}
BASE = {"cs": "/clanky/", "en": "/en/articles/"}
NEWS = {"cs": "#zpravy", "en": "#news"}
COPY = {
    "cs": {
        "label": "Články",
        "list_title": "Články",
        "list_eyebrow": "Od autora webu",
        "list_lead": "Delší texty o Cardanu, Midnightu a kryptu, které píše provozovatel webu.",
        "all": "Všechny články",
        "months": ["ledna", "února", "března", "dubna", "května", "června", "července", "srpna",
                   "září", "října", "listopadu", "prosince"],
        "note": "Článek napsal provozovatel webu s pomocí AI. Není investičním doporučením.",
    },
    "en": {
        "label": "Articles",
        "list_title": "Articles",
        "list_eyebrow": "From the author",
        "list_lead": "Longer pieces about Cardano, Midnight and crypto written by the site’s operator.",
        "all": "All articles",
        "months": ["January", "February", "March", "April", "May", "June", "July", "August",
                   "September", "October", "November", "December"],
        "note": "Written by the site’s operator with the help of AI. Not investment advice.",
    },
}
ID = re.compile(r"^(\d{4}-\d{2}-\d{2})-([a-z0-9-]+)$")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def plain_text(markup):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", markup)).split())


def long_date(lang, day):
    year, month, d = (int(x) for x in day.split("-"))
    m = COPY[lang]["months"][month - 1]
    return f"{d}. {m} {year}" if lang == "cs" else f"{d} {m} {year}"


# ---------------------------------------------------------------- sources

def load_articles():
    """[{id, date, langs: {lang: {slug, title, lead, body, path}}}], newest first."""
    articles = []
    src = ROOT / "src" / "articles"
    if not src.is_dir():
        return articles
    for folder in sorted(p for p in src.iterdir() if p.is_dir()):
        m = ID.match(folder.name)
        if not m:
            raise SystemExit(f"src/articles/{folder.name}: the folder must be named YYYY-MM-DD-name")
        item = {"id": folder.name, "date": m[1], "langs": {}}
        for lang in LANGS:
            file = folder / f"{lang}.html"
            if not file.is_file():
                continue
            text = file.read_text(encoding="utf-8")
            slug_m = re.search(r"<!--\s*slug:\s*([^\s]+)\s*-->", text)
            slug = slug_m[1] if slug_m else m[2]
            if not SLUG.match(slug):
                raise SystemExit(f"{file}: invalid slug {slug!r}")
            wide = bool(re.search(r"<!--\s*layout:\s*wide\s*-->", text))
            text = re.sub(r"<!--.*?-->", "", text, flags=re.S).strip()
            title_m = re.search(r"<h1\b[^>]*>(.*?)</h1>", text, re.S)
            leads = re.findall(r'<p class="lead">(.*?)</p>', text, re.S)
            if not title_m or not leads:
                raise SystemExit(f"{file}: needs <h1> and <p class=\"lead\">")
            body = text.replace(title_m[0], "", 1)
            body = re.sub(r'\s*<p class="lead">.*?</p>', "", body, flags=re.S).strip()
            item["langs"][lang] = {"slug": slug, "title": title_m[1].strip(), "lead": leads[0].strip(),
                                   "leads": [l.strip() for l in leads], "wide": wide,
                                   "body": body, "path": f"{BASE[lang]}{slug}/"}
        if "cs" not in item["langs"]:
            raise SystemExit(f"src/articles/{folder.name}: the Czech version cs.html is required")
        articles.append(item)
    for lang in LANGS:
        slugs = [a["langs"][lang]["slug"] for a in articles if lang in a["langs"]]
        if len(slugs) != len(set(slugs)):
            raise SystemExit(f"duplicate {lang} article slug")
    articles.sort(key=lambda a: (a["date"], a["id"]), reverse=True)
    return articles


# ---------------------------------------------------------------- homepage menu

def with_menu(page, lang, show):
    """Add or remove the articles item right after the news item of the main menu."""
    item = f'\n      <a href="{BASE[lang]}">{COPY[lang]["label"]}</a>'
    page = page.replace(item, "")
    if show:
        news = f'<a href="{NEWS[lang]}">'
        start = page.index('<nav id="main-nav"')
        at = page.index(news, start)
        end = page.index("</a>", at) + len("</a>")
        page = page[:end] + item + page[end:]
    return page


# ---------------------------------------------------------------- pages

def template(lang, homepage):
    before, rest = homepage.split('<main id="obsah">\n', 1)
    _, after = rest.split("</main>", 1)
    return before, after


def assemble(lang, homepage, path, alternates, title, description, content, og_type="website"):
    before, after = template(lang, homepage)
    home = HOME[lang]
    brand = re.search(r"<title>(.*?)</title>", before)[1]
    full_title = f"{html.escape(title)} · {brand}"
    description = html.escape(shorten(description, width=155, placeholder="…"))
    before = before.replace(f"<title>{brand}</title>", f"<title>{full_title}</title>")
    before = before.replace(f'<meta property="og:title" content="{brand}">', f'<meta property="og:title" content="{full_title}">')
    before = before.replace('<meta property="og:type" content="website">', f'<meta property="og:type" content="{og_type}">')
    before = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + description, before)
    before = before.replace(f'<meta property="og:url" content="{SITE}{home}">', f'<meta property="og:url" content="{SITE}{path}">')
    before = before.replace(f'<link rel="canonical" href="{SITE}{home}">', f'<link rel="canonical" href="{SITE}{path}">')
    # hreflang only for language versions that exist; x-default is the Czech one.
    for code in (*LANGS, "x-default"):
        target = alternates.get("cs" if code == "x-default" else code)
        pattern = rf'<link rel="alternate" hreflang="{code}" href="[^"]*">\n'
        repl = f'<link rel="alternate" hreflang="{code}" href="{SITE}{target}">\n' if target else ""
        before = re.sub(pattern, lambda m: repl, before)
    # The language switch leads to the other version, or to the other edition's article list.
    for code in LANGS:
        target = alternates.get(code, BASE[code])
        before = before.replace(f'<a href="{HOME[code]}" hreflang="{code}"', f'<a href="{target}" hreflang="{code}"')
    before = before.replace(f'<a href="{BASE[lang]}">', f'<a href="{BASE[lang]}" aria-current="page">', 1)
    page = before + f'<main id="obsah" data-guide-view="clanky">\n{content}\n</main>' + after
    page = page.replace(f'href="{NEWS[lang]}"', f'href="{home}{NEWS[lang]}"')
    return "<!-- Generated by tools/render_articles.py. Edit src/articles/ instead. -->\n" + page


def article_page(lang, homepage, article):
    a = article["langs"][lang]
    c = COPY[lang]
    alternates = {code: v["path"] for code, v in article["langs"].items()}
    leads = "\n".join(f'<p class="lead">{lead}</p>' for lead in a["leads"])
    if len(a["leads"]) > 1:
        leads = f'<div class="stack" style="gap: 16px">\n{leads}\n</div>'
    body_style = "gap: 32px" if a["wide"] else "gap: 18px; max-width: 46em"
    content = f"""<article class="sec page">
<div class="wrap stack" style="gap: 32px">
<header class="page-intro">
<div class="stack">
<div class="eyebrow"><a href="{BASE[lang]}">{c['all']}</a> · <time datetime="{article['date']}">{long_date(lang, article['date'])}</time></div>
<h1 class="page-title">{a['title']}</h1>
</div>
{leads}
</header>
<div class="stack article-body" style="{body_style}">
{a['body']}
</div>
<p class="small muted" style="max-width: 46em">{c['note']}</p>
</div>
</article>"""
    return assemble(lang, homepage, a["path"], alternates, plain_text(a["title"]), plain_text(a["lead"]),
                    content, og_type="article")


def list_page(lang, homepage, articles):
    c = COPY[lang]
    items = []
    for art in articles:
        a = art["langs"].get(lang)
        if not a:
            continue
        items.append(f'<a class="arch-link" href="{a["path"]}">'
                     f'<span class="mono small muted" style="display: block; font-weight: 400">'
                     f'<time datetime="{art["date"]}">{long_date(lang, art["date"])}</time></span>'
                     f'<span style="display: block; margin-top: 4px">{a["title"]}</span>'
                     f'<span class="muted" style="display: block; margin-top: 4px; font-weight: 400">{a["lead"]}</span></a>')
    listing = "\n".join(items) if items else ""
    content = f"""<section class="sec page">
<div class="wrap stack" style="gap: 32px">
<header class="page-intro">
<div class="stack">
<div class="eyebrow">{c['list_eyebrow']}</div>
<h1 class="page-title">{c['list_title']}</h1>
</div>
<p class="lead">{c['list_lead']}</p>
</header>
<div style="display: flex; flex-direction: column; border-top: 1px solid var(--line); max-width: 46em">
{listing}
</div>
</div>
</section>"""
    return assemble(lang, homepage, BASE[lang], dict(BASE), c["list_title"], c["list_lead"], content)


def sitemap(articles):
    rows = []

    def row(loc, alternates, lastmod=None):
        links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{u}"/>'
                        for l, u in alternates.items())
        mod = f"\n    <lastmod>{lastmod}</lastmod>" if lastmod else ""
        return f"  <url>\n    <loc>{SITE}{loc}</loc>{mod}{links}\n  </url>"

    if articles:
        newest = articles[0]["date"]
        for lang in LANGS:
            rows.append(row(BASE[lang], dict(BASE), newest))
        for art in articles:
            alternates = {code: v["path"] for code, v in art["langs"].items()}
            for code, path in alternates.items():
                rows.append(row(path, alternates, art["date"]))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + ("\n".join(rows) + "\n" if rows else "") + "</urlset>\n")


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check that the rendered files are up to date")
    args = parser.parse_args()
    articles = load_articles()
    pages = {}
    for lang in LANGS:
        name = (Path(HOME[lang].strip("/")) / "index.html").as_posix()
        homepage = with_menu((ROOT / name).read_text(encoding="utf-8"), lang, bool(articles))
        pages[name] = homepage
        if not articles:
            continue
        pages[BASE[lang].strip("/") + "/index.html"] = list_page(lang, homepage, articles)
        for art in articles:
            if lang in art["langs"]:
                pages[art["langs"][lang]["path"].strip("/") + "/index.html"] = article_page(lang, homepage, art)
    pages["articles-sitemap.xml"] = sitemap(articles)

    # Folders of removed articles (or the whole section when no article is left).
    wanted = {Path(name).parent for name in pages}
    extra = []
    for lang in LANGS:
        base = ROOT / BASE[lang].strip("/")
        if not base.is_dir():
            continue
        if not articles:
            extra.append(base)
            continue
        extra += [p for p in base.iterdir() if p.is_dir() and p.relative_to(ROOT) not in wanted]

    stale = []
    for name, rendered in pages.items():
        path = ROOT / name
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != rendered:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rendered, encoding="utf-8", newline="\n")
    for path in extra:
        if args.check:
            stale.append(path.relative_to(ROOT).as_posix() + "/ (remove)")
        else:
            shutil.rmtree(path)
    if stale:
        parser.exit(1, "Run python tools/render_articles.py to update:\n" + "\n".join(stale) + "\n")
    print(f"articles: {len(articles)}")


if __name__ == "__main__":
    main()
