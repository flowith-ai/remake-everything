# Remake Everything

**Any shot, remade in 3D. Then re-film it, play it, or reuse it.**

Give your coding agent a clip from a film, an anime or a game. It rebuilds the shot in 3D, frame for frame, and proves it with the original playing right above the remake. Then the scene is yours. Fly where the original camera never went, turn 2D animation into a 3D world (or a 3D film into ink), make it playable, or open it in Blender, Unity, Unreal and Godot.

<sub>**English** · [简体中文](README.zh-CN.md)</sub>

<p align="center"><img src="docs/media/wall.webp" alt="Originals above, 3D remakes below: Comet NEOWISE, A Trip to the Moon, a milk crown, Piranesi's Prisons, Curiosity on Mars, and Hokusai's wave flowing into A Thousand Li of Rivers and Mountains" width="100%"></p>

<p align="center"><b><a href="https://flowith-ai.github.io/remake-everything/">▶ See the gallery</a></b> · <b><a href="#remake-a-shot-with-your-agent">Install the skill</a></b> · <b><a href="https://flowith.io/?utm_source=github&utm_medium=readme&utm_campaign=remake-everything&utm_content=hero">Remake yours on Flowith</a></b></p>

## Remakes

<!-- gallery:start -->
| # | Remake | From | Conversion | Status |
| --- | --- | --- | --- | --- |
| 000 | [1984 · the commercial, rebuilt](remakes/000-rebuilding-1984) · [▶](https://github.com/flowith-ai/rebuilding-1984/raw/main/docs/media/hero.webp) | Apple’s 1984 commercial (1984) | Shot for shot + New style | Released |
| 001 | [NASA Crew Dragon docks with the ISS](remakes/001-iss-dm2-docking) | NASA DM-2 docking (2020) | Shot for shot + Leave the frame + Film → playable | Released |
| 003 | [Hokusai's wave flows into Wang Ximeng's mountains](remakes/003-wave-to-mountains) | The Great Wave off Kanagawa (Katsushika Hokusai, c.1831) → A Thousand Li of Rivers and Mountains (Wang Ximeng, 1113) | Crossover + 2D → 3D | Released |
| 004 | [Curiosity at Dingo Gap · flown over Mars](remakes/004-mars-dunes) | Curiosity's view of the dune at Dingo Gap (NASA PIA17944, 2014) | 2D → 3D + Leave the frame | Released |
| 005 | [Big Buck Bunny · morning stretch, then ink](remakes/005-big-buck-bunny-ink) | Big Buck Bunny (Blender Foundation, 2008) | 3D → 2D + New style | Released |
| 006 | [Piranesi's Imaginary Prisons · flown through](remakes/006-piranesi-prisons) | The Drawbridge, Carceri d'invenzione VII (Giovanni Battista Piranesi, 1761) | 2D → 3D + Leave the frame | Released |
| 008 | [A milk crown, 0.15 seconds, frozen and walked around](remakes/008-milk-crown) | Milk crown HighSpeedPhoto (Phonon.b, 2019) | Leave the frame + Shot for shot | Released |
| 009 | [Yoshitoshi's Son Goku and the Jade Rabbit · walked around](remakes/009-yoshitoshi-son-goku) | Jade Rabbit: Sun Wukong (Tsukioka Yoshitoshi, 1889) | 2D → 3D + Leave the frame | Released |
| 010 | [Comet NEOWISE over Lake Mead · flown to](remakes/010-neowise-comet) | Comet NEOWISE over Lake Mead (NPS photo, 2020) | 2D → 3D + Leave the frame | Released |
| 011 | [A Trip to the Moon (1902) · the rocket in the eye](remakes/011-melies-moon) | A Trip to the Moon (Georges Méliès, 1902) | Shot for shot + Leave the frame | Released |
| 012 | [The Great Wave off Kanagawa · walked into](remakes/012-great-wave) | The Great Wave off Kanagawa (Katsushika Hokusai, c.1831) | 2D → 3D | Released |
| 013 | [A Thousand Li of Rivers and Mountains · flown into](remakes/013-qianli-jiangshan) | A Thousand Li of Rivers and Mountains (Wang Ximeng, 1113) | 2D → 3D + Leave the frame | Released |
| 015 | [Anyone's phone clip · a cat in its bed](remakes/015-phone-cat) | Housecat Grooming Itself (Thebombzen, 2016) | Shot for shot + Leave the frame | Released |
| 017 | [Hiroshige's Sudden Shower over Shin-Ōhashi · walked into the rain](remakes/017-hiroshige-sudden-shower) | Sudden Shower over Shin-Ōhashi Bridge and Atake (Utagawa Hiroshige, 1857) | 2D → 3D + Leave the frame | Released |
<!-- gallery:end -->

New remakes land in batches. Watch the repository to see each one, and [tell us which shot to remake next](../../issues/new?labels=suggestion&title=Remake%3A%20).

## Remake a shot with your agent

Add the skill to Codex, Claude Code or any agent that reads skills:

```sh
npx skills add flowith-ai/remake-everything
```

Then give it your clip and one sentence:

```text
Follow the remake-everything skill.
Remake frames 0–240 of my-clip.mp4 in 3D, shot for shot,
then leave the frame and fly into the station.
```

The agent trims and measures the reference, proves the hardest beat at the original camera, renders the whole shot at the original frame rate, makes clay and wireframe passes, and cuts a top-and-bottom comparison for 4:5, 9:16 and 16:9. Then it does the conversion you asked for.

No setup on your machine? [Run it on Flowith](docs/run-on-flowith.md): a Codex card with GPT-6.3 Astra, your clip attached, and a cloud machine for the render.

## What you get from one remake

| Output | What it is for |
| --- | --- |
| Comparison film | The original above, the remake below, locked frame for frame. Clay and wireframe passes sweep across the remake. |
| The remake on its own | Full resolution, rendered from code. |
| A playable scene | `play/index.html` opens offline. It starts on the original camera; drag to leave it. |
| A scene file | `scene/scene.glb` and the camera track, for Blender, Unity, Unreal, Godot or a 3D print. |
| New shots | A tiny `remix.json` stores a new camera, light, style or aspect ratio against the same scene. |

## The tools

`tools/remake.py` needs Python 3.9+ and FFmpeg. Everything else is the agent's job.

| Command | Does |
| --- | --- |
| `ingest clip.mp4 --out work/ref --start S --end E` | Trims one shot, keeps the frame rate, hashes it, writes numbered stills and a contact sheet |
| `diff ref.mp4 remake.mp4 --out work/diff` | Per-frame SSIM and an edge overlay: red is the original, cyan the remake, white where they agree |
| `compare --ref ref.mp4 --remake remake.mp4 --out cmp.mp4` | The comparison film. `--aspect 4:5 / 9:16 / 1:1 / 16:9`, `--layout wipe`, `--pass clay.mp4@3@1`, `--end-card` / `--no-end-card` (a short credit card is added by default) |
| `sheet video.mp4 --every 12` | Numbered contact sheet of any video |
| `new 004 my-shot` · `validate` · `gallery` | Start a remake folder, check it, rebuild this page |
| `site --out site` | Builds the gallery website (one page per language, playable scenes included) for GitHub Pages |

`diff` and `compare` refuse a remake whose frame rate or frame count differs from the reference, so drift is caught before anyone sees it.

## How a shot gets matched

1. **Camera first.** Stable edges (a horizon, a hull, a doorway) must stay put on top of the original. If they drift, nothing else matters yet.
2. **Then layout, motion, light and material,** one cause at a time.
3. **Prove the hardest beat** (one or two seconds) before building the rest.
4. **Pass the swap test.** At full speed, a viewer cannot tell which half moved wrong.

The [skill](skills/remake-everything/SKILL.md) has the full procedure, the [paths that have already worked](skills/remake-everything/references/paths.md), and [what to do after the match](skills/remake-everything/references/conversions.md). The folder format is in [spec/remake-pack.md](spec/remake-pack.md).

## Contributing

Remake a shot and open a pull request with a folder in `remakes/` that passes `python3 tools/remake.py validate`. Or open an issue with the shot, its timecode and the conversion you would like to see. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Rights

Code is [MIT](LICENSE). Our renders are CC BY 4.0, except where a remake's folder says otherwise (renders made from share-alike footage stay CC BY-SA 4.0). Films, anime, games, characters, designs and soundtracks belong to their owners. They are not included in this repository and not licensed by it. You bring your own copy of a reference, and it stays on your machine. Each remake is an independent study, unaffiliated with the rights holder. If you hold rights in a work shown here and want something changed or removed, open an issue with the `takedown` label or write to support@flowith.cc. See [NOTICE.md](NOTICE.md).

Made by [Flowith](https://flowith.io/?utm_source=github&utm_medium=readme&utm_campaign=remake-everything).
