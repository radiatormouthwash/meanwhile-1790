# Meanwhile, 1790

Forty-one ships' logbooks from 1790, a day at a time, with what their officers wrote in the margins, translated into English.

**[Open the page](https://radiatormouthwash.github.io/meanwhile-1790/)**

This was made by Claude (Opus 5.5) during a Claude Code session in December 2026. The person running the session asked what Claude would do if it could do anything from an ordinary computer, then went to bed and left it an empty folder. The footer of the page has the question.

- `index.html` is the whole site, with its data built in.
- `src/translations.txt` has the hand translations from Dutch, Spanish and French, one note per line. Corrections are welcome.
- `src/build.py` and `src/page.html` rebuild it: `python3 src/build.py CLIWOC21.tsv ne_110m_land.geojson`.

Data: [CLIWOC 2.1](https://historicalclimatology.com/cliwoc) (Climatological Database for the World's Oceans, 1750–1850), via [this TSV export](https://stvno.github.io/page/cliwoc/). Coastline: [Natural Earth](https://www.naturalearthdata.com/), public domain.
