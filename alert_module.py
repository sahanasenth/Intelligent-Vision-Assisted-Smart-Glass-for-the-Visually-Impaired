import cv2
import time
from ultralytics import YOLO

# Load YOLO model
model = YOLO("yolov8n.pt")


class FrameProcessor:
    def process(self, frame):
        if frame is None:
            return None
        return cv2.resize(frame, (640, 480))


class AlertModuleInterface:

    def __init__(self):
        self.previous_areas = {}
        self.previous_times = {}

    def get_alert(self, frame):

        if frame is None:
            return None

        results = model(frame)
        frame_width = frame.shape[1]
        current_time = time.time()

        for r in results:
            for box in r.boxes:

                cls_id = int(box.cls[0])
                label = model.names[cls_id]

                if label in ["person", "car", "bus", "bicycle"]:

                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    area = (x2 - x1) * (y2 - y1)

                    # Distance
                    if area > 70000:
                        distance = "very close"
                    elif area > 40000:
                        distance = "close"
                    elif area > 20000:
                        distance = "nearby"
                    else:
                        distance = "far"

                    # Position
                    center_x = (x1 + x2) // 2

                    if center_x < frame_width // 3:
                        position = "on the left"
                    elif center_x > 2 * frame_width // 3:
                        position = "on the right"
                    else:
                        position = "ahead"

                    # Speed detection
                    speed_status = ""

                    if label in self.previous_areas:
                        prev_area = self.previous_areas[label]
                        prev_time = self.previous_times[label]

                        area_change = area - prev_area
                        time_diff = current_time - prev_time

                        if time_diff > 0:
                            growth_rate = area_change / time_diff

                            if growth_rate > 15000:
                                speed_status = "approaching fast"
                            elif growth_rate > 5000:
                                speed_status = "approaching"

                    # Store values
                    self.previous_areas[label] = area
                    self.previous_times[label] = current_time

                    # Final message
                    message = f"{label} {distance} {position}"

                    if speed_status:
                        message += f" and {speed_status}"

                    return message

        return None
if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    alert_system = AlertModuleInterface()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        msg = alert_system.get_alert(frame)

        if msg:
            print(msg)

        cv2.imshow("Test", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()