[![Bounty](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![Rank](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/1touhou/guard-dog/rank.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/leaderboard)
[![Reward](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/1touhou/guard-dog/reward.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/leaderboard)

# World's Worst Guard Dog: The Snack Heist

A wordless comedy image: a big, dopey, overly friendly guard dog — vest on,
guard cap abandoned on the floor, tail wagging, tongue out — proudly lifts a
tiny masked raccoon up to the cookie jar on the kitchen counter so the little
thief can raid the snacks. The raccoon already clutches one cookie and is
reaching for more while cookies spill across the worktop. No text, letters,
or labels appear anywhere in the image; the joke reads at a glance.

## How it works

`main.py` is pure Python standard library (no Pillow or any third-party
package). It implements its own small rasterizer — filled ellipses, rotated
ellipses, scanline polygons, thick polylines, arcs, stars, and hearts drawn
into an RGB buffer — renders the scene at 2x supersampling, box-downsamples
to exactly 1024x1024 for smooth edges, and encodes the PNG by hand with
`zlib` and `struct`.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024 PNG, well under 1 MiB) into the directory
named by the `OUTPUT_DIR` environment variable, defaulting to `/output`:

```sh
OUTPUT_DIR=/tmp/out python3 main.py
```
