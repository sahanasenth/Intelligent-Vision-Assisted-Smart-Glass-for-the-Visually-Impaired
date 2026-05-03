import cv2
import pyttsx3
import pytesseract
import speech_recognition as sr

from alert_module import AlertModuleInterface
from transport_module import TransportModule

# 🔧 TESSERACT PATH
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# 🔊 AUDIO
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def speak(text):
    print("SPEAK:", text)
    engine.say(text)
    engine.runAndWait()


# 🎤 VOICE INPUT FUNCTION
def listen():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        speak("Please tell your destination")
        print("Listening...")

        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

        try:
            text = recognizer.recognize_google(audio)
            print("You said:", text)
            speak(f"You said {text}")
            return text

        except:
            speak("Sorry, I did not understand")
            return ""


# 🧭 NAVIGATION
class NavigationController:

    def __init__(self, destination):
        self.destination = destination
        self.steps = [
            f"Starting navigation to {destination}",
            "Go straight",
            "Turn left",
            "Go straight",
            "Turn right",
            f"You reached {destination}"
        ]
        self.current_step = 0

    def get_next_instruction(self):
        if self.current_step < len(self.steps):
            step = self.steps[self.current_step]
            self.current_step += 1
            return step
        return None


# 📷 OCR
def read_text_from_image(image):
    if image is None:
        return ""

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    text = pytesseract.image_to_string(gray)
    return text.strip()


# 🚀 MAIN
def main():

    speak("Smart system started")

    # 🎯 VOICE INPUT INSTEAD OF TEXT
    destination = listen()

    if destination == "":
        speak("Using default destination Gandhipuram")
        destination = "Gandhipuram"

    alert_system = AlertModuleInterface()
    transport = TransportModule()
    nav = NavigationController(destination)

    cap = cv2.VideoCapture(0)

    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1

        # 🚨 ALERT SYSTEM
        if frame_count % 15 == 0:

            result = alert_system.get_alert(frame)

            # 🚌 BUS DETECTED
            if isinstance(result, tuple):
                label, bus_crop = result

                if label == "bus_detected":

                    speak("Bus detected, reading details")

                    text = read_text_from_image(bus_crop)
                    print("OCR TEXT:", text)

                    if text:
                        bus_msg = transport.detect_bus(text)
                        speak(bus_msg)
                    else:
                        speak("Unable to read bus details")

            # 🚶 OBSTACLE ALERT
            elif isinstance(result, str):

                if "person" in result or "car" in result:
                    speak("Obstacle ahead, please step aside")
                else:
                    speak(result)

        # 🧭 NAVIGATION
        if frame_count % 30 == 0:

            nav_msg = nav.get_next_instruction()

            if nav_msg is None:
                nav.current_step = 0
                nav_msg = nav.get_next_instruction()

            if nav_msg:
                speak(nav_msg)

        # DISPLAY
        cv2.imshow("Smart Glass System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()