"""
SHOULDER GIMBAL BLOCK — Part 02
3-DOF shoulder joint housing (J1/J2/J3).
Houses 3× T-Motor AK80-9 and 3× angular contact bearings.
Material: 6061-T6 Aluminium  |  Mass: ~0.85 kg
Run: python 02_shoulder_block.py
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "output_step")
os.makedirs(OUT, exist_ok=True)

# ── Outer gimbal sphere shell ──────────────────────────
# Sphere radius = 46 mm, wall thickness = 8 mm
sphere_R  = 46
bore_flex = 48   # J1 flex/ext bore diameter (motor + bearing)
bore_abd  = 48   # J2 abd/add bore diameter
bore_rot  = 38   # J3 axial rotation bore

# Outer shell (split into two halves for assembly)
half = (
    cq.Workplane("XY")
    .sphere(sphere_R)
    .cut(
        cq.Workplane("XY").sphere(sphere_R - 8)   # hollow
    )
    # Cut lower hemisphere to get top half
    .cut(
        cq.Workplane("XY").box(200, 200, 100).translate((0, 0, -50))
    )
)

# Bore for J1 axis (flex/ext — Y axis)
half = half.cut(
    cq.Workplane("YZ").cylinder(200, bore_flex/2)
)

# Bore for J2 axis (abd/add — X axis)
half = half.cut(
    cq.Workplane("XZ").cylinder(200, bore_abd/2)
)

# Mounting flange on flat face
flange = (
    cq.Workplane("XY")
    .circle(sphere_R + 10)
    .extrude(8)
    .faces(">Z").workplane()
    .circle(sphere_R)
    .cutThruAll()
)

block = half.union(flange)

# Bolt circle on flange (M6 × 8 bolts)
block = (
    block
    .faces(">Z").workplane()
    .polarArray(sphere_R + 5, 0, 360, 8)
    .hole(6.5)
)

# Grease nipple holes
block = (
    block
    .faces(">X").workplane().center(0, sphere_R*.4)
    .hole(6, 10)
    .faces("<X").workplane().center(0, sphere_R*.4)
    .hole(6, 10)
)

cq.exporters.export(block, os.path.join(OUT, "02_shoulder_block.step"))
print("✓ 02_shoulder_block.step generated")

try:
    show_object(block, name="Shoulder Block", options={"color":"#e65100","alpha":0.85})
except NameError:
    pass
