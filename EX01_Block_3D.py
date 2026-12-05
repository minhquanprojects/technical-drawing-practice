import os
import struct
import numpy as np

def triangulate_polygon(pts):
    n = len(pts)
    idx = list(range(n))
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def point_in_tri(p, a, b, c):
        return (cross(a, b, p) >= -1e-9 and cross(b, c, p) >= -1e-9 and cross(c, a, p) >= -1e-9)

    while len(idx) > 3:
        m = len(idx)
        ear_found = False
        for k in range(m):
            i_prev, i_curr, i_next = idx[(k - 1) % m], idx[k], idx[(k + 1) % m]
            a, b, c = pts[i_prev], pts[i_curr], pts[i_next]
            if cross(a, b, c) <= 1e-9:
                continue
            if not any(point_in_tri(pts[o], a, b, c) for o in idx if o not in (i_prev, i_curr, i_next)):
                tris.append((i_prev, i_curr, i_next))
                idx.pop(k)
                ear_found = True
                break
        if not ear_found:
            break

    if len(idx) == 3:
        tris.append((idx[0], idx[1], idx[2]))
    return tris

def extrude_slab(pts, z0, z1):
    tris_2d = triangulate_polygon(pts)
    facets = []
    for i0, i1, i2 in tris_2d:
        p0, p1, p2 = pts[i0], pts[i1], pts[i2]
        facets.append(((0.0, 0.0, 1.0), (p0[0], p0[1], z1), (p1[0], p1[1], z1), (p2[0], p2[1], z1)))
        facets.append(((0.0, 0.0, -1.0), (p0[0], p0[1], z0), (p2[0], p2[1], z0), (p1[0], p1[1], z0)))

    n = len(pts)
    for k in range(n):
        a, b = pts[k], pts[(k + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = np.hypot(dx, dy)
        if length < 1e-9:
            continue
        nx, ny = dy / length, -dx / length
        v00, v10, v11, v01 = (a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)
        facets.append(((nx, ny, 0.0), v00, v10, v11))
        facets.append(((nx, ny, 0.0), v00, v11, v01))
    return facets

def build_support_block_stl():
    x_step = 10.0 * (26.0 - 14.0) / (40.0 - 14.0)
    c10 = np.sqrt(18.0**2 - 10.0**2)

    th_full = np.linspace(np.pi, 0.0, 90)
    arch_full = [(40.0 + 18.0 * np.cos(t), 18.0 * np.sin(t)) for t in th_full[1:-1]]

    a_start = np.pi - np.arcsin(10.0 / 18.0)
    a_end = np.arcsin(10.0 / 18.0)
    th_top = np.linspace(a_start, a_end, 70)
    arch_top = [(40.0 + 18.0 * np.cos(t), 18.0 * np.sin(t)) for t in th_top[1:-1]]

    # Half-arch segments for center slice split by through-hole (X = 30..50)
    a_hole_l = np.pi - np.arccos(10.0 / 18.0)
    a_hole_r = np.arccos(10.0 / 18.0)
    th_left = np.linspace(a_start, a_hole_l, 30)
    arch_left = [(40.0 + 18.0 * np.cos(t), 18.0 * np.sin(t)) for t in th_left[1:]]
    th_right = np.linspace(a_hole_r, a_end, 30)
    arch_right = [(40.0 + 18.0 * np.cos(t), 18.0 * np.sin(t)) for t in th_right[:-1]]

    # 1. Outer flanges (|Z| in)
    poly_outer = (
        [(0.0, 0.0), (22.0, 0.0)] + arch_full
        + [(58.0, 0.0), (80.0, 0.0), (80.0, 14.0), (80.0 - x_step, 26.0), (x_step, 26.0), (0.0, 14.0)]
    )

    # 2. Inner flanges above Y = 10 slot (|Z| in)
    poly_inner = (
        [(0.0, 10.0), (40.0 - c10, 10.0)] + arch_top
        + [(40.0 + c10, 10.0), (80.0, 10.0), (80.0, 14.0), (80.0 - x_step, 26.0), (x_step, 26.0), (0.0, 14.0)]
    )

    # 3. Solid upper rib beside through-hole (|Z| in)
    poly_rib = (
        [(0.0, 10.0), (40.0 - c10, 10.0)] + arch_top
        + [(40.0 + c10, 10.0), (80.0, 10.0), (80.0, 14.0), (70.0, 40.0), (60.0, 40.0),
           (60.0, 30.0), (20.0, 30.0), (20.0, 40.0), (10.0, 40.0), (0.0, 14.0)]
    )

    # 4. Center slice split into Left & Right halves by 20 x 16 through-hole (Z in [-8, 8])
    poly_center_left = (
        [(0.0, 10.0), (40.0 - c10, 10.0)] + arch_left
        + [(30.0, 30.0), (20.0, 30.0), (20.0, 40.0), (10.0, 40.0), (0.0, 14.0)]
    )
    poly_center_right = (
        [(50.0, 30.0)] + arch_right
        + [(40.0 + c10, 10.0), (80.0, 10.0), (80.0, 14.0), (70.0, 40.0), (60.0, 40.0), (60.0, 30.0)]
    )

    slabs = [
        (poly_outer, -24.0, -18.0),
        (poly_inner, -18.0, -14.0),
        (poly_rib, -14.0, -8.0),
        (poly_center_left, -8.0, 8.0),
        (poly_center_right, -8.0, 8.0),
        (poly_rib, 8.0, 14.0),
        (poly_inner, 14.0, 18.0),
        (poly_outer, 18.0, 24.0),
    ]

    all_facets = []
    for pts, z0, z1 in slabs:
        all_facets.extend(extrude_slab(pts, z0, z1))

    out_dir = os.path.dirname(os.path.abspath(__file__))
    stl_path = os.path.join(out_dir, "EX01_Block_3D.stl")

    with open(stl_path, "wb") as f:
        header = b"Binary STL - EX01 Support Block (80x48x40 mm)" + b"\x00" * 35
        f.write(header[:80])
        f.write(struct.pack("<I", len(all_facets)))
        for normal, v1, v2, v3 in all_facets:
            f.write(struct.pack("<12fH", *normal, *v1, *v2, *v3, 0))

if __name__ == "__main__":
    build_support_block_stl()
