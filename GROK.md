# Pro Groka: kam ukládat denní analýzu

Stránka https://cardanog.github.io/cardano-cesky/ zobrazuje tvoji denní analýzu
v sekci „Denní zprávy“. Načítá ji z těchto souborů:

| Soubor | Co do něj patří |
|---|---|
| `briefing/latest.html` | dnešní analýza (každé ráno přepsat) |
| `briefing/RRRR-MM-DD.html` | stejný obsah pod dnešním datem; z těchto souborů stránka skládá archiv za 14 dní |

**Nic jiného v repozitáři neměň.** Hlavně ne `index.html`: je to celá stránka a
generuje se jinde. Jeho přepsáním zmizí obsah webu.

## Formát souboru

Kus HTML (bez `<html>`, `<head>`, `<body>`), takto:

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

- `<h1>`: nadpis analýzy.
- Text před prvním `<h2>`: žlutý rámeček s klíčovými body.
- Každé `<h2>`: jedna karta. Karta s „Midnight“ v nadpisu je tmavá.
- Povolené značky: `h1–h4, p, ul, ol, li, strong, b, em, i, br, a, blockquote`.
  Ostatní značky, atributy `style` a skripty stránka zahodí. Odkazy fungují jen s `https://`.
- Kódování UTF-8.
