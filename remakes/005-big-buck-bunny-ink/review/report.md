# Remake #005 — Big Buck Bunny in ink

Big Buck Bunny © Blender Foundation | www.bigbuckbunny.org, CC BY 3.0

This adaptation uses assets from Project Peach, scene `scenes/02_rabbit/02.blend`. The production files were recovered from the public `bigbuckbunny_production` archive mirror at the Internet Archive. The attribution appears here and in the Blender file so the pictures can remain free of text, logos and watermarks.

| File | Format | Duration |
| --- | --- | --- |
| `out/hero-16x9.mp4` | 1920 × 1080, 24 fps, H.264 | 20.00 s |
| `out/hero-9x16.mp4` | 1080 × 1920, 24 fps, H.264 | 20.00 s |
| `out/compare-4x5.mp4` | 1080 × 1350, 24 fps, H.264 | 8.00 s |
| `scene/scene.blend` | Blender 5.3; local geometry, animation and packed art | 480-frame timeline |

## What was reused and what was built

- **From Peach:** Bunny’s body and eye meshes, control rig, performance, fur groom and skin maps; the burrow, roots, rocks, grass, forest, sky and hills; the shot camera and the original light rig for the legacy render passes.
- **Rebuilt for this delivery:** A fresh clean render of the set and fresh animated 3D foreground passes from Blender Internal 2.49. The opening was assembled from these passes with a measured camera drift, a new color grade, contact shadows, and grass and rock holdouts. The supplied video appears as picture only in the upper panel of the comparison. It was also used to measure the alignment and the contact edges.
- **New animation finish:** From 8 seconds, a continuous pullback and retimed departure keep Bunny in view while the color gives way to ink. The sky clears into paper, grass breaks into dotted and dry strokes, and Bunny’s silhouette and shadow side carry the dry marks. From 14 seconds the scene is fully in ink. Bunny exits right, the landscape dissolves, and an unlettered vermilion ring holds on paper. The portrait cut has its own framing. Both films and the comparison have no audio track.

## Match and limits

The opening follows production frames 7–198, aligned to all 192 frames of `refs/shot01.mp4`. Both comparison panels keep the full 16:9 image. The cave and rock landmarks, acting beats and pace line up closely. The panels are visibly different in places: Bunny’s fur is a little crisper, the deepest shadows and foot contact differ, and the clean set plate does not reproduce every moving grass blade or the original vector blur. The first crawl exposes a little more of Bunny’s lower body. This is a reconstruction using production assets, with a new layered render and composite; it is not a pixel-exact restoration or an independently remodeled rabbit. During the deliberately slower ink departure, fine silhouette details can soften between poses. The widest stretch can brush the edge of the portrait framing.

## Opening the Blender file

`01 | 3D Reconstruction` contains the posed meshes, animated camera, relight and original environment geometry. The evaluated motion is editable through the pose shape keys on the three Bunny meshes. The archived rest skeleton is separate. The woodland shader projects the packed rerendered set onto the geometry for camera viewing and includes timed changes for the ink and end card. `02 | Ink plates and seal` isolates the packed landscape study and ring. The native render is an editable preview; the finer moving ink masks, contact details and final portrait crop are in the MP4 composites.

## Render time and cost

One GPU-class machine was requested for the large render batch: **35 min 58 s from request to close; 32 min 41 s after it was ready**. The platform billed **US$1.128 (about 1,128 credits)**. Blender Internal’s legacy passes ran on that machine’s CPUs. The set plate, ink compositing, encoding and review were done in the local container. No generative media credits were used.
