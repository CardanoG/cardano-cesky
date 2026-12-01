# Zadání pro Groka k vydávání denních zpráv

Každé ráno připrav čtyři přehledy pro 45b.cz: o Cardanu a Midnightu, o altcoinech,
o technickém pokroku dalších kryptoprojektů a o regulaci krypta. Každý napiš česky i anglicky. Obě jazykové verze
mají stejné datum, zprávy a odkazy na konkrétní zdroje.

## Co smíš měnit

Zapisuj **jen do složky `briefing/`** a jejích podsložek `alty/`, `krypto/`, `regulace/`, `en/`, `en/altcoins/`, `en/crypto/` a `en/regulation/`.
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
| Angličtina | Crypto | `briefing/en/crypto/latest.html` | `briefing/en/crypto/YYYY-MM-DD.html` |
| Angličtina | Regulation | `briefing/en/regulation/latest.html` | `briefing/en/regulation/YYYY-MM-DD.html` |
| Čeština | Cardano + Midnight | `briefing/latest.html` | `briefing/YYYY-MM-DD.html` |
| Čeština | Alty | `briefing/alty/latest.html` | `briefing/alty/YYYY-MM-DD.html` |
| Čeština | Krypto | `briefing/krypto/latest.html` | `briefing/krypto/YYYY-MM-DD.html` |
| Čeština | Regulace | `briefing/regulace/latest.html` | `briefing/regulace/YYYY-MM-DD.html` |

- Pro každý řádek ulož totožný obsah do `latest.html` i souboru `YYYY-MM-DD.html`.
  Do názvu souboru i nadpisu použij datum vydání podle časového pásma `Europe/Prague`.
- **Všech 16 souborů nahraj v jednom commitu**: osm `latest.html` a osm `YYYY-MM-DD.html`.
  Nenahrávej je po jednom, web by se mezitím několikrát přestavěl s neúplnými daty.
- **Hotovo musí být do 5:59.** Nahraj soubory hned, jak je dopíšeš a zkontroluješ. V 6:00 vydání kontroluje a případně opravuje Claude.
- **Před koncem zkontroluj commit:** musí obsahovat přesně těchto 16 souborů a v každém
  `<h1 data-issue-date="YYYY-MM-DD">` s dnešním datem. Když některý chybí, hned ho doplň.
- Upravuj jen příslušné soubory ve složce `briefing/`. Starší datované soubory
  nemaž, web z nich skládá archiv. Vydání starší než rok smaže automatizace webu sama.
- Po nasazení zkontroluj všechny čtyři záložky v [českých zprávách](https://45b.cz/#zpravy)
  a [anglických zprávách](https://45b.cz/en/#news).

## Co patří do které záložky

- **Cardano + Midnight:** komunita, vývoj, governance a novinky obou sítí.
- **Alty:** tokeny a projekty z ekosystému Cardana a Midnightu (například Strike, Indigo, Liqwid, Hosky).
- **Krypto:** technický pokrok a inovace u těchto projektů:
  BTC, ETH, SOL, HYPE, ZCASH, MONERO, LINK, NEAR, CC, AVAX, SUI, ICP, DOT, KAS, LIT, ALGO,
  Base, MegaETH, Polygon, Monad a Robinhood Chain.
  - Patří sem jen technika: vydání a upgrady sítě, hard forky, návrhy na změnu protokolu
    (BIP, EIP, SIMD a podobně), testnety, nové verze klientů, výzkum, škálování,
    soukromí, bezpečnost a kryptografie, vývojářské nástroje.
  - **Nepatří sem** ceny, obchodování, ETF, cenové predikce, partnerství ani spolupráce.
  - Každý fakt doplň odkazem na primární zdroj: GitHub (vydání, pull request), oficiální blog,
    dokumentaci nebo oficiální účet projektu na X.

  Dej jedno `<h2>` na každý projekt, například `<h2>Bitcoin (BTC)</h2>` nebo `<h2>Ethereum (ETH)</h2>`,
  a pod ním `<h3>` podle témat jako u Cardana. Kartu má každý projekt ze seznamu, i když se nic nestalo
  (viz „Den bez novinek“ níže).
  Nadpis českého vydání: `Denní technický přehled krypta – 30. listopadu 2026`,
  anglického: `Daily crypto tech briefing – November 30, 2026`.

- **Regulace:** aktuální stav regulace krypta a co se za posledních 24 hodin změnilo.
  - Oblasti: **EU** (MiCA, přechodná období a licence CASP, AMLR a pravidlo pro převody, DAC8),
    **Česko** (zákon o kryptoaktivech, ČNB, daně), **USA** (SEC, CFTC, zákony o stablecoinech
    a struktuře trhu, výkonná nařízení) a **svět** (Velká Británie, Asie, FATF, BIS).
  - U každé změny napiš, v jaké fázi je: návrh, schváleno, účinné od data.
  - Fakta ber z primárních zdrojů: EUR-Lex, ESMA, EBA, cnb.cz, zakonyprolidi.cz, sec.gov, cftc.gov,
    congress.gov, federalregister.gov. Komentáře právníků a médií označ jako názor.
  - Nepatří sem ceny, obchodování ani rady, co dělat. Přehled není právní poradenství.

  Dej jedno `<h2>` na každou oblast: `<h2>EU</h2>`, `<h2>Česko</h2>`, `<h2>USA</h2>`, `<h2>Svět</h2>`.
  Kartu má každá oblast, i když se nic nezměnilo (viz „Den bez novinek“ níže).
  Nadpis českého vydání: `Denní přehled regulace krypta – 30. listopadu 2026`,
  anglického: `Daily crypto regulation briefing – November 30, 2026`.

### Den bez novinek

Platí pro každou minci v Altech, každý projekt v Kryptu i každou kartu Regulace:
když se za posledních 24 hodin nic nestalo, nadpis `<h2>` zůstane a pod ním je **jen jedna věta**,
například `<p>Dnes nic nového.</p>` (anglicky `<p>Nothing new today.</p>`).
Žádné starší zprávy, shrnutí platného stavu ani další podrobnosti.
Web takovou kartu čtenářům nezobrazí, v souboru ale zůstane jako záznam, že sekce byla zkontrolovaná.

## Formát souboru

Všech osm variant používá fragment HTML v UTF-8. Příklad českého vydání:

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
  U altů dej jedno `<h2>` na každou minci nebo téma, například `<h2>Strike Finance (STRIKE)</h2>`.
- Povolené značky: `h1–h4, p, ul, ol, li, strong, b, em, i, br, a, blockquote`.
  Web z prvního nadpisu načte datum vydání. V zobrazeném textu zachová bezpečné odkazy s `https://`.
