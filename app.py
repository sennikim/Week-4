
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import random, io

st.set_page_config(page_title="Week 4 – Interactive Flowers & Spheres", page_icon="🎨", layout="centered")
st.title("🎨 Week 4 – Interactive Poster (Flowers & Spheres)")
st.caption("Kim Seyeon | Arts & Advanced Big Data")

# -------------------------
# Palettes
PALETTES = [
    ["#FFB3BA", "#FFDFBA", "#FFFFBA", "#BAFFC9", "#BAE1FF"],
    ["#F7C8E0", "#FFDDCC", "#FFE6EB", "#D6F5F5", "#C9E4FF"],
    ["#FDE2E4", "#FAD2E1", "#E2ECE9", "#BEE1E6", "#C6DEF1"],
    ["#FF4C4C", "#FFD93D", "#6BCB77", "#4D96FF", "#FF6F91"],  # vivid pastel (for Part B too)
]

# -------------------------
# Generators
def generate_flower(center=(0.5, 0.5), petals=8, radius=0.2, points=50):
    curves = []
    angles = np.linspace(0, 2*np.pi, petals, endpoint=False)
    for a in angles:
        t = np.linspace(0, 1, points)
        x = center[0] + t * radius * np.cos(a) + np.random.normal(0, 0.01, size=points)
        y = center[1] + t * radius * np.sin(a) + np.random.normal(0, 0.01, size=points)
        curves.append((x, y))
    return curves

def generate_sphere(center=(0.5, 0.5), radius=0.05, points=100):
    t = np.linspace(0, 2*np.pi, points)
    x = center[0] + radius * np.cos(t)
    y = center[1] + radius * np.sin(t)
    return x, y

# -------------------------
# State
if "flowers" not in st.session_state:
    st.session_state.flowers = [generate_flower()]
if "spheres" not in st.session_state:
    st.session_state.spheres = [generate_sphere()]

# -------------------------
# Sidebar Controls (common)
mode = st.sidebar.radio("Mode", ["🌸 Flower (Part A)", "🍓 Sphere (Part B)"])
seed_value = st.sidebar.slider("🎲 Random Seed", 0, 9999, 0)
random.seed(seed_value); np = __import__("numpy"); np.random.seed(seed_value)  # ensure numpy RNG seeded

# Palette selection (index)
palette_idx = st.sidebar.selectbox("Palette", list(range(len(PALETTES))), format_func=lambda i: f"Palette #{i}")

# -------------------------
# Mode-specific sliders
if "Flower" in mode:
    layers = st.sidebar.slider("Layers", 1, 12, 3)
    wobble = st.sidebar.slider("Wobble (noise)", 0.0, 0.10, 0.01, 0.005)
    # Add flower controls
    st.subheader("🌸 Flower Controls")
    c1, c2, c3 = st.columns(3)
    with c1:
        fx = st.number_input("X (0~1)", min_value=0.0, max_value=1.0, value=0.5, step=0.01)
    with c2:
        fy = st.number_input("Y (0~1)", min_value=0.0, max_value=1.0, value=0.5, step=0.01)
    with c3:
        fr = st.slider("Radius", 0.05, 0.40, 0.20, 0.01)
    petals = st.slider("Petals", 4, 16, 8, 1)
    if st.button("➕ Add Flower"):
        st.session_state.flowers.append(generate_flower(center=(fx, fy), petals=petals, radius=fr))

else:
    layers = st.sidebar.slider("Layers", 1, 15, 5)
    shadow_offset = st.sidebar.slider("Shadow Offset", 0.0, 0.08, 0.02, 0.005)
    # Add sphere controls
    st.subheader("🍓 Sphere Controls")
    c1, c2, c3 = st.columns(3)
    with c1:
        sx = st.number_input("X (0~1)", min_value=0.0, max_value=1.0, value=0.5, step=0.01, key="sx")
    with c2:
        sy = st.number_input("Y (0~1)", min_value=0.0, max_value=1.0, value=0.5, step=0.01, key="sy")
    with c3:
        sr = st.slider("Radius", 0.01, 0.20, 0.05, 0.005, key="sr")
    if st.button("➕ Add Sphere"):
        st.session_state.spheres.append(generate_sphere(center=(sx, sy), radius=sr))

# -------------------------
# Draw
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
colors = PALETTES[palette_idx]

if "Flower" in mode:
    for flower in st.session_state.flowers:
        for (x, y) in flower:
            for l in range(layers):
                xs = x + np.random.normal(0, wobble, size=len(x))
                ys = y + np.random.normal(0, wobble, size=len(y))
                ax.plot(xs, ys,
                        color=random.choice(colors),
                        linewidth=3 + (layers - l),
                        alpha=0.6,
                        solid_capstyle='round')
    ax.set_title(f"🌸 Spring Abstract | Layers={layers}, Wobble={wobble:.3f}, Palette={palette_idx}")
else:
    for (x, y) in st.session_state.spheres:
        for l in range(layers):
            xs = x + (shadow_offset * (layers - l))
            ys = y - (shadow_offset * (layers - l))
            ax.fill(xs, ys, color="gray", alpha=0.2)  # shadow
            ax.fill(x, y, color=random.choice(colors), alpha=0.9)  # sphere
    ax.set_title(f"🍓 Fruity 3D Poster | Layers={layers}, Shadow={shadow_offset:.3f}, Palette={palette_idx}")

st.pyplot(fig)

# -------------------------
# Save/Download
st.divider()
c1, c2 = st.columns(2)
with c1:
    fname = st.text_input("Save filename (PNG)", value="week4_poster.png")
with c2:
    if st.button("💾 Save & Download PNG"):
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=300, bbox_inches="tight")
        buf.seek(0)
        st.download_button("⬇️ Download PNG", data=buf, file_name=fname, mime="image/png")
        st.success("Image prepared! Click the download button above.")

# Clear buttons
st.divider()
c3, c4 = st.columns(2)
with c3:
    if st.button("🧹 Clear Flowers"):
        st.session_state.flowers = []
with c4:
    if st.button("🧹 Clear Spheres"):
        st.session_state.spheres = []
