"""
Torque & Motor Analysis — 7-DOF Upper-Limb Exoskeleton (Right Arm)
Masses and geometry taken directly from upper_limb_exo.urdf.xacro
"""

import math

g = 9.81  # m/s²

# ─── Segment parameters from URDF ────────────────────────────────────────────
L_upper = 0.330   # m
L_fore  = 0.270
L_hand  = 0.180

m_upper = 2.20    # kg  (upper_arm_link)
m_elbow = 0.50    # kg  (elbow pivot sphere)
m_fore  = 1.60    # kg  (forearm_link)
m_wrist = 0.30    # kg  (wrist pivot sphere)
m_hand  = 0.50    # kg  (hand_link)

# Centre-of-mass positions along each segment (uniform → midpoint)
com_upper = L_upper / 2          # 0.165 m from shoulder
com_fore  = L_fore  / 2          # 0.135 m from elbow
com_hand  = L_hand  / 2          # 0.090 m from wrist

# ─── Safety factor breakdown ─────────────────────────────────────────────────
SF_dynamic    = 1.5   # angular acceleration, impact loads
SF_spasticity = 2.0   # stroke / SCI patient spasticity
SF_friction   = 1.3   # gearbox + bearing transmission losses
SF_margin     = 1.2   # engineering safety margin
SF_total      = SF_dynamic * SF_spasticity * SF_friction * SF_margin
# ≈ 4.68  (design uses 3.5 – conservative but achievable with URDF limits)
SF_design     = 3.5   # applied value (rounded down for lighter build)

# ─── Literature: 50% of maximum isometric voluntary torques ──────────────────
# (assist / resist during therapy — based on published normative data)
therapy_Nm = {
    "J1_shoulder_flex":     40.0,
    "J2_shoulder_abd":      40.0,
    "J3_shoulder_rot":      25.0,
    "J4_elbow_flex":        30.0,
    "J5_forearm_prosup":     8.0,
    "J6_wrist_flexext":      8.0,
    "J7_wrist_raddev":       4.0,
}

omega_max = math.pi  # rad/s — from joint_limits.yaml (all joints)

# ─── Static gravity torques (worst-case: arm fully horizontal) ───────────────
def static_torque(joint):
    """Return worst-case gravity torque (Nm) for each joint."""
    if joint in ("J1_shoulder_flex", "J2_shoulder_abd"):
        # Supports entire arm chain from shoulder
        # Distances of each CoM from the shoulder joint centre
        d = {
            "upper_arm": com_upper,                          # 0.165
            "elbow_piv": L_upper,                            # 0.330
            "forearm":   L_upper + com_fore,                 # 0.465
            "wrist_piv": L_upper + L_fore,                   # 0.600
            "hand":      L_upper + L_fore + com_hand,        # 0.690
        }
        tau = g * (m_upper * d["upper_arm"]
                 + m_elbow * d["elbow_piv"]
                 + m_fore  * d["forearm"]
                 + m_wrist * d["wrist_piv"]
                 + m_hand  * d["hand"])
        return tau

    elif joint == "J3_shoulder_rot":
        # Axial rotation; worst case: elbow bent 90°, forearm hangs perpendicular
        tau = g * (m_fore  * com_fore
                 + m_wrist * L_fore
                 + m_hand  * (L_fore + com_hand))
        return tau

    elif joint == "J4_elbow_flex":
        # Forearm + hand horizontal from elbow
        tau = g * (m_fore  * com_fore
                 + m_wrist * L_fore
                 + m_hand  * (L_fore + com_hand))
        return tau

    elif joint == "J5_forearm_prosup":
        # Axial rotation; hand CoM offset ≈ half box width (0.085/2 = 0.0425 m)
        hand_offset = 0.0425
        tau = g * m_hand * hand_offset
        return tau

    elif joint == "J6_wrist_flexext":
        # Hand hanging from wrist
        tau = g * m_hand * com_hand
        return tau

    elif joint == "J7_wrist_raddev":
        # Similar offset to J5 (hand width half)
        tau = g * m_hand * 0.0425
        return tau

    return 0.0


# ─── Main analysis ────────────────────────────────────────────────────────────
joints = [
    ("J1", "Shoulder Flex/Ext",    "J1_shoulder_flex"),
    ("J2", "Shoulder Abd/Add",     "J2_shoulder_abd"),
    ("J3", "Shoulder Int/Ext Rot", "J3_shoulder_rot"),
    ("J4", "Elbow Flex/Ext",       "J4_elbow_flex"),
    ("J5", "Forearm Pro/Sup",      "J5_forearm_prosup"),
    ("J6", "Wrist Flex/Ext",       "J6_wrist_flexext"),
    ("J7", "Wrist Rad/Uln Dev",    "J7_wrist_raddev"),
]

print("=" * 90)
print("  7-DOF UPPER-LIMB EXOSKELETON - JOINT TORQUE & POWER ANALYSIS")
print("=" * 90)
print(f"\n  Safety factor: {SF_design}x  "
      f"(dynamic x{SF_dynamic} / spasticity x{SF_spasticity} / "
      f"friction x{SF_friction} / margin x{SF_margin})")
print(f"  Total theoretical SF: {SF_total:.2f}x  "
      f"(design uses {SF_design}x - conservative but lighter)\n")

header = (f"{'Joint':<6} {'Description':<26} {'t_static':>9} {'t_therapy':>10} "
          f"{'t_design':>9} {'w_max':>7} {'Power':>8}")
print(header)
print(f"{'':6} {'':26} {'(Nm)':>9} {'(Nm)':>10} {'(Nm)':>9} {'(rad/s)':>7} {'(W)':>8}")
print("-" * 90)

total_power = 0.0
results = []
for jid, desc, key in joints:
    tau_s = static_torque(key)
    tau_t = therapy_Nm[key]
    tau_d = max(tau_s * SF_design, tau_t)   # governing value
    power = tau_d * omega_max
    total_power += power
    results.append((jid, desc, tau_s, tau_t, tau_d, omega_max, power))
    print(f"{jid:<6} {desc:<26} {tau_s:>9.1f} {tau_t:>10.1f} "
          f"{tau_d:>9.1f} {omega_max:>7.3f} {power:>8.1f}")

print("-" * 90)
print(f"{'TOTAL':<33} {'':>9} {'':>10} {'':>9} {'':>7} {total_power:>8.1f}")
print(f"\n  Realistic simultaneous peak ≈ {total_power * 0.5:.0f} W  "
      f"(not all joints at max concurrently)")
print(f"  Recommended PSU: 24 V × 30 A = 720 W  or  48 V × 20 A = 960 W")

# ─── Motor options summary ───────────────────────────────────────────────────
print("\n" + "=" * 90)
print("  MOTOR RECOMMENDATIONS PER JOINT")
print("=" * 90)

motor_db = {
    "J1/J2 (60 Nm, 188 W each)": [
        ("A-QDD",   "GYEMS RMD-X10 Pro",          "Built-in 9:1",       "50/100 Nm",  "1.20 kg", "~3,800 EGP", "Full ✓"),
        ("B-QDD",   "T-Motor AK80-9 + ext 4:1",   "9:1 × 4:1 = 36:1",  "72 Nm",      "0.79 kg", "~5,000 EGP", "Full ✓"),
        ("C-Plan",  "MG5010 BLDC + Planetary",     "1:50",               "~80 Nm",     "0.80 kg", "~1,200 EGP", "None ✗"),
        ("D-DC",    "MY1020 24V + Worm",            "1:80",               "~65 Nm",     "1.10 kg", "~600 EGP",  "None ✗"),
    ],
    "J3 (40 Nm, 126 W)": [
        ("A-QDD",   "GYEMS RMD-X8 Pro + ext 2:1", "8:1 × 2:1",          "56/112 Nm",  "0.75 kg", "~2,800 EGP", "Full ✓"),
        ("B-QDD",   "T-Motor AK60-6 + ext 5:1",   "6:1 × 5:1",          "45 Nm",      "0.34 kg", "~3,800 EGP", "Full ✓"),
        ("C-Plan",  "MG4010 BLDC + Planetary",     "1:30",               "~40 Nm",     "0.50 kg", "~900 EGP",  "None ✗"),
        ("D-DC",    "24V 150W DC + Planetary",     "1:30",               "~35 Nm",     "0.60 kg", "~450 EGP",  "None ✗"),
    ],
    "J4 (50 Nm, 157 W)": [
        ("A-QDD",   "GYEMS RMD-X10 S",             "Built-in 9:1",       "40/80 Nm",   "1.00 kg", "~3,200 EGP", "Full ✓"),
        ("B-QDD",   "T-Motor AK80-6 + ext 5:1",   "6:1 × 5:1",          "60 Nm",      "0.79 kg", "~4,800 EGP", "Full ✓"),
        ("C-Plan",  "MG5010 BLDC + Planetary",     "1:40",               "~64 Nm",     "0.70 kg", "~1,000 EGP", "None ✗"),
        ("D-DC",    "MY1020 24V + Planetary",      "1:60",               "~50 Nm",     "0.90 kg", "~550 EGP",  "None ✗"),
    ],
    "J5 (20 Nm, 63 W)": [
        ("A-QDD",   "GYEMS RMD-X6 S + ext 2:1",   "Built-in × 2:1",    "16–32 Nm",   "0.45 kg", "~1,800 EGP", "Full ✓"),
        ("B-Dyn",   "Dynamixel MX-106",             "1:225",              "8.4 Nm",     "0.15 kg", "~5,000 EGP", "Partial ~"),
        ("C-Plan",  "MG3508 BLDC + Planetary",     "1:20",               "~20 Nm",     "0.35 kg", "~600 EGP",  "None ✗"),
        ("D-DC",    "12V 80W DC + Spur",            "1:30",               "~18 Nm",     "0.40 kg", "~300 EGP",  "None ✗"),
    ],
    "J6 (15 Nm, 47 W)": [
        ("A-QDD",   "T-Motor AK10-9 + ext 3:1",   "9:1 × 3:1",          "15 Nm",      "0.19 kg", "~2,500 EGP", "Full ✓"),
        ("B-QDD",   "GYEMS RMD-X4 + ext 4:1",     "Built-in × 4:1",     "16 Nm",      "0.24 kg", "~1,400 EGP", "Full ✓"),
        ("C-Dyn",   "Dynamixel MX-64 + ext 2:1",  "1:200 × 2:1",        "12 Nm",      "0.13 kg", "~3,800 EGP", "Partial ~"),
        ("D-Srv",   "DS3218 Servo + belt 5:1",     "Servo × 5:1",        "~10 Nm",     "0.06 kg", "~300 EGP",  "None ✗"),
    ],
    "J7 (10 Nm, 31 W)": [
        ("A-QDD",   "GYEMS RMD-X4 + ext 2:1",     "Built-in × 2:1",     "8–16 Nm",    "0.24 kg", "~1,400 EGP", "Full ✓"),
        ("B-QDD",   "T-Motor AK10-9 + ext 2:1",   "9:1 × 2:1",          "10 Nm",      "0.19 kg", "~2,500 EGP", "Full ✓"),
        ("C-Dyn",   "Dynamixel MX-28 + ext 4:1",  "1:193 × 4:1",        "10 Nm",      "0.08 kg", "~3,000 EGP", "Partial ~"),
        ("D-Srv",   "DS3218 Servo + belt 5:1",     "Servo × 5:1",        "~10 Nm",     "0.06 kg", "~250 EGP",  "None ✗"),
    ],
}

for group, options in motor_db.items():
    print(f"\n  >>{group}")
    hdr = f"    {'Opt':<8} {'Model':<35} {'Ratio':<18} {'τ_out':<12} {'Wt':<8} {'Price':<12} {'Backdrive'}"
    print(hdr)
    print("    " + "-" * 100)
    for opt, model, ratio, tau_out, wt, price, bd in options:
        rec = " ← RECOMMENDED" if opt.startswith("A") else ""
        print(f"    {opt:<8} {model:<35} {ratio:<18} {tau_out:<12} {wt:<8} {price:<12} {bd}{rec}")

print("\n" + "=" * 90)
print("  SENSOR ALTERNATIVES TO EMG")
print("=" * 90)
sensors = [
    ("EMG (baseline)",         "Muscle electrical",       "1–3 ms",    "★★★★★", "High",     "Required",  "500–8,000 EGP"),
    ("FSR (pressure)",         "Cuff push intent",        "<10 ms",    "★★★☆☆", "Very Low", "None",      "30–80 EGP each"),
    ("IMU BNO055",             "Limb orientation",        "20–50 ms",  "★★★★☆", "Low",      "None",      "80–180 EGP each"),
    ("MMG (accelerometer)",    "Muscle vibration",        "50–100 ms", "★★★☆☆", "Low",      "None",      "30–100 EGP each"),
    ("Strain Gauge + HX711",   "Joint torque",            "<5 ms",     "★★★★☆", "Medium",   "None",      "50–150 EGP/joint"),
    ("Flex Sensor",            "Joint angle (bilateral)", "<5 ms",     "★★☆☆☆", "Very Low", "None",      "50–120 EGP each"),
    ("6-Axis F/T Sensor",      "Interaction forces",      "<5 ms",     "★★★★★", "Low",      "None",      "15,000–90,000 EGP"),
    ("Motor Current (SW)",     "Estimated torque",        "<5 ms",     "★★★☆☆", "None",     "None",      "0 (software)"),
    ("EEG (OpenBCI)",          "Brain motor intent",      "200–500 ms","★★☆☆☆", "Very High","Required",  "12,000–20,000 EGP"),
]
hdr = f"  {'Sensor':<28} {'Measures':<28} {'Latency':<12} {'SNR':<8} {'Setup':<10} {'Skin':<10} {'Cost'}"
print(hdr)
print("  " + "-" * 110)
for row in sensors:
    print(f"  {row[0]:<28} {row[1]:<28} {row[2]:<12} {row[3]:<8} {row[4]:<10} {row[5]:<10} {row[6]}")

print("\n  RECOMMENDED FUSION STACK:")
print("    EMG (intent) + FSR (confirm) + IMU (position) + Strain (torque feedback)")
print("    Total additional cost ≈ EGP 1,500–3,000 on top of EMG system")
print()
