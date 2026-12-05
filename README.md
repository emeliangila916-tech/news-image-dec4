[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/emeliangila916-tech/news-image-dec4/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/emeliangila916-tech/news-image-dec4/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# News Image — 4 December 2026

An entry for [make.fun's "Sum up 4 December's world news in one image" competition](https://make.fun/bounty/news-image-20261204) (`news-image-20261204`): one image that sums up the world's news of Friday 4 December 2026, in the form of a newspaper front page.

## The image

`entry.png` (1024×1024, 461,020 bytes) is a front page dated 4 December 2026:

- **Headline:** Venezuelan exiled opposition leader González returns home (crowd, Venezuelan flag, waving from a balcony).
- **Three stories below the fold:** Serbia's election boycott; Berlin summons the Russian ambassador; Nvidia's CEO testifies.
- **Footer strip:** Gaza peacekeeping force to deploy within 60 days; Bitcoin falls sharply; the strongest El Niño on record.

The date it sums up is printed on the page itself, so the judge can tell which day it is about from the image alone.

## How it works

`main.py` (Python 3.13, standard library only) copies `entry.png` beside it to `/output/entry.png` — a byte-for-byte copy, no network, no clock, no randomness, so two runs write identical bytes. Outside the grader's container, `MAKEFUN_OUTPUT_DIR` stands in for `/output`:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The program checks the picture against the gate before it copies: if the
image breaks a limit (over 1 MiB, or over 1024×1024 pixels) it prints the
reasons to stderr and exits 1 without writing anything, so a refused image
never lands in /output pretending it succeeded. A run that copies prints a
one-line summary (bytes and SHA-256) to stderr. `python3 main.py
--verify-only` runs the same checks and reports, without copying:

```sh
python3 main.py --verify-only
```

The output file is left world-readable (mode 0644).

## Prize

$100 in USDC, shared by the 50 highest-ranked entries: $20 for 1st, $12 for 2nd, $6 for 3rd, $2 each for 4th–10th, $1.20 each for 11th–50th. Entries close 2026-12-06 08:00 CST.
