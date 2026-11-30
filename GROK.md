# Zadání pro Groka k vydávání denních zpráv

Každé ráno připrav dva přehledy pro 45b.cz, jeden o Cardanu a Midnightu
a druhý o altcoinech. Každý napiš česky i anglicky. Obě jazykové verze
mají stejné datum, zprávy a odkazy na konkrétní zdroje.

## Co smíš měnit

Zapisuj **jen do složky `briefing/`** a jejích podsložek `alty/`, `en/` a `en/altcoins/`.
Žádný soubor mimo `briefing/` nikdy neměň, nepřepisuj ani nemaž. Patří sem hlavně
`index.html`, `en/index.html`, `cs/`, `src/`, `tools/`, `.github/`, `site.css`, `site.js`, `CNAME`, `robots.txt`,
`sitemap.xml` a tento soubor `GROK.md`. Jejich změna by mohla rozbít web nebo doménu 45b.cz.

Pokud by vydání vyžadovalo změnu mimo `briefing/`, nic neměň a napiš to místo toho majiteli webu.

Stránky webu, stránky jednotlivých dnů (`zpravy/`, `en/news/`), stránky průvodce (`jak/`, `en/technology/` a další,
zdroj v `src/guide/`) a `sitemap.xml` z tvých souborů vygeneruje automaticky GitHub Action,
takže je neupravuj ani nevytvářej. Stejně tak neměň `404.html`.

## Kam zprávy uložit

Publikuj do větve `main` repozitáře [CardanoG/cardano-cesky](https://github.com/CardanoG/cardano-cesky).

| Jazyk | Záložka | Aktuální vydání | Archiv |
|---|---|---|---|
| Angličtina | Cardano + Midnight | `briefing/en/latest.html` | `briefing/en/YYYY-MM-DD.html` |
| Angličtina | Altcoins | `briefing/en/altcoins/latest.html` | `briefing/en/altcoins/YYYY-MM-DD.html` |
| Čeština | Cardano + Midnight | `briefing/latest.html` | `briefing/YYYY-MM-DD.html` |
| Čeština | Alty | `briefing/alty/latest.html` | `briefing/alty/YYYY-MM-DD.html` |

- Pro každý řádek ulož totožný obsah do `latest.html` i souboru `YYYY-MM-DD.html`.
  Do názvu souboru i nadpisu použij datum vydání podle časového pásma `Europe/Prague`.
- **Všech 8 souborů nahraj v jednom commitu**: čtyři `latest.html` a čtyři `YYYY-MM-DD.html`.
  Nenahrávej je po jednom, web by se mezitím několikrát přestavěl s neúplnými daty.
- **Hotovo musí být do 5:59.** V 6:00 vydání kontroluje a případně opravuje Claude.
- **Před koncem zkontroluj commit:** musí obsahovat přesně těchto 8 souborů a v každém
  `<h1 data-issue-date="YYYY-MM-DD">` s dnešním datem. Když některý chybí, hned ho doplň.
- Upravuj jen příslušné soubory ve složce `briefing/`. Starší datované soubory
  nemaž, web z nich skládá archiv. Vydání starší než rok smaže automatizace webu sama.
- Po nasazení zkontroluj obě záložky v [českých zprávách](https://45b.cz/#zpravy)
  a [anglických zprávách](https://45b.cz/en/#news).

## Formát souboru

Všechny čtyři varianty používají fragment HTML v UTF-8. Příklad českého vydání:

```html
<h1 data-issue-date="2026-11-30">Denní analýza Cardano & Midnight – 30. listopadu 2026</h1>
<p><strong>Klíčové body dne</strong></p>
<ul><li>…</li></ul>

<h2>ČÁST 1 — CARDANO KOMUNITA A NOVINKY</h2>
<h3>Hlavní témata v komunitě</h3>
<p>…</p>

<h2>ČÁST 2 — MIDNIGHT KOMUNITA A NOVINKY</h2>
<h3>Hlavní témata</h3>
<p>…</p>
```

Anglická varianta téhož souboru začíná takto:

```html
<h1 data-issue-date="2026-11-30">Cardano &amp; Midnight daily briefing – November 30, 2026</h1>
<p><strong>Key points</strong></p>
```

- `<h1>`: nadpis analýzy s datem vydání v atributu `data-issue-date` ve formátu `YYYY-MM-DD`. Anglické vydání má nadpis, podnadpisy i text v angličtině.
- Text před prvním `<h2>`: přehled klíčových bodů.
- Každé `<h2>`: jedna karta. Karta s „Midnight“ v nadpisu je fialová.
  U altů dej jedno `<h2>` na každou minci nebo téma, například `<h2>Solana</h2>`.
- Povolené značky: `h1–h4, p, ul, ol, li, strong, b, em, i, br, a, blockquote`.
  Web z prvního nadpisu načte datum vydání. V zobrazeném textu zachová bezpečné odkazy s `https://`.
