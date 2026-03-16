import os
import sys
import pandas as pd
from src.exception import CustomException
from src.logger import logging
from dataclasses import dataclass
from sklearn.model_selection import train_test_split

# Dataclass is a clean way to define configuration variables (file paths)
@dataclass
class DataIngestionConfig:
    train_data_path: str = os.path.join('artifacts', "train.csv")
    test_data_path: str = os.path.join('artifacts', "test.csv")
    raw_data_path: str = os.path.join('artifacts', "data.csv")

class DataIngestion:
    def __init__(self):
        self.ingestion_config = DataIngestionConfig()

    def initiate_data_ingestion(self):
        logging.info("Entered the Data Ingestion component")
        try:
            # Step 1: Read the raw data
            df = pd.read_csv('notebook/data/raw_logs.csv')
            logging.info('Successfully read the raw dataset into a Pandas DataFrame')

            # Step 2: Create the 'artifacts' folder if it doesn't exist
            os.makedirs(os.path.dirname(self.ingestion_config.train_data_path), exist_ok=True)

            # Step 3: Save a copy of the raw data in artifacts
            df.to_csv(self.ingestion_config.raw_data_path, index=False, header=True)

            # Step 4: Split the data into Train (80%) and Test (20%) sets
            logging.info("Initiating Train-Test split")
            train_set, test_set = train_test_split(df, test_size=0.2, random_state=42)

            # Step 5: Save Train and Test sets into the artifacts folder
            train_set.to_csv(self.ingestion_config.train_data_path, index=False, header=True)
            test_set.to_csv(self.ingestion_config.test_data_path, index=False, header=True)

            logging.info("Data Ingestion completed successfully")

            return (
                self.ingestion_config.train_data_path,
                self.ingestion_config.test_data_path
            )
        except Exception as e:
            raise CustomException(e, sys)

# Quick test to run the ingestion process
if __name__ == "__main__":
    obj = DataIngestion()
    obj.initiate_data_ingestion()