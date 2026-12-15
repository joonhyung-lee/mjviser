# Uniform vertex colors

![Median time per operation](comparison.png)

## Reproduce

Use Git and uv. The script generates three icospheres locally and binds a viewer to loopback. It needs no robot assets, browser or GPU.

```sh
git clone -b bench/uniform-vertex-colors https://github.com/joonhyung-lee/mjviser.git
cd mjviser
git worktree add --detach ../mjviser-after 83184d5ceac42329f0ee05532b745fd8c110e685
uv run --frozen --python 3.14 python benchmark/measure.py
cp timings.json benchmark/before.json
script="$PWD/benchmark/measure.py"
(cd ../mjviser-after && uv run --frozen --python 3.14 python "$script")
cp ../mjviser-after/timings.json benchmark/after.json
uv run --frozen --python 3.14 --with matplotlib python benchmark/plot.py
```

The benchmark branch adds only this directory to upstream `a9e52d5`. The second worktree contains the proposed patch. Each command imports mjviser from its own project. The plot compares SHA-256 hashes of the merged vertices, triangle indices and RGBA arrays at all sizes and stops on a mismatch.

## Measurements

Each row in the JSON files contains three separate wall times in milliseconds. They overlap in scope and should not be summed.

1. `_can_merge_vertices` on an opaque single-color trimesh.
2. `merge_geoms` on a compiled MuJoCo model with a single mesh.
3. `ViserMujocoScene` construction with one environment and no browser connected.

One warmup precedes nine timed repetitions per size. The plot shows the largest size with each before bar set to 100%. Compilation, server startup, network transfer and browser rendering are outside the timed sections. The recorded results are from an Apple M4 Pro with Python 3.14.6, NumPy 2.4.3, trimesh 4.11.5 and MuJoCo 4.0.1. Absolute times vary by machine.
