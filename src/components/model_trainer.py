import os
import sys
import pandas as pd
from dataclasses import dataclass
from sklearn.ensemble import IsolationForest
import mlflow
import mlflow.sklearn

from src.exception import CustomException
from src.logger import logging
from src.utils import save_object

@dataclass
class ModelTrainerConfig:
    trained_model_file_path = os.path.join("artifacts", "model.pkl")

class ModelTrainer:
    def __init__(self):
        self.model_trainer_config = ModelTrainerConfig()

    def initiate_model_trainer(self, train_data_path):
        try:
            logging.info("Loading transformed training data")
            train_df = pd.read_csv(train_data_path)

            # Define our model parameters
            contamination_rate = 0.05
            random_state = 42

            # --- 🚀 START MLFLOW TRACKING ---
            # Set a name for the experiment so it's easy to find in the dashboard
            mlflow.set_experiment("Log_Anomaly_Detection")
            
            with mlflow.start_run():
                logging.info("Initializing Isolation Forest Model")
                model = IsolationForest(
                    contamination=contamination_rate, 
                    random_state=random_state
                )

                logging.info("Training the model on the numerical features")
                model.fit(train_df)

                # 1. Log the parameters we used
                mlflow.log_param("contamination", contamination_rate)
                mlflow.log_param("random_state", random_state)
                mlflow.log_param("model_type", "IsolationForest")

                # 2. Log the actual model to MLflow's artifact store
                mlflow.sklearn.log_model(model, "model")
                
                logging.info("Successfully logged parameters and model to MLflow")
            # --- END MLFLOW TRACKING ---

            # We still save the local .pkl file so your FastAPI app keeps working seamlessly
            logging.info(f"Saving the local trained model to {self.model_trainer_config.trained_model_file_path}")
            save_object(
                file_path=self.model_trainer_config.trained_model_file_path,
                obj=model
            )

            logging.info("Model training completed successfully.")
            return self.model_trainer_config.trained_model_file_path

        except Exception as e:
            raise CustomException(e, sys)

if __name__ == "__main__":
    try:
        obj = ModelTrainer()
        model_path = obj.initiate_model_trainer('artifacts/train_transformed.csv')
        print(f"✅ Model Training Successful! MLflow run logged.")
    except Exception as e:
        print(f"❌ Error during training: {e}")