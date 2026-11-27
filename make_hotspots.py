import pandas as pd

# Load your sample data
df = pd.read_csv("sample_data/historical_accidents_sample.csv")

# Rename columns to match what the map code expects
df2 = df.rename(columns={"Start_Lat": "lat", "Start_Lng": "lng"})
df2["desc"] = "Severity: " + df2["Accident_Severity"].astype(str)

# Save only the needed columns for the map
df2[["lat", "lng", "desc"]].to_csv("sample_data/accident_hotspots.csv", index=False)