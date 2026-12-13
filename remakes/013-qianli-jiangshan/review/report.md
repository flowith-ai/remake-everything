# Remake #013 ·《千里江山图》：飞进画里

**Review / 审片** — Two silent 20-second masters, a stacked source comparison, two geometry studies, and editable and portable 3D scenes. The reconstruction uses the supplied scans of Wang Ximeng’s *A Thousand Li of Rivers and Mountains* (1113) as its visual source.

| File | Deliverable | Checked output |
| --- | --- | --- |
| `out/hero-16x9.mp4` | Landscape master | 1920 × 1080 · 20.00 s |
| `out/hero-9x16.mp4` | Portrait master with dedicated camera framing | 1080 × 1920 · 20.00 s |
| `out/compare-4x5.mp4` | Original scan above; rendered relief below | 1080 × 1350 · 8.00 s |
| `out/clay.mp4` | Untextured mountain and bridge study | 1440 × 810 · 7.50 s |
| `out/wire.mp4` | Mountain and pavilion mesh study | 1440 × 810 · 7.50 s |
| `scene/scene.blend` | Blender scene with wide and portrait timelines, cameras, lights, shape keys and nine packed images | Reopened and checked in Blender 5.3 |
| `scene/scene.glb` | Portable, static exploration model with three viewpoints | Reimported: 131 mesh nodes, five embedded images |

All MP4s are H.264 at 24 fps with no audio tracks, added text, logos, or watermarks.

**What plays.** The central peak opens on an aligned projection of the supplied scan. Around 4 seconds the traced folds lift and separate while the camera begins to move. From 8 seconds the camera skims the river, passes moving waist-high ink washes and reflected shores, and goes under the pavilion deck at about 16.3 seconds. At 17 seconds the cut moves to an overhead pullback; the mountains and bridge collapse back onto the long-bridge section of the original scroll.

**What matches.** The front-facing opening keeps the main peak’s profile, the mineral blue and green against its ochre foot, and the photographed silk grain. On the first decoded frame of the stacked comparison the independently cropped source and the registered render differ by a mean of 1.98 out of 255 per color channel. The bridge follows the painted deck slope, narrow trestles, and layered pavilion roof. Pigment, river marks, and background weave come from the supplied image files. The full-scroll thumbnail was used only to orient the two selections.

**Where it departs from the painting.** The low camera reveals slopes the scroll never shows. These are interpreted geometry: some strokes stretch around the steep sides, shore terraces are simplified, and the return uses a cut before the relief folds back. The pavilion’s central opening is wider than depicted to accommodate the camera. The mist is made of animated ink-wash layers; the water is kept matte, with soft reflections most visible under the bridge. The GLB preserves the standing forms and texture maps; the animated fold, haze, and film lighting are in the Blender file. In Blender, choose either `Hero` scene and play frames 1–480.

**Verification and cost.** All five final MP4s decoded end to end; resolution, duration, frame counts, and sampled frames were checked. One RTX PRO 6000 was ready for **37 min 58 s** (request to close: 40 min 17 s, including provisioning). The machine meter reported **$1.3019**, approximately **1,302 credits**. No image or video generation credits were used.

> 中文审片：开场用原图对位，主峰随后展开成可飞越的山体；约 16.3 秒从桥亭底下穿过，17 秒切到俯视拉远，再收回长桥段原卷。背坡、岸线与桥底通航空间属重建；雾用绘画薄层表现。两版成片均为 20 秒静音，GPU 账单约 1,302 积分。
