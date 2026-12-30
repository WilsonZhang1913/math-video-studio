# Reusable Math Video Studio

**Current video:** `outputs/combinations-v4-narrated.mp4` (13:05). Run `python build_combinations.py` to rebuild. The silent opening has been removed; earlier versions are preserved.

Rendered MP4 files are generated locally and excluded from Git. Source code, narration assets, and the thumbnail are included so you can rebuild the videos.

![Eight formula racers](assets/thumbnails/formulas-combinations-thumbnail.png)

Python + Pillow + NumPy + FFmpeg, with interchangeable math topics. This repository retains its original `math-ball-race` folder name and commands.

## Setup and run

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m math_video --topic ball-race
python -m math_video --topic pythagoras
```

Both topics use the same frame loop, timing interface, styling, audio effects, and MP4 exporter. Output defaults to this repository's `outputs/` directory. Installation needs internet; rendering uses local files. No music or external video is used.

## What is reusable?

```text
math_video/
  core/
    topic.py         Topic / PreparedTopic contracts
    timeline.py      Simulation progress ↔ video seconds, including holds
    canvas.py        Fonts, colors, headers, footer, drawing surface
    audio.py         Event clicks and narration mixing
    export.py        Video settings and streaming FFmpeg encoder
    pipeline.py      Prepare → render frames → encode → mix → save report
  topics/
    registry.py      Available topic names
    ball_race/
      simulation.py  Exact formulas, milestones, elimination rules
      topic.py       Race chart, ball positions, race report
    pythagoras/
      topic.py       Right-triangle math, triangle diagram, geometry report
configs/
  pythagoras.json     Geometry episode parameters
race.json             Race episode parameters (kept for compatibility)
```

Topic-specific code owns the mathematical model and the visual explanation. Core code owns video production. A triangle lesson does not need race concepts such as balls, rankings, or elimination checkpoints.

## Add a topic

1. Create `math_video/topics/<name>/topic.py`.
2. Implement `prepare(config)` returning an object with `timeline`, `events`, `report`, and `draw(canvas, progress, seconds)`. See `core/topic.py` for the contract and `pythagoras/topic.py` for a small complete example.
3. Precompute topic math in `prepare`; draw the current state in `draw`. Progress can mean counts, an angle, or normalized lesson progress. Events are dictionaries with a video `time` in seconds; simultaneous events produce one original noise click. Use an empty list for silent lessons. Reports must be JSON serializable.
4. Register the topic class in `topics/registry.py`. Add its default config path in `__main__.py` if desired, or always supply `--config`.
5. Run `python -m math_video --topic <name> --config configs/<name>.json --output outputs/<name>.mp4`.

New episode with the same topic? Edit only its JSON. New math model or diagram? Add a topic. New codec, visual style, or audio mixing behavior? Change the shared core.

## Narration

Use an existing narration WAV matched to the episode's timing:

```sh
python -m math_video --topic ball-race --narration outputs/narration.wav --output outputs/race-narrated.mp4
```

Or mix a previously rendered video:

```sh
python mix_narration.py --video outputs/demo.mp4 --narration outputs/narration.wav --output outputs/demo-narrated.mp4
```

The mixer lowers effects to 25%, preserves video frames, pads short narration with silence, and trims long narration to the video duration. Supplied narration was generated separately with Sound; this code does not generate speech. A changed topic or pace needs a matching script and recording. The original script is in `outputs/narration-script.md`.

## Original commands still work

```sh
python math_ball_race.py
python math_ball_race.py --width 1920 --fps 30 --output outputs/full-hd.mp4
```

Race settings include exact decimal-base fractions, formulas, colors, milestones and checkpoints. All tied last-place racers leave together unless all active racers tie. Eliminated racers continue moving in gray but cannot win. The camera uses a fixed logarithmic scale; zero has its own starting line. Default duration is 22.7 seconds. PNG previews and JSON reports accompany each video. Formula kinds: `linear`, `power` (integer exponent), `exponential`, `factorial`.

## Verify

```sh
python -m unittest discover -s tests -v
```

Tests cover exact fractions, original eliminations and winner, ties, checkpoint timing holds, both topic renderers, geometry and invalid video settings.

## Narrated Pythagoras demo

`outputs/pythagoras-narrated.mp4` combines the eight-second geometry animation with a Sound-generated voiceover. The script is in `configs/pythagoras-narration.md`. The existing recording is `outputs/pythagoras-narration.wav`.

```sh
python build_pythagoras.py          # Mix the existing video and recording
python build_pythagoras.py --render # Re-render the animation and add the recording
```

Both commands use shared `math_video.core` functions. They do not call a speech generator. If you change the mathematical example or timing, update the script and supply a matching voiceover with `--narration path/to/voice.wav`.

## Eight formulas race to overflow (20 layers)

```sh
python build_overflow.py                 # Render and add supplied narration
python build_overflow.py --mix-only      # Mix the existing animation and WAV
python build_overflow.py --silent        # Render with event clicks only
python -m math_video --topic overflow-race
```

The combined episode is `outputs/overflow-race-narrated.mp4`. Config: `configs/overflow-race.json`. Script: `configs/overflow-narration.md`. Source: `math_video/topics/overflow_race/topic.py`. The narrator audio was generated separately with Sound; the build script uses the existing WAV.

All eight lanes start at 2. One layer applies one operation; each lane's four-operation cycle repeats five times. Highlighted blocks show the operation currently being animated. For example A performs square, add 10, cube, multiply by 2; one full cycle is `2 * (x*x + 10)**3`. B performs add 100, cube, square, multiply by 3; its cycle is `3 * (x+100)**6`. These are original formula combinations.

The finish criterion is **exact integer greater than `int(sys.float_info.max)`**, approximately 1.7976931348623157 × 10^308. It is a threshold definition, not a claim that every language overflows at precisely that input (floating-point rounding can matter). Python integers do not overflow at that threshold. Results and crossing layers are computed exactly; only drawing uses logarithms and interpolates between whole layers. Winners are the first to cross at a whole-layer checkpoint, with shared wins for equal first-crossing layers. The balls stop visually at the line, while all calculations continue through layer 20. Later operations may produce different digit counts even after all balls finish.

B crosses at layer 11; all eight cross by layer 15. The video continues to layer 20. Exact decimal digit counts accompany the JSON report; enormous integer strings are intentionally omitted. Tests verify the first full cycle, all crossing boundaries, winner, timeline, rendering, and decimal digit boundaries.

## Ten combinations, eight formulas

The new episode uses the requested **ten target layers** rather than the older 20-operation overflow demo. Every formula takes the same positive integer turn n; the first strict crossing wins one point. Simultaneous crossings use the larger result. All eight must finish before the next layer resets n.

```sh
python build_combinations.py              # Re-render and add the supplied voiceover
python build_combinations.py --mix-only   # Mix existing animation and voiceover
python build_combinations.py --silent     # Render with event effects only
python assemble_narration.py              # Rebuild WAV/MP3 from saved speech sections
python -m math_video --topic combinations
```

Final video: `outputs/combinations-narrated.mp4`. Target config: `configs/combinations.json`. Timed voiceover script: `configs/combinations-narration.md` and `.json`. Source/assumption notes: `configs/combinations-sources.md`. Topic math: `math_video/topics/combinations/math_model.py`; scenes: `topic.py`. Generic audio assembly is reusable in `math_video/core/narration.py`. Original Sound-generated speech sections and their timing manifest are in `assets/narration/combinations/`. The scripts assemble existing speech rather than calling a speech generator.

The configured episode lasts 785 seconds at 1280×720 and 24 fps. Its shared timeline compresses empty turn gaps; it never iterates to astronomical turn counts. Crossings and scores use exact integers, symbolic expressions and certified logarithm intervals. The two largest targets remain the requested model values and are labeled as illustrative. `n` is correctly described as linear, and ordered lineups explain the target of 120 ordered lineups.

Results for the standard Ackermann definition: Warper wins layer 1; Jumper wins layer 2; Devourer wins layers 3–10. Final score: Devourer 8, Warper 1, Jumper 1. The separate older demo and its build commands remain available.

### Earlier beginner-friendly revision (v2)

The episode now gives each formula six seconds and shows its first four values at n=1,2,3,4. Tower and Ackermann's fourth values use exact symbolic expressions. Rules have a separate twelve-second scene. Each target layer lasts fourteen seconds, and the final score lasts ten seconds (210 seconds total).

Narration uses shorter sentences and beginner vocabulary. Source speech sections are stretched with pitch-preserving `atempo=0.85`, then padded to their scene duration and normalized together. Each manifest entry records `playback_rate`. `assemble_narration.py` rebuilds the slower voiceover, and `build_combinations.py` rebuilds the complete episode. The same exact race calculations and score apply.

The turn display uses bold type, a high-contrast panel and a small 4% scale pulse when the turn changes. Long symbolic turn labels shrink to fit the panel. Introduction cards label each of the first four turns separately.

### Cartoon and turn-commentary revision

The current storyboard is 531 seconds (8:51). It opens with a 16-second topic hook, then preserves the first-four-values introductions and rules. The opening does not reveal the scores or winning racer. Cartoon balls have printed formulas, eyes, small smiles, and thin soft-black outlines. The reusable drawing primitive is `Canvas.cartoon_ball`.

The race now has 75 shown turns. Each has a synchronized spoken line and matching caption, generated from `topics/combinations/storyboard.py`. Only empty intervals are compressed; each newly displayed turn explains the balls' movement or crossings. Layer duration is derived from its number of shown turns, rather than fixed at fourteen seconds. The pacing is controlled with `target_seconds`, `turn_seconds`, and `layer_hold_seconds`. The exact math and scoreboard are unchanged.

**Draft audio limitation:** Sound blocked the section covering 0:00–0:28 without supplying a reason. The visuals and on-screen explanations remain; this section has no narration. No replacement voiceover was generated for the blocked section. The narration manifest explicitly records this gap as silence. Other planned narration sections use a warmly enthusiastic, measured delivery and pitch-preserving 0.9 playback rate.

Latest draft: `outputs/combinations-v3-draft.mp4`. Rebuild with `python build_combinations.py`; mix-only uses `outputs/combinations-v3.mp4` and `outputs/combinations-v3-narration.wav`. `python assemble_narration.py` uses `assets/narration/combinations-v3/manifest.json`. Earlier completed videos are preserved.

### Podium and teaching revision (v4)

The latest storyboard lasts 785 seconds (13:05). It adds a six-second full-screen transition between layers; longer name → growth → first-four-terms announcements; an Ackermann/recursion/inverse-Ackermann lesson before the race; a googol discussion after layer 7 has fully finished; and a Graham-sequence comparison after the scores. The font is Comic Sans when available, with local fallbacks. Font files are not bundled.

Gold, silver and bronze boxes identify the first three distinct finishing places. Outlines pulse gently at 0.8 Hz. Exact ties share a place; only the layer winner earns a point.

The earlier failed opening hook has been omitted, rather than regenerated. The video starts with the new voiced formula announcements and an on-screen topic title. New formula announcements and new educational segments are separate requests. The race commentary is reused from the previously completed v3 sections, preserving timing and the same voice. New and reused sections are normalized individually before mixing. Earlier video versions remain available.

Current finished video: `outputs/combinations-v4-narrated.mp4`. `python build_combinations.py` rebuilds this version; `--mix-only` combines the saved v4 animation and voiceover. `python assemble_narration.py` uses `assets/narration/combinations-v4/manifest.json`. The first announcement begins immediately; there is no retained silent opening.
