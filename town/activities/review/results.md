# Results of the simulated player

Written by `csharp/test`; do not edit. Every activity was played by a program on the real roads of the map, not by a person and not in Unity.

**Careful** keeps to 92 percent of the speed limit, brakes softly and waits at red lights. **Hurried** drives at 130 percent, corners hard, hits something every 110 s and learns from failing. *Way there* is the time from the start to the end of the first step, from Cherry Lane or from the giver; *length* is everything after it. Activities with drawn places: mean of 12 draws, shortest to longest in brackets.

| activity | kind | steps | way there, min | length careful, min | length hurried, min | by wheel, km | on foot, m | stars careful / hurried | retries hurried | tightest timer, careful | hour of the game, careful |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|---|---|
| Forty-One Years Overdue (`overdue`) | favour | 7 | 0.7 | 6.8 | 4.7 | 4.8 | 13 | 3 / 1 | 0 | no timer | 10:00 to 10:57 |
| The Lease Ends at Noon (`couch`) | favour | 9 | 6.0 | 6.3 | 4.6 | 7.1 | 111 | 3 / 2 | 0 | 73 % used, `first` | 10:00 to 11:32 |
| Last Slice Standing (`slice`) | job | 4 | 0.1 | 8.7 (6.2–13.0) | 6.1 (4.4–9.1) | 4.8 | 8 | 3 / 3 | 0 | 85 % used, `swap` | 21:00 to 21:48 |
| October Is Mine (`leaves`) | job | 4 | 7.7 | 17.7 | 11.5 | 9.7 | 1334 | 2 / 3 | 0 | no timer | 10:00 to 13:10 |
| The Commodore's Egg Timer (`railtrail`) | race | 5 | 0.0 | 6.8 | 5.4 | 2.5 | 8 | 2 / 3 | 0 | 82 % used, `south` | 10:00 to 10:52 |
| Somewhere to Put It (`gameday`) | job | 4 | 6.0 | 6.5 (4.6–9.3) | 4.7 (3.3–6.7) | 6.0 | 411 | 3 / 2 | 0 | 70 % used, `hunt` | 10:00 to 11:20 |
| Fourteen Crates of Trust (`squash`) | job | 6 | 11.6 | 7.6 | 5.1 | 14.1 | 55 | 3 / 2 | 0 | 66 % used, `drive` | 10:00 to 12:24 |
| Slow Is a Speed (`shine`) | favour | 4 | 6.4 | 3.8 | 2.9 | 5.8 | 0 | 3 / 2 | 0 | 50 % used, `rain` | 10:00 to 11:16 |
| A Short Cut, Briefly (`stuck`) | favour | 8 | 6.0 | 10.7 | 8.1 | 10.2 | 241 | 3 / 2 | 0 | no timer | 18:30 to 20:36 |
| The History of Getting Lost (`professor`) | favour | 4 | 0.2 | 4.0 | 4.0 | 0.0 | 330 | 3 / 3 | 0 | no timer | 10:00 to 10:32 |
| You're Not My Ride (`rides`) | job | 8 | 6.8 | 13.2 (9.5–15.5) | 8.6 (5.9–10.2) | 12.2 | 0 | 3 / 3 | 0 | no timer | 10:00 to 12:28 |
| Jasper's Best Way (`shortcut`) | race | 3 | 10.9 | 5.4 | 3.0 | 10.1 | 0 | 3 / 2 | 0 | no timer | 10:00 to 12:02 |
| The Last Bus Is a Feeling (`nightbus`) | mission | 13 | 7.3 | 15.2 | 13.3 | 10.8 | 127 | 3 / 1 | 1 | no timer | 23:00 to 1:15 |
| The Duchess Is Missing (`gourd`) | mission | 13 | 12.0 | 14.0 | 10.0 | 17.3 | 137 | 3 / 2 | 0 | 68 % used, `hadley` | 10:00 to 13:15 |
| Three Campuses, One Spoon (`hunt`) | mission | 8 | 9.1 | 17.1 | 11.7 | 13.1 | 804 | 2 / 3 | 0 | 70 % used, `octagon` | 15:30 to 17:28 |
| The Long Table (`longtable`) | mission | 13 | 0.7 | 11.0 | 8.0 | 5.8 | 375 | 3 / 3 | 0 | 41 % used, `common` | 16:30 to 18:51 |

## Failing, quitting, saving

*Ways to fail*: every condition of every step, the clock, everybody who can be hurt and every vehicle that can be wrecked, each brought about once; then retry from the checkpoint and on to the end. *Quits*: at each step on arrival, after three seconds, after a failure and after a retry. *Saves*: at each step into a new engine, then on to the end.

| activity | ways to fail | failed, retried, finished | quits, all clean | saves, all finished |
|---|--:|--:|--:|--:|
| `overdue` | 13 | 13 | 25 | 7 |
| `couch` | 36 | 36 | 35 | 9 |
| `slice` | 21 | 21 | 16 | 4 |
| `leaves` | 9 | 9 | 15 | 4 |
| `railtrail` | 14 | 14 | 19 | 5 |
| `gameday` | 6 | 6 | 13 | 4 |
| `squash` | 14 | 14 | 23 | 6 |
| `shine` | 8 | 8 | 14 | 4 |
| `stuck` | 15 | 15 | 32 | 8 |
| `professor` | 10 | 10 | 15 | 4 |
| `rides` | 22 | 22 | 32 | 8 |
| `shortcut` | 5 | 5 | 10 | 3 |
| `nightbus` | 65 | 65 | 52 | 13 |
| `gourd` | 66 | 66 | 52 | 13 |
| `hunt` | 7 | 7 | 21 | 8 |
| `longtable` | 52 | 52 | 51 | 13 |
| all | 363 | 363 | 425 | 113 |

## One autumn from a new game

The careful player answers every message at once and visits the people who stand in town: 5.0 hours.

```
   1 min  message: Hattie Crumhorn
   9 min  done  1: Forty-One Years Overdue (7.8 min, 3 stars, 50 dollars)
  20 min  done  2: Last Slice Standing (10.7 min, 1 stars, 96 dollars)
  32 min  done  3: The Commodore's Egg Timer (6.9 min, 2 stars, 126 dollars)
  47 min  done  4: The History of Getting Lost (4.2 min, 3 stars, 156 dollars)
  50 min  message: Wilhelmina Puddifoot
  75 min  done  5: October Is Mine (25.1 min, 2 stars, 236 dollars)
  77 min  message: Tansy Kettlewhip
  93 min  done  6: You're Not My Ride (15.3 min, 3 stars, 311 dollars)
  95 min  message: Gil Fiddlestick
 114 min  done  7: A Short Cut, Briefly (18.4 min, 3 stars, 356 dollars)
 116 min  message: Jasper Wobbleton
 129 min  done  8: Jasper's Best Way (13.1 min, 3 stars, 406 dollars)
 132 min  message: Lindqvist Oats
 152 min  done  9: The Last Bus Is a Feeling (20.6 min, 3 stars, 606 dollars)
 157 min  message: Posy Marrowfat
 176 min  done 10: Fourteen Crates of Trust (19.1 min, 3 stars, 696 dollars)
 178 min  message: Marnie Quillfeather
 191 min  done 11: The Lease Ends at Noon (12.1 min, 3 stars, 776 dollars)
 193 min  message: Pim Gallowglass
 201 min  done 12: Somewhere to Put It (7.8 min, 2 stars, 811 dollars)
 203 min  message: Nell Snickerby
 214 min  done 13: Slow Is a Speed (10.3 min, 3 stars, 871 dollars)
 220 min  message: Posy Marrowfat
 242 min  done 14: The Duchess Is Missing (21.4 min, 3 stars, 1121 dollars)
 244 min  message: Cosmo Dandelion
 267 min  done 15: Three Campuses, One Spoon (22.9 min, 2 stars, 1221 dollars)
 273 min  message: Hattie Crumhorn
 298 min  done 16: The Long Table (24.8 min, 3 stars, 1421 dollars)
```

## Engine

- Memory per step: 0 bytes over 145046 steps of all activities and 20000 idle ones.
- Damaged saves: 10586 tried, no exception; none with a wrong checksum was taken.
- Random input, including NaN and infinity: 1200000 steps, nothing out of range.
- Loader: 25 wrong activity files, all refused with file and reason; 1500 real files with random damage, loaded or refused, no other exception.
- Failed checks: 0.
