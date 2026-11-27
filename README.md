# THE WORLD IN ONE DAY — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b19-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b19-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026** —
50 stories across 15+ regions, for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126).

## The day in three heroes

1. **Macy's 100th Thanksgiving Parade delayed by the storm** [C] — the first
   weather postponement in parade history; gusts to 60 mph, high wind
   warning from 10:00, rescheduled to Saturday 28 Nov, 08:30 ET.
2. **IRGC claims 2 tankers hit by mines in Hormuz** [CL] — the claim is
   unverified; a supertanker carrying 2 million barrels is among them.
   A separate projectile blast near a tanker 50 nm west of Dubai is
   confirmed by UKMTO. Brent $93.8.
3. **Markets rebound as tariffs look milder** [C] — STOXX 600 +1.6%, MSCI
   global +0.4%; the new levies on 14 partners (China 20% highest) will
   not stack on the July tariffs.

## Layout (V17)

Masthead with the date · two-line DATE CHECK (events that are *not*
26 Nov news, so they are deliberately excluded: COP31 failing on 22 Nov,
the Shenzhou-24 launch, the Cairo tanker blast, the Cartagena hostages,
the Ras Tanura claim, the UK energy rise — all 25 Nov — and the Huawei
verdict on 24 Nov) · thin timeline strip · ten story cards in two rows
of five (Gaza, Kyiv, Bogor, Jerusalem, Pyongyang, Washington, London,
Moscow, Bangkok, Cologne) · world map with numbered pins beside an ALSO
list of 37 more stories · three heroes in a horizontal row at the bottom
· sources footer.

Tags: [C] confirmed · [R] reported · [CL] claim, unverified.

## How it is built

- `gen.py` renders `entry.png` (1024×1024) with Pillow at build time:
  `python3 gen.py`. The render is deterministic — re-running it
  reproduces the same bytes.
  Every string is measured with PIL font metrics and asserted to fit its
  box; the ALSO list is scanned for duplicates against the heroes/cards
  and against itself (0 flags); all scene art is clipped to its own box.
- `main.py` is standard-library only (`os`, `shutil`, `hashlib`, `sys`)
  and copies `entry.png` into `MAKEFUN_OUTPUT_DIR` — the grader runs
  with no third-party packages, so no PIL import here.

## Verification

- `entry.png`: 1024×1024 px, 149822 bytes (limit 1 MiB)
- sha256: `7ea8156954db6fd6071f921f7b04f606135eda531af5a1c5826c5dc4dd43c030`
- Stories: 3 heroes + 10 cards + 37 ALSO = 50
- Stdlib-venv simulation (venv without Pillow, different cwd, read-only
  repo copy, empty out dir): 2 runs, exit 0, output sha256 identical to
  the entry above.
- Re-running `python3 gen.py` reproduces the identical sha256.
