#!/usr/bin/env python3
import time
from pymavlink import mavutil

# -------------------
# Connect to Flight Controller
# -------------------
# Replace '/dev/ttyAMA0' with your telemetry port
connection = mavutil.mavlink_connection('/dev/ttyAMA0', baud=57600)
print("[INFO] Connecting to FC...")

# Wait for heartbeat from FC
connection.wait_heartbeat()
print(f"[INFO] Heartbeat received from system {connection.target_system}, component {connection.target_component}")

# -------------------
# Pre-arm checks
# -------------------
print("[INFO] Checking GPS fix...")
gps = connection.recv_match(type='GPS_RAW_INT', blocking=True)
if gps.fix_type >= 3:
    print("[INFO] GPS OK")
else:
    print("[WARN] GPS NOT FIXED")

print("[INFO] Checking EKF status...")
ekf = connection.recv_match(type='STATUSTEXT', blocking=True)
print(f"[INFO] EKF STATUS: {ekf.text if ekf else 'Unknown'}")

# -------------------
# Arm the drone
# -------------------
print("[INFO] Arming drone...")
connection.mav.command_long_send(
    connection.target_system,
    connection.target_component,
    mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
    0,
    1, 0, 0, 0, 0, 0, 0
)

# Wait a few seconds to ensure arming
time.sleep(2)
print("[INFO] Drone armed successfully!")

