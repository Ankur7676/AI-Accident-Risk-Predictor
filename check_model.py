import joblib, pickle

path = "models/xgb_accident_model.pkl"

try:
    model = joblib.load(path)
    print("✅ Loaded with joblib:", type(model))
except Exception as e:
    print("❌ joblib failed:", e)

try:
    with open(path, "rb") as f:
        model = pickle.load(f)
    print("✅ Loaded with pickle:", type(model))
except Exception as e:
    print("❌ pickle failed:", e)
