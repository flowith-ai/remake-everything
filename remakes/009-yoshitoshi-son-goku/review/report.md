# R09 · The Jade Rabbit and Sun Wukong

**Source** — Tsukioka Yoshitoshi, *One Hundred Aspects of the Moon: Jade Rabbit, Sun Wukong* (1889), Minneapolis Institute of Art, 2017.106.171. The supplied public-domain scan, `refs/yoshitoshi-son-goku.jpg` (3465 × 4954), was the sole visual reference. The inscriptions, signature and seals visible in the print belong to that original. No titles, logos, watermarks, soundtrack or other audio were added.

## The cut

| File | Picture | Duration |
|---|---:|---:|
| `out/hero-16x9.mp4` | 1920 × 1080 | 20 s |
| `out/hero-9x16.mp4` | 1080 × 1920 | 20 s |
| `out/compare-4x5.mp4` | 1440 × 1800 | 9 s |
| `out/clay.mp4` | 1920 × 1080 | 8 s |
| `out/wire.mp4` | 1920 × 1080 | 8 s |

**0–4 s · Registration.** Both hero cuts hold the actual scan. The wide version extends the surrounding paper, while the portrait version fills the width with the original printed area. The very close match at rest comes from using the print itself, rather than a claim that an independently shaded mesh matches it pixel for pixel.

**4–9 s · Wind.** Local warps move the ends of the sleeve, sash, beard and rabbit ears. A lighter wash reveals the moon. Curved bands of cloud move behind the figures. The camera moves in toward the exchange of glances. The comparison uses the same push-in above and below: the source above, and a composite of the source projected onto moving geometry and the animated print below. It does not show an untextured model.

**9–17 s · Turn.** A short dissolve hands the image to the modeled scene. The orthographic camera travels about **171°**, crossing Wukong’s face and settling on the opposite profile. The raised arm lifts to clear the eyes and the rabbit arcs across the moon. The landscape framing favors the expression; portrait keeps more of the costume. Ink contours follow changes in depth, and hard bands of light describe the planes of the forms. The moon, night sky and paper use grain sampled from the scan.

**17–20 s · Return.** A faster reverse camera move pulls back into the registered view and holds the opening picture. The two model studies use the same rotation and timing as one another, framed wider than the hero close-up to show the full pose.

## What matches and what is inferred

The diagonal staff, bent leg, red eye surround, yellow iris, gold scroll, pale muzzle, flying cloth and rabbit silhouette are taken from the print. The frontal bridge of the nose, second eye, grin, reverse side of the robe and far ear are interpretations. The far profile has less finely cut hair and brocade than the source. In the turn, some patterns stretch and the layered shoulder, sleeves and hem can intersect. The beard moves as small groups of modeled tufts and printed lines. The cloud silhouettes are new; they do not appear in the original. The return is deliberately faster than the outward move.

## Scene handoff

- `scene/scene.blend` — Blender 5.3, frames 1–480 at 24 fps. Opens at frame 313, near the frontal view. Scrub to 1 for the starting pose or 409 for the far profile. Camera A is landscape. For camera B set the output to 1080 × 1920. Sixteen motion groups use absolute shape keys; named vertex groups identify the original components. The reference, texture atlas and moon are packed.
- `scene/scene.glb` — static opening pose with 172 figure and prop meshes, one lunar disc, two cameras and embedded textures. Use this for inspecting individual parts. The animation belongs to the Blender file.

The Blender file contains the geometry, motion, camera moves and textured moon. The finished videos use a separate rendering and compositing pass for scan registration, animated clouds, ink edges, paper and stepped shading. Rendering the Blender scene alone will show the underlying 3D shot without that finish. Neither scene is a rig for arbitrary character poses.

**Verification and cost** — Checked all five H.264 files at 24 fps, 4:2:0, with a single video stream each. Checked the first and last frames of both heroes, reopened the Blender file, rendered frame 409 and reimported the GLB. Local CPU rendering only. **Rented GPU: 0 minutes · 0 credits · US$0.00.** No paid image or video generation was used.
