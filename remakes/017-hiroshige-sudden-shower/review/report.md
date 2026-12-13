# R02b · Into the Rain / 走进那场雨

**Remake Everything** · Utagawa Hiroshige, *Sudden Shower over Shin-Ōhashi Bridge and Atake* (1857). Source: the supplied public-domain Library of Congress scan, `refs/hiroshige-sudden-shower.jpg` (3432 × 5200). All extracted paper, sky and water plates come from that scan.

## The cut

| Time | Picture |
|---|---|
| 0–4 s | A held crop of the print registers the original bridge, umbrellas and raft. The landscape crop favors the crossing; the vertical crop keeps the dark sky, cartouche and deep blue below the trestles. |
| 4–8 s | A short dissolve releases the print into the modeled view. Six travelers start walking, the raft drifts, the pole moves, and oblique rain falls through the space. Small rings expand on the river. |
| 8–16 s | The camera descends to the deck, passes the two dark umbrellas and straw hat, then looks across the rail to the timber raft and misty bank. |
| 16–20 s | The camera pulls out. The travelers reset outside the camera view to recover the original grouping. The scan returns over the model and holds from about 19.3 s. |

## Where it matches and where it differs

The two rail curves were fitted to the scan. The curved deck, timber piles and braces, red hems, paired black umbrellas, shared ochre umbrella, rain cape and raft are modeled in depth. The moving image uses flat pigment, directional shade, depth outlines and scanned paper grain. The rain pass uses 17,900 moving strokes in a 3D volume, with depth testing; the water uses 920 expanding ring instances. No new lettering, logos, watermark or soundtrack were added. The visible calligraphy belongs to the source print.

**The exact opening and closing registration comes from the original plate.** The model alone differs in the rounder umbrellas, simplified gait and hands, regular framing timbers and invented far-bank silhouettes. The comparison holds the scan above the reconstruction; the lower still includes 13% source for registration, fading to zero as the walk starts. The near view can show small sleeve or hem intersections. The rain and ripples are art-directed separately, not a fluid simulation. Neither aspect ratio contains the whole paper margin.

## Files and reuse

| File | Format and purpose |
|---|---|
| `out/hero-16x9.mp4` | 1920 × 1080 · 20 s · 480 frames |
| `out/hero-9x16.mp4` | 1080 × 1920 · 20 s · 480 frames |
| `out/compare-4x5.mp4` | 1440 × 1800 · 8 s · original above, reconstruction below |
| `out/clay.mp4`, `out/wire.mp4` | 1920 × 1080 · 8 s each · same camera as 8–16 s of the wide master, weather and print effects switched off |
| `scene/scene.blend` | Blender 5.3 · editable geometry, keyed movement, camera and timeline markers. Open the **START HERE • R02b** text for the packed rendering source and seven image plates. |
| `scene/scene.glb` | Portable unlit vertex colors, 113 meshes, one camera and one combined motion clip. |

The Blender viewport is a geometry and motion preview. Scrub to frame 303 for the umbrellas and 385 for the raft. Both scene formats use lightweight grouped rain ribbons. The GLB stores a fixed lens; use Blender for animated lens and shift. The masters use a separate OpenGL print pass for the depth ink, full rain, ripples, texture, lens adjustment and scan transitions. The scripts packed in the Blender Text Editor regenerate the films from the shared model definition. A normal Blender render or a GLB viewer will not reproduce that finish automatically.

## Checks and cost

Decoded all 1,536 frames across five H.264 videos and inspected frames from both cuts, the stacked comparison and the two geometry passes. All files run at 24 fps and have no audio stream. Reopened the packed Blender file and rendered a deck-height preview. Re-imported the GLB and verified its colors and animation.

**Rented GPU: 0 minutes · 0 credits · US$0.00.** Rendering and encoding ran locally on CPU using Mesa software OpenGL and FFmpeg. No external rendering machine or paid image/video generation was used.
