# Remake #000 · Film title · the shot

<!-- Replace this block with the 4:5 comparison as a GIF/WebP preview (≤ 8 MB) that links to the full film in the release. -->

**One line: what the original shot is and what the remake does after it.**

| | |
| --- | --- |
| Original | Film (year) · shot · timecode · rights holder |
| Frames | N frames at fps, width × height |
| Conversion | Shot for shot, then … |
| Built with | GPT-6.3 Astra (Codex on Flowith) · Blender / C++ |

## Watch and play

- Comparison film: release asset
- Play it: `play/index.html` (offline, drag to orbit)
- Scene: `scene/scene.glb` opens in Blender, Unity, Unreal and Godot

## What is measured and what is made up

| Observed in the shot | Fitted to the shot | Inferred |
| --- | --- | --- |
| | | |

## Rebuild it

```sh
# 1. your own copy of the reference, trimmed to the same frames
python3 tools/remake.py ingest /path/to/your-copy.mp4 --out work/ref --start S --end E
# 2. render (see build.md in this folder)
# 3. check and compare
python3 tools/remake.py diff work/ref/reference.mp4 out/remake.mp4 --out work/diff
python3 tools/remake.py compare --ref work/ref/reference.mp4 --remake out/remake.mp4 --out out/compare_4x5.mp4
```

## Rights

The code in this folder is MIT and our renders are CC BY 4.0. The original film, its frames, characters, designs and sound belong to their owners and are not included or licensed here. This is an independent study, unaffiliated with the rights holder.
