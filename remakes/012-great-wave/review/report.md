# Remake #012 — The Great Wave off Kanagawa

Source: the supplied public-domain scan, `refs/great-wave.jpg` (4,335 × 2,990), of Katsushika Hokusai’s print, ca. 1831. The original cartouche and signature are part of the artwork. The videos add no text, logos, watermarks, or audio.

## The cut

| Time | What plays |
|---|---|
| 0:00–0:04 | The whole print is visible. The wide cut starts on the source scan and dissolves into the aligned 3D view just before the wave moves. The portrait and comparison cuts put the source above a live render of the scene. |
| 0:04–0:08 | The crest folds inward, the foam tips and spray follow, and the three boats pitch. The camera stays at the print view until the push begins. |
| 0:08–0:16 | The camera drops to the boats, moves under the curled lip, and heads out toward Fuji as the near and far wave surfaces pass in front of it. The portrait cut reframes this move for the taller aperture. |
| 0:16–0:20 | The camera pulls back to the original pose and lens. The wide cut settles on the source scan; the portrait cut settles on the original above the registered 3D view. |

| File | Frame size | Duration |
|---|---:|---:|
| `out/hero-16x9.mp4` | 1920 × 1080 | 20 s |
| `out/hero-9x16.mp4` | 1080 × 1920 | 20 s |
| `out/compare-4x5.mp4` | 1080 × 1350 | 8 s |
| `out/clay.mp4` | 1920 × 1080 | 8 s |
| `out/wire.mp4` | 1920 × 1080 | 8 s |

The clay and wire views run on the wide hero camera from 0:08 to 0:16. Clay shows the forms under a hard, directional key; wire shows the topology over shaded surfaces so the distant and near edges read separately. All five files were decoded and checked: H.264, 24 fps, with no audio stream.

## Where the reconstruction matches

The registered shot preserves the large indigo silhouette, the clawed foam, the ochre placement of all three boats, and small Fuji in the notch. The visible faces carry ink and grain from the supplied scan. The barrel, water field and retouched sky carry drawn color bands and grain sampled from the same paper. The curling shell, the modeled foam along its rim, the heaving hulls, and the low sea are animated in depth. In the encoded 4:5 comparison, the unmoving top and bottom print areas at the first frame measured 0.922 luma SSIM (1.000 would be identical); the lower panel moves independently as the crest breaks.

## Where it differs

The aligned 3D view is close but not pixel-identical to the scan. Fine foam edges, spray marks, and occlusion around the boats and Fuji differ slightly. The newly visible side of the wave and Fuji’s lower slopes are interpretations of surfaces the print does not show. Some seams between scan-mapped relief and sculpted surfaces read in close perspective, especially around the near swell. The crews are simplified and pitch with the hulls. The scene is built for these cameras: the motion is authored with mesh deformations, and portions of the distant scene use textured relief rather than fully modeled scenery from all angles.

## Scene files and cost

`scene/scene.blend` contains two camera scenes, packed images, editable crest and tide shapes, and timeline markers at registration, break, entry, Fuji, and return. `scene/scene.glb` embeds the textures, meshes, shape animation, and both camera transforms. Its camera lenses are fixed; use Blender for the animated lenses and sky grade. The comparison panels and paper margins are part of the video edit. Both scene formats were reopened in Blender and checked for animated crest motion and the two cameras.

Rented GPU time: **0 min**. GPU rental cost: **$0.00 (0 credits)**. The videos were rasterized locally on the CPU from the same meshes and camera curves as the scene files. No paid image or video generation was used.
