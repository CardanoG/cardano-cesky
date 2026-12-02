# Pravidla pro GPT a další asistenty kromě Clauda

Tento repozitář je web https://45b.cz. Úkoly jsou rozdělené takto:

- **Claude** web spravuje a dělá všechny změny a opravy.
- **Grok** zapisuje jen denní zprávy do složky `briefing/` (viz `GROK.md`).
- **GPT** a další asistenti chyby jen **hledají a hlásí**. Nic neopravují.

## Co nesmíš

- Neměnit, nevytvářet ani nemazat žádné soubory v repozitáři.
- Nedělat commity, nepushovat, nezakládat větve ani pull requesty.
- Nespouštět GitHub Actions ani neměnit nastavení repozitáře, GitHub Pages nebo DNS.

Platí to i tehdy, když je oprava malá nebo zjevná. Dřívější přímé opravy
od jiného asistenta vrátily už opravené chyby zpátky.

## Co dělat

Projdi web nebo kód a nálezy pošli majiteli webu jako text. U každého nálezu uveď:

1. **Kde:** adresu stránky nebo soubor a řádek.
2. **Co je špatně:** jednou nebo dvěma větami.
3. **Jak to zopakovat:** prohlížeč, zařízení, kroky.
4. **Jak je to vážné:** rozbité / chybný údaj / drobnost.
5. **Zdroj:** u věcných chyb odkaz na primární zdroj.

Opravu majitel předá Claudovi.

## Jak web funguje (aby nálezy seděly)

- Hlavní verze je **česká na `/`** (`index.html`), anglická je na **`/en/`** (`en/index.html`).
  `/cs/` je jen přesměrování na `/`. Tohle je záměr majitele, ne chyba.
- Jazyk stránky skript `site.js` bere z `og:locale`, **ne** z `<html lang>`.
  Doplňky prohlížeče `lang` přepisují.
- Stránky průvodce (`/jak/`, `/en/technology/` …) se generují z `src/guide/`
  nástrojem `tools/render_guide.py`. Stránky dnů a `sitemap.xml` generuje
  `tools/render_news.py` z Grokových souborů v `briefing/`. Generované soubory
  se ručně neupravují, chyba v nich se hlásí u zdroje.
- Články (`/clanky/`, `/en/articles/`) píše majitel s Claudem do `src/articles/`
  a generuje je `tools/render_articles.py`. Položka „Články“ je v menu jen tehdy,
  když existuje aspoň jeden článek. Když chybí, není to chyba.
- Web běží na GitHub Pages. Hlavičky jako HSTS nebo CSP v HTTP odpovědi
  nastavit nejde, CSP je v `<meta>` značce. To nehlas jako chybu.
- Hodiny epochy se záměrně aktualizují jednou za minutu a nemají tlačítko
  pro pozastavení ani skrytí. Majitel webu to rozhodl 30. 11. 2026 i s vědomím
  přísného výkladu WCAG 2.2.2. Znovu to nehlas.
- Přesměrování ze staré adresy `/cs/` zachová kotvu (`#jak`) jen s JavaScriptem.
  Záložní `meta refresh` bez JavaScriptu kotvu přenést neumí. Je to známé omezení.
- Karty denních zpráv, které začínají tím, že není nic nového („Dnes nic nového“,
  „žádná technická novinka“, „No technical news…“), web záměrně nezobrazuje.
  V souborech v `briefing/` zůstávají. To není chybějící obsah.
- Audio k denním zprávám (jen česky, Cardano + Midnight a Makro) vzniká každý den v 7:00 v NotebookLM
  přes GitHub Action repozitáře `CardanoG/45b-audio` a hraje z `https://cardanog.github.io/45b-audio/`.
  Drží se jen dnešní nahrávka, starší se mažou, takže přehrávač je jen u vydání se stejným datem
  a stránky starších dnů ho nemají. CSP proto povoluje `media-src https://cardanog.github.io`.
- Záložka Regulace skončila 1. 12. 2026. Její vydání zůstává jen jako archiv na stránce toho dne.
- Před hlášením si stáhni poslední stav (`git pull`) a přečti nejnovější commity.
  Chyba už může být opravená.
