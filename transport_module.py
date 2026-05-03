import pandas as pd

class TransportModule:

    def __init__(self, dataset_path="bus_dataset.csv"):
        try:
            self.bus_df = pd.read_csv(dataset_path)
            print("[TRANSPORT] Dataset loaded successfully")
        except Exception as e:
            print("[TRANSPORT] Error loading dataset:", e)
            self.bus_df = None

    def detect_bus(self, text):

        if self.bus_df is None:
            return "Bus data not available"

        for _, row in self.bus_df.iterrows():

            destination = str(row["destination"]).lower()

            if destination in text.lower():
                return f"Bus {row['bus_number']} from {row['pickup']} to {row['destination']}"

        return "Bus not found"


# ✅ TEST CODE (OUTSIDE CLASS)
if __name__ == "__main__":
    tm = TransportModule()

    test_text ="Gandhipuram"

    result = tm.detect_bus(test_text)

    print("OUTPUT:", result)