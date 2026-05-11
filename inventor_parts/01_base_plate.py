"""
BASE MOUNTING PLATE — Part 01
Attaches the exoskeleton to the user's torso harness.
Material: 6061-T6 Aluminium
Dimensions: 150 × 100 × 40 mm
Run: python 01_base_plate.py
Output: output_step/01_base_plate.step
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "output_step")
os.makedirs(OUT, exist_ok=True)

# ── Main body ──────────────────────────────────────────
plate = (
    cq.Workplane("XY")
    .box(150, 100, 40)
    # Chamfer all top edges
    .edges("|Z").chamfer(3)
    .edges(">Z").chamfer(2)
)

# ── M8 mounting holes (to harness) ────────────────────
plate = (
    plate
    .faces(">Z").workplane()
    .rect(110, 60, forConstruction=True)
    .vertices()
    .cboreHole(8, 14, 8)          # M8 counterbore
)

# ── Shoulder pivot boss ────────────────────────────────
plate = (
    plate
    .faces(">Z").workplane()
    .center(55, 0)                 # right edge
    .cylinder(40, 28, centered=(True, True, False))
    .faces(">Z").workplane()
    .hole(24)                      # bore for shoulder bearing
)

# ── Side lightening pockets ────────────────────────────
plate = (
    plate
    .faces(">Y").workplane()
    .center(0, 0)
    .rect(110, 24)
    .cutBlind(-15)
    .faces("<Y").workplane()
    .center(0, 0)
    .rect(110, 24)
    .cutBlind(-15)
)

# ── M5 harness strap slots ─────────────────────────────
plate = (
    plate
    .faces(">Z").workplane()
    .slot2D(40, 8, 0)             # horizontal slot
    .cutThruAll()
)

cq.exporters.export(plate, os.path.join(OUT, "01_base_plate.step"))
print("✓ 01_base_plate.step generated")

# ── Show in CQ-editor if available ────────────────────
try:
    show_object(plate, name="Base Plate", options={"color":"#263238"})
except NameError:
    pass
