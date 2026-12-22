# As-rigid-as-possible deformation, presented with slope, from Python.
#
# The same talk as ../arap, written in Python. The solver is in arap.py, the
# slides in deck.yaml, the timing in snippets.lua, and the two panels are
# shaders. When you save this file or arap.py, slope reloads the slides.
#
#   pip install "slope-slides>=0.3.1" scipy
#   python talk.py
import numpy as np
import slope
from slope import polyscope_bindings as psb

from arap import Solver

MAX_SWEEPS = 10

# the point where the ear is pulled. snippets.lua gives the progress.
PULL = np.array([0.34, 0.13, -0.05])

deck = slope.DeckLoader()
deck.init("arap", "deck.yaml")


# y is up in the obj file and z is up in slope. The bunny is also centered in
# the unit box.
def load_bunny():
    mesh = slope.Mesh.Add("bunny.obj", False)
    mesh.normalize()
    V = mesh.getVertices()
    V = np.column_stack([V[:, 0], -V[:, 2], V[:, 1]])
    lo, hi = V.min(axis=0), V.max(axis=0)
    V = (V - 0.5 * (lo + hi)) / (hi - lo).max()
    mesh.updateMesh(V)
    return mesh, V


mesh, P0 = load_bunny()
F = mesh.getFaces()
by_height = np.argsort(P0[:, 2])
pinned = by_height[: len(P0) // 20]
handle = by_height[-1]
solver = Solver(P0, F, np.append(pinned, handle))

state = {"P": P0.copy(), "curve": np.ones(1), "last": None}


# the energy is plotted only before the "live" keyframe, so it is not computed
# when you drag the handle
def solve(goal, sweeps, plot=True):
    P = P0.copy()
    P[handle] = goal
    solver.local_step(P)
    curve = [solver.energy(P)] if plot else []
    for _ in range(sweeps):
        solver.global_step(P)
        solver.local_step(P)
        if plot:
            curve.append(solver.energy(P))
    state["P"] = P
    if plot:
        state["curve"] = np.array(curve) / max(curve[0], 1e-12)


# the vertex with the largest rotation of its one-ring, on the side that the
# camera shows
solve(P0[handle] + PULL, 6)
angle = solver.rotation_angles()
towards_camera = np.array([2.05, -2.15, 1.05])
towards_camera /= np.linalg.norm(towards_camera)
seen = (np.linalg.norm(P0 - P0[handle], axis=1) >= 0.06) & \
       (P0 @ towards_camera / np.linalg.norm(P0, axis=1) >= 0.10)
ring_v = int(np.flatnonzero(seen)[np.argmax(angle[seen])])
ring_js = set(solver.neighbours(ring_v).tolist())

# the talk sets the goal before the "live" keyframe, and the gizmo sets it after
grab = slope.Params.AddVec("arap/handle", P0[handle] + PULL)
live_sweeps = slope.Params.AddInt("arap/sweeps", 4, 0, MAX_SWEEPS).show(slope.Params.Visible.Panel)


def target(t):
    if t.afterKeyframe("live"):
        return grab.value
    return P0[handle] + float(slope.Snippet.get("pull")) * PULL


def sweep_count(t):
    n = live_sweeps.value if t.afterKeyframe("live") else int(slope.Snippet.get("sweeps"))
    return int(np.clip(n, 0, MAX_SWEEPS))


rotation = mesh.pc.add_vertex_scalar_quantity("rotation", solver.rotation_angles().astype(np.float32))
rotation.set_color_map("reds")
rotation.set_map_range((0.0, 1.1))
turn = slope.AddPolyscopeQuantity(rotation)

mesh.pc.set_color(psb.glm_vec3(0.93, 0.90, 0.86))
mesh.pc.set_material("wax")
mesh.pc.set_smooth_shade(False)
mesh.pc.set_edge_width(0.6)


def deform(t):
    live = t.afterKeyframe("live")
    slope.Params.setVisible("arap/handle", slope.Params.Visible.Handle if live else slope.Params.Visible.None_)
    if not live:
        grab.set(P0[handle] + PULL)

    goal, sweeps = target(t), sweep_count(t)
    # the updater runs at each frame, so it solves again only when an input
    # changed
    key = (tuple(goal), sweeps)
    if key != state["last"]:
        state["last"] = key
        solve(goal, sweeps, plot=not live)
        mesh.updateMesh(state["P"])
        turn.update(solver.rotation_angles())


mesh.updater = deform


# polyscope numbers the edges in the order of their first face, so this loop
# reads the faces in the same order to get the index of each edge
def ring_edges():
    seen, on = set(), []
    for f in F:
        for k in range(3):
            a, b = sorted((int(f[k]), int(f[(k + 1) % 3])))
            if (a, b) in seen:
                continue
            seen.add((a, b))
            on.append((a == ring_v and b in ring_js) or (b == ring_v and a in ring_js))
    return np.array(on, dtype=np.float32)


on = ring_edges()
mesh.pc.set_edge_permutation(np.arange(len(on), dtype=np.int32), len(on))
ring_q = mesh.pc.add_edge_scalar_quantity("one ring", on)
ring_q.set_color_map("reds")
ring_q.set_map_range((0.0, 1.0))
ring = slope.AddPolyscopeQuantity(ring_q)

pins = slope.PointCloud.Add(P0[pinned], 0.011)
pins.pc.set_color(psb.glm_vec3(0.16, 0.20, 0.25))

grip = slope.Point.Add(lambda: grab.value, 0.022)
grip.pc.set_color(psb.glm_vec3(0.886, 0.447, 0.357))

rest_grip = slope.Point.Add(P0[handle], 0.016)
rest_grip.pc.set_color(psb.glm_vec3(0.482, 0.545, 0.639))

# "follow:" in deck.yaml uses these, and slope projects them again at each frame
deck.registerPlacer("rest_point", lambda: slope.WorldToScreen(P0[handle]))
deck.registerPlacer("target_point", lambda: slope.WorldToScreen(grab.value))

# the frames use the name of one of these three groups, instead of a list of
# objects
bunny = slope.PrimitiveGroup()
bunny << mesh << pins << grip << rest_grip
bunny_field = slope.PrimitiveGroup()
bunny_field << mesh << pins << grip << rest_grip << turn
one_ring = slope.PrimitiveGroup()
one_ring << mesh << pins << ring

deck.registerObject("bunny", bunny)
deck.registerObject("bunny_field", bunny_field)
deck.registerObject("one_ring", one_ring)

plot = slope.Shader.FromFile("energy.frag")
plot.setResolution(760, 380)
plot.set("max_sweeps", float(MAX_SWEEPS))
plot.updater = lambda t: plot.set("energies", state["curve"])
deck.registerObject("energy_plot", plot)

deck.run()
