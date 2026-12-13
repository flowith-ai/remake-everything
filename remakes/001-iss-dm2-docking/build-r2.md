# Build Round 2

Open `scene/scene-r2.blend` in Blender 5.3.0. There are four numbered shot scenes, two studies, and **Leave the frame**. The editable geometry, lighting, cameras, frame keys and both necessary Earth maps are self-contained. The game uses a small Y-up GLB of the same Dragon and local docking equipment. The source MP4 files are required only if rebuilding diagnostics or comparisons; supply them separately in `../../refs/`.

Blender uses `--device OPTIX` on the RTX runner; substitute `--device CPU` as needed. `--frames` uses the zero-based source frame index. Beauty, clay and wire use the same active frame and camera. Cycles renders the picture before the optical response is applied in a separate, reproducible pass.

```bash
# Run from Remake/001-iss-dm2-docking/.
R2_SCRATCH=$(mktemp -d)
R2_REFS=$(realpath ../../refs)
R2_ROOT=$PWD
python3 src/get-assets-r2.py "$R2_SCRATCH/assets"
blender -b -t 5 --python-exit-code 21 --python src/render-r2.py -- \
  --build --assets "$R2_SCRATCH/assets" --save "$R2_SCRATCH/raw.blend"
blender -b "$R2_SCRATCH/raw.blend" --python-exit-code 21 --python src/clean-scene-r2.py -- "$R2_SCRATCH/scene-r2.blend"

# Keep raw captures and scratch files outside the canvas. Make a package copy for generated output.
R2_BUILD="$R2_SCRATCH/001-iss-dm2-docking"
mkdir -p "$R2_BUILD/out" "$R2_BUILD/review" "$R2_SCRATCH/incoming"
for shot in 1 2 3 4; do
  for pass in beauty clay wire; do
    case "$pass" in beauty) R2_SPP=28; R2_CRF=17;; clay) R2_SPP=10; R2_CRF=19;; wire) R2_SPP=5; R2_CRF=21;; esac
    blender -b "$R2_SCRATCH/scene-r2.blend" --python-exit-code 21 --python src/render-r2.py -- \
      --shot "$shot" --layer "$pass" --samples "$R2_SPP" --threads 5 --device OPTIX --frames all \
      --out "$R2_SCRATCH/raw-$shot-$pass" --crf "$R2_CRF" --video "$R2_SCRATCH/incoming/shot0$shot-$pass.mp4"
  done
  python3 src/camera-process-r2.py "$shot" "$R2_SCRATCH/incoming/shot0$shot-beauty.mp4" "$R2_BUILD/out/shot0$shot-r2.mp4"
done
blender -b "$R2_SCRATCH/scene-r2.blend" --python-exit-code 21 --python src/render-r2.py -- \
  --shot orbit --samples 20 --threads 6 --device OPTIX --frames all --out "$R2_SCRATCH/orbit" \
  --crf 17 --video "$R2_SCRATCH/incoming/orbit-beauty.mp4"

git clone --depth 1 https://github.com/flowith-ai/remake-everything "$R2_SCRATCH/remake-everything"
# Review was built with remake-everything commit 503e545a99b37c9edba314eec4d4ad90a3b81268.
R2_TOOL="$R2_SCRATCH/remake-everything/tools/remake.py"
for mode in '--shots 1 2 3 4' ''; do
  python3 src/package-r2.py --project "$R2_BUILD" --reference "$R2_REFS" --incoming "$R2_SCRATCH/incoming" \
    --work "$R2_SCRATCH/packaging" --remake "$R2_TOOL" $mode
done
```

For the game, `src/game-mesh-r2.py` exports the two movable groups and camera; `src/optimize-game-r2.mjs` joins and compresses them. Python image/analysis helpers use Pillow, OpenCV and NumPy. The browser build uses Three.js 0.179.1, Meshoptimizer and `esbuild`; the GLB optimization scripts also need `@gltf-transform/core`, `@gltf-transform/extensions`, and `@gltf-transform/functions` 4.5.x. Install them into a scratch folder and run the node scripts beside that folder's dependencies. `src/bundle-game-r2.mjs` embeds the geometry and JavaScript so the delivered `play/index-r2.html` opens directly from disk without a server. Meshopt is included in the game bundle. The [portable game archive](play/soft-capture-r2.zip) contains `index.html` and `scene.glb` under the conventional names.

`remake-r2.json` follows the upstream format. It is suffixed alongside the R1 manifest so the first delivery remains reproducible. For upstream validation in a separate scratch directory named `001-iss-dm2-docking`, copy the R2 manifest as `remake.json` and include its relative paths, then run `python3 tools/remake.py validate /path/to/001-iss-dm2-docking`.

| Asset | Source and use |
|---|---|
| DM-2 footage | [NASA/JSC catalogue](https://images.nasa.gov/details/jsc2020m000166_DM-2_Docking_200531). Four separately supplied cuts, identified and hashed in `scene/timeline-r2.json`. The original pixels do not enter modeling, lighting, rendering, graded rebuilds or the game. |
| ISS exterior | [NASA Science ISS 3D Model](https://science.nasa.gov/resource/international-space-station-3d-model/), `ISS_stationary.glb`. Wide station geometry is adapted, existing atlas textures are removed, and the visible PMA/IDA is built for this reconstruction. NASA’s [ISS facts and figures](https://www.nasa.gov/international-space-station/space-station-facts-and-figures/) gave a scale check. |
| Earth | NASA Blue Marble Next Generation `world.200407.3x5400x2700.jpg` and NASA Blue Marble `cloud_combined_2048.tif`. They are georeferenced textures for the orbit, separate from the archived video. Downloads and SHA-256 checks are in `src/get-assets-r2.py`. |

NASA archive imagery and the listed NASA Earth data are credited as public domain. The reconstruction carries no NASA or SpaceX insignia and implies no endorsement. These credits do not relicense the NASA source assets.
