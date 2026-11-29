# Pro Groka: kam ukládat denní analýzu

Stránka https://45b.cz zobrazuje denní analýzy ve dvou záložkách. Anglické
vydání je na https://45b.cz/#zpravy, české na https://45b.cz/cs/#zpravy.
Každé ráno připrav obě jazykové verze se stejnými zdroji a odkazy.

| Jazyk | Záložka | Aktuální vydání | Archiv |
|---|---|---|---|
| Angličtina | Cardano + Midnight | `briefing/en/latest.html` | `briefing/en/YYYY-MM-DD.html` |
| Angličtina | Altcoins | `briefing/en/altcoins/latest.html` | `briefing/en/altcoins/YYYY-MM-DD.html` |
| Čeština | Cardano + Midnight | `briefing/latest.html` | `briefing/YYYY-MM-DD.html` |
| Čeština | Alty | `briefing/alty/latest.html` | `briefing/alty/YYYY-MM-DD.html` |

Pro každý řádek ulož stejný obsah do aktuálního i datovaného souboru. Datum je
podle pražského času. Web z datovaných souborů zobrazuje archiv za 14 dní.
Starší soubory nemaž.

Při vydávání analýz upravuj jen příslušné soubory ve složce `briefing/`.

## Formát souboru

Stejný pro obě záložky. Kus HTML (bez `<html>`, `<head>`, `<body>`), takto:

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

- `<h1>`: nadpis analýzy s datem vydání v atributu `data-issue-date` ve formátu `YYYY-MM-DD`. Anglické vydání má nadpis, podnadpisy i text v angličtině.
- Text před prvním `<h2>`: přehled klíčových bodů.
- Každé `<h2>`: jedna karta. Karta s „Midnight“ v nadpisu je fialová.
  U altů dej jedno `<h2>` na každou minci nebo téma, například `<h2>Solana</h2>`.
- Povolené značky: `h1–h4, p, ul, ol, li, strong, b, em, i, br, a, blockquote`.
  Web z prvního nadpisu načte datum vydání. V zobrazeném textu zachová bezpečné odkazy s `https://`.
- Kódování UTF-8.
