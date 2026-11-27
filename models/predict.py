import xgboost as xgb
import pandas as pd

class SeverityModel:
    def __init__(self, path='model/xgb_severity.json'):
        self.model = xgb.XGBClassifier()
        self.model.load_model(path)

    def predict(self, hour, lat, lng):
        df = pd.DataFrame([{'hour': hour, 'lat': lat, 'lng': lng}])
        return