import os
import sys
import pandas as pd
from src.exception import CustomException
from src.utils import load_object

class PredictPipeline:
    def __init__(self):
        pass

    def predict(self, features):
        try:
            model_path = os.path.join("artifacts", "model.pkl")
            preprocessor_path = os.path.join("artifacts", "preprocessor.pkl")
            
            # Load the AI model and the mathematical scaler
            model = load_object(file_path=model_path)
            preprocessor = load_object(file_path=preprocessor_path)
            
            # Scale the incoming live data
            data_scaled = preprocessor.transform(features)
            
            # Make the prediction (Isolation Forest returns 1 for Normal, -1 for Anomaly)
            preds = model.predict(data_scaled)
            
            return preds
        except Exception as e:
            raise CustomException(e, sys)

class CustomData:
    """This class maps the inputs from your API/Dashboard to your ML model."""
    def __init__(self, error_count: int, warn_count: int, info_count: int, log_rate: int):
        self.error_count = error_count
        self.warn_count = warn_count
        self.info_count = info_count
        self.log_rate = log_rate
        # Calculate the error ratio automatically so the user doesn't have to
        self.error_ratio = error_count / log_rate if log_rate > 0 else 0

    def get_data_as_data_frame(self):
        try:
            custom_data_input_dict = {
                "error_count": [self.error_count],
                "warn_count": [self.warn_count],
                "info_count": [self.info_count],
                "log_rate": [self.log_rate],
                "error_ratio": [self.error_ratio],
            }
            return pd.DataFrame(custom_data_input_dict)
        except Exception as e:
            raise CustomException(e, sys)

# Trigger for testing
if __name__ == "__main__":
    try:
        pipeline = PredictPipeline()

        # 🟢 TEST 1: Simulate a NORMAL minute of server traffic (Lots of INFO, no ERRORs)
        print("--- Testing NORMAL Server Traffic ---")
        normal_data = CustomData(error_count=0, warn_count=2, info_count=45, log_rate=47)
        df_normal = normal_data.get_data_as_data_frame()
        
        result_normal = pipeline.predict(df_normal)
        
        if result_normal[0] == 1:
            print("✅ Output: NORMAL server behavior.\n")
        else:
            print("🚨 Output: ANOMALY detected!\n")

        # 🔴 TEST 2: Simulate an ANOMALOUS minute (Database crash, huge spike in ERRORs)
        print("--- Testing ANOMALOUS Server Traffic ---")
        bad_data = CustomData(error_count=35, warn_count=5, info_count=10, log_rate=50)
        df_bad = bad_data.get_data_as_data_frame()
        
        result_bad = pipeline.predict(df_bad)
        
        if result_bad[0] == 1:
            print("✅ Output: NORMAL server behavior.")
        else:
            print("🚨 Output: ANOMALY detected!")

    except Exception as e:
        print(f"Error during prediction: {e}")