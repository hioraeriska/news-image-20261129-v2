[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/hioraeriska/news-image-20261129-v2/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/hioraeriska/news-image-20261129-v2/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# THE WORLD IN ONE DAY — Sunday 29 November 2026

One image that sums up the world's news of Sunday 29 November 2026: a
map-first atlas edition with 48 dated stories from 11 regions — not a
text grid. A numbered world map leads the page, with a hero trio, a
chronology spine, and a dated story list below.

- **Hero:** Spain's right wins 186 of 350 — PP 132, PSOE 116, Vox 52;
  Sánchez concedes, Feijóo to be prime minister.
- **Second lead:** the IRGC claims three tankers hit mines in Hormuz —
  unverified, no ships named; Brent holds near $97.
- **Third lead:** Zelenskyy offers a front-line ceasefire, "a very big
  compromise", and rejects a deal that makes Kyiv pay.
- **Across the map:** Ebola deaths pass 6,000 in Congo, an M7.4 quake
  rocks the Aleutians, Taiwan votes nuclear back, Switzerland eases arms
  exports 54.3%, Shenzhou-23 lands Pakistan's first astronaut — plus 39
  more dated stories, every one dated 29 November 2026 (local time where
  shown) or first reported that day, with a date-check audit in the footer.

## How it works

`render.py` (Python 3, Pillow, no network) draws the front page and writes
`entry.png` (1024×1024 PNG). `main.ts` (Node 22, no dependencies, no
network) copies that image to `$MAKEFUN_OUTPUT_DIR/entry.png`. The output
is fully deterministic: two runs produce byte-identical files.

```sh
python3 render.py
MAKEFUN_OUTPUT_DIR=output node main.ts
```

## Sources

AP · Reuters · AFP · BBC · Al Jazeera · Xinhua · USGS · Swiss Federal
Chancellery. Claims are labelled as claims where unconfirmed.
