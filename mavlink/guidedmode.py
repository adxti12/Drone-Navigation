#!/usr/bin/env python3
import time
from pymavlink import mavutil

# -------------------
# Connect to Flight Controller
# -------------------
# Change this to your FC port (USB = /dev/ttyACM0, UART = /dev/ttyAMA0)
connection = mavutil.mavlink_connection('/dev/ttyAMA0', baud=57600)
print("[INFO] Connecting to Flight Controller...")

# Wait for heartbeat
connection.wait_heartbeat()
print(f"[INFO] Heartbeat received from system {connection.target_system}, component {connection.target_component}")

# -------------------
# Try to set GUIDED mode
# -------------------
print("[INFO] Attempting to switch to GUIDED mode...")

try:
    mode_id = connection.mode_mapping()['GUIDED']
except KeyError:
    print("[ERROR] GUIDED mode not supported by this autopilot firmware")
    exit(1)

connection.set_mode(mode_id)

# Wait for ACK
ack = connection.recv_match(type='COMMAND_ACK', blocking=True, timeout=5)
if ack and ack.result == 0:
    print("[INFO] Successfully switched to GUIDED mode ✅")
else:
    print("[WARN] Could not switch to GUIDED mode (ACK:", ack, ")")

