import os
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import numpy as np

MODEL_OUT = os.path.join("models", "accident_severity_pipeline.pkl")
DATA_IN = os.path.join("sample_data", "historical_accidents_sample.csv")

def featurize_enhanced(df):
    """
    Enhanced featurization to match Streamlit app requirements
    """
    df = df.copy()
    
    # Basic datetime features
    if "Start_Time" in df.columns:
        df["Start_Time"] = pd.to_datetime(df["Start_Time"], errors="coerce")
        df["hour"] = df["Start_Time"].dt.hour.fillna(12).astype(int)
        df["day_of_week"] = df["Start_Time"].dt.dayofweek.fillna(0).astype(int)
        df["month"] = df["Start_Time"].dt.month.fillna(6).astype(int)
    else:
        df["hour"] = 12
        df["day_of_week"] = 0
        df["month"] = 6
    
    # Required coordinates
    if "Start_Lat" not in df.columns:
        df["Start_Lat"] = 12.9716  # Default to Bangalore
    if "Start_Lng" not in df.columns:
        df["Start_Lng"] = 77.5946
    
    # Create comprehensive feature set matching Streamlit app
    features = {
        # Basic geographic features
        "longitude": df["Start_Lng"],
        "latitude": df["Start_Lat"],
        
        # Time features
        "hour": df["hour"],
        "day_of_week": df["day_of_week"],
        "month": df["month"],
        
        # Road and environmental features (with defaults)
        "Speed_limit": df.get("Speed_Limit", 60),
        "Number_of_Vehicles": df.get("Number_of_Vehicles", 1),
        "Number_of_Casualties": df.get("Number_of_Casualties", 0),
        
        # Categorical features encoded as numeric
        "Weather_Code": 1,  # Default: Fine no high winds
        "Road_Surface_Code": 1,  # Default: Dry
        "Light_Condition_Code": 1,  # Default: Daylight
        "Urban_or_Rural_Area": 1,  # Default: Urban
        "Vehicle_Type": 1,  # Default: Car
        "Road_Type": 1,  # Default: Single carriageway
        "Junction_Detail": 0,  # Default: No junction
        "Pedestrian_Crossing": 0,  # Default: No crossing
        
        # Historical context (defaults for training)
        "Historical_Accident_Count": 0,
        "Average_Accident_Severity": 0
    }
    
    # Create feature DataFrame
    X = pd.DataFrame(features)
    
    # Handle target variable
    if "Severity" in df.columns:
        y = df["Severity"]
        # Map severity to risk levels (1-3) if needed
        if y.max() > 3:
            y = y.clip(upper=3)  # Cap at 3 for classification
    else:
        raise KeyError("Severity column missing from dataframe")
    
    return X, y

def create_synthetic_features(X):
    """
    Create additional synthetic features for better model performance
    """
    X = X.copy()
    
    # Time-based features
    X["is_rush_hour"] = ((X["hour"] >= 7) & (X["hour"] <= 9)) | ((X["hour"] >= 17) & (X["hour"] <= 19))
    X["is_night"] = (X["hour"] >= 20) | (X["hour"] <= 5)
    X["is_weekend"] = (X["day_of_week"] >= 5)
    
    # Geographic features
    X["distance_from_city_center"] = np.sqrt(
        (X["latitude"] - 12.9716)**2 + (X["longitude"] - 77.5946)**2
    )
    
    return X

def main():
    # Create directories
    os.makedirs("models", exist_ok=True)
    
    try:
        # Load data
        print("Loading data...")
        df = pd.read_csv(DATA_IN)
        print(f"Data loaded: {len(df)} records")
        
        # Enhanced featurization
        print("Creating features...")
        X, y = featurize_enhanced(df)
        
        # Add synthetic features
        X = create_synthetic_features(X)
        
        print(f"Features: {X.columns.tolist()}")
        print(f"Target distribution:\n{y.value_counts().sort_index()}")
        
        # Clean data
        mask = y.notna()
        X = X.loc[mask]
        y = y.loc[mask]
        
        # Ensure target is integer (1, 2, 3)
        y = y.astype(int)
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"Training set: {X_train.shape}")
        print(f"Test set: {X_test.shape}")
        
        # Enhanced XGBoost classifier
        xgb_clf = xgb.XGBClassifier(
            use_label_encoder=False,
            eval_metric="mlogloss",
            random_state=42,
            n_estimators=300,
            max_depth=8,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            verbosity=1,
        )
        
        # Create pipeline
        pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("xgb", xgb_clf),
        ])
        
        # Train model
        print("Training model...")
        pipeline.fit(X_train, y_train)
        
        # Evaluate model
        print("Evaluating model...")
        y_pred = pipeline.predict(X_test)
        
        accuracy = accuracy_score(y_test, y_pred)
        print(f"Accuracy: {accuracy:.4f}")
        
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        print("\nConfusion Matrix:")
        print(confusion_matrix(y_test, y_pred))
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': X.columns,
            'importance': pipeline.named_steps['xgb'].feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nTop 10 Feature Importances:")
        print(feature_importance.head(10))
        
        # Save model
        joblib.dump(pipeline, MODEL_OUT)
        print(f"\n✅ Model pipeline saved to {MODEL_OUT}")
        
        # Also save feature names for reference
        feature_info = {
            'feature_names': X.columns.tolist(),
            'feature_importance': feature_importance.to_dict('records'),
            'training_samples': len(X_train),
            'test_accuracy': accuracy
        }
        
        joblib.dump(feature_info, os.path.join("models", "feature_info.pkl"))
        print("✅ Feature information saved")
        
    except Exception as e:
        print(f"❌ Error during training: {e}")
        raise

def validate_model_compatibility():
    """
    Validate that the trained model works with Streamlit app expectations
    """
    try:
        # Load the model
        pipeline = joblib.load(MODEL_OUT)
        
        # Create sample input matching Streamlit app format
        sample_input = pd.DataFrame([{
            "longitude": 77.5946,
            "latitude": 12.9716,
            "Speed_limit": 60,
            "Number_of_Vehicles": 1,
            "Number_of_Casualties": 0,
            "hour": 14,
            "day_of_week": 2,
            "month": 6,
            "Weather_Code": 1,
            "Road_Surface_Code": 1,
            "Light_Condition_Code": 1,
            "Urban_or_Rural_Area": 1,
            "Vehicle_Type": 1,
            "Road_Type": 1,
            "Junction_Detail": 0,
            "Pedestrian_Crossing": 0,
            "Historical_Accident_Count": 0,
            "Average_Accident_Severity": 0,
            "is_rush_hour": 0,
            "is_night": 0,
            "is_weekend": 0,
            "distance_from_city_center": 0.0
        }])
        
        # Test prediction
        prediction = pipeline.predict(sample_input)
        probability = pipeline.predict_proba(sample_input)
        
        print(f"✅ Model compatibility test passed!")
        print(f"   Prediction: {prediction[0]}")
        print(f"   Probabilities: {probability[0]}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model compatibility test failed: {e}")
        return False

if __name__ == "__main__":
    main()
    
    # Validate model works with Streamlit app
    print("\n" + "="*50)
    print("VALIDATING MODEL COMPATIBILITY")
    print("="*50)
    validate_model_compatibility()