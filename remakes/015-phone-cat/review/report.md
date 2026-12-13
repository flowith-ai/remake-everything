# Remake #015 · Your phone footage works, too

**The window seat** · 20 seconds · 30 fps · silent

The opening keeps all 150 consecutive frames of the supplied clip. At 5 seconds the cat has already turned away, so the edit cuts back to the direct gaze at **source frame 88** (zero-based, 2.933 s into the excerpt). The cat stays in that pose for the rest of the film. The last 20 frames hold the original view.

| File | Picture | Length |
| --- | --- | ---: |
| `out/hero-16x9.mp4` | 1920 × 1080 · full composition | 600 frames / 20 s |
| `out/hero-9x16.mp4` | 1080 × 1920 · portrait crop following the face | 600 frames / 20 s |
| `out/compare-4x5.mp4` | 1080 × 1350 · source above, reconstruction below | 150 frames / 5 s |
| `out/reveal.mp4` | 1920 × 1080 · frames 390–509 of the wide take, separately encoded | 120 frames / 4 s |

All four files are H.264 MP4s. There are no titles, logos, watermarks or audio tracks. Credits are in the metadata and below.

## How the shot was made

- **0–5 s · Match.** Depth Anything V2 Small estimated relative depth for each moving frame. Optical flow on room and bed features, followed by robust perspective pose fitting, estimated the handheld path relative to frame 88. Each frame was unprojected into a textured surface and rendered back through its own camera. This keeps the actual lick, eye reflections, blur and handheld motion. The portrait version uses a tracked horizontal crop.
- **5–13 s · Turn.** The frozen geometry uses only frame 88. Predictions at three resolutions, mirrored views and closer face crops were combined. The face, coat, whiskers, bed and room were separated to avoid joining foreground fur to distant surfaces. The camera moves to the right, rises and pushes closer. The optical axis turns 8.6° horizontally and 3.8° vertically at its furthest point. The visible separation of the muzzle, near shoulder, window edge and wall is the main depth cue.
- **13–17 s · Reveal.** The move eases to rest as a depth-offset sweep replaces the photograph with directionally lit white material. A second sweep shows a coarse triangular grid tied to the surface coordinates. The grid is spaced for screen legibility; it does not draw every triangle in the dense asset. The white pass retains source-derived luminance relief for fur detail.
- **17–20 s · Return.** The camera retraces the arc, the photograph returns, and the last few degrees resolve to the source still.

## Review and limits

Across frames 0–149, full-resolution mean luma SSIM versus the supplied original was **0.9971** for the lossless reconstruction master and **0.9893** for the encoded landscape hero (minimum **0.9872**). These scores measure source-view alignment only. The source image supplies the colors, so a high score does not verify depth. The comparison uses the project's `tools/remake.py compare` with `--aspect 4:5 --layout stack --trim --top-label '' --bottom-label '' --no-end-card`. Both panels use the same centered crop. The tool revision is `flowith-ai/remake-everything@2f647a34c3d8d3e496cbf2bc8b3547cc4723c2ac`.

The scene is a **view-dependent reconstruction**. Single-view depth cannot recover the back of the head or the complete bed. A wider test exposed stretching behind the cheek, so the final move stops short of a profile. Narrow uncovered strips use adjacent pixels from the same frame, including fabric and wall repairs. The far whiskers can soften, the bed behind the chin is approximate, and the eye sockets and ear folds are smoother in the white pass. The vertical frame crops the ear tips and much of the room. No generated background or stock assets were used.

## Opening the scene

`scene/phone-cat.glb` contains five textured surfaces (657,982 triangles), embedded images and a perspective camera. Select **015 | Original to side** and play **Frozen take | 05–20 s** at 16:9. The 15-second camera animation starts at film time 5 s. It uses the photographic materials throughout; the diagnostic sweeps are in the videos. Use a viewer with unlit materials and alpha blending. The GLB passed glTF validation with zero errors and zero warnings.

`scene/camera.json` holds all 600 camera-to-world matrices, source indices, lens intrinsics and the portrait crop track. Frame 88 is the world reference. Coordinates are relative, with OpenCV axes (+X right, +Y down, +Z forward). Conversion to the GLB axes is specified in the file. The first 150 poses describe the moving footage, whose changing cat geometry is not part of the frozen GLB.

**Rented GPU time:** 0 seconds. **GPU cost:** 0 credits ($0.00). Depth inference and rendering ran on the local CPU.

## Attribution and reuse

Source: [“Housecat Grooming Itself”](https://commons.wikimedia.org/wiki/File:Housecat_Grooming_Itself.webm) by **Thebombzen**, via Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Supplied excerpt: 00:02–00:08, `refs/cat-clip.mp4`.

**Remake Everything #015** adapts the source through excerpting, 3D reconstruction, reframing, a time freeze, virtual camera motion, material visualization and stacked comparison. Both hero cuts, the comparison, the reveal and the reconstructed scene are released under **Creative Commons Attribution–ShareAlike 4.0 International**. Keep this attribution, link the license, indicate further changes and share adaptations under the same license.
