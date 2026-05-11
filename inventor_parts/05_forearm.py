"""
FOREARM LINK — Part 05
Structural link from elbow to wrist.
Contains forearm rotation bearing (J5 pro/sup) at mid-span.
Material: 6061-T6 Aluminium tube  |  OD=56 mm, wall=4.5 mm, L=270 mm
Run: python 05_forearm.py
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "output_step")
os.makedirs(OUT, exist_ok=True)

OD   = 56
WALL = 4.5
ID   = OD - 2*WALL
L    = 270

# ── Main tube ─────────────────────────────────────────
tube = (
    cq.Workplane("XY")
    .circle(OD/2).extrude(L)
    .faces(">Z").workplane()
    .circle(ID/2).cutThruAll()
)

# ── Top (elbow) mount flange ───────────────────────────
top_f = (
    cq.Workplane("XY")
    .circle(OD/2 + 7).extrude(10)
    .faces(">Z").workplane()
    .circle(ID/2).cutThruAll()
    .faces(">Z").workplane()
    .polarArray(OD/2 + 3, 0, 360, 6).hole(5.5)
)
tube = tube.union(top_f)

# ── Pro/Sup rotation bearing housing (at 100 mm from top) ─
ROT_POS = 100
rot_housing = (
    cq.Workplane("XY")
    .circle(OD/2 + 10).extrude(20)
    .translate((0, 0, ROT_POS))
    .faces(">Z").workplane()
    .circle(ID/2 - 2).cutThruAll()
    # Bearing outer race groove (6901 bearing OD=28mm)
    .faces(">Z").workplane()
    .circle(14 + 1).cutBlind(-6)
)
# Bolt circle for rotation bearing clamp ring
rot_housing = (
    rot_housing
    .faces(">Z").workplane()
    .polarArray(OD/2 + 6, 0, 360, 8).hole(4.5)
)
tube = tube.union(rot_housing)

# ── Bottom (wrist) mount flange ────────────────────────
bot_f = (
    cq.Workplane("XY")
    .circle(OD/2 + 6).extrude(8)
    .translate((0, 0, L - 8))
    .faces(">Z").workplane()
    .circle(ID/2).cutThruAll()
    .faces(">Z").workplane()
    .polarArray(OD/2 + 2, 0, 360, 6).hole(5.5)
)
tube = tube.union(bot_f)

# ── Orthotic cuff attachment slots ────────────────────
for z_pos in [L*0.45, L*0.72]:
    slot = (
        cq.Workplane("XZ")
        .center(0, z_pos)
        .slot2D(60, 10, 90)
        .extrude(OD + 30)
        .translate((-OD/2 - 15, 0, 0))
    )
    tube = tube.cut(slot)

# ── Wire channel ──────────────────────────────────────
groove = (
    cq.Workplane("XY")
    .center(OD/2 - 2, 0)
    .box(5, 7, L + 2)
)
tube = tube.cut(groove)

tube = tube.edges("<Z or >Z").chamfer(1.2)

cq.exporters.export(tube, os.path.join(OUT, "05_forearm.step"))
print("✓ 05_forearm.step generated")

try:
    show_object(tube, name="Forearm", options={"color":"#1565c0"})
except NameError:
    pass
