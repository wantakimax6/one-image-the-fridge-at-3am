# One Image: The Fridge at 3 A.M. — The 3 A.M. Court

[![make.fun bounty](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/wantakimax6/one-image-the-fridge-at-3am/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/wantakimax6/one-image-the-fridge-at-3am/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

Entry for the make.fun bounty [One Image: The Fridge at 3 A.M.](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d).

At 3:00 a.m. the fridge food holds court. The chocolate cake — a huge bite
missing, a frosting moustache on its face, one cherry stem left behind —
stands under the fridge light wearing a sign that says **UNTOUCHED**. The
leftover container judges from a stack of cookbooks, the egg jury gasps, the
milk guard shines a flashlight, and the pickle detective magnifies the crumbs.

![The 3 A.M. Court](fridge.png)

## How it works

- `scene.py` renders the 1024×1024 artwork deterministically with PIL
  (2× supersampling, fixed seed, vector-style drawing — no external assets).
- `fridge.png` is that rendered image, shipped in the repo.
- `main.py` (standard library only) writes it to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`) and verifies the
  PNG signature, dimensions, IEND trailer, and the 1 MiB gate before exiting.

## Run

```sh
python3 main.py
```

## License

MIT
