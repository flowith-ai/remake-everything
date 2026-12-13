# Remake #R06 · The Drawbridge

The film opens on the crossed stays, split drawbridge and tower from Plate VII of Giovanni Battista Piranesi’s *Carceri d’invenzione*. From 0–4 s the camera holds on the registered print. At 4–8 s it eases sideways and forward, separating the stair, bridge decks and foreground cables. At 8–16 s it passes through the near arch, threads the gap between the bridge leaves and climbs two flights into the ribbed vault. From 16–20 s it pulls back to the opening view and holds there.

| File | Dimensions · duration | What to look for |
| --- | --- | --- |
| [hero-16x9.mp4](../out/hero-16x9.mp4) | 1920 × 1080 · 20 s | A wide crop around the bridge leaves and crossing cables. |
| [hero-9x16.mp4](../out/hero-9x16.mp4) | 1080 × 1920 · 20 s | A taller composition that keeps the upper beams and lower walks in view. |
| [compare-4x5.mp4](../out/compare-4x5.mp4) | 1080 × 1350 · 8 s | Fixed scan above; camera projection on the model below. Both panels open on the same crop. |
| [clay.mp4](../out/clay.mp4) | 1920 × 1080 · 8 s | White model under a hard key light. The inward move is retimed from 5.5–16 s of the wide hero. |
| [wire.mp4](../out/wire.mp4) | 1920 × 1080 · 8 s | The same retimed camera and visible mesh edges, without texture. |

**What matches the print.** The opening and closing use the supplied scan projected onto the geometry from the registered camera. That preserves the original marks and silhouette at that viewpoint. Both crops keep the bridge leaves and their crossing cables as the point of reference. Behind the projection there are twelve modeled assemblies, including the timber trestles, the west stair winding around its tower and the east drum tower. Once the camera moves inside, close surfaces use swatches taken from the engraving itself. Pale paper, dense brown-black hatching, hard directional shadows and small figures carry the scale through the flight.

**What changes in 3D.** The stair landings and inner vaults are interpretations of spaces the engraving only partly shows. Some galleries and supports shift relative to the print as the camera moves. During the transition, a few rails and cables briefly show a second edge where the projected drawing gives way to geometry. The figures are static silhouettes, and the strongest registration is at the opening and return viewpoint.

**Working scenes.** [scene.blend](../scene/scene.blend) contains the editable geometry, both animated cameras, timing markers, packed textures and the renderer source in the Text Editor. Start with `READ ME · R06`; the scene menu switches aspect ratios. Blender previews the same path with a simpler projection and shading setup than the MP4 renderer. [scene.glb](../scene/scene.glb) contains the architecture, embedded ink textures and two camera transform animations. Its cameras use fixed fields of view; the animated gate and opening scan projection are available in the Blender scene.

**Checks and cost.** All five files decoded end to end as silent, 24 fps H.264. I reviewed frames through the registration, bridge crossing, stair climb and return in both crops. The first comparison panels differ by about 1.6 levels out of 255 on average after encoding. The two hero cuts return to their respective opening compositions. The rented NVIDIA RTX PRO 6000 ran for **32 min 20 s** including startup and transfer, at **$1.0827** (about **1,083 credits**). There were no paid image or video generation calls.

Source: supplied public-domain Rijksmuseum scan, *The Drawbridge*, Plate VII, accession **RP-P-1966-394** (`refs/piranesi-carceri-vii.jpg`). The five films contain no added titles, logos, watermarks or music.
