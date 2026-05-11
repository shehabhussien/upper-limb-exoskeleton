# Autodesk Inventor Import & Assembly Guide
## Upper-Limb Exoskeleton — Right Arm · 7-DOF

---

## Step 1 — Generate STEP Files

```bash
# Install CadQuery (one-time)
pip install cadquery

# Generate all 7 STEP files
python run_all.py
```

Files appear in `output_step/`:
```
01_base_plate.step        ← Torso mounting plate
02_shoulder_block.step    ← 3-DOF shoulder gimbal
03_upper_arm.step         ← Upper arm link (330 mm)
04_elbow_block.step       ← Elbow pivot (J4)
05_forearm.step           ← Forearm link (270 mm)
06_wrist_block.step       ← 2-DOF wrist gimbal
07_hand_platform.step     ← Hand orthosis (180 mm)
```

---

## Step 2 — Import into Inventor

1. Open **Autodesk Inventor Professional** (2020 or later)
2. **File → Open**
3. Change file type filter to **STEP Files (*.step, *.stp)**
4. Open `01_base_plate.step`
5. Inventor imports and shows a **conversion dialog** → click **OK**
6. **File → Save As** → save as `01_base_plate.ipt`
7. Repeat for all 7 files

---

## Step 3 — Create the Assembly (.iam)

1. **File → New → Metric → Standard (mm).iam**
2. **Assemble tab → Place** → select `01_base_plate.ipt` → click once to place → right-click → Done
3. Right-click base plate → **Ground** (fixes it in space)
4. Place all remaining parts

### Assembly order:
```
01_base_plate.ipt       (GROUNDED)
  └── 02_shoulder_block.ipt
        └── 03_upper_arm.ipt
              └── 04_elbow_block.ipt
                    └── 05_forearm.ipt
                          └── 06_wrist_block.ipt
                                └── 07_hand_platform.ipt
```

---

## Step 4 — Apply Joints / Constraints

For each joint, use **Assemble → Joint** (or Constraint):

| Joint | Type | Axis | Motion |
|-------|------|------|--------|
| J1 Shoulder Flex/Ext | Revolute | Y-axis of shoulder block | −60° → +180° |
| J2 Shoulder Abd/Add  | Revolute | X-axis of shoulder block | −30° → +180° |
| J3 Shoulder Rotation | Revolute | Z-axis (arm long axis)  | −90° → +90°  |
| J4 Elbow Flex/Ext   | Revolute | Y-axis of elbow block   | 0° → +145°  |
| J5 Forearm Pro/Sup  | Revolute | Z-axis of forearm       | −90° → +90°  |
| J6 Wrist Flex/Ext   | Revolute | Y-axis of wrist block   | −70° → +70°  |
| J7 Wrist Deviation  | Revolute | X-axis of wrist block   | −25° → +25°  |

**To add a revolute joint in Inventor:**
1. Assemble tab → **Joint**
2. Type: **Rotation**
3. Select face 1 (from parent part) + face 2 (from child part) on pivot axis
4. Set angle limits in the **Limits** tab

---

## Step 5 — Set Materials & Appearance

| Part | Material | Color |
|------|----------|-------|
| Base plate | Al 6061-T6 | Dark Gunmetal |
| Shoulder block | Al 6061-T6 | Orange Anodized |
| Upper arm | Al 6061-T6 | Blue Anodized |
| Elbow block | Stainless 17-4 PH | Red-Orange |
| Forearm | Al 6061-T6 | Blue Anodized |
| Wrist block | Al 6061-T6 | Orange Anodized |
| Hand platform | HDPE (Medical) | Light Grey |

In Inventor: right-click part → **iProperties → Physical** tab → set Material

---

## Step 6 — Engineering Drawings

1. **File → New → Drawing (idw)**
2. **Place Views** → select your assembly
3. Create: **Front**, **Side (Right)**, **Top**, **Isometric** views
4. **Annotate → Dimension** → add key dimensions:
   - Upper arm: 330 mm
   - Forearm: 270 mm
   - Hand: 180 mm
   - Total arm reach: 780 mm
   - Shoulder to floor height: customizable
5. Add **Parts List** → right-click drawing → Insert Parts List

---

## Step 7 — Export for Manufacturing

- **DWG/DXF**: For 2D machining drawings → File → Export → CAD Format → DWG
- **STL**: For 3D printing prototype → File → Export → CAD Format → STL
- **PDF**: For documentation → File → Print → PDF
- **STEP (re-export)**: For sharing → File → Export → CAD Format → STEP

---

## DH Parameters (for reference in Inventor constraints)

| Joint | a (mm) | α (deg) | d (mm) | θ offset |
|-------|--------|---------|--------|----------|
| J1    | 0      | 90      | 0      | 0        |
| J2    | 0      | −90     | 0      | 0        |
| J3    | 0      | 90      | 330    | 0        |
| J4    | 0      | −90     | 0      | 0        |
| J5    | 0      | 90      | 270    | 0        |
| J6    | 0      | −90     | 0      | 0        |
| J7    | 0      | 0       | 180    | 0        |

Total reach (fully extended): 330 + 270 + 180 = **780 mm**
