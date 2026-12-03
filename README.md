# news-image-20261203 v4 — "The World in One Day"

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v4/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v4/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for the [make.fun bounty "Sum up 3 December's world news in one image"](https://make.fun/bounty/news-image-20261203) ($100 in USDC).

A newspaper front page summing up Thursday 3 December 2026 in one image:
**40 verified stories, 9 regions, 28 drawn scenes** (3 pictured leads +
25 pictured briefs + 12 one-liners). Built on the v2 front page (35 stories,
rank 73) by promoting the 5 most consequential missing threads to full
brief cards — the 25-killed daytime strikes on Ukraine, the Kharkiv
bus-station strike, Eisenkot's government, the Senate's second Epstein
bill, and the UNESCO listing that adds South-East Asia as the 9th region —
without repeating v3's one-liner densification, which regressed the entry
(rank 73 → 295).

## The image

- Navy masthead: **THURSDAY 3 DECEMBER 2026**, with the day's three top
  stories as a subline and a region chip per region.
- Three pictured leads: Kim's armoured train into Beijing, Warren Buffett
  dies aged 96, the M7.5 Aleutian quake — each with a drawn scene, a
  WHY IT MATTERS line and a named source.
- A six-number stats strip (96 · 7.5 · 224 · 363 · $96+ · 419), each tied
  to a pictured story.
- "THE DAY IN TWENTY-FIVE": 25 brief cards, each with its own drawn scene,
  headline, deck, source and CONFIRMED/REPORTED badge.
- "ALSO TODAY": 12 one-liners, capped at v2's size.
- A pin map (world + "EUROPE & THE MED" inset) and a DATE CHECK box that
  catches items that are not 3 December news — including a correction to
  v3's Kyiv dating: the British ambassador's residence was hit on 1 Dec
  (5 killed in Kyiv), while the 25-killed daytime strikes were 2 Dec,
  first reported 3 Dec.

All 28 scenes are drawn in code. No AI images, no network at runtime.

## How to run

```sh
python3 build.py   # renders entry.png (1024x1024, deterministic)
python3 main.py    # copies entry.png to $MAKEFUN_OUTPUT_DIR (default: out/)
```

Verify determinism:

```sh
rm -rf /tmp/out1 /tmp/out2 && mkdir -p /tmp/out1 /tmp/out2
MAKEFUN_OUTPUT_DIR=/tmp/out1 python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/out2 python3 main.py
md5sum /tmp/out1/entry.png /tmp/out2/entry.png entry.png
```

Requirements: Python 3.13, Pillow (the renderer imports only `PIL` plus
the standard library). DejaVu fonts from the system font directories.

## Files

- `main.py` — entry point (stdlib only; copies `entry.png` to the output dir)
- `build.py` — the renderer (stdlib + Pillow; every headline, deck, source
  and pin distance is measured and asserted in code)
- `entry.png` — the front page (1024×1024, ≤ 1 MiB)
- `stories.md` — the full verified story list with a named source per story
- `LICENSE` — MIT
