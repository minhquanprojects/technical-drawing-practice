import os
import numpy as np
import plotly.graph_objects as go

def create_orthographic_drawing():
    fig = go.Figure()

    styles = {
        "outline": dict(color="#000000", width=2.1, dash="solid"),
        "hidden": dict(color="#333333", width=1.25, dash="dash"),
        "center": dict(color="#CC0000", width=0.95, dash="dashdot"),
        "hatch": dict(color="#222222", width=0.85, dash="solid"),
        "dim": dict(color="#000000", width=0.85, dash="solid"),
        "border": dict(color="#000000", width=1.8, dash="solid"),
    }

    def line(x, y, st="outline"):
        fig.add_trace(go.Scatter(x=list(x), y=list(y), mode="lines", line=styles[st], showlegend=False, hoverinfo="skip"))

    def arrow(xt, yt, ang, L=2.2, a=0.22):
        x1, y1 = xt - L * np.cos(ang - a), yt - L * np.sin(ang - a)
        x2, y2 = xt - L * np.cos(ang + a), yt - L * np.sin(ang + a)
        fig.add_trace(go.Scatter(x=[xt, x1, x2, xt], y=[yt, y1, y2, yt], mode="lines", fill="toself",
                                 fillcolor="#000000", line=dict(color="#000000", width=0.5), showlegend=False, hoverinfo="skip"))

    def linear_dim(p1, p2, off, txt, shift=2.1, vert=False, font_size=10.5):
        x1, y1, x2, y2 = p1[0], p1[1], p2[0], p2[1]
        d = np.hypot(x2 - x1, y2 - y1)
        nx, ny = -(y2 - y1) / d, (x2 - x1) / d
        s = 1.0 if off >= 0 else -1.0
        line((x1 + 0.6 * s * nx, x1 + (off + 1.5 * s) * nx), (y1 + 0.6 * s * ny, y1 + (off + 1.5 * s) * ny), "dim")
        line((x2 + 0.6 * s * nx, x2 + (off + 1.5 * s) * nx), (y2 + 0.6 * s * ny, y2 + (off + 1.5 * s) * ny), "dim")
        dx1, dy1, dx2, dy2 = x1 + off * nx, y1 + off * ny, x2 + off * nx, y2 + off * ny
        line((dx1, dx2), (dy1, dy2), "dim")
        ang = np.arctan2(dy2 - dy1, dx2 - dx1)
        arrow(dx1, dy1, ang + np.pi)
        arrow(dx2, dy2, ang)
        fig.add_annotation(x=0.5 * (dx1 + dx2) + shift * nx, y=0.5 * (dy1 + dy2) + shift * ny, text=txt,
                           showarrow=False, textangle=-90 if vert else 0, font=dict(size=font_size, color="#000000", family="Arial"))

    # 1. FRONT VIEW
    fx, fy = 32.0, 128.0
    th = np.linspace(0.0, np.pi, 200)
    arch_x = list(fx + 40.0 + 18.0 * np.cos(th))
    arch_y = list(fy + 18.0 * np.sin(th))

    line([fx, fx, fx + 10, fx + 20, fx + 20, fx + 60, fx + 60, fx + 70, fx + 80, fx + 80] + arch_x + [fx],
         [fy, fy + 14, fy + 40, fy + 40, fy + 30, fy + 30, fy + 40, fy + 40, fy + 14, fy] + arch_y + [fy], "outline")

    x_step = 10.0 * (26.0 - 14.0) / (40.0 - 14.0)
    line((fx + x_step, fx + 80.0 - x_step), (fy + 26.0, fy + 26.0), "outline")

    c10 = np.sqrt(18.0**2 - 10.0**2)
    line((fx, fx + 40.0 - c10), (fy + 10.0, fy + 10.0), "hidden")
    line((fx + 40.0 + c10, fx + 80.0), (fy + 10.0, fy + 10.0), "hidden")
    line((fx + 30.0, fx + 30.0), (fy + c10, fy + 30.0), "hidden")
    line((fx + 50.0, fx + 50.0), (fy + c10, fy + 30.0), "hidden")
    line((fx + 40.0, fx + 40.0), (fy - 5.0, fy + 45.0), "center")

    linear_dim((fx + 30.0, fy + 30.0), (fx + 50.0, fy + 30.0), 6.0, "20", shift=2.1)
    linear_dim((fx, fy), (fx + 22.0, fy), -6.5, "22", shift=2.1)
    linear_dim((fx + 80.0, fy), (fx + 80.0, fy + 10.0), -6.5, "10", shift=2.2, vert=True)

    y_r = 1.6
    x_r = fx + 40.0 - np.sqrt(18.0**2 - y_r**2)
    line((x_r, x_r + 10.5), (fy + y_r, fy + y_r), "dim")
    arrow(x_r, fy + y_r, np.pi)
    fig.add_annotation(x=x_r + 6.2, y=fy + y_r + 2.1, text="R18", showarrow=False, font=dict(size=10.5, color="#000000", family="Arial"))

    # 2. TOP VIEW
    tx, ty = 32.0, 66.0
    line((tx, tx + 80, tx + 80, tx, tx), (ty - 24, ty - 24, ty + 24, ty + 24, ty - 24), "outline")

    for xv in (x_step, 80.0 - x_step):
        line((tx + xv, tx + xv), (ty + 14.0, ty + 24.0), "outline")
        line((tx + xv, tx + xv), (ty - 24.0, ty - 14.0), "outline")

    for s in (-1.0, 1.0):
        line((tx + x_step, tx + 80.0 - x_step), (ty + s * 14.0, ty + s * 14.0), "outline")

    for xv in (10.0, 20.0, 60.0, 70.0):
        line((tx + xv, tx + xv), (ty - 14.0, ty + 14.0), "outline")

    x_slot_l, x_slot_r = 40.0 - c10, 40.0 + c10
    for s in (-1.0, 1.0):
        line((tx + 22.0, tx + 22.0), (ty + s * 18.0, ty + s * 24.0), "hidden")
        line((tx + 58.0, tx + 58.0), (ty + s * 18.0, ty + s * 24.0), "hidden")
        line((tx, tx + x_slot_l), (ty + s * 18.0, ty + s * 18.0), "hidden")
        line((tx + x_slot_r, tx + 80.0), (ty + s * 18.0, ty + s * 18.0), "hidden")

    line((tx + x_slot_l, tx + x_slot_l), (ty - 18.0, ty + 18.0), "hidden")
    line((tx + x_slot_r, tx + x_slot_r), (ty - 18.0, ty + 18.0), "hidden")
    line((tx + 30.0, tx + 50.0, tx + 50.0, tx + 30.0, tx + 30.0), (ty - 8.0, ty - 8.0, ty + 8.0, ty + 8.0, ty - 8.0), "hidden")

    line((tx + 40.0, tx + 40.0), (ty - 28.0, ty + 28.0), "center")
    line((tx - 4.0, tx + 84.0), (ty, ty), "center")

    linear_dim((tx, ty + 24.0), (tx + 80.0, ty + 24.0), 6.5, "80", shift=2.1)
    linear_dim((tx + 50.0, ty), (tx + 50.0, ty + 8.0), -1.8, "8", shift=-1.5, vert=True, font_size=9.0)
    linear_dim((tx + 80.0, ty - 14.0), (tx + 80.0, ty + 14.0), -6.5, "28", shift=2.1, vert=True)
    linear_dim((tx + 80.0, ty - 18.0), (tx + 80.0, ty + 18.0), -13.0, "36", shift=2.1, vert=True)
    linear_dim((tx + 80.0, ty - 24.0), (tx + 80.0, ty + 24.0), -19.5, "48", shift=2.1, vert=True)

    # 3. SIDE VIEW (HALF SECTION)
    sx, sy = 200.0, 128.0
    y_pocket = 16.5

    line((sx, sx - 18.0, sx - 18.0, sx - 24.0, sx - 24.0, sx - 14.0, sx - 14.0, sx),
         (sy + 10.0, sy + 10.0, sy, sy, sy + 26.0, sy + 26.0, sy + 40.0, sy + 40.0), "outline")
    line((sx - 24.0, sx + 24.0), (sy + 14.0, sy + 14.0), "outline")

    line((sx - 24.0, sx - 8.0), (sy + 18.0, sy + 18.0), "hidden")
    line((sx - 8.0, sx - 8.0, sx), (sy + 30.0, sy + y_pocket, sy + y_pocket), "hidden")
    line((sx - 14.0, sx), (sy + 30.0, sy + 30.0), "hidden")

    line((sx, sx + 18.0, sx + 18.0, sx + 24.0, sx + 24.0, sx + 14.0, sx + 14.0, sx + 8.0, sx + 8.0, sx),
         (sy + 10.0, sy + 10.0, sy, sy, sy + 26.0, sy + 26.0, sy + 30.0, sy + 30.0, sy + y_pocket, sy + y_pocket), "outline")
    line((sx + 8.0, sx + 24.0), (sy + 18.0, sy + 18.0), "outline")
    line((sx, sx + 8.0), (sy + 30.0, sy + 30.0), "outline")
    line((sx + 14.0, sx + 14.0, sx), (sy + 30.0, sy + 40.0, sy + 40.0), "outline")

    cut_poly = [((8.0, 18.0), (24.0, 18.0)), ((24.0, 18.0), (24.0, 26.0)), ((24.0, 26.0), (14.0, 26.0)),
                ((14.0, 26.0), (14.0, 30.0)), ((14.0, 30.0), (8.0, 30.0)), ((8.0, 30.0), (8.0, 18.0))]
    for c in np.arange(-6.0, 24.0, 2.0):
        pts = []
        for (z1, y1), (z2, y2) in cut_poly:
            f1, f2 = y1 - z1 - c, y2 - z2 - c
            if f1 * f2 <= 0 and (f1 != 0 or f2 != 0):
                t = f1 / (f1 - f2)
                if 0.0 <= t <= 1.0:
                    zi, yi = z1 + t * (z2 - z1), y1 + t * (y2 - y1)
                    if not any(np.hypot(zi - pz, yi - py) < 1e-6 for pz, py in pts):
                        pts.append((zi, yi))
        if len(pts) == 2:
            line((sx + pts[0][0], sx + pts[1][0]), (sy + pts[0][1], sy + pts[1][1]), "hatch")

    line((sx, sx), (sy - 5.0, sy + 45.0), "center")
    linear_dim((sx + 24.0, sy), (sx + 24.0, sy + 40.0), -6.5, "40", shift=2.1, vert=True)

    # 4. ISO A4 BORDER & CUSTOM TITLE BLOCK (140 x 32 mm)
    line((10, 287, 287, 10, 10), (10, 10, 200, 200, 10), "border")
    line((147, 287, 287, 147, 147), (10, 10, 42, 42, 10), "border")
    line((147, 287), (26, 26), "dim")
    line((217, 217), (10, 42), "dim")
    line((147, 217), (34, 34), "dim")
    line((167, 167), (26, 42), "dim")
    line((202, 202), (26, 42), "dim")
    line((267, 267), (10, 26), "dim")
    line((267, 287), (18, 18), "dim")

    font_std = dict(size=8.5, color="#000000", family="Arial")
    font_sm = dict(size=7.2, color="#000000", family="Arial")

    fig.add_annotation(x=157.0, y=38.0, text="Drawn by", showarrow=False, font=font_std)
    fig.add_annotation(x=184.5, y=38.0, text="Ngo Minh Quan", showarrow=False, font=font_std)
    fig.add_annotation(x=209.5, y=38.0, text="3.11.26", showarrow=False, font=font_std)
    fig.add_annotation(x=157.0, y=30.0, text="Checked by", showarrow=False, font=font_std)
    fig.add_annotation(x=184.5, y=30.0, text="-", showarrow=False, font=font_std)
    fig.add_annotation(x=149.5, y=18.0, xanchor="left", text="Personal project - Mechanical internship", showarrow=False, font=font_sm)
    fig.add_annotation(x=252.0, y=34.0, text="CAD EXERCISE 01", showarrow=False, font=dict(size=11.0, color="#000000", family="Arial"))
    fig.add_annotation(x=220.0, y=18.0, xanchor="left", text="Material: -", showarrow=False, font=font_std)
    fig.add_annotation(x=269.0, y=22.0, xanchor="left", text="Scale: 1:1", showarrow=False, font=font_sm)
    fig.add_annotation(x=269.0, y=14.0, xanchor="left", text="DWG No. 01", showarrow=False, font=font_sm)

    fig.update_xaxes(visible=False, range=(0, 297))
    fig.update_yaxes(visible=False, range=(0, 210), scaleanchor="x", scaleratio=1)
    fig.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF", width=1188, height=840, margin=dict(l=0, r=0, t=0, b=0))

    out_dir = os.path.dirname(os.path.abspath(__file__))
    fig.write_html(os.path.join(out_dir, "EX01_Block_Python.html"))
    fig.write_image(os.path.join(out_dir, "EX01_Block_Python.pdf"))

if __name__ == "__main__":
    create_orthographic_drawing()
