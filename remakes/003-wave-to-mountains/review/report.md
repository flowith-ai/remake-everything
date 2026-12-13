# R03 · Wave to Mountains

**Remake Everything** · Katsushika Hokusai, *The Great Wave off Kanagawa* (c. 1831) → Wang Ximeng, *A Thousand Li of Rivers and Mountains* (1113)

The visual hinge is the small white peak inside the curl. As the boat slips out of frame, a blue-green summit rises through Fuji’s snow. The last white flecks drift across the first visible bridge piers.

| Time | Picture and technique |
|---|---|
| 0–4 s | The opening uses #012’s registered lens axis and the supplied print. A slight push begins while the painted registration layer gives way to the animated relief. |
| 4–9 s | The retimed #012 camera descends past the skiffs and inside the rolled lip. Pieces of the original crest follow the moving edge. Individual drops use 36 shapes sampled from the print. |
| 9–12 s | Separate masks for sky, mountain, water and curl uncover the next landscape at different rates. Flecks spread into horizontal washes; the surface shifts from cream paper and indigo to silk, azurite and malachite. |
| 12–17 s | A low pass along #013’s modeled pavilion and bridge, then a rising turn. The central summit, island, banks and nearest rocks move as separate painted layers. The lake uses sampled scroll water and a broken ink reflection. |
| 17–20 s | Perspective flattens toward the bridge section. The pavilion registers with the original scan, which holds from about 18.9 s to the end. |

## What matches, and where the illusion shows

The strongest matches are the opening wave silhouette, the low view of Fuji between the hull and curl, and the final bridge placement. The wide version preserves more of the boats and both banks. The vertical version tracks the curl, then gives the high peak and roofline more space. The original print’s cartouche is part of the artwork; there are no added titles, logos, watermarks or sound.

The shot is a continuous **composite of two overlapping 3D stages**. The source scan contributes directly to the opening and final hold. The intervening views are interpretive: the wave’s inner ribs are more regular than the hand-cut marks, and at the closest pass the layered foam and edge of the near swell can read as paper cutouts, particularly in portrait. The pavilion has more distinct beams and heavier posts than the tiny painted original. The camera passes along its face, then rises; it does not go beneath the deck. The mist conceals a gradual change of projection. Played frame by frame, both mountain silhouettes can briefly be seen together.

## Files and playback

| File | Frame size | Contents |
|---|---:|---|
| `out/hero-16x9.mp4` | 1920 × 1080 | Landscape master |
| `out/hero-9x16.mp4` | 1080 × 1920 | Independently framed portrait master |
| `out/compare-4x5.mp4` | 1440 × 1800 | Original above, matching landscape pass below. Only the upper reference changes at 10.00 s. |
| `scene/scene.blend` | Blender 5.3 | Review timelines, four working stages, packed plates and reproducible ink pass |

All three exports are 480 frames, 24 fps, 20.000 s, H.264, BT.709, 4:2:0, silent. Keep `scene/` and `out/` together: Blender scenes 01–03 preview the delivered movies via relative paths. Scenes 10–11 contain the wave relief and retimed camera/shape keys; scenes 20–21 contain the timber geometry, crane cameras and separated scenic planes.

**For a new render:** open `00 / READ ME` in Blender’s Text Editor. The manual extractor in the next text block writes the standalone Python/GLSL renderer, packed artwork and the geometry/camera snapshot to `R03-render-kit` next to the blend. Run `render.py` and then `compare.py` in that directory using the dependencies listed in the file. The working stages approximate the look in Blender; the final ink pass uses the cached geometry and its own projection, pigment and mist shaders. Changes to viewport meshes do not automatically update the cached pass.

## Verification and cost

Reopened the blend, verified packed source images against the originals, checked the three relative movie paths, rendered a Sequencer preview, and regenerated five test frames from the extracted kit. Checked both hero sequences through the handoff and verified the comparison at the opening, the 10-second change and the closing hold.

**Rented GPU: 0 seconds · 0 credits · $0.00.** The two hero render runs took about 151 s and 144 s locally using software rasterization with 1.5× linear supersampling. The comparison was assembled locally. All image material came from the supplied scans and reconstructions; no paid image-generation calls were used.
