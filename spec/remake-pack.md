# Remake Pack · v0.1

A remake folder is everything someone else needs to watch, replay, re-film or reuse a remade shot without the original footage.

```text
remakes/<id>-<slug>/
  remake.json        facts, rights, outputs, evidence (required)
  README.md          what it is, how to rebuild it (required)
  build.md           exact commands for this remake's renderer
  scene/             scene.glb plus sidecars (cameras.json, timeline.json)
  src/               the code that builds and renders the scene (C++, Blender Python, or both)
  play/index.html    offline viewer
  template/          the Flowith community template kit, if there is one
  remix/             remix.json patches people have shared
```

Large media (finished films, comparison films, 4K masters) go in a GitHub release, not in git. No file in the folder may exceed 95 MB.

## remake.json

| Field | Meaning |
| --- | --- |
| `schema` | `remake-everything/0.1` |
| `id`, `slug` | three-digit number and kebab name; the folder is `<id>-<slug>` |
| `status` | `planned`, `in-production`, `in-review`, `released` |
| `title`, `hook` | `{ "en", "zh" }`; the hook is one line a stranger would stop for |
| `source` | `work`, `kind` (`film`, `anime`, `game`, `open-movie`, `archive`, `original`), `owner`, `shot`, `timecode`, `rights` (`third-party`, `cc-by`, `cc-by-sa`, `cc0`, `public-domain`, `own`), `referenceInRepo`, and the frame facts of the trimmed reference: `fps` (rational), `frames`, `width`, `height`, `sha256` |
| `conversion` | `kind` is one of `faithful`, `leave-frame`, `2d-to-3d`, `3d-to-2d`, `film-to-game`, `game-to-film`, `combo`, `style`; `also` lists extra kinds; `note` says what happens after the shot-for-shot part |
| `engines` | any of `blender`, `cpp`, `web` |
| `models` | which model did what, through which tool, at which effort |
| `outputs` | paths inside the folder or release URLs: `remake`, `compare`, `breakdown`, `play`, `scene`, `template`; optional `preview` (a short muted web clip, ≤ 8 MB, shown on the gallery site) and `poster` (a still) |
| `evidence` | `ssimMean` from `remake.py diff`, and three lists: what was `observed` in the shot, `fitted` to it, or `inferred` |
| `links` | `flowith`, `x`, `release` |
| `license` | `code`, `renders`, and a sentence on third-party material |

`python3 tools/remake.py validate` enforces the required fields, the folder name, file sizes, and that third-party reference footage never enters the repo.

## Frame contract

The remake renders **the same number of frames at the same rational frame rate** as the trimmed reference. Frame 0 is the first frame of the trimmed reference. `remake.py diff` and `remake.py compare` refuse mismatches, so drift is caught before anyone sees it.

## Scene sidecars

- `scene/scene.glb`: glTF 2.0, metres, Y up, stable node names (`cam_ref`, `set_*`, `prop_*`, `actor_*`).
- `scene/cameras.json`: `{ "fps": "24000/1001", "cameras": { "cam_ref": [ { "frame": 0, "position": [x,y,z], "target": [x,y,z], "fovY": 38.2, "roll": 0 } … ] } }`. `cam_ref` reproduces the original framing; any other camera is a new shot.
- `scene/timeline.json`: named beats with frame ranges, so edits and remixes can refer to "the dock" instead of frame 212.

## remix.json

A remix stores only what changed against a pack, so two people can share a new shot with a tiny file.

```json
{
  "schema": "remake-everything/remix-0.1",
  "base": { "remake": "001-interstellar-docking", "sha256": "<scene.glb hash>" },
  "changes": [
    { "op": "camera", "id": "cam_orbit", "keys": [ { "frame": 0, "position": [0, 2, 9], "target": [0, 0, 0], "fovY": 35 } ] },
    { "op": "light", "id": "sun", "direction": [-0.4, -0.8, 0.2], "intensity": 3.0 },
    { "op": "style", "value": "clay" },
    { "op": "aspect", "value": "9:16" }
  ]
}
```

Allowed ops in v0.1: `camera`, `light`, `style` (`lit`, `clay`, `wire`, `ink`, `toon`), `aspect`, `range` (frame in/out). A remix whose base hash does not match is rejected instead of silently applied.
