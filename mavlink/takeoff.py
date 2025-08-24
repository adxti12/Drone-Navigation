#!/usr/bin/env python3
import time
import threading
import keyboard  # pip install keyboard
from pymavlink import mavutil

# -------------------
# Connect to Flight Controller
# -------------------
connection = mavutil.mavlink_connection('/dev/ttyAMA0', baud=57600)
print("[INFO] Connecting to Flight Controller...")
connection.wait_heartbeat()
print(f"[INFO] Heartbeat received from system {connection.target_system}, component {connection.target_component}")

# -------------------
# Arm and takeoff
# -------------------
def arm_and_takeoff(target_altitude=10):
    print("[INFO] Arming drone...")
    connection.mav.command_long_send(
        connection.target_system,
        connection.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        1, 0, 0, 0, 0, 0, 0
    )
    time.sleep(2)

    print("[INFO] Switching to GUIDED mode...")
    mode_id = connection.mode_mapping()['GUIDED']
    connection.set_mode(mode_id)
    time.sleep(2)

    print(f"[INFO] Taking off to {target_altitude} meters...")
    connection.mav.command_long_send(
        connection.target_system,
        connection.target_component,
        mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
        0,
        0, 0, 0, 0, 0, 0, target_altitude
    )
    time.sleep(10)  # wait until stable in air

    print("[INFO] Switching to LOITER mode...")
    mode_id = connection.mode_mapping()['LOITER']
    connection.set_mode(mode_id)
    print("[INFO] Drone should now hover in LOITER mode.")


# -------------------
# Keyboard control (velocity commands in NED frame)
# -------------------
def send_velocity(vx, vy, vz):
    """
    Send velocity command in NED frame (North, East, Down)
    vx = forward/backward (m/s)
    vy = right/left (m/s)
    vz = up/down (m/s)
    """
    connection.mav.set_position_target_local_ned_send(
        0,
        connection.target_system,
        connection.target_component,
        mavutil.mavlink.MAV_FRAME_LOCAL_NED,
        0b0000111111000111,  # only velocity enabled
        0, 0, 0,             # position
        vx, vy, vz,          # velocity
        0, 0, 0,             # acceleration
        0, 0
    )

def keyboard_control():
    print("[INFO] Use W/A/S/D for movement, Q/E for altitude, X to stop.")
    while True:
        if keyboard.is_pressed("w"):
            send_velocity(1, 0, 0)   # forward
        elif keyboard.is_pressed("s"):
            send_velocity(-1, 0, 0)  # backward
        elif keyboard.is_pressed("a"):
            send_velocity(0, -1, 0)  # left
        elif keyboard.is_pressed("d"):
            send_velocity(0, 1, 0)   # right
        elif keyboard.is_pressed("q"):
            send_velocity(0, 0, -0.5)  # up
        elif keyboard.is_pressed("e"):
            send_velocity(0, 0, 0.5)   # down
        elif keyboard.is_pressed("x"):
            send_velocity(0, 0, 0)   # stop
        time.sleep(0.1)


# -------------------
# Main
# -------------------
if __name__ == "__main__":
    arm_and_takeoff(target_altitude=10)

    # Run keyboard control in a separate thread
    t = threading.Thread(target=keyboard_control)
    t.start()

    # Keep main alive
    while True:
        time.sleep(1)

