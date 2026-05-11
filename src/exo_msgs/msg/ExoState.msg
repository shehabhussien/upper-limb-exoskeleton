# Full exoskeleton state broadcast at control rate
std_msgs/Header header

# Joint feedback
string[]  joint_names
float64[] position        # rad
float64[] velocity        # rad/s
float64[] effort          # Nm

# End-effector pose (wrist frame w.r.t. shoulder base)
geometry_msgs/Pose  end_effector_pose

# Safety
bool emergency_stop
bool fault_detected
string fault_message

# Mode
uint8 operation_mode   # 0=idle 1=passive 2=assistive 3=resistive 4=transparent
float64 battery_voltage
float64 cpu_temp_c
