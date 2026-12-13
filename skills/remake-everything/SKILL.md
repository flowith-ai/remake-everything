---
name: remake-everything
description: Remake a shot from a film, anime, game or any video in 3D, frame for frame, then re-film it, convert it (2D→3D, 3D→2D, film→playable) or export it. Use when someone gives a reference clip or names a famous shot and wants it rebuilt, matched, compared side by side, made playable or reused.
---

# Remake Everything

A remake has two halves. **First, match the original shot frame for frame in 3D.** Then do one thing only 3D can do: leave the original camera, switch dimension, or make it playable. The first half earns the second; never skip it.

Tools: `python3 tools/remake.py <command>` from the repository root (Python 3.9+, FFmpeg). If you only have this skill, get them first: `git clone --depth 1 https://github.com/flowith-ai/remake-everything`. Read [the pack format](https://github.com/flowith-ai/remake-everything/blob/main/spec/remake-pack.md) before writing outputs.

## 1. Take in the reference

- The user supplies the clip. Keep it local. Never commit it, never ship its pixels inside the renderer, and only show it in the comparison film.
- `remake.py ingest clip.mp4 --out work/ref --start S --end E` trims to one shot, keeps the source frame rate, hashes it and writes numbered stills plus a contact sheet. Record `fps`, `frames`, `width`, `height` and `sha256` in `remake.json`.
- Watch it at speed, then frame by frame. Write `work/shot.md`: beats with frame ranges, lens and camera height, the camera move, every object and material, the light (key direction, colour, haze), what moves and how. Mark each line **observed**, **fitted** (to be measured) or **inferred** (hidden or guessed).

## 2. Choose the path

Pick per shot, and write the reason in `shot.md`. Read [paths](references/paths.md) for what has worked.

- **Blender (Cycles)** for photographic materials, complex light, volumes, water, crowds. Painted plates from an image model can supply detail the code cannot (sky, matte, distant terrain).
- **C++** for code-native looks, space, architecture, stylised shading, and when the same scene must also run in the browser. Adapt proven techniques from the `code-to-video-cpp` skill (github.com/petergpt/cpp-3d-styles) instead of starting from zero.
- **Web (three.js)** for the playable build, from the same `scene.glb`.

## 3. Prove the hardest beat first

Before building the whole shot, match the decisive 1–2 seconds at the reference camera.

1. **Camera first.** Lock stable edges (horizon, architecture, a hull). If they drift, the camera is wrong; fix it before touching anything else.
2. **Layout, then motion, then light, then material.** Change one cause per pass.
3. Render the beat at the reference frame rate and frame count, then run `remake.py diff work/ref/reference.mp4 work/beat.mp4 --out work/diff --trim`. Read `edges_sheet.jpg` at the worst frames: red is the original, cyan is the remake, white is agreement.
4. SSIM is only an alignment alarm. The gate is a viewer who cannot spot the swap in the top-and-bottom comparison at full speed.

Stop and report after two rounds that fail on look. Say which beat fails and what you would change; do not keep spending.

## 4. Make the whole shot

- Render every frame at the reference rate. Same count, frame 0 = reference frame 0.
- Render the same camera as **clay** and **wire** passes for the breakdown.
- `remake.py compare --ref … --remake … --pass clay.mp4@3@1 --out out/compare_4x5.mp4` for X; repeat with `--aspect 9:16` and `--aspect 16:9`. Default audio is none; never reuse the original soundtrack unless its rights allow it.

## 5. The second half: one conversion

Pick one and make it land. Read [conversions](references/conversions.md).

- **Leave the frame:** from `cam_ref`, fly somewhere the original camera never went.
- **Switch dimension:** 2D animation → lit 3D world, or 3D film/game → ink, toon, pixel.
- **Make it playable:** a small web game in the same set (walk, ride, dock, fold).
- **Cross over:** hand one remake's set to another's with a continuous move.

## 6. Package

Write the folder in [the pack format](https://github.com/flowith-ai/remake-everything/blob/main/spec/remake-pack.md): `remake.json`, `README.md`, `build.md`, `scene/scene.glb` with `cameras.json`, `src/`, `play/index.html`, and big films as release assets. Run `remake.py validate remakes/<id>-<slug>` and fix everything it reports.

## Rules

- People are stylised figures (clay, mannequin, toon). No real likenesses, no faces traced to pixels.
- Never claim more than was measured. Fill `evidence.observed / fitted / inferred` truthfully.
- An independent reviewer watches the exact export (picture and sound) before anything is called done. Give the first reading cold, then the brief.
