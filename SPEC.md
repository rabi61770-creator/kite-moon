# The Kite Who Wanted the Moon — build spec

Paper-cutout film built in code (HyperFrames: HTML/CSS/GSAP baked to MP4).
Dur 95.0 s · 1920×1080 · 24 fps · characters animated on 2s.

## Structure

| # | Scene | In–out | Beats |
|---|-------|--------|-------|
| 1 | Title | 0.0–8.0 | black, scissors snip, sky sheet drops, clouds pop out, title letters drop one by one and wobble, gust blows them off |
| 2 | Rooftop | 8.0–22.0 | camera pans down out of the sky, clothesline and pot pop in, Meera runs in (braids bounce), winds up and throws Laal, he loops on the breeze, tail stops dead when he sees the moon |
| 3 | The wish | 22.0–34.0 | dusk cross-fades to indigo, stars pop and twinkle, Laal tied to the pot, three tugs on the thread, a dream bubble rises, glows silver and pops |
| 4 | Storm | 34.0–52.0 | clouds roll in from the right (only handheld shake in the film), garlands whip, thread snaps, Laal is flung, lightning (2 frames bolt + 1 frame invert), tissue-paper rain, wet spots, corner rip, spin and fall, 1 s slow-mo at 6 fps, splash in the lane |
| 5 | Repair | 52.0–70.0 | she runs out into the ebbing rain, sinks down, frown; card-turn into the house; six montage beats — dry it with the dupatta, cut a newspaper patch, tear a corner off her drawing, snip a square from the kurta hem, tape crosses, new thread and a fourth bow; mirror; nose tap |
| 6 | Moon in the puddles | 70.0–87.0 | aerial village where the puddle moons pop on one by one, cut to the roof, Laal wobbles then finds the air, mended panels catch the moon, close on his eyes with two small moons mirrored in them, pull back, loop-the-loop, Meera laughs |
| 7 | Ending | 87.0–95.0 | the two of them on the roof, the moon winks (2-frame crater), the laugh, pull back to reveal a cardboard-box diorama, lid closes like a book cover, the last line on the cardboard |

## Style systems (from the style bible)

- Five multiplane layers, parallax by camera only: sky 0.1×, far hills 0.3×, village 0.6×, action 1×, foreground garland 1.4×.
- Every camera move is a 2–4 s eased move; no shake except the storm.
- Light: top-left key by day; moon top-right at night; the storm is flat grey with a single hard flash.
- Layer shadows: 6–10 px offset, 12 px blur, 35% tinted shadow (baked into each sprite's rim/shadow pass).
- Edges: torn + white fibres for nature (hill, clouds, kite paper, rain, splash); clean scissor cuts for man-made things (house, pot, box, mirror, tape).
- Textures: kraft, crepe, tissue (60–70% opacity), Hindi newsprint, silver foil, glitter cardstock, corrugated board. 8–12% grain per layer.
- Joints: brass split pins at shoulders, hips, beak-line; faces swap (Meera 3 mouths, Laal 4 eye states).
- Entrances: card-flip (scene 5 interior) and pop-up (pot, title letters, puddle moons); 1–2 frame paper wobble on every landing.

## Palette

- Day: turmeric #E3A72F, terracotta #C65D3B, sky #8EC5D6, kraft #C9A27A, newsprint #EDE6D6
- Night: #1E2350, #2E3A78, foil #D8DCE3, lantern #F29E4C
- Storm: #5B6470, #8A8F96, rain #F4F6F8, lightning #FFE27A
- Kite: red #D7263D, bamboo #8B5E34, thread #FAFAFA

## Sound

- One music bed, 95 s, synthesized (soft plucked strings, drone, bell), 0.30.
- Seven per-scene foley/music stems, 0.38–0.55.
- Four narrator lines (`en-IN-NeerjaNeural`, rate −12%, pitch −2 Hz) at 11.2, 25.2, 62.4, 74.6 s on their own lane, ducking under the music.

## Files

- `kite/index.html` — root timeline, seven scene hosts, audio lanes.
- `kite/compositions/s1..s7.html` — one scene each, all motion `fromTo` so any frame can be seeked.
- `kite/assets/` — `bg/` painted plates, `ch/` character and storm sprites, `tx/` paper textures and small props, `props/` hand props, `audio/` music, sfx, VO.
- `build/` — the Python generators that baked every sprite and texture (PIL + numpy).
- `script.txt` — the source script.

## Render

From `kite/`, run `npx hyperframes render` (or `npx hyperframes preview` for the Studio). The project declares 24 fps, 1920×1080, 95 s. HyperFrames uses its own managed chrome-headless-shell when available; on this aarch64/musl sandbox it falls back to the system Chromium with slow screenshot capture.
