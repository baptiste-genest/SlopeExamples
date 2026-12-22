# A mesh built in Python, an updater whose shape is a snippet section, and the
# two ways of showing a scalar field. The same talk as ../ripple.
#
#   pip install "slope-slides>=0.3.1"
#   python talk.py
import numpy as np
import slope
from slope import polyscope_bindings as psb

N = 128

deck = slope.DeckLoader()
deck.init("ripple", "deck.yaml")

# a (N+1) x (N+1) grid on [-1, 1]^2, with two triangles in each cell
x = np.linspace(-1.0, 1.0, N + 1)
X, Y = np.meshgrid(x, x)
rest = np.column_stack([X.ravel(), Y.ravel(), np.zeros(X.size)])
ids = np.arange((N + 1) ** 2).reshape(N + 1, N + 1)
a, b = ids[:-1, :-1].ravel(), ids[:-1, 1:].ravel()
c, d = ids[1:, 1:].ravel(), ids[1:, :-1].ravel()
F = np.concatenate([np.column_stack([a, b, c]), np.column_stack([a, c, d])])

sheet = slope.Mesh.Add(rest, F)
r2 = np.sum(rest[:, :2] ** 2, axis=1)

# it has bounds, so the Tuner shows a slider. Press A to open it, Ctrl+S to save.
amplitude = slope.Params.Add("ripple/amplitude", 0.18, 0.0, 0.5)

# any polyscope quantity can become a primitive, and the deck can then show it on
# its own slide
height = sheet.pc.add_vertex_scalar_quantity("height", np.zeros(len(rest), dtype=np.float32))
height.set_color_map("coolwarm")
# without a fixed range, polyscope adapts the colors to the data
height.set_map_range((-0.25, 0.25))
field = slope.AddPolyscopeQuantity(height)

# MeshScalarField keeps a copy of the vertex values. Its intro first changes the
# surface color to the color map, then shows the field.
profile = slope.MeshScalarField.Add(sheet, "envelope", np.exp(-1.5 * r2), "viridis")
profile.color_split = 0.4  # part of the intro used for the color change

sheet.pc.set_color(psb.glm_vec3(0.93, 0.90, 0.86))
sheet.pc.set_material("wax")


def ripple(t):
    wave = slope.Snippet.fn("wave", 1, 0.0)  # once per frame
    # one call for each vertex, and the loop runs in C++, not in Python
    h = float(amplitude) * wave.map(r2)
    sheet.updateMesh(np.column_stack([rest[:, 0], rest[:, 1], h]))
    field.update(h)


sheet.updater = ripple

# the names that deck.yaml uses with `object:`
deck.registerObject("sheet", sheet)
deck.registerObject("height", field)
deck.registerObject("envelope", profile)

deck.run()
