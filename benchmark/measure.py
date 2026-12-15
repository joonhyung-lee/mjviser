"""Measure a local mjviser checkout with an in-memory MuJoCo model."""

import hashlib
import json
import platform
from pathlib import Path
from time import perf_counter_ns

import mujoco as mj
import numpy as np
import trimesh
import viser

from mjviser import conversions
from mjviser.scene import ViserMujocoScene


def make_model(mesh):
  spec = mj.MjSpec()
  spec.add_mesh(
    name="ball",
    uservert=mesh.vertices.ravel(),
    userface=mesh.faces.ravel(),
    maxhullvert=64,
  )
  body = spec.worldbody.add_body()
  body.add_freejoint()
  body.add_geom(type=mj.mjtGeom.mjGEOM_MESH, meshname="ball", rgba=[0.1, 0.6, 0.8, 1])
  return spec.compile()


def measure(server, subdivisions):
  mesh = trimesh.creation.icosphere(subdivisions=subdivisions)
  mesh.visual.vertex_colors = [25, 153, 204, 255]
  model = make_model(mesh)
  merged = conversions.merge_geoms(model, [0])
  digest = hashlib.sha256()
  for array in (merged.vertices, merged.faces, merged.visual.vertex_colors):
    digest.update(array.tobytes())

  samples = []
  for i in range(10):
    server.scene.reset()
    start = perf_counter_ns()
    uniform = conversions._can_merge_vertices(mesh)
    checked = perf_counter_ns()
    result = conversions.merge_geoms(model, [0])
    converted = perf_counter_ns()
    scene = ViserMujocoScene(server, model, 1)
    built = perf_counter_ns()
    assert uniform
    if i:
      samples.append(
        [
          (checked - start) / 1e6,
          (converted - checked) / 1e6,
          (built - converted) / 1e6,
        ]
      )
    del scene, result
  print(len(mesh.vertices), np.median(samples, axis=0))
  return dict(vertices=len(mesh.vertices), sha256=digest.hexdigest(), ms=samples)


if __name__ == "__main__":
  server = viser.ViserServer(host="127.0.0.1", port=0, verbose=False)
  try:
    results = [measure(server, level) for level in (4, 6, 7)]
  finally:
    server.stop()
  data = dict(
    python=platform.python_version(),
    numpy=np.__version__,
    trimesh=trimesh.__version__,
    mujoco=mj.__version__,
    results=results,
  )
  Path("timings.json").write_text(json.dumps(data, indent=2) + "\n")
