# Remake #R04 · Mars Dunes

A 20-second reconstruction of Dingo Gap for **Remake Everything**. The frame starts with Curiosity’s photograph, holds at rover height as the wind rises, clears the dune crest, and settles back into the photograph.

## Files

| File | Dimensions / duration | Contents |
|---|---:|---|
| `out/hero-16x9.mp4` | 1920 × 1080 · 20.0 s | Main film, with the original mosaic outline fading as the camera leaves the rover view. |
| `out/hero-9x16.mp4` | 1080 × 1920 · 20.0 s | Reframed camera move with the tracks at the center and extended sky above. |
| `out/compare-4x5.mp4` | 1080 × 1350 · 9.0 s | Original mosaic above, registered 3D render below. Both panels use the same irregular outline. |
| `out/clay.mp4` | 1920 × 1080 · 7.5 s | The landscape camera’s rover view and abbreviated climb, in white clay with directional light. |
| `out/wire.mp4` | 1920 × 1080 · 7.5 s | The same frames and timing as the clay pass, with a decimated topology overlay for readability. |
| `scene/scene.blend` | Blender scene with packed assets | Two camera edits, separate terrain meshes, silt and sand ripple geometry nodes, lighting, and the original plate. |
| `scene/scene.glb` | Self-contained glTF 2.0 | Seven textured terrain and panorama meshes and two camera animations. |

All MP4s are silent H.264 at 24 fps. No text, logos, or watermarks were added to the picture.

## What matches, and what was reconstructed

The windward face uses the supplied NASA mosaic projected onto shaped 3D surfaces. The crest, both tracks, the dark rocks on the left, the mountains and the hard light from camera left align in the original view. The comparison’s lower panel is rendered from the scene from its first frame. At that frame, the mean absolute difference between the two panels is about **2.6 out of 255 per RGB channel** inside their shared visible area. The hero clips use the photo at both ends; the portrait framing crops out some of the left bank.

Sand wisps travel from points along the crest in 3D and interact with scene depth. Small animated vertical displacements and a moving relief texture carry the ripples across the face. The wind treatment depicts drifting sand; it is not a calibrated airflow or erosion simulation.

The photo gives no depth survey for the reverse slope. The basin, the continuation of the tracks, and terrain outside the photographed angle are visual reconstructions. The distant mountains use the original photograph on a curved backdrop with limited parallax. During the closest part of the flyover, especially around **11–13 seconds**, some rocks and tread highlights soften or stretch, and the track join can still be seen. The source light is mostly baked into the textures, so it will not fully respond to a new sun angle.

## Opening the scene

In Blender, choose `01 | LANDSCAPE` or `02 | PORTRAIT`. Frame **1** is the photo lock, **193** shows the wind, and **409** is the widest reveal. Toggle the `03  WIND | Live geometry` collection or the `Migrating ripples` modifiers to inspect the still terrain. `R04 | SCENE NOTES` is included in the Blender Text Editor. The rendered MP4s use the same camera paths and terrain with separate compositing for the photo transitions, atmospheric blend, and dust. The two scene files use compact texture atlases. The GLB carries baked color, Draco-compressed meshes, and simplified camera framing; live wind, animated lens shifts, and the photo transitions stay in the Blender project.

## Source and production cost

**NASA/JPL-Caltech/MSSS, PIA17944** — [*Curiosity’s Color View of Martian Dune After Crossing It*](https://science.nasa.gov/photojournal/curiositys-color-view-of-martian-dune-after-crossing-it/), Mastcam mosaic acquired **February 9, 2014**, at Dingo Gap. Source on this canvas: `refs/mars-dingo-gap.jpg` (public-domain source image as supplied). The two original Nano Banana 3 studies were a low aerial view of the lee basin and a top-down trackway texture. They were used for unseen terrain and to repair texture stretching on the banks; they are embedded as baked textures in the scene files.

**GPU rental: 0 minutes, $0.00 (0 credits).** Both studies cost **228 Flowith credits** in total. The five final video exports rendered and encoded locally in about four minutes, excluding modeling and review.

Checked: all frames of all five MP4s decoded; the hero bookends matched after encoding apart from compression differences; both Blender camera tracks and the live wind evaluated; the GLB re-imported with textures, seven meshes, and both camera animations. The delivered package is approximately **112 MB**.
