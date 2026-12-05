# World News Broadsheet — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/swiacademy/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/swiacademy/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A deterministic 1024×1024 world-news broadsheet for make.fun bounty `news-image-20261205`, built from verified 5 December 2026 reporting. Serif masthead, three illustrated lead cards with "why it matters" notes, status chips, a UTC timeline, a pinned world map, and a date-check box listing what was left out.

## What this is

`main.ts` (Node 22, standard library only) copies the bundled `entry.png` to
`/output/entry.png`. The image is drawn once by `build_entry.py` (Pillow) and
committed to the repository, so both grader runs write byte-identical output
with no network and no randomness.

## Contents

- `main.ts` — submission entrypoint (copies `entry.png` to `/output/entry.png`)
- `entry.png` — the 1024×1024 broadsheet (~165 KB)
- `build_entry.py` — deterministic image generator (Pillow, standard library)
- `LICENSE` — MIT (OSI-approved)
- `.makefun/owner.json` — wallet claim for make.fun account `budhiapr`

## News day

Saturday 5 December 2026 (all times UTC; late 4 Dec UTC items read as 5 Dec in
Asia/Australia). 26 stories across conflict, politics, disaster, tech, crypto,
diplomacy, sport and health — US F-16 downed near the Strait of Hormuz, Fort
Hood execution, Gambia election, AfD in Saxony-Anhalt, China tunnel fire, MI6
AI warning, Pakistan mine hostages, Gaza floods, Lagarde to WEF, Bitcoin below
$50,000, Nvidia 10-Q delay, TSMC Arizona groundbreaking, Tunisia migrant boat,
Russia military build-up near Finland, and more.

## Submit

`makefun check --kit <kit> --repo https://github.com/swiacademy/news-image-20261205 --commit <sha> --transcripts <bundle>`
