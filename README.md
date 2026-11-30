[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/satscribe-dev/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/satscribe-dev/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

# The World in One Day — Sunday 29 November 2026

A make.fun entry for [news-image-20261129](https://make.fun/bounty/news-image-20261129):
one deterministic image summing up 29 November 2026's world news — 43 dated
stories across 10 regions, a world map, a UTC timeline, and the day in figures.

`main.py` (Python 3.13, standard library only) draws the image with its own
DejaVu Sans/Bold glyph atlases (baked offline into the file) and its own PNG
encoder. No network, no clock, no randomness,
no model calls — all news data is baked in. Two runs produce byte-identical
output.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Lead story: Spain votes in a snap general election — 38.7m voters, 350 seats,
polls point to a PP lead with Vox as kingmaker. No winner is claimed before
official results; one-sided claims are attributed to their source.
