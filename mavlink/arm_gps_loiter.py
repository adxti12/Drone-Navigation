#!/usr/bin/env python3
import time
from pymavlink import mavutil

# -------------------
# Connect to Flight Controller
# -------------------
# Change to correct port (USB = /dev/ttyACM0, UART = /dev/ttyAMA0)
#connection = mavutil.mavlink_connection('/dev/ttyAMA0', baud=57600)
connection = mavutil.mavlink_connection('/dev/ttyACM0', baud=115200)

print("[INFO] Connecting to Flight Controller...")

# Wait for heartbeat
connection.wait_heartbeat()
print(f"[INFO] Heartbeat received from system {connection.target_system}, component {connection.target_component}")


# -------------------
# Pre-arm checks
# -------------------
def prearm_checks():
    print("[INFO] Checking GPS fix...")
    while True:
        gps = connection.recv_match(type='GPS_RAW_INT', blocking=True, timeout=5)
        if gps and gps.fix_type >= 3:   # 3D fix
            print("[INFO] GPS OK (3D Fix)")
            break
        else:
            print("[WARN] Waiting for GPS fix...")
            time.sleep(1)

    print("[INFO] Checking EKF status...")
    while True:
        msg = connection.recv_match(type='EKF_STATUS_REPORT', blocking=True, timeout=5)
        if msg:
            if msg.flags & 0x01:  # Bitmask: attitude/pos estimate OK
                print("[INFO] EKF OK")
                break
        print("[WARN] Waiting for EKF OK...")
        time.sleep(1)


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
    ack = connection.recv_match(type='COMMAND_ACK', blocking=True, timeout=5)
    if ack and ack.result == 0:
        print("[INFO] Drone armed successfully!")
    else:
        print("[ERROR] Arming failed or no ACK received")


# -------------------
# Set LOITER mode
# -------------------
def set_loiter_mode():
    print("[INFO] Switching to LOITER mode...")
    mode_id = connection.mode_mapping()['LOITER']
    connection.set_mode(mode_id)

    # Wait for confirmation
    ack = connection.recv_match(type='COMMAND_ACK', blocking=True, timeout=5)
    if ack and ack.result == 0:
        print("[INFO] Drone set to LOITER mode")
    else:
        print("[WARN] LOITER mode change not confirmed")


# -------------------
# Read GPS data continuously
# -------------------
def read_gps():
    print("[INFO] Reading GPS data...")
    while True:
        gps = connection.recv_match(type='GPS_RAW_INT', blocking=True, timeout=5)
        if gps:
            lat = gps.lat / 1e7
            lon = gps.lon / 1e7
            alt = gps.alt / 1000.0
            print(f"[GPS] Lat: {lat:.7f}, Lon: {lon:.7f}, Alt: {alt:.2f}m, FixType: {gps.fix_type}")
        else:
            print("[WARN] No GPS data received")
        time.sleep(1)


# -------------------
# Main sequence
# -------------------
if __name__ == "__main__":
    prearm_checks()
    arm_drone()
    set_loiter_mode()
    read_gps()

