import requests

class NavigationController:

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OSRM_URL = "https://router.project-osrm.org/route/v1/foot"

    def __init__(self):
        self.steps = []
        self.current_step = 0
        self.headers = {"User-Agent": "SmartGlassesApp"}

    def _geocode(self, place):
        params = {"q": place, "format": "json", "limit": 1}
        try:
            res = requests.get(self.NOMINATIM_URL, params=params, headers=self.headers)
            data = res.json()
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
        except:
            pass
        return None

    def load_route(self, origin, destination):

        o = self._geocode(origin)
        d = self._geocode(destination)

        if not o or not d:
            print("[NAV] Using fallback route")
            self.steps = [
                "Go straight",
                "Turn left",
                "Walk 50 meters",
                "Destination reached"
            ]
            self.current_step = 0
            return

        url = f"{self.OSRM_URL}/{o[1]},{o[0]};{d[1]},{d[0]}"
        params = {"steps": "true"}

        try:
            res = requests.get(url, params=params).json()

            self.steps = []

            for leg in res["routes"][0]["legs"]:
                for step in leg["steps"]:

                    instruction = step["maneuver"]["type"]

                    # ✅ Convert to readable text
                    if instruction == "turn":
                        text = "Turn"
                    elif instruction == "depart":
                        text = "Start walking"
                    elif instruction == "arrive":
                        text = "You reached destination"
                    else:
                        text = "Continue"

                    self.steps.append(text)

            self.current_step = 0

        except:
            print("[NAV] Error, using fallback")
            self.steps = [
                "Go straight",
                "Turn right",
                "Destination reached"
            ]
            self.current_step = 0

    def get_next_instruction(self):

        if self.current_step < len(self.steps):
            step = self.steps[self.current_step]
            self.current_step += 1
            return step

        return "You reached destination"
if __name__ == "__main__":
    nav = NavigationController()
    nav.load_route("Gandhipuram", "Coimbatore Railway Station")

for _ in range(6):
    print(nav.get_next_instruction())