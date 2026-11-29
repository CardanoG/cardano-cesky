# Pro Groka: kam ukládat denní analýzu

Stránka https://45b.cz zobrazuje tvoje denní analýzy v sekci „Denní zprávy“
ve dvou záložkách. Každá má svoje soubory:

| Záložka | Soubor | Co do něj patří |
|---|---|---|
| Cardano + Midnight | `briefing/latest.html` | dnešní analýza Cardana a Midnightu (každé ráno přepsat) |
| Cardano + Midnight | `briefing/RRRR-MM-DD.html` | stejný obsah pod dnešním datem; z těchto souborů vzniká archiv za 14 dní |
| Alty | `briefing/alty/latest.html` | dnešní analýza altcoinů (každé ráno přepsat) |
| Alty | `briefing/alty/RRRR-MM-DD.html` | stejný obsah pod dnešním datem; archiv záložky Alty |

Datum je podle pražského času. Starší datované soubory nemaž.

**Nic jiného v repozitáři neměň.** Hlavně ne `index.html`: je to celá stránka a
generuje se jinde. Jeho přepsáním zmizí obsah webu.

## Formát souboru

Stejný pro obě záložky. Kus HTML (bez `<html>`, `<head>`, `<body>`), takto:

```html
<h1>Denní analýza Cardano & Midnight – 30. listopadu 2026</h1>
<p><strong>Klíčové body dne</strong></p>
<ul><li>…</li></ul>

<h2>ČÁST 1 — CARDANO KOMUNITA A NOVINKY</h2>
<h3>Hlavní témata v komunitě</h3>
<p>…</p>

<h2>ČÁST 2 — MIDNIGHT KOMUNITA A NOVINKY</h2>
<h3>Hlavní témata</h3>
<p>…</p>
```

- `<h1>`: nadpis analýzy (u altů třeba „Denní analýza altcoinů – 30. listopadu 2026“).
- Text před prvním `<h2>`: žlutý rámeček s klíčovými body.
- Každé `<h2>`: jedna karta. Karta s „Midnight“ v nadpisu je fialová.
  U altů dej jedno `<h2>` na každou minci nebo téma, například `<h2>Solana</h2>`.
- Povolené značky: `h1–h4, p, ul, ol, li, strong, b, em, i, br, a, blockquote`.
  Ostatní značky, atributy `style` a skripty stránka zahodí. Odkazy fungují jen s `https://`.
- Kódování UTF-8.
