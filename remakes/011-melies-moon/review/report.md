# Remake #011 · Le Voyage dans la Lune

The film opens at the locked position of the supplied 1902 shot. The moon advances in the original 192-frame cadence, with the capsule appearing in its right eye (left in the image) on source frame **82** at **00:03.417**. No flight path was added before the substitution. At eight seconds the camera leaves the original position, passes the face and the angled capsule, and reveals the painted flats, muslin sky, and the carriage beneath the moon. The sky cloth rises as the camera reaches the rear. The last pullback shows the whole stage; a short iris returns to the original camera position and holds the impact pose.

The moon is a modeled plaster and papier-mâché relief with a squint and mouth deformation. Its capsule, outer rim, timber ribs, cloth, and rail carriage are separate 3D objects. For the locked shot I tracked the moon’s size, position, and silhouette in `refs/shot01.mp4` and applied sampled facial tones and painted cloud textures from that clip to the rebuilt surfaces. The original moving image appears in the comparison’s upper panel. Both panels preserve the original 4:3 gate. The hero versions extend that gate into their respective formats and use separately framed camera moves. The orbit uses directional stage lights and physical materials; the hero files retain grain, flicker, dust, and scratches through the final hold.

The first eight seconds match the timing, framing, silhouette, and substitution closely. They are not a pixel match: the capsule tip and contact shadow differ slightly, the mouth and eyelid shapes are simplified between texture samples, and the background is more stable than the original print. The portrait and widescreen edges extend beyond the source gate. The stage layout behind and beside the moon is an interpretation, since those angles do not appear in the supplied clip.

| File | Contents |
| --- | --- |
| `out/hero-16x9.mp4` | 1920 × 1080 · 480 frames · 20.00 s |
| `out/hero-9x16.mp4` | 1080 × 1920 · 480 frames · 20.00 s |
| `out/compare-4x5.mp4` | 1080 × 1350 · 192 frames · 8.00 s · original above the rebuild |
| `out/clay.mp4` | 1280 × 720 · 192 frames · 8.00 s · untextured orbit excerpt |
| `scene/scene.blend` | Editable animation and lights, both cameras, and packed asset textures. Source frame 82 is Blender frame 83. The release grain, splice treatment, and closing iris are applied in the video masters. |
| `scene/scene.glb` | Self-contained, textured stage at the impact pose, without the Blender camera and lighting animation. Reimported successfully. |

All videos were checked at 24 fps and contain no audio tracks, titles, logos, or watermarks. GPU: one NVIDIA RTX PRO 6000, open for **30 min 02 s** including startup and transfer; the platform recorded **$0.9582** (about **958 credits**, equivalent to about **28 min 45 s** at $2/hour). No CPU machine was rented.
