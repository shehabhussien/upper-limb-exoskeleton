"""
HAND PLATFORM — Part 07
End-effector attachment and hand orthosis.
Supports all fingers + thumb, houses TCP reference marker.
Material: Medical-grade HDPE (white) + Al insert for TCP
Length: 180 mm  |  Mass: ~0.5 kg
Run: python 07_hand_platform.py
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "output_step")
os.makedirs(OUT, exist_ok=True)

L, W, H = 180, 80, 22   # mm

# ── Main palm plate ────────────────────────────────────
palm = (
    cq.Workplane("XY")
    .rect(W, L).extrude(H)
    .edges("|Z").fillet(5)
    .edges(">Z").chamfer(1.5)
)

# ── Finger guide channels (4 fingers) ─────────────────
for i, x in enumerate([-27, -9, 9, 27]):
    channel = (
        cq.Workplane("XY")
        .center(x, 0)
        .rect(10, L - 30).extrude(H + 2)
        .translate((0, 0, -1))
        .cut(
            cq.Workplane("XY")
            .center(x, 0)
            .rect(5, L - 35).extrude(H + 2)
            .translate((0, 0, -1))
        )
    )
    palm = palm.cut(channel)

# ── Thumb opposition slot ──────────────────────────────
thumb_slot = (
    cq.Workplane("XZ")
    .center(W/2 - 10, L/4)
    .slot2D(40, 16, 0)
    .extrude(30)
    .translate((-15, 0, 0))
)
palm = palm.cut(thumb_slot)

# ── Wrist strap slots (2× Velcro) ─────────────────────
for y_pos in [-L*.25, L*.25]:
    slot = (
        cq.Workplane("XY")
        .center(0, y_pos)
        .slot2D(W + 10, 14, 90)
        .extrude(H + 2)
        .translate((0, 0, -1))
    )
    palm = palm.cut(slot)

# ── Dorsal cover mounting holes ────────────────────────
palm = (
    palm
    .faces(">Z").workplane()
    .rect(65, L - 30, forConstruction=True)
    .vertices()
    .hole(4, 10)
)

# ── TCP reference insert (aluminium, centre-bottom) ───
tcp_boss = (
    cq.Workplane("XY")
    .center(0, -L/2 + 10)
    .circle(8).extrude(H + 6)
    .faces(">Z").workplane()
    .hole(4, 8)     # M4 TCP marker threaded hole
)
palm = palm.union(tcp_boss)

# ── Wrist attachment flange (top) ─────────────────────
flange = (
    cq.Workplane("XY")
    .center(0, L/2 - 12)
    .rect(60, 24).extrude(H + 8)
    .edges("|Z").fillet(4)
    .faces(">Z").workplane()
    .polarArray(22, 0, 360, 4).hole(5, 12)
)
palm = palm.union(flange)

cq.exporters.export(palm, os.path.join(OUT, "07_hand_platform.step"))
print("✓ 07_hand_platform.step generated")

try:
    show_object(palm, name="Hand Platform", options={"color":"#90a4ae"})
except NameError:
    pass
