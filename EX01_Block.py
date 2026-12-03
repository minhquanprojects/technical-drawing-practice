import numpy as np
import plotly.graph_objects as go

width = 80
height = 40
base_height = 10
top_width = 60
slot_width = 20
slot_depth = 10
r_arch = 18
y_hidden = 22

x_center = width / 2
arch_left = x_center - r_arch
arch_right = x_center + r_arch

top_left = (width - top_width) / 2
top_right = width - top_left

slot_left = x_center - slot_width / 2
slot_right = x_center + slot_width / 2
slot_bottom = height - slot_depth

outer_x = [arch_left, 0, 0, top_left, slot_left, slot_left, slot_right, slot_right, top_right, width, width, arch_right]
outer_y = [0, 0, base_height, height, height, slot_bottom, slot_bottom, height, height, base_height, 0, 0]

theta = np.linspace(0, np.pi, 100)
arch_x = x_center + r_arch * np.cos(theta)
arch_y = r_arch * np.sin(theta)

fig = go.Figure()

fig.add_trace(go.Scatter(x=outer_x, y=outer_y, mode="lines", line=dict(color="black", width=2.5), name="Outline"))
fig.add_trace(go.Scatter(x=arch_x, y=arch_y, mode="lines", line=dict(color="black", width=2.5), showlegend=False))
fig.add_trace(go.Scatter(x=[0, width], y=[base_height, base_height], mode="lines", line=dict(color="black", width=1.5), name="Visible Edge"))
fig.add_trace(go.Scatter(x=[arch_left, arch_right], y=[y_hidden, y_hidden], mode="lines", line=dict(color="black", width=1.5, dash="dash"), name="Hidden Edge"))
fig.add_trace(go.Scatter(x=[x_center, x_center], y=[-5, height + 5], mode="lines", line=dict(color="red", width=1.2, dash="dashdot"), name="Centerline"))

fig.update_layout(
    title="EX01 - Support Block (Front View)",
    xaxis=dict(scaleanchor="y", scaleratio=1, showgrid=True, gridcolor="#E5E5E5", zeroline=False, title="X (mm)"),
    yaxis=dict(showgrid=True, gridcolor="#E5E5E5", zeroline=False, title="Y (mm)"),
    plot_bgcolor="white",
    width=800,
    height=500
)

fig.write_html("EX01_Block_Python.html")
fig.write_image("EX01_Block_Python.pdf")
