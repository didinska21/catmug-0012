# Paw Still On The Mug — "Gravity Did It."

[![make.fun · u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![make.fun rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/didinska21/catmug-0012/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![make.fun reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/didinska21/catmug-0012/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

One square picture for the make.fun bounty **The Cat Clearly Did Not Knock
Over That Mug**: a calm orange tabby with a tilted halo sits beside a
freshly tipped coffee mug, wearing its most innocent face and insisting
"GRAVITY DID IT. I WAS NEVER HERE." — while one paw is still resting on
the mug, dripping coffee.

## The evidence (all of it attached to the cat)

- One paw is **still on the tipped mug**, soaked and dripping coffee.
- A trail of **coffee paw-prints** leads from the spill straight to the cat;
  its hind paw and tail tip are coffee-stained, and a drop hangs from its chin.
- Its **wall shadow replays the push** — silhouette paw shoving the mug over.
- A shocked **witness dog points** at the culprit.
- The **kitchen camera is rolling**: REC, 07:42:13.
- The cat's defence, in full: gravity did it; it was never here. The tilted
  halo and the pupils slid as far from the mug as they go sell the act.

## How it runs

`main.py` is 100% standard-library Python (no Pillow, no network,
deterministic). It rasterises the scene with a small scanline renderer at
2x supersampling, box-downsamples, and writes a 1024x1024 PNG to
`/output/entry.png`:

```sh
python3 main.py
```

Set `ENTRY_OUT` to write somewhere else for a local preview.
