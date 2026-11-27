import joblib
import pandas as pd
import os

# Load model and encoders from models folder
model_path = os.path.join("models", "xgb_accident_model.pkl")
encoder_path = os.path.join("models", "label_encoders.pkl")

model = joblib.load(model_path)
label_encoders = joblib.load(encoder_path)

def predict_risk(features: dict):
    """
    Predict accident risk level.
    Returns:
        pred (int)  -> numeric class (e.g., 0, 1, 2)
        prob (array) -> probability array for each class
    """
    input_df = pd.DataFrame([features])

    # Encode categorical features
    for col, le in label_encoders.items():
        if col in input_df.columns:
            if input_df[col].iloc[0] not in le.classes_:
                input_df[col] = le.transform([le.classes_[0]])
            else:
                input_df[col] = le.transform(input_df[col])

    pred = model.predict(input_df)[0]  # numeric
    prob = model.predict_proba(input_df)[0]  # array

    return int(pred), prob
