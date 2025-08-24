import cv2

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Could not open camera")
    exit()

ret, frame = cap.read()
if ret:
    cv2.imwrite("frame.jpg", frame)   # save a snapshot
    print("✅ Saved frame.jpg")
else:
    print("❌ Failed to capture frame")

cap.release()

