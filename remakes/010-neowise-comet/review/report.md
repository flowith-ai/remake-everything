# R10 · Flight to NEOWISE

**Remake Everything** · Lake Mead · July 13, 2020  
Source: the supplied public-domain National Park Service photograph, `refs/comet-neowise-lake-mead.jpg` (5,000 × 3,136).

## Viewing order

| File | Frame | Duration | What to watch |
|---|---:|---:|---|
| `out/hero-16x9.mp4` | 1920 × 1080 | 20 s | The wide view keeps the full width of the original. |
| `out/hero-9x16.mp4` | 1080 × 1920 | 20 s | A separate portrait camera gate follows the head of the comet. |
| `out/compare-4x5.mp4` | 1440 × 1800 | 9 s | Photograph above, reconstruction below. Each half is 1440 × 900. |
| `out/clay.mp4` | 1920 × 1080 | 8 s | Untextured terrain and a pale silhouette of the plume. |
| `out/wire.mp4` | 1920 × 1080 | 8 s | Selected grid lines on the same flight, with guide grids for the projected sky, horizon and tail. |

The five H.264 files are 24 fps, with no audio track, titles, watermark or logo. Both breakdowns start just before lift-off and follow the ascent, omitting the return.

## What matches

The first four seconds hold the viewpoint. The lake, four pieces of shoreline and two mountain ranges have separate depths and share a projection from the NPS camera position. The ridge profile follows the photograph. The cloud shapes, twilight gradient, individual bright stars and distant comet come from the source. In the decoded comparison’s first frame, the mean absolute difference between the two halves is **1.52 out of 255 per RGB channel**. The closest match is at the original viewpoint; the numbers measure image alignment, not geographic accuracy.

From 4–9 s, the highlights rotate slowly, the tail shifts along its length and the lake reflections ripple. From 9–17 s, the camera rises past the shore and crest. The distant terrain gives way to a curved, illuminated horizon, with the town lights beneath the dust fan. The 17–20 s return retraces the view and holds the opening composition for about half a second. The faster movement uses several shutter samples per frame. Fine grain comes from a high-frequency residual of the source sky.

## Interpretation and limits

One image cannot resolve the backs of the hills, town locations or the close comet. The aerial relief, orbital light pattern, deeper star field and dust/ion detail use four original Nano Banana 3 plates. The scales and travel time are deliberately compressed. The apparent size of the comet and its proximity to Earth are cinematic choices, not astronomical measurements. The distant atmosphere and plume use layered, camera-facing imagery rather than a simulated gas volume. Water uses displaced photographic reflections. A little stretching remains at the shore during lift-off; some texture is softer behind the ridge. The change in sky exposure and the handoff to the orbital plate are most apparent on the fast return.

## Scene and reproduction

- **`scene/scene.blend`** — Blender 5.3 project, 480 frames, with packed images, two terrain UV sets, camera keys, timeline markers and the shot renderer in the Text Editor. The native camera render previews the stage. The final films use the same terrain and flight through a separate OpenGL renderer for the lens gates, water, moving sky, transitions, tail and shutter sampling. F12 alone does not reproduce the finished composite.
- **`scene/scene.glb`** — portable scene with 12 meshes, six embedded images, one camera and a single animation. Select the embedded camera and play the animation. The fixed lens, projection layers and unlit materials approximate the composition. The orbital layer switches directly, and the fine animated shader effects are absent. Free orbit reveals the projection surfaces.

For a film rebuild, open `00 — READ ME` in Blender’s Text Editor. Running the included `EXTRACT.py` writes `R10_renderer` beside the project. From that directory, use `python3 film.py h v c clay wire` with NumPy, OpenCV, ModernGL, EGL and FFmpeg with libx264. `motion.py` sets the path and framing. Preserve grid topology when editing the exported relief. The extracted comparison uses the packed photographic copy, so recompression can change pixels slightly.

## Checks and cost

All 1,560 frames decoded successfully. The two masters contain 480 frames each, the comparison 216, and the breakdowns 192 each. The Blender file was reopened and its extracted renderer tested. The GLB was reimported and checked through its camera at the opening, during ascent and near the top.

**Rented GPU: 0 minutes · US$0.00 · 0 credits.** Rendering ran locally using CPU OpenGL and FFmpeg. Separately, the four image generations were priced at 114 credits each, **456 image credits** total.
