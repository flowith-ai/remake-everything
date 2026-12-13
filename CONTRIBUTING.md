# Contributing

## Suggest a shot

Open an issue titled `Remake: <film or game> · <the shot>`. Include the timecode, why the shot is iconic, and the conversion you want (leave the frame, 2D → 3D, 3D → 2D, playable, crossover).

## Add a remake

1. `python3 tools/remake.py new <next id> <slug>` creates `remakes/<id>-<slug>/` from the template.
2. Follow [the skill](skills/remake-everything/SKILL.md). Keep your reference clip outside the repository.
3. Fill `remake.json` truthfully, especially `evidence.observed / fitted / inferred` and `source.rights`.
4. Put films larger than a few megabytes in a release or link them. A GIF or WebP preview of at most 8 MB can live in the folder.
5. Run `python3 tools/remake.py validate remakes/<id>-<slug>` and `python3 tools/remake.py gallery`.
6. Open a pull request with the comparison film linked.

## Rules for remakes

- No third-party footage, stills, audio or extracted assets in the repository.
- People are stylised figures, never likenesses.
- The remake matches the reference frame rate and frame count.

## Code

`tools/remake.py` uses only the Python standard library and FFmpeg. Keep it that way. Test changes with a short synthetic clip (`ffmpeg -f lavfi -i testsrc2=size=1280x544:rate=24:duration=3 t.mp4`).
