import sys
import os
import pandas as pd
import numpy as np
from dataclasses import dataclass
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.exception import CustomException
from src.logger import logging
from src.utils import save_object

@dataclass
class DataTransformationConfig:
    preprocessor_obj_file_path = os.path.join('artifacts', "preprocessor.pkl")

class DataTransformation:
    def __init__(self):
        self.data_transformation_config = DataTransformationConfig()

    def aggregate_logs(self, df):
        """Groups raw text logs into 1-minute time windows and extracts numerical features."""
        try:
            # 1. Convert timestamp strings to actual datetime objects
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # 2. Create numerical dummy columns for counting
            df['error_count'] = (df['level'] == 'ERROR').astype(int)
            df['warn_count'] = (df['level'] == 'WARN').astype(int)
            df['info_count'] = (df['level'] == 'INFO').astype(int)
            
            # 3. Set timestamp as the index so pandas can group by time
            df.set_index('timestamp', inplace=True)
            
            # 4. Resample into 1-minute windows ('1min') and sum the counts
            aggregated = df.resample('1min').agg({
                'error_count': 'sum',
                'warn_count': 'sum',
                'info_count': 'sum',
                'level': 'count' # This counts total logs in that minute
            }).rename(columns={'level': 'log_rate'})
            
            # 5. Calculate the error ratio
            aggregated['error_ratio'] = np.where(
                aggregated['log_rate'] > 0, 
                aggregated['error_count'] / aggregated['log_rate'], 
                0
            )
            
            # 6. Drop empty minutes and reset the index
            aggregated = aggregated[aggregated['log_rate'] > 0].reset_index()
            return aggregated
            
        except Exception as e:
            raise CustomException(e, sys)

    def get_data_transformer_object(self):
        """Creates a mathematical pipeline to scale our numerical features."""
        try:
            numerical_columns = ['error_count', 'warn_count', 'info_count', 'log_rate', 'error_ratio']
            
            # StandardScaler ensures no single feature dominates the ML model
            num_pipeline = Pipeline(
                steps=[
                    ("scaler", StandardScaler())
                ]
            )
            
            preprocessor = ColumnTransformer(
                transformers=[
                    ("num_pipeline", num_pipeline, numerical_columns)
                ]
            )
            return preprocessor
            
        except Exception as e:
            raise CustomException(e, sys)

    def initiate_data_transformation(self, train_path, test_path):
        try:
            logging.info("Reading train and test data")
            train_df = pd.read_csv(train_path)
            test_df = pd.read_csv(test_path)

            logging.info("Aggregating raw logs into time windows")
            train_agg = self.aggregate_logs(train_df)
            test_agg = self.aggregate_logs(test_df)

            logging.info("Loading the StandardScaler pipeline")
            preprocessing_obj = self.get_data_transformer_object()

            numerical_columns = ['error_count', 'warn_count', 'info_count', 'log_rate', 'error_ratio']

            logging.info("Applying Standard Scaling to training and testing data")
            
            # Fit & transform the training data
            train_scaled_features = preprocessing_obj.fit_transform(train_agg[numerical_columns])
            
            # ONLY transform the test data (to prevent data leakage)
            test_scaled_features = preprocessing_obj.transform(test_agg[numerical_columns])

            # Convert numpy arrays back to DataFrames for easy handling
            train_scaled_df = pd.DataFrame(train_scaled_features, columns=numerical_columns)
            test_scaled_df = pd.DataFrame(test_scaled_features, columns=numerical_columns)

            logging.info("Saving preprocessing object to artifacts")
            save_object(
                file_path=self.data_transformation_config.preprocessor_obj_file_path,
                obj=preprocessing_obj
            )
            
            # Save the transformed dataframes to artifacts so we can feed them to the model next
            train_scaled_df.to_csv(os.path.join('artifacts', 'train_transformed.csv'), index=False)
            test_scaled_df.to_csv(os.path.join('artifacts', 'test_transformed.csv'), index=False)

            logging.info("Data Transformation complete.")

            return (
                train_scaled_df,
                test_scaled_df,
                self.data_transformation_config.preprocessor_obj_file_path,
            )
            
        except Exception as e:
            raise CustomException(e, sys)

# Trigger for testing
if __name__ == "__main__":
    obj = DataTransformation()
    train_data, test_data, preprocessor_path = obj.initiate_data_transformation(
        'artifacts/train.csv', 
        'artifacts/test.csv'
    )
    print("✅ Transformation successful! Processed Train Data Shape:", train_data.shape)