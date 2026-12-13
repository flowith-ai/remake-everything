# Run a remake on Flowith

You need a clip, a Flowith account and a few minutes of setup. The render runs on a cloud machine, so your laptop stays free.

1. Open [Flowith](https://flowith.io/?utm_source=github&utm_medium=docs&utm_campaign=remake-everything) and start a new canvas.
2. Add a **Codex** card and choose **GPT-6.3 Astra**.
3. Set thinking to **Extra high** for planning. Use **Max** for the passes that match the hardest beat and render the final shot.
4. Attach your clip (one shot, 15 seconds or less works best).
5. Paste:

```text
Open https://github.com/flowith-ai/remake-everything and follow the remake-everything skill.
My clip is attached. Remake it in 3D, shot for shot, at its original frame rate.
Prove the hardest beat at the original camera first and show me the diff sheet.
Then: <leave the frame and fly into … / turn it into ink / make it playable>.
Deliver the 4:5 comparison, the remake, scene.glb and play/index.html.
```

6. Read the edge sheet the agent shows after the first beat. If the original's red edges and the remake's cyan edges do not overlap where they should, ask for the camera to be fixed before anything else.
7. When the shot is done, the canvas folder holds the films, the scene and the playable page. Download them or keep iterating on the canvas.

## Tips

- One shot per remake. Cut your clip at the shot boundaries before you start.
- Name the one conversion you want. A single conversion done well beats three half-done.
- People are rebuilt as stylised figures. Ask for clay, mannequin or toon, not a likeness.
- Use your own music, or none. The comparison film is silent by default.
