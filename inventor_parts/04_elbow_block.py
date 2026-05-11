"""
ELBOW PIVOT BLOCK — Part 04
Single-axis revolute joint (J4: 0° → 145°).
Houses T-Motor AK60-6 + 2× angular contact bearings.
Material: 17-4 PH Stainless Steel (high-load pivot)
Run: python 04_elbow_block.py
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "output_step")
os.makedirs(OUT, exist_ok=True)

# ── Main pivot body ────────────────────────────────────
# Saddle shape: two flanges connected by a web
W   = 80   # total width mm
H   = 70   # height mm
D   = 55   # depth mm

body = (
    cq.Workplane("XY")
    .rect(W, D).extrude(H)
    .edges("|Z").fillet(8)
)

# ── Central pivot bore (bearing seats) ────────────────
# Two bearing seats 72 mm apart (matches upper arm OD)
body = (
    body
    .faces(">X").workplane()
    .circle(36).cutThruAll()          # main bore  Ø72
)

# Inner bearing shoulder
body = (
    body
    .faces(">X").workplane()
    .circle(32).cutBlind(-10)         # bearing seat step
)

# ── Motor pocket (AK60-6 diameter ~86 mm) ─────────────
body = (
    body
    .faces(">Z").workplane()
    .circle(44).cutBlind(-35)         # motor recess
)

# ── Hardstop pins (limit 145°) ─────────────────────────
# Pin hole at 145° position
body = (
    body
    .faces(">X").workplane()
    .center(30, 0)
    .hole(5, 15)
)

# ── Lightening pockets ─────────────────────────────────
body = (
    body
    .faces(">Y").workplane()
    .rect(45, 30).cutBlind(-18)
    .faces("<Y").workplane()
    .rect(45, 30).cutBlind(-18)
)

# ── Bolt pattern to upper arm ──────────────────────────
body = (
    body
    .faces(">Z").workplane()
    .polarArray(30, 0, 360, 6)
    .hole(5.5, 15)
)

# ── Bolt pattern to forearm ────────────────────────────
body = (
    body
    .faces("<Z").workplane()
    .polarArray(28, 0, 360, 6)
    .hole(5.5, 12)
)

body = body.edges().chamfer(.8)

cq.exporters.export(body, os.path.join(OUT, "04_elbow_block.step"))
print("✓ 04_elbow_block.step generated")

try:
    show_object(body, name="Elbow Block", options={"color":"#b71c1c"})
except NameError:
    pass
