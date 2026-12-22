# As-rigid-as-possible surface deformation (Sorkine & Alexa, 2007).
#
# Only numpy and scipy, without slope. talk.py shows it in the slides.
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu


def rotations(S):
    # The Newton iteration gives the orthogonal factor U V^T of S = U s V^T, and
    # R = V U^T is its transpose. It works on the 9 entries, and each entry is an
    # array with one value for each vertex. numpy does this much faster than an
    # SVD of each matrix.
    a, b, c, d, e, f, g, h, i = S.reshape(-1, 9).T
    scale = a * a + b * b + c * c + d * d + e * e + f * f + g * g + h * h + i * i
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    hard = ~(det > 1e-12 * scale ** 1.5)
    X = [a.copy(), b.copy(), c.copy(), d.copy(), e.copy(), f.copy(), g.copy(), h.copy(), i.copy()]
    for k in (0, 4, 8):
        X[k][hard] = 1.0
    for k in (1, 2, 3, 5, 6, 7):
        X[k][hard] = 0.0
    for _ in range(6):
        a, b, c, d, e, f, g, h, i = X
        # the inverse transpose is the cofactor matrix divided by the determinant
        C = [e * i - f * h, f * g - d * i, d * h - e * g,
             c * h - b * i, a * i - c * g, b * g - a * h,
             b * f - c * e, c * d - a * f, a * e - b * d]
        det = a * C[0] + b * C[1] + c * C[2]
        nx = sum(x * x for x in X)
        nc = sum(x * x for x in C) / (det * det)
        gamma = (nc / nx) ** 0.25
        X = [0.5 * (gamma * x + y / (gamma * det)) for x, y in zip(X, C)]
    R = np.stack(X, axis=1).reshape(-1, 3, 3).swapaxes(1, 2)
    # reflections and degenerate rings use the SVD, and a reflection becomes the
    # closest rotation
    if hard.any():
        U, _, Vt = np.linalg.svd(S[hard])
        V = np.swapaxes(Vt, 1, 2)
        V[np.linalg.det(V @ np.swapaxes(U, 1, 2)) < 0, :, 2] *= -1
        R[hard] = V @ np.swapaxes(U, 1, 2)
    return R


class Solver:
    def __init__(self, P0, F, fixed):
        self.P0 = np.asarray(P0, dtype=float)
        n = len(self.P0)

        # cotangent weights, half of the cotangent of each opposite angle
        I, J, W = [], [], []
        for k in range(3):
            a, b, c = F[:, k], F[:, (k + 1) % 3], F[:, (k + 2) % 3]
            u, v = self.P0[a] - self.P0[c], self.P0[b] - self.P0[c]
            cot = np.einsum("ij,ij->i", u, v) / np.linalg.norm(np.cross(u, v), axis=1)
            I.append(np.minimum(a, b)); J.append(np.maximum(a, b)); W.append(0.5 * cot)
        w = sp.coo_matrix((np.concatenate(W), (np.concatenate(I), np.concatenate(J))), shape=(n, n)).tocsr()
        w.sum_duplicates()
        w = w + w.T

        # each directed edge i -> j once, so the edges from i give the one-ring of i
        w = w.tocoo()
        self.i, self.j, self.w = w.row, w.col, w.data
        self.e0 = self.P0[self.i] - self.P0[self.j]
        self.we0 = 0.5 * self.w[:, None] * self.e0
        # the sums over the one-ring of each vertex, done as one sparse product
        self.ring_sum = sp.csr_matrix((np.ones(len(self.i)), (self.i, np.arange(len(self.i)))), shape=(n, len(self.i)))

        L = sp.diags(np.asarray(w.sum(axis=1)).ravel()) - w
        L = L.tocsr()
        imposed = np.zeros(n, dtype=bool)
        imposed[fixed] = True
        self.free = np.flatnonzero(~imposed)
        self.fixed = np.flatnonzero(imposed)
        self.Lfc = L[self.free][:, self.fixed]
        # factored once, so each global step is only a back-substitution
        self.solve_free = splu(L[self.free][:, self.free].tocsc()).solve

        # R_i can go out of the sum over the ring of i, so half of each global step
        # does not change
        self.ring_e0 = self.ring_sum @ self.we0
        self.R = np.tile(np.eye(3), (n, 1, 1))

    def local_step(self, P):
        e = P[self.i] - P[self.j]
        S = self.ring_sum @ (self.w[:, None] * np.einsum("ka,kb->kab", self.e0, e).reshape(-1, 9))
        self.R = rotations(S.reshape(-1, 3, 3))

    def global_step(self, P):
        own = np.einsum("kab,kb->ka", self.R, self.ring_e0)
        theirs = self.ring_sum @ np.einsum("kab,kb->ka", self.R[self.j], self.we0)
        B = (own + theirs)[self.free] - self.Lfc @ P[self.fixed]
        P[self.free] = self.solve_free(B)

    def energy(self, P):
        e = P[self.i] - P[self.j]
        r = e - np.einsum("kab,kb->ka", self.R[self.i], self.e0)
        return float(np.sum(self.w * np.einsum("ka,ka->k", r, r)))

    def rotation_angles(self):
        tr = np.trace(self.R, axis1=1, axis2=2)
        return np.arccos(np.clip(0.5 * (tr - 1), -1, 1))

    def neighbours(self, v):
        return self.j[self.i == v]
