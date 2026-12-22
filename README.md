# A Cat Working the Night Shift at a Convenience Store

[![make.fun](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![rank](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/rinu2347-max/cat-night-shift/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![reward](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/rinu2347-max/cat-night-shift/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)

![entry](entry.png)

3:00 AM at the Meow Mart. Mochi the orange cat is working the night shift
alone: mini vest on, name tag straight, one paw propping up a very sleepy
chin and the other paw parked on the barcode scanner while a can of tuna
slides away under the red scan beam. The wall clock and the register both
say 3:00, the neon OPEN sign glows in the dark window, snack shelves blaze
under the fluorescent lights, and the only customer is yawning over an
instant-ramen cup. The gag reads at thumbnail size: huge sleepy cat face,
scanner paw, tuna, 3 AM.

## Run

```bash
python3 main.py
```

Stdlib only (no Pillow): `main.py` draws the scene with simple vector shapes
into a pixel buffer, supersamples it, and writes a 1024x1024 PNG by hand
with `zlib`/`struct`. It writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` when
set, to `/output/` best-effort, and next to the script / in the working
directory, always exiting 0.
