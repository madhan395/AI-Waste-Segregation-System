"""
camera.py
EcoLink IEEE — Physical webcam capture script (Raspberry Pi 4B / Laptop simulation).

Simulates 800-2400 lux Raspberry Pi camera environment.
Press 'c' to capture → sends to /api/predict → displays BIEC formula.
Press 'q' to quit.
"""

import cv2
import requests
import io
from PIL import Image

API_URL = "http://localhost:5000/api/predict"
DEFAULT_USER_ID = "USR_ADYAR_100"

# Lux simulation text (for IEEE demo)
LUX_RANGES = ["800 lux", "1200 lux", "1600 lux", "2000 lux", "2400 lux"]
lux_frame = 0


def capture_and_predict(user_id: str = DEFAULT_USER_ID):
    global lux_frame
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Could not open webcam.")
        return

    print("=" * 65)
    print("  EcoLink — Raspberry Pi Camera Simulation (800-2400 lux)")
    print("  Press 'c' : Capture & Classify")
    print("  Press 'q' : Quit")
    print(f"  User ID  : {user_id}")
    print("=" * 65)

    prediction_overlay = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Lux overlay (simulates IEEE paper lighting condition)
        lux_frame = (lux_frame + 1) % (len(LUX_RANGES) * 20)
        lux_text = LUX_RANGES[lux_frame // 20]

        cv2.putText(frame, f"[EcoLink] {lux_text} | Press C=Capture Q=Quit",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 150), 2)

        for i, line in enumerate(prediction_overlay):
            cv2.putText(frame, line, (10, 65 + i * 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 150), 2)

        cv2.imshow('EcoLink — Waste Classifier (IEEE Demo)', frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break

        elif key == ord('c'):
            print("\n📸 Capturing frame…")
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(frame_rgb)
            buf = io.BytesIO()
            pil_img.save(buf, format='JPEG', quality=90)
            buf.seek(0)

            try:
                resp = requests.post(
                    API_URL,
                    files={'image': ('capture.jpg', buf, 'image/jpeg')},
                    data={'user_id': user_id},
                    timeout=10
                )
                if resp.status_code == 200:
                    d = resp.json()
                    prediction_overlay = [
                        f"Category  : {d['category']}",
                        f"Confidence: {d['confidence_pct']}  (C = {d['confidence']:.4f})",
                        f"Alpha (α) : {d['alpha']:.3f}",
                        f"BIEC I_u  : {d['biec_formula']}",
                    ]
                    print(f"  ✓ {d['category']} | C={d['confidence']:.4f} | α={d['alpha']:.3f} | I_u=₹{d['I_u_preview']}")
                else:
                    err = resp.json().get('error', 'Unknown error')
                    print(f"  ✗ Error: {err}")
                    prediction_overlay = [f"Error: {err}"]
            except requests.ConnectionError:
                print("  ✗ Cannot connect to Flask. Start with: python app.py")
                prediction_overlay = ["Backend offline — start Flask first"]
            except Exception as e:
                print(f"  ✗ {e}")
                prediction_overlay = [f"Error: {str(e)}"]

    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    import sys
    uid = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_USER_ID
    capture_and_predict(uid)
