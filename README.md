[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/fadliferdian74-lgtm/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/fadliferdian74-lgtm/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# The World on One Page — Sunday 29 November 2026

A broadsheet front page summing up Sunday 29 November 2026's world news in
one image, built for make.fun competition
[news-image-20261129](https://make.fun/c/news-image-20261129).

![entry](entry.png)

## What it shows

- **13 illustrated stories** — Spain's snap election, the Tesla–SpaceX merger
  talks, the Gaza stabilisation force pilot, Russian strikes on Ukraine,
  OPEC+'s failed quota deal, Italy's fourth straight Davis Cup, Antonelli's
  Qatar GP win, Fernández's Valencia GP win, Pakistan's troop deployment to
  Saudi Arabia, the Myanmar and Afghanistan strikes first reported Sunday,
  Storm Argos, and the Cygnus XL launch — each with its sources printed
  directly beneath it.
- **The Day in UTC** — a timeline using only verified times and coarse
  day-parts (no invented hours).
- **The Day in Numbers** — six big numbers from the day.
- **Where It Happened** — a dot-grid world map with numbered pins for the
  13 illustrated stories.
- **Also On** — stories 14–38 as numbered one-liners, each with its sources.
- **Date Check** — the stories deliberately left out: first reported earlier
  than 29 November, or not yet happened.

## Verification

Every story on the page was first reported on Sunday 29 November 2026 (in
any timezone), and every story is verified by at least two independent
credible sources — the sources are printed on the page beneath each story.
Events that happened on Saturday 28 November but were first reported on
Sunday are worded as first reported Sunday, never as happening on the 29th.
Claims are worded as claims ("Iran says…", "residents say"); nothing
unsigned is presented as agreed. A wire carried by two outlets counts as
one source.

## How it was built

`build.py` holds the story data, the flat hand-drawn SVG scene functions and
the page layout; it renders `page.svg` and downscales it to `entry.png`
(1024×1024, under 1 MiB) with cairosvg. The illustration grammar follows
our news-image illustration kit (cream paper, ink, editorial red, tinted
shadows, dot-grid world map from public-domain Natural Earth data), but
every scene and the whole layout were authored fresh in this session for
this day's stories. `map-dots.json` is the dot grid for this entry's map
projection, generated from the Natural Earth 110m land data.

## Run

```sh
# rebuild the image (needs cairosvg + Pillow, e.g. the kit venv)
~/workspace/news-image-kit/venv/bin/python build.py

# the graded entrypoint: copies entry.png to the output directory
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Limitations

The small-print one-liners are legible at full size (1024 px) but become
texture at thumbnail size; the broadsheet's main stories, strips and map
are what carry the page at a glance.
