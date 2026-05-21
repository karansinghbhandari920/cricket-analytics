import pandas as pd
import json
import os

deliveries = []

json_folder = "all_male_json"

files = [
    f for f in os.listdir(json_folder)
    if f.endswith(".json")
]

for filename in files:

    filepath = os.path.join(json_folder, filename)

    with open(filepath, "r") as file:

        data = json.load(file)

        for inning in data.get("innings", []):

            for over in inning.get("overs", []):

                for delivery in over.get("deliveries", []):

                    deliveries.append({

                        "Match": filename,

                        "Batter": delivery.get("batter"),

                        "Bowler": delivery.get("bowler"),

                        "Runs": delivery["runs"]["batter"],

                        "Ball": 1,

                        "Six": 1 if delivery["runs"]["batter"] == 6 else 0,

                        "Wicket": 1 if "wickets" in delivery else 0
                    })

df = pd.DataFrame(deliveries)

df.to_csv("all_matches.csv", index=False)

print("CSV CREATED SUCCESSFULLY")
print(df.head())