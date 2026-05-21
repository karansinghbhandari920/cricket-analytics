import pandas as pd

df = pd.read_csv("all_matches.csv")

df.head(5000).to_csv("sample.csv", index=False)

print("sample.csv created")
