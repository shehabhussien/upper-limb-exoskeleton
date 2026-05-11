"""
GENERATE ALL STEP FILES FOR AUTODESK INVENTOR
=============================================
Runs all 7 part scripts in order.
Output: inventor_parts/output_step/*.step

SETUP (one-time):
  pip install cadquery

RUN:
  python run_all.py

IMPORT INTO INVENTOR:
  1. Open Autodesk Inventor
  2. File → Open → Change filter to "STEP Files (*.step)"
  3. Open each file from output_step/ folder
  4. Inventor auto-converts STEP → .ipt (save when prompted)
  5. Use File → New → Assembly (.iam) to assemble all parts
"""
import subprocess, sys, os, time

PARTS = [
    "01_base_plate.py",
    "02_shoulder_block.py",
    "03_upper_arm.py",
    "04_elbow_block.py",
    "05_forearm.py",
    "06_wrist_block.py",
    "07_hand_platform.py",
]

PART_NAMES = [
    "Base Mounting Plate",
    "Shoulder Gimbal Block (3-DOF)",
    "Upper Arm Link (330 mm)",
    "Elbow Pivot Block",
    "Forearm Link (270 mm)",
    "Wrist Gimbal Block (2-DOF)",
    "Hand Platform / Orthosis",
]

print("=" * 60)
print("  UPPER-LIMB EXOSKELETON — STEP FILE GENERATOR")
print("  Right Arm · 7-DOF · Full Engineering Parts")
print("=" * 60)

errors = []
t0 = time.time()

for i, (script, name) in enumerate(zip(PARTS, PART_NAMES)):
    script_path = os.path.join(os.path.dirname(__file__), script)
    print(f"\n[{i+1}/7] Generating: {name}")
    print(f"       Script: {script}")
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            print(f"       ✓ SUCCESS — {result.stdout.strip()}")
        else:
            print(f"       ✗ ERROR:\n{result.stderr[:300]}")
            errors.append(script)
    except subprocess.TimeoutExpired:
        print(f"       ✗ TIMEOUT after 120s")
        errors.append(script)
    except Exception as e:
        print(f"       ✗ EXCEPTION: {e}")
        errors.append(script)

elapsed = time.time() - t0
print("\n" + "=" * 60)
print(f"  Completed in {elapsed:.1f}s")
print(f"  Output folder: {os.path.join(os.path.dirname(__file__), 'output_step')}")

if errors:
    print(f"\n  ⚠  {len(errors)} script(s) failed:")
    for e in errors: print(f"     - {e}")
    print("\n  Fix: pip install cadquery  (then re-run)")
else:
    print(f"\n  ✓ All 7 STEP files generated successfully!")
    print("\n  NEXT STEPS:")
    print("  1. Open Autodesk Inventor")
    print("  2. File → Open → STEP Files (*.step)")
    print("  3. Open output_step/01_base_plate.step … 07_hand_platform.step")
    print("  4. Save each as .ipt when Inventor prompts")
    print("  5. New → Assembly → Place Component → add all 7 .ipt files")
    print("  6. Use Joint constraints to connect the kinematic chain")
    print("=" * 60)
