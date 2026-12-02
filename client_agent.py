import time
import httpx
import pygetwindow as gw

# Configuration for this specific lab computer
# Change to the teacher PC's IP on a school LAN (e.g., http://192.168.1.10:8000)
SERVER_URL = "http://127.0.0.1:8000"
# Match the ID of this PC registered on your dashboard
COMPUTER_ID = 1
CHECK_INTERVAL_SECONDS = 10           # How often to report active window


def get_active_window_title() -> str:
    try:
        window = gw.getActiveWindow()
        if window and window.title.strip():
            return window.title.strip()
    except Exception:
        pass
    return "Desktop / Idle"


def start_monitoring():
    print(f"Starting Lab Monitor Agent for Computer ID #{COMPUTER_ID}...")
    student_name = input("Enter Student Name: ").strip() or "Unknown Student"
    student_class = input(
        "Enter Student Class (e.g. S.4B): ").strip() or "Unassigned"

    print(
        f"\nMonitoring active for {student_name} ({student_class}). Press Ctrl+C to stop.\n")
    last_reported = None

    while True:
        active_title = get_active_window_title()

        # Only send an update if the student switched to a new window/tab
        if active_title != last_reported:
            payload = {
                "computer_id": COMPUTER_ID,
                "student_name": student_name,
                "student_class": student_class,
                "app_or_url": active_title,
                "duration_minutes": 1,
            }

            try:
                response = httpx.post(
                    f"{SERVER_URL}/logs/", json=payload, timeout=5.0)
                if response.status_code == 200:
                    data = response.json()
                    status = "FLAGGED MISUSE!" if data["is_misuse"] else "OK"
                    print(f"[{status}] Reported: {active_title}")
                    last_reported = active_title
                else:
                    print(
                        f"[Server Error {response.status_code}] {response.text}")
            except httpx.RequestError:
                print("[Offline] Cannot reach FastAPI server. Retrying...")

        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    start_monitoring()
