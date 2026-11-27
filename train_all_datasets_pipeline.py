import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

# ----------------------------------------------------
# 1️⃣ Load all datasets
# ----------------------------------------------------
print("🔹 Loading datasets...")
us_df = pd.read_csv("data/US_Accidents_March23.csv")
accident_df = pd.read_csv("data/accidents.csv")
vehicle_df = pd.read_csv("data/vehicles.csv")
casualty_df = pd.read_csv("data/casualties.csv")
state_df = pd.read_csv("data/state_statistics.csv")

# ----------------------------------------------------
# 2️⃣ Merge datasets
# ----------------------------------------------------
print("🔹 Merging datasets...")

# Ensure key columns exist
if 'Accident_ID' in us_df.columns:
    merged_df = us_df.merge(accident_df, on='Accident_ID', how='left')
else:
    merged_df = us_df.copy()

if 'Accident_ID' in vehicle_df.columns:
    merged_df = merged_df.merge(vehicle_df, on='Accident_ID', how='left')

if 'Accident_ID' in casualty_df.columns:
    merged_df = merged_df.merge(casualty_df, on='Accident_ID', how='left')

# Merge state info if available
if 'State' in merged_df.columns and 'State' in state_df.columns:
    merged_df = merged_df.merge(state_df, on='State', how='left')

print(f"✅ Final merged shape: {merged_df.shape}")

# ----------------------------------------------------
# 3️⃣ Preprocess and select features
# ----------------------------------------------------
print("🔹 Selecting features and cleaning data...")

merged_df.rename(columns={
    "Distance(mi)": "Distance",
    "Temperature(F)": "Temperature",
    "Wind_Chill(F)": "Wind Chill",
    "Humidity(%)": "Humidity",
    "Pressure(in)": "Pressure",
    "Visibility(mi)": "Visibility",
    "Wind_Speed(mph)": "Wind Speed",
    "Precipitation(in)": "Precipitation",
    "Weather_Condition": "Weather Condition",
    "Sunrise_Sunset": "Sunrise/Sunset",
    "Civil_Twilight": "Civil Twilight",
    "Nautical_Twilight": "Nautical Twilight",
    "Astronomical_Twilight": "Astronomical Twilight"
}, inplace=True, errors='ignore')

# Choose important columns for prediction
features = [
    "Start_Lat", "Start_Lng", "Distance", "City", "County", "State",
    "Timezone", "Temperature", "Wind Chill", "Humidity", "Pressure",
    "Visibility", "Wind_Direction", "Wind Speed", "Precipitation",
    "Weather Condition", "Sunrise/Sunset", "Civil Twilight",
    "Nautical Twilight", "Astronomical Twilight"
]

target = "Severity"

merged_df = merged_df[features + [target]].dropna()

# ----------------------------------------------------
# 4️⃣ Train/Test Split
# ----------------------------------------------------
print("🔹 Splitting data into train and test...")
X = merged_df[features]
y = merged_df[target] - 1  # Convert Severity [1–4] → [0–3]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ----------------------------------------------------
# 5️⃣ Build preprocessing + model pipeline
# ----------------------------------------------------
print("🔹 Building preprocessing pipeline...")

numeric_features = [
    "Start_Lat", "Start_Lng", "Distance", "Temperature",
    "Wind Chill", "Humidity", "Pressure", "Visibility",
    "Wind Speed", "Precipitation"
]

categorical_features = [
    "City", "County", "State", "Timezone", "Wind_Direction",
    "Weather Condition", "Sunrise/Sunset", "Civil Twilight",
    "Nautical Twilight", "Astronomical Twilight"
]

numeric_transformer = StandardScaler()
categorical_transformer = OneHotEncoder(handle_unknown="ignore")

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_features),
        ("cat", categorical_transformer, categorical_features)
    ]
)

# ----------------------------------------------------
# 6️⃣ Create and train model
# ----------------------------------------------------
print("🔹 Training model...")

pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", XGBClassifier(
        n_estimators=250,
        learning_rate=0.1,
        max_depth=7,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        use_label_encoder=False,
        eval_metric="mlogloss"
    ))
])

pipeline.fit(X_train, y_train)

# ----------------------------------------------------
# 7️⃣ Save trained pipeline
# ----------------------------------------------------
os.makedirs("models", exist_ok=True)
joblib.dump(pipeline, "models/accident_severity_pipeline.pkl")

print("✅ Model training complete!")
print("🎯 Saved model at: models/accident_severity_pipeline.pkl")
