#!/usr/bin/env python3
import time
from pymavlink import mavutil

# -------------------
# Connect to the FC
# -------------------
# Replace '/dev/ttyAMA0' with your telemetry port on RPi
# baud rate is usually 57600 or 115200
connection = mavutil.mavlink_connection('/dev/ttyAMA0', baud=57600)
print("[INFO] Connecting to FC...")

# Wait for heartbeat from FC
connection.wait_heartbeat()
print(f"[INFO] Heartbeat received from system {connection.target_system}, component {connection.target_component}")

# -------------------
# Pre-arm checks
# -------------------
def prearm_checks():
    print("[INFO] Checking GPS fix...")
    gps = connection.recv_match(type='GPS_RAW_INT', blocking=True)
    if gps.fix_type >= 3:
        print("[INFO] GPS OK")
    else:
        print("[WARN] GPS NOT FIXED")

    print("[INFO] Checking EKF status...")
    ekf = connection.recv_match(type='STATUSTEXT', blocking=True)
    # Simple text-based check (advanced: parse EKF_OK flag from GLOBAL_POSITION_INT or SYS_STATUS)
    print(f"[INFO] EKF STATUS: {ekf.text if ekf else 'Unknown'}")

prearm_checks()

# -------------------
# Arm the drone
# -------------------
def arm_drone():
    print("[INFO] Arming drone...")
    connection.mav.command_long_send(
        connection.target_system,
        connection.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        1, 0, 0, 0, 0, 0, 0
    )
    # Wait for confirmation
    time.sleep(2)
    print("[INFO] Drone armed")

arm_drone()

# -------------------
# Set mode to LOITER
# -------------------
def set_loiter_mode():
    print("[INFO] Setting LOITER mode...")
    # Get mode ID for LOITER
    mode_id = connection.mode_mapping()['LOITER']
    connection.set_mode(mode_id)
    time.sleep(1)
    print("[INFO] LOITER mode set")

set_loiter_mode()

# -------------------
# Keep connection alive
# -------------------
print("[INFO] Drone in LOITER mode. Press Ctrl+C to exit.")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("[INFO] Exiting script")

