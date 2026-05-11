"""
WRIST GIMBAL BLOCK — Part 06
2-DOF wrist joint housing (J6 flex/ext + J7 radial/ulnar dev).
Houses 2× T-Motor AK10-9.
Material: 6061-T6 Aluminium  |  Mass: ~0.35 kg
Run: python 06_wrist_block.py
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "output_step")
os.makedirs(OUT, exist_ok=True)

# ── Wrist block body ───────────────────────────────────
W, H, D = 55, 45, 40

body = (
    cq.Workplane("XY")
    .rect(W, D).extrude(H)
    .edges("|Z").fillet(6)
    .edges(">Z").chamfer(2)
    .edges("<Z").chamfer(2)
)

# ── Bore for J6 flex/ext pivot ─────────────────────────
body = (
    body
    .faces(">X").workplane()
    .circle(22).cutThruAll()          # Ø44 main bore
    .faces(">X").workplane()
    .circle(18).cutBlind(-8)          # bearing shoulder
)

# ── Motor pocket (J6) ─────────────────────────────────
body = (
    body
    .faces(">Z").workplane()
    .circle(26).cutBlind(-28)         # AK10-9 motor seat
)

# ── J7 deviation axis boss ─────────────────────────────
dev_boss = (
    cq.Workplane("YZ")
    .center(0, H/2 + 10)
    .circle(14).extrude(20)
    .translate((0, 0, 0))
    .faces(">X").workplane()
    .circle(10).cutThruAll()
)
body = body.union(dev_boss)

# ── Bolt pattern to forearm ────────────────────────────
body = (
    body
    .faces("<Z").workplane()
    .polarArray(22, 0, 360, 6).hole(5, 12)
)

# ── Cable exit slot ────────────────────────────────────
body = (
    body
    .faces(">Y").workplane()
    .center(0, 0)
    .slot2D(20, 8, 0)
    .cutBlind(-10)
)

body = body.edges().chamfer(.7)

cq.exporters.export(body, os.path.join(OUT, "06_wrist_block.step"))
print("✓ 06_wrist_block.step generated")

try:
    show_object(body, name="Wrist Block", options={"color":"#b71c1c"})
except NameError:
    pass
