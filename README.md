# 🛡️ Intelligent Log Anomaly Detection & Root Cause Analysis System

## Project Overview

Modern applications generate thousands of logs every minute. Engineers often struggle to manually monitor these logs and identify abnormal patterns such as sudden spikes in errors, system failures, or service degradation.

This project builds an **AI-powered log monitoring system** that automatically:
1. Collects logs from applications
2. Processes and converts logs into structured data
3. Uses **unsupervised machine learning (Isolation Forest)** to detect anomalies
4. Performs **root cause analysis (NLP/Clustering)** to identify the likely source of the issue
5. Tracks model experiments using **MLflow**
6. Displays system health and alerts through a **Streamlit real-time monitoring dashboard**

The system simulates a mini intelligent monitoring platform similar to tools like Datadog, Splunk, and NewRelic.

---

## 🏗️ Technology Stack

* **Backend & API:** FastAPI, Uvicorn, Pydantic
* **Database:** Supabase (PostgreSQL)
* **Frontend Dashboard:** Streamlit
* **Machine Learning:** Scikit-learn (Isolation Forest), MLflow (Experiment Tracking)
* **Data Processing:** Pandas, NumPy, Regex
* **NLP (Root Cause Analysis):** TF-IDF Vectorization, Clustering (K-Means)

---

## 📂 Modular Project Structure

```text
ML_PROJECT/
├── artifacts/                    # Saved ML models (model.pkl) and transformed datasets
├── dashboard/
│   └── streamlit_app.py          # Streamlit monitoring frontend
├── mlruns/                       # MLflow experiment tracking logs
├── notebook/
│   └── data/
│       └── log_generator.py      # Script to simulate raw server traffic
├── src/                          # Core Machine Learning Package
│   ├── components/               # ML Lifecycle stages
│   │   ├── __init__.py
│   │   ├── data_ingestion.py     # Reads raw logs and splits train/test data
│   │   ├── data_transformation.py# Time-window aggregation and standard scaling
│   │   └── model_trainer.py      # Trains the AI and logs metrics to MLflow
│   ├── pipeline/                 
│   │   ├── __init__.py
│   │   ├── predict.py            # Inference pipeline for the FastAPI backend
│   │   └── train.py              # Orchestrates the entire training lifecycle
│   ├── __init__.py
│   ├── exception.py              # Custom detailed error handling
│   ├── logger.py                 # System execution logging
│   └── utils.py                  # Helper functions (save/load objects)
├── .env                          # Secret API keys (Not tracked in git)
├── app.py                        # FastAPI Backend Server
├── requirements.txt              # Project dependencies
└── setup.py                      # Makes 'src' an installable Python package
```
## ⚙️ Setup & Installation

1. Environment Setup
    Clone the repository and navigate to the project directory:
    ```text 
    git clone <your-repo-link> 
    cd ML_Project 
    ```

    Create and activate a virtual environment:
    ```text
    # Windows
    python -m venv venv
    venv\Scripts\activate

    # macOS/Linux
    python3 -m venv venv
    source venv/bin/activate

    ```

2. Install Dependencies
    Install all required packages and the local src package in editable mode:

    ```text
    pip install -r requirements.txt
    pip install -e .
    ```
3. Database Configuration (Supabase)
    Create a new project in Supabase and run the following SQL in the Supabase SQL Editor to create the necessary tables:

    ```text 
    CREATE TABLE logs (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    level VARCHAR(10),
    message TEXT,
    service_name VARCHAR(50) DEFAULT 'API-SERVER-01'
    );

    CREATE TABLE predictions (
        id SERIAL PRIMARY KEY,
        timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        error_count INT,
        log_rate INT,
        is_anomaly BOOLEAN,
        root_cause TEXT,
        suggested_fix TEXT
    ); 
    ```

## 🚀 Execution Guide
Follow these steps to run the complete end-to-end system. You will need multiple terminal windows open for the backend, frontend, and MLflow.

**Step 1:** Generate Training Data
Run the simulator to create raw_logs.csv with a mix of normal traffic and simulated anomalies.
``` python notebook/data/log_generator.py ```

**Step 2:** Train the AI Model & Track via MLflow
Run the master training pipeline. This ingests data, transforms it, trains the Isolation Forest, and logs the run parameters to MLflow.

``` python -m src.pipeline.train ```

**Step 3:** Start the Backend API
Launch the FastAPI server to handle live predictions and database logging.
``` python app.py ```

**Step 4:** Start the Monitoring Dashboard

``` python -m streamlit run dashboard/streamlit_app.py ```

**Step 5:** View MLflow Metrics

``` python -m mlflow ui ```

Access the dashboard at ``` http://127.0.0.1:5000. ```