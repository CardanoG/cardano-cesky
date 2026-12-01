# Zadání pro Groka k vydávání denních zpráv

Každé ráno připrav čtyři přehledy pro 45b.cz: o Cardanu a Midnightu, o altcoinech,
o technickém pokroku dalších kryptoprojektů a o kryptomakru. Každý napiš česky i anglicky. Obě jazykové verze
mají stejné datum, zprávy a odkazy na konkrétní zdroje.

## Co smíš měnit

Zapisuj **jen do složky `briefing/`** a jejích podsložek `alty/`, `krypto/`, `makro/`, `en/`, `en/altcoins/`, `en/crypto/` a `en/macro/`.
Složky `regulace/` a `en/regulation/` jsou archiv bývalé záložky, nic do nich nepiš ani je nemaž.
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
| Angličtina | Macro | `briefing/en/macro/latest.html` | `briefing/en/macro/YYYY-MM-DD.html` |
| Čeština | Cardano + Midnight | `briefing/latest.html` | `briefing/YYYY-MM-DD.html` |
| Čeština | Alty | `briefing/alty/latest.html` | `briefing/alty/YYYY-MM-DD.html` |
| Čeština | Krypto | `briefing/krypto/latest.html` | `briefing/krypto/YYYY-MM-DD.html` |
| Čeština | Makro | `briefing/makro/latest.html` | `briefing/makro/YYYY-MM-DD.html` |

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

- **Makro (kryptomakro):** celkový stav kryptotrhu a vlivy, které ho hýbou, za posledních 24 hodin.
  Jedno `<h2>` na každou oblast, vždy v tomto pořadí:
  - `<h2>Trh</h2>`: celková kapitalizace kryptotrhu, dominance BTC, objem obchodů, index strachu a chamtivosti.
  - `<h2>ETF a instituce</h2>`: denní čisté toky do spotových ETF na BTC a ETH, nákupy firem do treasury.
  - `<h2>Stablecoiny a likvidita</h2>`: celková zásoba stablecoinů a její změna, velké mince a pálení USDT a USDC.
  - `<h2>Deriváty</h2>`: otevřené pozice (open interest), funding rate, likvidace za 24 hodin.
  - `<h2>Makro a centrální banky</h2>`: rozhodnutí a výroky Fedu, ECB a ČNB, inflace a trh práce v USA,
    dolarový index, výnosy dluhopisů. Jen to, co se dne týká kryptotrhu.
  - `<h2>Týden dopředu</h2>`: termíny, které trh čeká (FOMC, CPI, velké odemykání tokenů, expirace opcí).
  - U každého čísla uveď zdroj a čas odečtu v SEČ, například „podle CoinGlass k 5:30“.
    Zdroje: CoinGecko nebo CoinMarketCap, Farside nebo vydavatelé ETF, DefiLlama, CoinGlass,
    federalreserve.gov, ecb.europa.eu, cnb.cz, bls.gov.
  - **Nepatří sem** cenové predikce, obchodní signály, rady co koupit nebo prodat, technický pokrok
    jednotlivých projektů (ten patří do Krypta) ani regulace (jen pokud přímo hýbe trhem, jednou větou).

  Nadpis českého vydání: `Denní kryptomakro – 2. prosince 2026`,
  anglického: `Daily crypto macro briefing – December 2, 2026`.

### Den bez novinek

Platí pro každou minci v Altech, každý projekt v Kryptu i každou kartu Makra:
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
