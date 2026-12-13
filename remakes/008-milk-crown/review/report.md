# Remake Everything · R08 — Milk Crown

**Review cue:** Open `out/compare-4x5.mp4` at 2.5 seconds. The upper image holds Phonon.b’s photograph while the lower camera moves around the reconstructed crown. At 12 seconds the lower camera has returned and both splashes resume. For the uncropped diagonal shadow, use `out/hero-16x9.mp4`.

## Timing and alignment

Source indices below start at **0**. The supplied clip has 155 frames at 24000/1001 fps. At source frame 5 only the shadow is visible. The drop enters at about 7, hits at 12, and raises a complete crown around 30–36. At 65 the rim has already fallen and the jet is rising. Using frames 5–65 at normal speed would freeze the wrong event.

| Film time | Blender frames | Action and source correspondence |
|---|---:|---|
| 0–2.5 s | 1–60 | Source 7 toward 35. Half-frame geometric samples, easing into the arrest. The comparison repeats whole source frames and selects the closest corresponding CG samples. |
| 2.5–12 s | 61–288 | Source 35. The camera moves through 360° and rises from 40.8° to 55.3° before returning. Light, surface and droplets stay fixed. |
| 12–17 s | 289–407 | Source 36–154 at one frame per frame. Rim collapse, falling beads, central rebound and spreading rings. |
| 17 s–end | 408–479 | Hold the final reconstructed ripple; the upper comparison holds source 154. |

The opening is time-aligned but retimed, not a continuous 1:1 run of source frames 5–65. The supplied directory contained no project `remake.py`. A local implementation of `python3 remake.py compare` built the comparison with identical 1728 × 1080 source windows scaled to 1080 × 675 per panel. Its code is saved in the Blender Text Editor.

## What matches and what differs

The model follows the measured crown ellipse, the off-center impact, the tall back prong, the cluster of three left tips and their long shadows. The footprint of the falling drop and the direction of its shadow informed the camera and key light. The mesh joins the inner wall, rolled rim and outer foot to the pool. Eighteen rim features and separate bead trajectories govern the break-up. The frozen mesh contains 482,311 vertices, including the extended pool.

The moving surface is a fitted, animated reconstruction. A single view cannot determine the back wall or each droplet’s depth uniquely. The reconstruction has a smoother, more regular lip; some small satellites, highlight positions and shadow lengths differ. The last part is less exact: secondary impacts form more regular waves, the rebound leans less and the final ring is cleaner than in the source. The comparison shows these differences directly. No photographed splash was substituted for the 3D subject.

Cycles shading combines subsurface scattering, translucency, a thin-wall lighting correction and a glossy surface. The reference’s empty frame 0 supplied a low-frequency exposure and color field in post. The finish softens the lens response and reduces an oversized pool reflection on the reverse view. The portrait film uses a taller render gate and follows the impact center; part of the long shadow leaves this narrower frame.

## Files and verification

| File | Format | Duration |
|---|---|---:|
| `out/hero-16x9.mp4` | 1920 × 1080 | 19.978 s |
| `out/hero-9x16.mp4` | 1080 × 1920 | 19.978 s |
| `out/compare-4x5.mp4` | 1080 × 1350 | 19.978 s |
| `out/clay.mp4` | 1920 × 1080 · matte white | 7.508 s |
| `out/wire.mp4` | 1920 × 1080 · 47,540-quad inspection mesh | 7.508 s |

All five H.264 files were decoded and checked: 24000/1001 fps, one video stream, no audio, no visible credits or graphics. The three longer films each have 479 frames, the longest whole-frame cut under 20 seconds at this rate. The two studies have 180 frames each. The original and return camera renders differed by an average of 0.023 levels per channel out of 255 before encoding.

- **`scene/scene.blend`** — Blender 5.3, opens at frame 61. Timeline markers locate the impact, orbit, release, jet and hold. Full-resolution crown, compact moving meshes with visibility keys, animated macro camera, material, sun and world are embedded. The moving meshes were reduced for file size; the films used the full extraction and separate finishing. The file was reopened and all 479 frames checked for a single visible liquid sample. Hide collection 03 and enable 05 at frame 61 to inspect the quad cage. The Text Editor includes the working scripts; no scripts or external caches are needed for playback.
- **`scene/scene.glb`** — Portable frozen crown, reduced pool extent, directional light and animated orbit camera. Select the embedded camera and play the animation in a compatible viewer. The portable PBR material approximates the Cycles look. The full splash animation and optical effects are in the Blender project and films.

## Render cost

One RTX PRO 6000 rental, now closed. Open-to-close time including startup: **17 min 53 s**; ready-to-close: **15 min 31 s**. At the quoted $2/hour tier, the platform recorded **$0.5578 (about 558 credits)** for this machine. Cost uses the platform’s settled amount, not the full wall-clock interval. Local modeling, test renders, compositing and encoding used no rented GPU.

## Publication credit · CC BY-SA 4.0

[“Milk crown HighSpeedPhoto”](https://commons.wikimedia.org/wiki/File:Milk_crown_HighSpeedPhoto.webm) by **Phonon.b**, via Wikimedia Commons, licensed under [Creative Commons Attribution–ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/).

**Remake Everything · R08 — Milk Crown** adapts the source through 3D reconstruction, retiming, a new camera orbit, reframing, grading and comparison editing. Both hero films, the comparison, the two studies and the scene adaptations are distributed under **CC BY-SA 4.0**. The MP4 copyright and comment fields carry the attribution and license. Keep this credit with published copies, particularly if a platform strips metadata.
