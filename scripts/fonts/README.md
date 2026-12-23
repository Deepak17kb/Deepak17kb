# Fonts

The README's images embed three typefaces, the same ones FinSight uses. Each is a modified version of a font from
Adobe's Source family, renamed as the licence requires: "Source" is a Reserved Font Name.

| File | Name here | Based on | What was changed |
|:--|:--|:--|:--|
| `ledger-serif-latin.woff2` | Ledger Serif | Source Serif 4 | weights 600–900 kept, optical size fixed at 40, Latin subset |
| `ledger-sans-latin.woff2` | Ledger Sans | Source Sans 3 | weights 400–700 kept, Latin subset |
| `ledger-mono-latin.woff2` | Ledger Mono | Source Code Pro | weights 400–700 kept, Latin subset |

Copyright Adobe (www.adobe.com), with Reserved Font Name "Source". All three are licensed under the SIL Open Font
License, Version 1.1 ([openfontlicense.org](https://openfontlicense.org)). Each file keeps Adobe's copyright,
trademark and licence records; only the family names were changed. `scripts/theme.py` cuts each one down further, to
the glyphs a single image draws, and those cut-down copies carry the same records.

The subsets cover Basic Latin, Latin-1, common punctuation, the rupee sign, arrows and a few shapes (▲ ▼ ■). A
circular arrow such as ↻ is not in them, so the images draw it as a path.
