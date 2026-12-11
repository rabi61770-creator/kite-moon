# Review — The Kite Who Wanted the Moon

## How it was checked

- `npx hyperframes check --json`: **0 errors** (lint, runtime, motion and contrast all pass). Remaining warnings are the intentional foreground garland / looping rain strips (overflow beyond the frame edge, by design) and duplicate-media notes for repeated patch sprites; `data-layout-allow-overflow` was added to the s4 garland/rain strips.
- The layout checker also reports 49 findings: 39 `escaped_container` (false positives for rig parts built by JavaScript at runtime), 8 `container_overflow` (intentional off-canvas elements: s1 cf/cm, s2 world/garland, s6 bcam/garland, s4 garland/gar2/sky, s5 flat) and 2 `canvas_covered` (#root's near-black background matches the page background, so no visual effect) — none are errors.
- `npx hyperframes snapshot` at 33 timestamps across all seven scenes, then numeric analysis of every frame (brightness per third, red-kite mask + bounding box, moon/light-source centroid, dark-text bands) — used because this session has no image input, so frames were judged by measurement rather than by eye.
- Audio: VO stems normalised to −18 LUFS, music bed at −0.22 gain, per-scene stems 0.38–0.55; each VO slot trimmed to its exact stem length.

## Blocking verified by measurement

| time | expected | measured |
|---|---|---|
| 0.2 s | black before the sky sheet drops | near-black frame |
| 3–6 s | title letters dropping/held, red tissue fill | red title band grows from one letter to the full three-line block, then exits right at 5.5 s |
| 10–20 s | rooftop, Meera, Laal red on kraft | kite red bbox centre-left, roof plate fills the lower half |
| 26–31 s | night roof, moon top-right, small kite | mean luminance drops to ~69, moon centroid (1508, 361) top-right |
| 36–49 s | storm grey, lightning flash, rain | luminance 80–89 flat, flash frame at 41.2 peaks to 255 |
| 52.5 s | lane after rain, torn kite on the ground | wet lane at mean 62 / max 140 (readable dim blue night, warm pool from the bulb), red kite low centre |
| 58–67 s | interior repair, patches, mirror | large red kite centre, patch sprites appearing one beat at a time |
| 71.5 s | s6 opening: aerial village + puddle moons | dim wet lane (mean 72), puddle-moon (foil) pixels in the left half (x 151–556, y 615–1013); kite/red action by 76 s |
| 78–83 s | roof, moon, kite eyes close-up | moon centroid (1418, 362), red kite large |
| 88.5 s | s7 diorama: moon top-right, seated pair in box window | moon disc silver (170–225 lum) at x 1250–1600, y 130–420; content spread across the box window (x 300–1620, y 150–930) |
| 89–91 s | seated pair + moon wink | moon disc (silver, 170–225 lum) at 1250–1600 x, 130–420 y; wink box texture changes for exactly two frames at 90.00–90.08 then reverts |
| 93–94.5 s | closed cardboard lid + last line | identical static frames, bright cardboard, dark text band centred |

## Deliberate deviations from the brief

- The supplied paper-cutout photo could not be opened in this session (no image input). All cutouts were built from the written style bible: five layers, torn vs scissor edges, brass pins, face swaps, the stated palette.
- The kite's tail carries six paper bows (alternating yellow / newsprint / blue / plain / green) so it reads as a cut-paper chain rather than a ribbon.
- Storm slow-motion is exactly 1 s at 6 fps (i.e. every 4th frame held) then snaps back to 24 fps.

## Defects found by measurement and fixed

- **s7 moon at the wrong place.** The moon and wink images had no `position: absolute` inside `#s7-cam`, so they fell into normal flow and stacked at the top-left corner of the frame. Added `#s7-cam > img { position: absolute; display: block; }`; the disc now sits top-right as the light source, as the style bible requires (verified: moon region at 88.5 s reads silver, mean 168 / max 242).
- **s5 first second too dark.** The night-wet-lane wash started at 0.9 opacity and took 2.2 s to clear (frame mean 30). It now starts at 0.46 and clears in 1.6 s, and the hanging-bulb glow ramps in from 45 % (fromTo, 2.0 s, from 0.2 s) — frame mean 62, highlight 140 at 52.5 s.
- **s6 aerial opening flat.** The village plate was graded up (brightness 1.28) so the puddle moons pop against a lit village rather than a black plate; at 71.5 s the puddle moons are now visible in the left half.
- **index.html missing `data-fps`.** The root host had no frame-rate metadata; added `data-fps="24"` so the composition renders at 24 fps (1920×1080, 95 s).
- **s4 intentional overflow flags.** Added `data-layout-allow-overflow` to `#s4-garland`, `#s4-gar2` and the `#s4-rain` strip so the checker stops flagging the deliberate out-of-frame storm strips.
