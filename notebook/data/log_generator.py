import pandas as pd
import random
from datetime import datetime, timedelta
import os

# Ensure the directory exists
os.makedirs('notebook/data', exist_ok=True)

def generate_logs(num_records=1000):
    data = []
    start_time = datetime.now()
    
    # Skew the logs so 'INFO' is the most common (normal behavior)
    levels = ['INFO', 'INFO', 'INFO', 'INFO', 'WARN', 'ERROR'] 
    
    messages = {
        'INFO': ['User login success', 'Request processed', 'Data fetched successfully'],
        'WARN': ['High memory usage detected', 'Response time slowing down'],
        'ERROR': ['Database connection failed', 'Timeout error', 'API rate limit exceeded']
    }

    for i in range(num_records):
        timestamp = start_time + timedelta(seconds=i*2) # 1 log every 2 seconds
        level = random.choice(levels)
        
        # 🚨 SIMULATE AN ANOMALY: Between record 400 and 450, force a bunch of errors
        if 400 < i < 450:
            level = 'ERROR'
        
        message = random.choice(messages[level])
        data.append([timestamp.strftime('%Y-%m-%d %H:%M:%S'), level, message])
        
    df = pd.DataFrame(data, columns=['timestamp', 'level', 'message'])
    
    # Save to the notebook/data folder
    file_path = 'notebook/data/raw_logs.csv'
    df.to_csv(file_path, index=False)
    print(f"✅ Generated {num_records} logs and saved to {file_path}")

if __name__ == "__main__":
    generate_logs()