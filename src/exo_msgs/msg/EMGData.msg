# Raw + processed EMG signals from surface electrodes
std_msgs/Header header
string[] channel_names       # muscle labels
float64[] raw_uv             # microvolts
float64[] envelope           # rectified & low-pass filtered
float64[] mvc_normalized     # 0.0 – 1.0  (fraction of max voluntary contraction)
bool[]    activation_flag    # threshold-based binary activation
