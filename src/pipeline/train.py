import sys
from src.exception import CustomException
from src.logger import logging

# Import all the components we built
from src.components.data_ingestion import DataIngestion
from src.components.data_transformation import DataTransformation
from src.components.model_trainer import ModelTrainer

class TrainPipeline:
    def __init__(self):
        pass

    def run_pipeline(self):
        """Runs the entire ML lifecycle from raw data to saved AI model."""
        try:
            logging.info("🚀 Starting the full Training Pipeline...")

            # --- Step 1: Data Ingestion ---
            logging.info("Starting Step 1: Data Ingestion")
            ingestion = DataIngestion()
            train_data_path, test_data_path = ingestion.initiate_data_ingestion()
            
            # --- Step 2: Data Transformation ---
            logging.info("Starting Step 2: Data Transformation")
            transformation = DataTransformation()
            train_df, test_df, preprocessor_path = transformation.initiate_data_transformation(
                train_path=train_data_path, 
                test_path=test_data_path
            )
            
            # --- Step 3: Model Training ---
            logging.info("Starting Step 3: Model Training")
            trainer = ModelTrainer()
            # We pass the path to the newly transformed training data
            transformed_train_path = 'artifacts/train_transformed.csv'
            model_path = trainer.initiate_model_trainer(train_data_path=transformed_train_path)

            logging.info("✅ Training Pipeline Completed Successfully!")
            print(f"\n✅ Pipeline complete! Your fresh AI model is saved at: {model_path}\n")

        except Exception as e:
            logging.error("❌ Training Pipeline Failed!")
            raise CustomException(e, sys)

# Trigger to run the full pipeline
if __name__ == "__main__":
    pipeline = TrainPipeline()
    pipeline.run_pipeline()