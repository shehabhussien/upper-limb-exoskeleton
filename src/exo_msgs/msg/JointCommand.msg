# Target joint command sent to the exoskeleton controllers
std_msgs/Header header
string[]  joint_names
float64[] position      # rad
float64[] velocity      # rad/s
float64[] torque        # Nm
uint8[]   control_mode  # 0=position 1=velocity 2=torque
