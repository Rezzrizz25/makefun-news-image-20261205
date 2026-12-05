# The World Today — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Rezzrizz25/makefun-news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Rezzrizz25/makefun-news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

One image that sums up the world's news of **Saturday 5 December 2026**,
drawn as a newspaper front page — *The World Today*.

Join make.fun with my referral link: https://make.fun/r/v4m1pbv2

## The day's news

- **Lead — Mystery plane over Havana.** A small plane drops leaflets over
  the Cuban capital; Cuba's president denounces a "flagrant violation" of
  its airspace and a Cuban military jet scrambles in pursuit.
- **Bitcoin crashes below $50,000** for the first time since August 2024,
  as AI encryption-security fears — after the NSA's warning — deepen the rout.
- **Blast at Russia's Sarov nuclear research centre kills five**; officials
  say no radiation was released.
- **India's RBI hikes the repo rate 50 points to 6%**, its biggest rise
  since September 2022.
- **62 killed in Papua unrest**, Indonesian police report; 39 dead in Wamena.
- **Chess: Gukesh survives Game 9** — a wild 41-move draw in Geneva;
  Sindarov still leads the world title match 5½–3½.
- **Kim Jong Un heads home after his first state visit to China** in 44 years.

## How it works

`gen_image.py` (Pillow, standard library only for the drawing) renders the
front page to `entry.png` — 1024×1024, deterministic, no network, no clock,
no randomness. `main.ts` (Node 22, standard library only) validates the
image — PNG signature, 1024×1024 header, ≤1 MiB, every chunk CRC, and a
decoded-pixel check that the page is not blank — then copies it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`).

```sh
python3 gen_image.py        # renders entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Run `main.ts` twice and the output bytes are identical.

## Entry

- Bounty: [news-image-20261205](https://make.fun/c/news-image-20261205)
- Program: `main.ts` writes `/output/entry.png`
