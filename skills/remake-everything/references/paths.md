# Paths that have worked

Start from a path that has already shipped. Change it when a shot needs it, and write down why.

## C++, frame for frame

**Parkour in C++** (Peter Gostev, MIT, github.com/petergpt/cpp-3d-styles/tree/main/films/parkour) remade five shots of a keynote opening: 554 frames, 30000/1001 fps, 3840×2160, rendered on the CPU with no reference, model downloads or network.

- The original informed camera, landmarks, light and timing. Tracked landmarks became body curves; the source pixels never entered the renderer.
- A body solver pins wrists and ankles; C++ builds face, hair, cloth, hands; a print camera adds shutter blur, lens softness and grain.
- The breakdown uses the same camera and performance: a band of light turns the set into an architectural drawing while everything keeps moving.
- A Python scheduler renders resumable frame blocks split at the cuts.
- The comparison stacks your own copy of the original above the remake, checks both timelines and verifies the audio.

Use it for: architecture, rigid machines, space, stylised looks, anything that must also compile to WebAssembly.

## Hybrid C++ + depth + WebGL

**Rebuilding 1984** (Flowith, MIT, github.com/flowith-ai/rebuilding-1984) rebuilt 1,527 frames of a commercial.

- A procedural stage (crowds, constrained limbs, a 125 Hz cable simulation) renders on Metal.
- Monocular depth fused with a body model reconstructs a runner as moving points; a C++ kernel splats them into a second camera.
- Fitted portrait meshes with visibility tests; audience rows as deformable depth surfaces.
- An offline WebGL viewer lets people orbit, relight and scrub; a GLB opens in Blender.
- The repository ships no film: you supply your own copy for the projection passes.

Use it for: shots with people in motion where an orbit is still wanted, and when a playable viewer matters.

## Blender + painted plates, run by Codex on Flowith

Flowith's own films (*ANNO 7777*, *Snowy Forest*, *The Northern Sea*) were made by GPT-6.3 Astra in Codex on a Flowith canvas.

- An image model painted the plates (matte skies, distant terrain, ship surfaces); Astra wrote every Blender scene and camera; Cycles path-traced the frames.
- Plates first, procedural detail second: early all-procedural drafts looked like game assets; plate-backed shots passed.
- Pure-code photorealism of clouds, stars and crowds failed three review rounds; architecture, light and stylised looks converged.
- The template kit rerenders only what a user changes (a title, a colour) from cached segments: seconds instead of hours.

Use it for: photographic shots, painted anime backgrounds (2D→3D), anything with sky, water or haze.

## Choosing

| Shot | Start with |
| --- | --- |
| Spacecraft, stations, rigid machines on black | C++ |
| Painted anime background with simple motion | Blender + painted plates |
| Architecture in daylight, photographic | Blender + plates; C++ if stylised |
| People in motion, orbit wanted | Hybrid depth + stylised figures |
| Anything that must be playable | Build `scene.glb` for three.js whichever renderer made the film |
