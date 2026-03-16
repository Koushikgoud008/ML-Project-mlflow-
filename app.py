import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv
from supabase import create_client, Client

# Import our custom prediction pipeline
from src.pipeline.predict import PredictPipeline, CustomData
from src.logger import logging

# Load the secret keys from your .env file
load_dotenv()

# Initialize Supabase Connection
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = None
if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("✅ Successfully connected to Supabase Cloud Database")
else:
    print("⚠️ Warning: Supabase credentials missing from .env file!")

# Initialize the FastAPI application
app = FastAPI(
    title="Intelligent Log Anomaly Detector",
    description="API for detecting server anomalies in real-time.",
    version="1.0.0"
)

class LogMetrics(BaseModel):
    error_count: int
    warn_count: int
    info_count: int
    log_rate: int

@app.get("/")
def home():
    return {"status": "API is live and connected to database."}

@app.post("/predict")
def detect_anomaly(metrics: LogMetrics):
    logging.info("Received new log metrics for prediction.")
    try:
        custom_data = CustomData(
            error_count=metrics.error_count,
            warn_count=metrics.warn_count,
            info_count=metrics.info_count,
            log_rate=metrics.log_rate
        )
        
        pred_df = custom_data.get_data_as_data_frame()
        predict_pipeline = PredictPipeline()
        prediction = predict_pipeline.predict(pred_df)
        
        is_anomaly = bool(prediction[0] == -1)
        
        root_cause = None
        suggested_fix = None
        
        if is_anomaly:
            if metrics.error_count > 15:
                root_cause = "Database timeout errors detected."
                suggested_fix = "Restart database connection pool."
            else:
                root_cause = "Unusual traffic spike."
                suggested_fix = "Monitor server load."

        response = {
            "server_status": "🚨 Anomaly Detected" if is_anomaly else "✅ Normal",
            "is_anomaly": is_anomaly,
            "analyzed_metrics": metrics.model_dump(),
            "root_cause": root_cause,
            "suggested_fix": suggested_fix
        }

        # --- ☁️ SUPABASE CLOUD LOGGING ---
        if supabase:
            db_record = {
                "error_count": metrics.error_count,
                "log_rate": metrics.log_rate,
                "is_anomaly": is_anomaly,
                "root_cause": root_cause,
                "suggested_fix": suggested_fix
            }
            # Insert the record into the 'predictions' table
            supabase.table("predictions").insert(db_record).execute()
            logging.info("Successfully logged prediction to Supabase.")

        return response

    except Exception as e:
        logging.error(f"Prediction API Error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error during prediction.")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)