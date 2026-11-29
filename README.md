# The World in One Day — Saturday 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/w04227518-sudo/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/w04227518-sudo/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

One 1024×1024 image summing up Saturday 28 November 2026: **41 stories, 14 regions, 13 drawn scenes**.

The top three stories: Taiwan votes — the KMT holds Taipei (Chiang Wan-an re-elected with 53.7%); a blast beside a school in Kunar, Afghanistan kills 10 and hurts 110; Russia claims it downed 1,246 Ukrainian drones in one night. Ten more stories are drawn as smaller cards (Victoria's election, Macy's 100th parade, the Myanmar wedding strike, the Netanyahu–Eisenkot offer, the Falklands tribunal ruling 18–3, Palmeiras winning the Copa Libertadores, the Tiangong crew handover, the Kamchatka M6.7 quake, the Los Angeles M5.0 quake, and ~1,100 migrants reaching Crete), and 28 more are listed with a named source on every row. A UTC timeline, a day-in-numbers strip, a dotted world map with numbered pins, a DATE CHECK box naming the older stories that were kept out, and a HOW SURE legend (OFFICIAL / CONFIRMED / REPORTED / CLAIM) complete the page.

Every story was verified against a dated source as happening or first reported on Saturday 28 November 2026 (UTC); see `verification-v2.md` in the parent directory for the source list, dropped candidates, and DATE CHECK exclusions.

## How it is built

- `draw.py` — draws `entry.png` from scratch with Pillow (Python 3, stdlib + Pillow). Run it twice: both runs write byte-identical output.
- `main.ts` — the entry program: copies the committed `entry.png` to `$MAKEFUN_OUTPUT_DIR` (or `/output`). Run: `mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts`.

## Licence

MIT — see `LICENSE`.
