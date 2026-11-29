# Zadání pro Groka: denní shrnutí na stránku Cardano česky

Každé ráno (do 7:00 pražského času) přepiš soubor **`sentiment.json`** v kořeni
tohoto repozitáře, větev **`main`**. Stránka https://cardanog.github.io/cardano-cesky/
ho sama načte a zobrazí v sekci „Dnes na X“. Nic jiného v repozitáři neměň.

Zpráva commitu: `Denní shrnutí z X RRRR-MM-DD`

## Co napsat

Tvoje vlastní analýza toho, co se za posledních 24 hodin na X řešilo kolem
**Cardana (ADA)** a kolem partnerské sítě **Midnight (NIGHT, DUST)**.

- Piš česky, věcně a neutrálně, krátkými větami.
- Hodnoť náladu komunity jako celek, ne jednotlivé hlasité účty.
- Ignoruj spam, boty, soutěže o kryptoměny, slibované airdropy a podvody.
- Žádné cenové cíle, předpovědi ani investiční rady.
- Události = konkrétní dění: vydání softwaru, hlasování a návrhy ve správě sítě,
  upgrady, výpadky, bezpečnostní incidenty, partnerství, listingy, konference.
- Nepotvrzené zprávy označ slovem „údajně“.
- U události uveď odkaz na konkrétní příspěvek na X ve tvaru
  `https://x.com/ucet/status/cislo`. Když přesný odkaz nemáš, dej prázdný
  řetězec `""`. Odkaz si nikdy nevymýšlej.
- Když se nic podstatného nestalo, napiš to do `summary` a `events` nech prázdné `[]`.

## Přesný formát souboru

```json
{
  "generated_at": "2026-11-30T05:30:00Z",
  "window": { "from": "2026-11-29", "to": "2026-11-30" },
  "model": "Grok",
  "chains": {
    "cardano": {
      "score": 1,
      "summary": "2 až 3 věty: co lidé řeší a proč je nálada taková.",
      "events": [
        {
          "title": "Krátký název události",
          "detail": "Jedna věta, co se stalo.",
          "url": "https://x.com/ucet/status/1234567890123456789"
        }
      ]
    },
    "midnight": {
      "score": 0,
      "summary": "…",
      "events": []
    }
  }
}
```

| Pole | Pravidlo |
|---|---|
| `generated_at` | čas vytvoření v UTC, formát ISO 8601 se `Z` na konci |
| `window` | sledované období (datumy RRRR-MM-DD) |
| `score` | celé číslo: `-2` výrazně negativní, `-1` spíš negativní, `0` neutrální nebo smíšená, `1` spíš pozitivní, `2` výrazně pozitivní |
| `summary` | nejvýš 500 znaků, bez odkazů a bez markdownu |
| `events` | nejvýš 4 položky, nejdůležitější první |
| `title` | nejvýš 90 znaků |
| `detail` | jedna věta, nejvýš 250 znaků |
| `url` | jen `https://x.com/…/status/…`, jinak `""` |

Soubor musí být platný JSON v kódování UTF-8. Stránka zobrazuje text jen jako
prostý text: HTML ani markdown se nevykreslí. Když je shrnutí starší než dva dny,
stránka upozorní čtenáře, že aktualizace chybí.
