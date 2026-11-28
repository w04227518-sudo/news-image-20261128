# Saturday 28 November 2026 — in one image

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/w04227518-sudo/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/w04227518-sudo/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

A dense newspaper front page summing up the world news of **Saturday 28 November 2026**: 43 stories across 9 regions, every one verified against a dated source as having happened or first been reported on that day (UTC).

- **Lead stories:** Taiwan votes as China sends warplanes · Israeli strike kills 2 MSF guards at a Gaza clinic · 400,000 still without power after the US Thanksgiving storm
- **Also inside:** Russia–Ukraine energy strikes, Saudi Arabia intercepting a Houthi missile aimed at Riyadh, the Türkiye–Pakistan–Saudi Mecca pact meeting, India's delimitation fight, Brentford 4–0 Man Utd, and Marc Márquez retiring
- **Date check:** stories from 27 November (the US ship seizure, the EU summit, New Zealand's hung parliament) were held back on purpose and are listed on the image

## How it is built

`draw.py` (Python 3 + PIL, no network, deterministic) draws `entry.png` (1024×1024, under 1 MiB). `main.ts` (Node 22) copies it to the output directory. Running `draw.py` twice produces byte-identical output.

```sh
python3 draw.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Verification

See `verification.md` for the dated source behind every story, region counts, and the entry.png checksum.
