"""
UPPER ARM LINK — Part 03
Structural link from shoulder to elbow.
Contains motor mount boss (top) and encoder mount (mid).
Material: 6061-T6 Aluminium tube  |  OD=60 mm, wall=5 mm, L=330 mm
Mass (empty tube): ~0.38 kg + motor assembly ~1.82 kg = ~2.2 kg total
Run: python 03_upper_arm.py
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "output_step")
os.makedirs(OUT, exist_ok=True)

OD   = 60    # outer diameter mm
WALL = 5     # wall thickness mm
L    = 330   # length mm
ID   = OD - 2*WALL

# ── Main tube ─────────────────────────────────────────
tube = (
    cq.Workplane("XY")
    .circle(OD/2).extrude(L)
    .faces(">Z").workplane()
    .circle(ID/2).cutThruAll()
)

# ── Top motor mount flange ─────────────────────────────
top_flange = (
    cq.Workplane("XY")
    .circle(OD/2 + 8).extrude(12)
    .faces(">Z").workplane()
    .circle(OD/2 - WALL).cutThruAll()
    # Bolt circle M5 × 8
    .faces(">Z").workplane()
    .polarArray(OD/2 + 4, 0, 360, 8)
    .hole(5.5)
)
tube = tube.union(top_flange)

# ── Bottom elbow mount flange ──────────────────────────
bot_flange = (
    cq.Workplane("XY")
    .circle(OD/2 + 6).extrude(10)
    .translate((0, 0, L - 10))
    .faces("<Z").workplane().circle(ID/2).cutThruAll()
    .faces(">Z").workplane()
    .polarArray(OD/2 + 2, 0, 360, 6)
    .hole(5.5)
)
tube = tube.union(bot_flange)

# ── Encoder mount boss (at L/3 from top) ──────────────
enc_boss = (
    cq.Workplane("XZ")
    .center(0, L/3)
    .circle(8).extrude(OD/2 + 14)
    .faces(">Y").workplane()
    .hole(6)
)
tube = tube.union(enc_boss)

# ── Wire channel (groove along length) ────────────────
groove = (
    cq.Workplane("XY")
    .center(OD/2 - 2, 0)
    .box(6, 8, L + 2)
)
tube = tube.cut(groove)

# ── Stiffening ribs (2× internal) ─────────────────────
rib = (
    cq.Workplane("XY")
    .center(0, 0)
    .box(WALL*1.5, ID*2, 4)
    .translate((0, 0, L/2))
)
tube = tube.union(rib)

# ── Chamfer tube ends ──────────────────────────────────
tube = tube.edges("<Z or >Z").chamfer(1.5)

cq.exporters.export(tube, os.path.join(OUT, "03_upper_arm.step"))
print("✓ 03_upper_arm.step generated")

try:
    show_object(tube, name="Upper Arm", options={"color":"#1565c0"})
except NameError:
    pass
