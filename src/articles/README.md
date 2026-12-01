# Články

Každý článek má vlastní složku `YYYY-MM-DD-kratky-nazev/` (datum = datum vydání)
se soubory `cs.html` (povinný) a `en.html` (anglická verze, volitelná).

```html
<!-- slug: kvantova-odolnost -->
<h1>Nadpis článku</h1>
<p class="lead">Perex: jedna nebo dvě věty, ukážou se i v seznamu článků.</p>
<h2 class="section-title">Mezititulek</h2>
<p>Text…</p>
```

- `<!-- layout: wide -->` roztáhne text na celou šířku (pro panely `g2`, `panel` a tabulky).
  Bez něj je článek jeden úzký sloupec pro pohodlné čtení.
- Perex může mít víc odstavců `<p class="lead">`, do seznamu článků jde jen první.
- `slug` určuje adresu: `/clanky/<slug>/`, anglicky `/en/articles/<slug>/`.
  Bez něj se použije název složky bez data.
- Text píše Claude podle zadání majitele, proto smí obsahovat běžné HTML
  (`h2`, `h3`, `p`, `ul`, `ol`, `blockquote`, `a`, `strong`, `em`, tabulky s `class="tblwrap"`).
- Stránky, seznam, menu a `articles-sitemap.xml` vygeneruje `python tools/render_articles.py`
  (GitHub Action to dělá po každém pushi). Generované složky `clanky/` a `en/articles/`
  se ručně neupravují.
